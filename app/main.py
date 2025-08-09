from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import time
import uuid
import warnings
import os
from contextlib import asynccontextmanager

# Suppress all deprecation warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*LangChain.*")
warnings.filterwarnings("ignore", message=".*deprecated.*")

# Disable Chroma telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY"] = "False"

from app.core.config import settings
from app.core.logger import get_logger, setup_logging
from app.core.exceptions import SMEScoringException
from app.api.routes import router as main_router
from app.api.scoring_routes import router as scoring_router
from app.api.simulation_routes import router as simulation_router
from app.api.qa_routes import router as qa_router
from app.services.cache_service import llm_cache  # Inicializa cache singleton

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting SME Scoring Backend", 
               version=settings.api_version,
               demo_mode=settings.demo_mode)
    
    # Initialize any startup tasks here
    try:
        # Create necessary directories
        import os
        os.makedirs("./logs", exist_ok=True)
        os.makedirs("./data", exist_ok=True)
        os.makedirs(settings.vector_db_path, exist_ok=True)
        
        # Initialize cache service
        logger.info("Initializing LLM Cache Service for performance optimization")
        cache_stats = llm_cache.get_stats()
        logger.info("Cache initialized", cache_size=cache_stats['cache_size'])
        
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error("Startup failed", error=str(e))
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down SME Scoring Backend")


# Create FastAPI application
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.demo_mode else ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if not settings.demo_mode:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.yourdomain.com"]
    )


# Request middleware for logging and metrics
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests and add request ID."""
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    # Add request ID to request state
    request.state.request_id = request_id
    
    logger.info("Request started",
               request_id=request_id,
               method=request.method,
               url=str(request.url),
               user_agent=request.headers.get("user-agent"))
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        
        logger.info("Request completed",
                   request_id=request_id,
                   status_code=response.status_code,
                   process_time=f"{process_time:.4f}s")
        
        # Add custom headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time:.4f}"
        
        return response
        
    except Exception as e:
        process_time = time.time() - start_time
        logger.error("Request failed",
                    request_id=request_id,
                    error=str(e),
                    process_time=f"{process_time:.4f}s")
        raise


# Exception handlers
@app.exception_handler(SMEScoringException)
async def sme_scoring_exception_handler(request: Request, exc: SMEScoringException):
    """Handle SME Scoring specific exceptions."""
    logger.error("SME Scoring Exception",
                request_id=getattr(request.state, 'request_id', 'unknown'),
                error_code=exc.error_code,
                error_message=exc.message,
                error_id=exc.error_id)
    
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "error_id": exc.error_id,
                "timestamp": exc.timestamp.isoformat(),
                "details": exc.details
            }
        }
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Handle 404 errors."""
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "NOT_FOUND",
                "message": "Endpoint not found",
                "path": str(request.url.path)
            }
        }
    )


@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    """Handle internal server errors."""
    error_id = str(uuid.uuid4())
    logger.error("Internal server error",
                request_id=getattr(request.state, 'request_id', 'unknown'),
                error_id=error_id,
                error=str(exc))
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred",
                "error_id": error_id
            }
        }
    )


# Include routers
app.include_router(main_router, prefix="/api/v1", tags=["Health & Status"])
app.include_router(scoring_router, prefix="/api/v1/scoring", tags=["Risk Scoring"])
app.include_router(simulation_router, prefix="/api/v1/simulation", tags=["What-If Simulation"])
app.include_router(qa_router, prefix="/api/v1/qa", tags=["Q&A System"])


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "description": settings.api_description,
        "demo_mode": settings.demo_mode,
        "endpoints": {
            "health": "/api/v1/health",
            "docs": "/docs",
            "scoring": "/api/v1/scoring/score",
            "simulation": "/api/v1/simulation/simulate",
            "qa": "/api/v1/qa/ask"
        },
        "message": "Welcome to the SME Scoring API! Visit /docs for interactive documentation."
    }


# API version endpoint
@app.get("/api/v1")
async def api_info():
    """API version information."""
    return {
        "version": "v1",
        "title": settings.api_title,
        "demo_mode": settings.demo_mode,
        "features": [
            "Multi-agent risk scoring",
            "What-if simulations", 
            "Natural language Q&A",
            "Digital reputation analysis",
            "Financial health assessment"
        ],
        "endpoints": {
            "scoring": {
                "score": "POST /api/v1/scoring/score",
                "factors": "GET /api/v1/scoring/factors",
                "agents": "POST /api/v1/scoring/agent/{agent_name}/execute"
            },
            "simulation": {
                "simulate": "POST /api/v1/simulation/simulate",
                "examples": "GET /api/v1/simulation/scenarios/examples",
                "quick": "POST /api/v1/simulation/quick"
            },
            "qa": {
                "ask": "POST /api/v1/qa/ask",
                "conversation": "GET /api/v1/qa/conversation/{conversation_id}",
                "examples": "GET /api/v1/qa/examples"
            },
            "system": {
                "health": "GET /api/v1/health",
                "metrics": "GET /api/v1/metrics",
                "status": "GET /api/v1/status"
            }
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting application directly",
               host=settings.host,
               port=settings.port,
               debug=settings.debug)
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )

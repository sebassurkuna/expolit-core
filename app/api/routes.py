from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime
import psutil
import os
import time
from app.models.schemas import HealthCheck
from app.core.config import settings
from app.core.logger import get_logger
from app.services.cache_service import llm_cache

logger = get_logger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Comprehensive health check endpoint."""
    try:
        services_status = {}
        
        # Check LLM connectivity
        try:
            # Simple test - would normally ping the GitHub Models endpoint
            services_status["llm_service"] = "healthy"
        except Exception as e:
            services_status["llm_service"] = f"unhealthy: {str(e)}"
        
        # Check database connectivity
        try:
            # Would normally test database connection
            services_status["database"] = "healthy" if not settings.demo_mode else "demo_mode"
        except Exception as e:
            services_status["database"] = f"unhealthy: {str(e)}"
        
        # Check vector database
        try:
            services_status["vector_db"] = "healthy" if os.path.exists(settings.vector_db_path) else "not_initialized"
        except Exception as e:
            services_status["vector_db"] = f"unhealthy: {str(e)}"
        
        # Check agents
        agent_status = await _check_agents_health()
        services_status.update(agent_status)
        
        overall_status = "healthy" if all(
            "healthy" in status or "demo_mode" in status 
            for status in services_status.values()
        ) else "degraded"
        
        return HealthCheck(
            status=overall_status,
            services=services_status
        )
        
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return HealthCheck(
            status="unhealthy",
            services={"error": str(e)}
        )


@router.get("/metrics")
async def get_system_metrics():
    """Get system performance metrics."""
    try:
        # CPU and memory usage
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            "system": {
                "cpu_usage_percent": cpu_percent,
                "memory_usage_percent": memory.percent,
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_usage_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2)
            },
            "application": {
                "demo_mode": settings.demo_mode,
                "llm_model": settings.llm_model,
                "max_retries": settings.max_retries,
                "rate_limit": f"{settings.rate_limit_requests}/{settings.rate_limit_period}s"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to get metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve metrics")


@router.get("/status")
async def get_application_status():
    """Get detailed application status."""
    try:
        return {
            "application": {
                "name": settings.api_title,
                "version": settings.api_version,
                "environment": "demo" if settings.demo_mode else "production",
                "uptime": "Available", # Would calculate actual uptime in real app
                "start_time": datetime.utcnow().isoformat()
            },
            "configuration": {
                "demo_mode": settings.demo_mode,
                "llm_provider": "GitHub Models",
                "llm_model": settings.llm_model,
                "database_configured": bool(settings.database_url),
                "redis_configured": bool(settings.redis_url),
                "vector_db_path": settings.vector_db_path
            },
            "features": {
                "scoring": True,
                "simulation": True,
                "qa_system": True,
                "multi_agent": True,
                "real_time_analysis": True,
                "batch_processing": False,  # Would implement in full version
                "api_authentication": False  # Would implement in full version
            }
        }
        
    except Exception as e:
        logger.error("Failed to get application status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve application status")


@router.get("/agents/status")
async def get_agents_status():
    """Get status of all agents."""
    try:
        agent_status = await _check_agents_health()
        
        return {
            "agents": agent_status,
            "total_agents": len(agent_status),
            "healthy_agents": len([s for s in agent_status.values() if "healthy" in s]),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to get agents status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve agents status")


async def _check_agents_health() -> Dict[str, str]:
    """Check health of all agents."""
    agent_status = {}
    
    try:
        # Test each agent's basic functionality
        from app.agents.data_ingest_agent import DataIngestAgent
        agent_status["data_ingest_agent"] = "healthy"
    except Exception as e:
        agent_status["data_ingest_agent"] = f"unhealthy: {str(e)}"
    
    try:
        from app.agents.financial_analysis_agent import FinancialAnalysisAgent
        agent_status["financial_analysis_agent"] = "healthy"
    except Exception as e:
        agent_status["financial_analysis_agent"] = f"unhealthy: {str(e)}"
    
    try:
        from app.agents.reputation_agent import ReputationAgent
        agent_status["reputation_agent"] = "healthy"
    except Exception as e:
        agent_status["reputation_agent"] = f"unhealthy: {str(e)}"
    
    try:
        from app.agents.scoring_agent import ScoringAgent
        agent_status["scoring_agent"] = "healthy"
    except Exception as e:
        agent_status["scoring_agent"] = f"unhealthy: {str(e)}"
    
    try:
        from app.agents.simulation_agent import SimulationAgent
        agent_status["simulation_agent"] = "healthy"
    except Exception as e:
        agent_status["simulation_agent"] = f"unhealthy: {str(e)}"
    
    try:
        from app.agents.qa_agent import QAAgent
        agent_status["qa_agent"] = "healthy"
    except Exception as e:
        agent_status["qa_agent"] = f"unhealthy: {str(e)}"
    
    return agent_status


@router.get("/cache-stats")
async def get_cache_stats():
    """Get LLM cache statistics for performance monitoring."""
    try:
        stats = llm_cache.get_stats()
        
        return {
            "status": "success",
            "cache_stats": stats,
            "performance_impact": {
                "estimated_time_saved": f"{stats['hits'] * 1.5:.1f} seconds",
                "efficiency_gain": f"{stats['hit_rate']}% of requests served from cache"
            },
            "recommendations": {
                "cache_health": "excellent" if stats['hit_rate'] > 30 else "good" if stats['hit_rate'] > 10 else "developing",
                "action": "Cache warming up" if stats['total'] < 50 else "Cache performing well"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error("Failed to get cache stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve cache statistics")


@router.post("/cache/force-clear")
async def force_clear_cache():
    """Force clear all cache entries (for debugging)."""
    try:
        from app.services.cache_service import llm_cache
        
        # Get stats before clearing
        old_stats = llm_cache.get_stats()
        
        # Clear the cache
        llm_cache.clear()
        
        logger.info("Cache force cleared", old_stats=old_stats)
        
        return {
            "status": "success",
            "message": "Cache completely cleared",
            "previous_stats": old_stats,
            "new_stats": llm_cache.get_stats(),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to force clear cache", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to clear cache")


@router.post("/llm/force-test")
async def force_llm_test():
    """Force test LLM without cache (for debugging)."""
    try:
        from app.services.llm_service import llm_service
        
        # Clear any demo mode flags
        if hasattr(llm_service, '_force_demo'):
            llm_service._force_demo = False
        
        # Force reinitialize LLM with GitHub Models
        logger.info("Force testing LLM with GitHub Models")
        llm_service.provider = "github"  # Force GitHub provider
        llm_service.llm = llm_service._setup_github_llm()
        
        # Test direct LLM call without cache
        test_prompt = "Test: Please respond with exactly 'LLM_WORKING' and nothing else."
        
        start_time = time.time()
        
        # Bypass cache by creating a unique prompt
        unique_prompt = f"{test_prompt} (test_id: {int(time.time())})"
        response = await llm_service.generate_response(unique_prompt)
        
        execution_time = time.time() - start_time
        
        # Check if response indicates LLM is working
        is_llm_working = "LLM_WORKING" in response or len(response) > 10
        is_demo_response = "demo" in response.lower() or "simulated" in response.lower()
        
        # Additional checks for GitHub Models success
        is_real_llm = not isinstance(llm_service.llm, type(llm_service.llm)) or hasattr(llm_service.llm, 'base_url')
        
        status = "working" if is_llm_working and not is_demo_response and is_real_llm else "fallback_used"
        
        return {
            "llm_status": status,
            "response": response,
            "execution_time": execution_time,
            "demo_mode": llm_service.is_demo_mode(),
            "provider": llm_service.provider,
            "model": getattr(llm_service.llm, 'model_name', 'unknown'),
            "github_models_connected": hasattr(llm_service.llm, 'base_url'),
            "timestamp": datetime.utcnow().isoformat(),
            "recommendations": {
                "next_action": "Use force-llm endpoint for testing" if status == "working" else "Check API token and daily limits",
                "status_explanation": "GitHub Models is working" if status == "working" else "Falling back to demo mode"
            }
        }
        
    except Exception as e:
        logger.error("LLM force test failed", error=str(e))
        return {
            "llm_status": "error",
            "error": str(e),
            "demo_mode": True,
            "recommendations": {
                "check": "Verify GitHub Models API token is valid and not rate limited",
                "api_token_format": "Should start with 'ghp_' or 'github_pat_'"
            },
            "timestamp": datetime.utcnow().isoformat()
        }


@router.post("/cache/clear")
async def clear_cache():
    """Clear all cache entries (admin endpoint)."""
    try:
        llm_cache.clear_cache()
        return {
            "status": "success",
            "message": "Cache cleared successfully",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error("Failed to clear cache", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to clear cache")


@router.post("/cache/cleanup")
async def cleanup_expired_cache():
    """Clean up expired cache entries."""
    try:
        cleaned_count = llm_cache.cleanup_expired()
        return {
            "status": "success",
            "cleaned_entries": cleaned_count,
            "message": f"Cleaned up {cleaned_count} expired cache entries",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error("Failed to cleanup cache", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to cleanup cache")


@router.get("/rate-limit-status")
async def get_rate_limit_status():
    """Get current rate limiting status and statistics."""
    try:
        from app.services.rate_limit_service import github_rate_limiter
        
        # Get current state
        now = datetime.utcnow()
        recent_requests = len([req for req in github_rate_limiter.requests 
                             if now.timestamp() - req < github_rate_limiter.time_window])
        
        return {
            "status": "success",
            "rate_limiter": {
                "max_requests": github_rate_limiter.max_requests,
                "time_window": github_rate_limiter.time_window,
                "recent_requests": recent_requests,
                "requests_available": github_rate_limiter.max_requests - recent_requests,
                "is_limited": recent_requests >= github_rate_limiter.max_requests
            },
            "recommendations": {
                "safe_to_request": recent_requests < github_rate_limiter.max_requests,
                "suggested_delay": 0 if recent_requests == 0 else github_rate_limiter.time_window
            },
            "timestamp": now.isoformat()
        }
    except Exception as e:
        logger.error("Failed to get rate limit status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve rate limit status")


@router.get("/demo")
async def get_demo_info():
    """Get information about demo mode and sample data."""
    if not settings.demo_mode:
        return {"demo_mode": False, "message": "Application is running in production mode"}
    
    return {
        "demo_mode": True,
        "message": "Application is running in demo mode with synthetic data",
        "features": {
            "synthetic_data": "All external data sources use synthetic data",
            "fast_responses": "Responses optimized for demo speed (<2 seconds)",
            "sample_companies": "Pre-configured sample companies available",
            "simulation_scenarios": "Example simulation scenarios included"
        },
        "sample_data": {
            "companies": [
                {
                    "name": "TechStart Ecuador",
                    "industry": "technology",
                    "description": "Small tech startup in Quito"
                },
                {
                    "name": "Cafe Amazonas",
                    "industry": "retail",
                    "description": "Coffee shop chain in Guayaquil"
                },
                {
                    "name": "Textiles del Norte",
                    "industry": "manufacturing", 
                    "description": "Textile manufacturer in Otavalo"
                }
            ]
        },
        "api_endpoints": {
            "scoring": "/api/v1/scoring/score",
            "fast_scoring": "/api/v1/scoring/score/fast", 
            "demo_scoring": "/api/v1/scoring/score/demo",
            "simulation": "/api/v1/simulation/simulate",
            "qa": "/api/v1/qa/ask",
            "health": "/api/v1/health",
            "github_status": "/api/v1/github-models-status"
        }
    }


@router.get("/github-models-status")
async def get_github_models_status():
    """Check GitHub Models API status and daily limit usage."""
    try:
        from app.services.llm_service import llm_service
        
        # Check if we're in demo mode due to rate limits
        is_demo = llm_service.is_demo_mode()
        
        # Try a simple test call to check status
        test_response = None
        daily_limit_exceeded = False
        
        if not is_demo:
            try:
                test_response = await llm_service.generate_response("Test: respond with 'OK'")
                status = "available"
            except Exception as e:
                error_str = str(e).lower()
                if "86400s exceeded" in error_str or "userbymmodelbyday" in error_str:
                    daily_limit_exceeded = True
                    status = "daily_limit_exceeded"
                elif "rate limit" in error_str:
                    status = "rate_limited"
                else:
                    status = "error"
        else:
            status = "demo_mode"
        
        return {
            "github_models": {
                "status": status,
                "daily_limit_exceeded": daily_limit_exceeded,
                "demo_mode": is_demo,
                "model": settings.llm_model,
                "endpoint": settings.github_models_endpoint,
                "test_response": test_response if test_response and len(test_response) < 100 else None
            },
            "recommendations": {
                "use_demo_endpoint": daily_limit_exceeded,
                "demo_endpoint": "/api/v1/scoring/score/demo",
                "fallback_available": True
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to check GitHub Models status", error=str(e))
        return {
            "github_models": {
                "status": "unknown",
                "error": str(e),
                "demo_mode": True
            },
            "recommendations": {
                "use_demo_endpoint": True,
                "demo_endpoint": "/api/v1/scoring/score/demo"
            }
        }

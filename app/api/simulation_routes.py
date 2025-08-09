from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
import uuid
from datetime import datetime
from app.models.schemas import SimulationRequest, SimulationResult, ScoringRequest, ScoringResult
from app.agents.simulation_agent import SimulationAgent
from app.core.logger import get_logger
from app.core.exceptions import SimulationError

# Import shared scoring functions for dynamic scoring
from app.api.scoring_routes import generate_dynamic_score

logger = get_logger(__name__)
router = APIRouter()

# Initialize only simulation agent (no need for scoring agent - we use shared functions)
simulation_agent = SimulationAgent()


@router.post("/simulate", response_model=SimulationResult)
async def run_simulation(request: SimulationRequest, background_tasks: BackgroundTasks):
    """
    🔄 Run what-if scenarios on scoring parameters with DYNAMIC scoring.
    
    This endpoint uses the same scoring logic as the main scoring endpoints
    to ensure consistent and realistic simulation results.
    """
    try:
        run_id = str(uuid.uuid4())
        start_time = datetime.utcnow()
        
        logger.info("🔄 Starting DYNAMIC simulation request", 
                   company=request.base_scoring_request.company_info.name,
                   scenarios_count=len(request.scenarios),
                   run_id=run_id)
        
        # Generate base score using REAL scoring logic (optimized for simulation)
        logger.info("Generating dynamic base score using real scoring logic", run_id=run_id)
        base_score_result = await generate_dynamic_score(
            request.base_scoring_request, 
            run_id=f"{run_id}-base",
            for_simulation=True  # Skip data ingestion for performance
        )
        
        # Convert ScoringResult to dict format expected by simulation_agent
        base_score_data = {
            "score": base_score_result.score,
            "risk_level": base_score_result.risk_level,
            "confidence": base_score_result.confidence,
            "recommended_credit_amount": base_score_result.recommended_credit_amount,
            "factors": base_score_result.factors,
            "explanation": base_score_result.explanation,
            "run_id": base_score_result.run_id
        }
        
        # Run simulation scenarios with dynamic scoring
        logger.info("Running simulation scenarios with dynamic scoring", run_id=run_id)
        simulation_result = await simulation_agent.run_simulation_with_dynamic_scoring(
            request.base_scoring_request,
            request.scenarios,
            base_score_data,
            generate_dynamic_score  # Pass the scoring function for dynamic calculations
        )
        
        # Format response
        execution_time = (datetime.utcnow() - start_time).total_seconds()
        
        result = SimulationResult(
            base_score=base_score_result,  # Use the ScoringResult directly
            scenario_results=simulation_result["scenario_results"],
            comparison=simulation_result["comparisons"]
        )
        
        logger.info("🔄 Dynamic simulation completed successfully", 
                   company=request.base_scoring_request.company_info.name,
                   scenarios_analyzed=len(request.scenarios),
                   base_score=base_score_result.score,
                   execution_time=execution_time,
                   run_id=run_id)
        
        return result
        
    except SimulationError as e:
        logger.error("Simulation failed with known error", 
                    company=request.base_scoring_request.company_info.name,
                    error=e.message,
                    run_id=run_id)
        raise HTTPException(status_code=400, detail=e.message)
    
    except Exception as e:
        logger.error("Simulation failed with unexpected error", 
                    company=request.base_scoring_request.company_info.name,
                    error=str(e),
                    run_id=run_id)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/simulate/scenarios/examples")
async def get_simulation_examples():
    """Get realistic business scenario examples for simulation."""
    return {
        "financial_scenarios": {
            "revenue_growth_aggressive": {
                "description": "Aggressive revenue growth (new contracts, market expansion)",
                "parameters": {
                    "financial.revenue": {"percentage_change": 30},
                    "financial.expenses": {"percentage_change": 15}  # Costs increase but proportionally less
                },
                "business_context": "New major contracts secured, market expansion"
            },
            "revenue_growth_moderate": {
                "description": "Moderate revenue growth (steady client acquisition)", 
                "parameters": {
                    "financial.revenue": {"percentage_change": 15},
                    "financial.expenses": {"percentage_change": 8}
                },
                "business_context": "Steady business growth, improved sales"
            },
            "cost_optimization": {
                "description": "Operational efficiency improvements",
                "parameters": {
                    "financial.expenses": {"percentage_change": -12},
                    "financial.payment_history_score": {"percentage_change": 5}
                },
                "business_context": "Process automation, supplier negotiation"
            },
            "debt_restructuring": {
                "description": "Strategic debt reduction and management",
                "parameters": {
                    "financial.liabilities": {"percentage_change": -25},
                    "financial.payment_history_score": {"percentage_change": 20}
                },
                "business_context": "Debt consolidation, improved payment discipline"
            }
        },
        "reputation_scenarios": {
            "digital_transformation": {
                "description": "Investment in digital presence and customer service",
                "parameters": {
                    "reputation.web_presence_score": {"percentage_change": 40},
                    "reputation.average_rating": {"percentage_change": 15},
                    "reputation.online_reviews_count": {"percentage_change": 50}
                },
                "business_context": "Website redesign, social media strategy, customer service training"
            },
            "reputation_recovery": {
                "description": "Recovery from reputation issues",
                "parameters": {
                    "reputation.average_rating": {"percentage_change": 25},
                    "reputation.sentiment_score": {"percentage_change": 30}
                },
                "business_context": "Customer service improvements, issue resolution"
            }
        },
        "comprehensive_scenarios": {
            "business_turnaround": {
                "description": "Complete business transformation",
                "parameters": {
                    "financial.revenue": {"percentage_change": 20},
                    "financial.expenses": {"percentage_change": -5},
                    "financial.liabilities": {"percentage_change": -20},
                    "financial.payment_history_score": {"percentage_change": 25},
                    "reputation.average_rating": {"percentage_change": 20}
                },
                "business_context": "New management, operational restructuring, market repositioning"
            },
            "steady_growth": {
                "description": "Sustainable business growth",
                "parameters": {
                    "financial.revenue": {"percentage_change": 12},
                    "financial.expenses": {"percentage_change": 6},
                    "financial.payment_history_score": {"percentage_change": 10},
                    "reputation.web_presence_score": {"percentage_change": 15}
                },
                "business_context": "Consistent performance improvement across all areas"
            }
        }
    }


@router.post("/simulate/quick")
async def quick_simulation(request: Dict[str, Any], background_tasks: BackgroundTasks):
    """
    ⚡ Quick simulation with predefined scenarios using DYNAMIC scoring.
    
    Optimized for fast execution with common business scenarios.
    """
    try:
        run_id = str(uuid.uuid4())
        
        logger.info("⚡ Starting quick simulation with dynamic scoring", run_id=run_id)
        
        if "scoring_request" not in request:
            raise HTTPException(status_code=400, detail="scoring_request required")
        
        # Parse the scoring request
        scoring_request = ScoringRequest(**request["scoring_request"])
        
        # Define realistic business scenarios
        quick_scenarios = {
            "optimistic_growth": {
                "description": "Strong business growth scenario",
                "financial.revenue": {"percentage_change": 25},
                "financial.expenses": {"percentage_change": 10},  # Expenses grow slower
                "financial.payment_history_score": {"percentage_change": 15}
            },
            "steady_improvement": {
                "description": "Gradual business improvement",
                "financial.revenue": {"percentage_change": 12},
                "financial.expenses": {"percentage_change": 5},
                "financial.payment_history_score": {"percentage_change": 10}
            },
            "cost_optimization": {
                "description": "Focus on cost reduction",
                "financial.expenses": {"percentage_change": -15},
                "financial.payment_history_score": {"percentage_change": 8}
            },
            "debt_reduction": {
                "description": "Debt management focus",
                "financial.liabilities": {"percentage_change": -30},
                "financial.payment_history_score": {"percentage_change": 20}
            }
        }
        
        # Create simulation request
        sim_request = SimulationRequest(
            base_scoring_request=scoring_request,
            scenarios=quick_scenarios
        )
        
        # Run simulation using dynamic scoring
        result = await run_simulation(sim_request, background_tasks)
        
        logger.info("⚡ Quick simulation completed with dynamic scoring", 
                   company=scoring_request.company_info.name,
                   scenarios_count=len(quick_scenarios),
                   run_id=run_id)
        
        return result
        
    except Exception as e:
        logger.error("Quick simulation failed", error=str(e), run_id=run_id)
        raise HTTPException(status_code=500, detail=f"Quick simulation failed: {str(e)}")



# ===============================
# DEPRECATED - Keeping for backward compatibility
# ===============================

async def _generate_base_score(scoring_request: ScoringRequest) -> Dict[str, Any]:
    """
    DEPRECATED: Use generate_dynamic_score from scoring_routes instead.
    
    This function is kept for backward compatibility but should not be used
    for new implementations. Use the shared generate_dynamic_score function
    which provides consistent and dynamic scoring logic.
    """
    logger.warning("Using deprecated _generate_base_score function. Use generate_dynamic_score instead.")
    
    # Call the new dynamic scoring function and convert to dict format
    result = await generate_dynamic_score(scoring_request, for_simulation=True)
    
    return {
        "score": result.score,
        "risk_level": result.risk_level,
        "confidence": result.confidence,
        "recommended_credit_amount": result.recommended_credit_amount,
        "factors": result.factors,
        "explanation": result.explanation,
        "run_id": result.run_id
    }

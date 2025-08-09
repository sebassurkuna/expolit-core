import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*LangChain.*")

import asyncio
import uuid
from typing import Dict, Any, List
from datetime import datetime
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from app.core.config import settings
from app.core.logger import get_logger
from app.core.exceptions import SimulationError
from app.models.schemas import ScoringRequest, FinancialData, DigitalReputationData

logger = get_logger(__name__)


class SimulationAgent:
    """Agent responsible for running what-if scenarios."""
    
    def __init__(self):
        self.llm = self._setup_llm()
        self.memory = ConversationBufferMemory(return_messages=True)
        self.run_id = None
        
        # Define the CrewAI agent
        self.agent = Agent(
            role="Financial Simulation Expert",
            goal="Run comprehensive what-if scenarios to analyze potential outcomes",
            backstory="""You are a financial modeling expert specializing in scenario 
            analysis for SMEs. You help businesses understand how changes in their 
            operations, market conditions, or financial structure might impact their 
            creditworthiness and risk profile.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm,
            memory=self.memory
        )
    
    def _setup_llm(self) -> ChatOpenAI:
        """Setup LLM with GitHub Models configuration."""
        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            openai_api_key=settings.github_token,
            openai_api_base=settings.github_models_endpoint,
            max_retries=settings.max_retries
        )
    
    async def run_simulation(
        self,
        base_request: ScoringRequest,
        scenarios: Dict[str, Any],
        base_score: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run what-if simulations on scoring parameters."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting simulation analysis", 
                       company=base_request.company_info.name,
                       scenarios_count=len(scenarios),
                       run_id=self.run_id)
            
            # Create simulation task
            task = Task(
                description=f"""
                Run comprehensive what-if analysis for company: {base_request.company_info.name}
                
                Base Scenario Results:
                - Current Score: {base_score.get('score', 0)}/100
                - Risk Level: {base_score.get('risk_level', 'Unknown')}
                - Recommended Credit: ${base_score.get('recommended_credit_amount', 0):,.2f}
                
                Scenarios to Analyze:
                {self._format_scenarios_for_analysis(scenarios)}
                
                Analysis Tasks:
                1. Model impact of each scenario on risk score
                2. Calculate score sensitivity to key variables
                3. Identify optimal improvement strategies
                4. Assess scenario feasibility and timeline
                5. Provide actionable recommendations
                
                Provide detailed scenario analysis with specific recommendations.
                """,
                agent=self.agent,
                expected_output="Comprehensive scenario analysis with improvement strategies"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Run individual scenario simulations
            scenario_results = {}
            for scenario_name, scenario_params in scenarios.items():
                scenario_result = await self._simulate_scenario(
                    base_request, scenario_params, scenario_name
                )
                scenario_results[scenario_name] = scenario_result
            
            # Calculate comparisons
            comparisons = self._calculate_comparisons(base_score, scenario_results)
            
            # Generate insights
            insights = self._generate_simulation_insights(
                base_score, scenario_results, comparisons
            )
            
            # Compile results
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "base_score": base_score,
                "scenario_results": scenario_results,
                "comparisons": comparisons,
                "insights": insights,
                "crew_analysis": str(crew_result),
                "metadata": {
                    "run_id": self.run_id,
                    "execution_time": execution_time,
                    "agent_name": "simulation_agent",
                    "timestamp": datetime.utcnow().isoformat(),
                    "scenarios_analyzed": len(scenarios)
                }
            }
            
            logger.info("Simulation analysis completed successfully", 
                       company=base_request.company_info.name,
                       scenarios_analyzed=len(scenarios),
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return result
            
        except Exception as e:
            logger.error("Simulation analysis failed", 
                        company=base_request.company_info.name,
                        error=str(e),
                        run_id=self.run_id)
            raise SimulationError(f"Simulation analysis failed: {str(e)}")
    
    async def _simulate_scenario(
        self,
        base_request: ScoringRequest,
        scenario_params: Dict[str, Any],
        scenario_name: str
    ) -> Dict[str, Any]:
        """Simulate a specific scenario."""
        try:
            # Create modified request based on scenario
            modified_request = self._apply_scenario_changes(base_request, scenario_params)
            
            # Calculate new metrics
            modified_financial = self._calculate_modified_financial_metrics(
                base_request.financial_data, scenario_params
            )
            
            modified_reputation = self._calculate_modified_reputation_metrics(
                base_request.digital_reputation or DigitalReputationData(),
                scenario_params
            )
            
            # Estimate new score (simplified calculation for demo)
            estimated_score = self._estimate_scenario_score(
                base_request, modified_financial, modified_reputation, scenario_params
            )
            
            return {
                "scenario_name": scenario_name,
                "modified_financial": modified_financial.dict(),
                "modified_reputation": modified_reputation.dict(),
                "estimated_score": estimated_score,
                "changes_applied": scenario_params,
                "feasibility": self._assess_scenario_feasibility(scenario_params),
                "timeline": self._estimate_implementation_timeline(scenario_params)
            }
            
        except Exception as e:
            logger.error("Scenario simulation failed", 
                        scenario=scenario_name, 
                        error=str(e))
            return {
                "scenario_name": scenario_name,
                "error": str(e),
                "estimated_score": 0
            }
    
    def _apply_scenario_changes(
        self, 
        base_request: ScoringRequest, 
        scenario_params: Dict[str, Any]
    ) -> ScoringRequest:
        """Apply scenario changes to create modified request."""
        # Create a copy of the base request
        modified_request = base_request.copy(deep=True)
        
        # Apply changes based on scenario parameters
        for param, change in scenario_params.items():
            if param.startswith("financial."):
                field = param.split(".", 1)[1]
                if hasattr(modified_request.financial_data, field):
                    current_value = getattr(modified_request.financial_data, field)
                    if isinstance(change, dict) and "percentage_change" in change:
                        new_value = current_value * (1 + change["percentage_change"] / 100)
                        setattr(modified_request.financial_data, field, new_value)
                    elif isinstance(change, (int, float)):
                        setattr(modified_request.financial_data, field, change)
        
        return modified_request
    
    def _calculate_modified_financial_metrics(
        self, 
        base_financial: FinancialData, 
        scenario_params: Dict[str, Any]
    ) -> FinancialData:
        """Calculate modified financial metrics based on scenario."""
        modified = base_financial.copy(deep=True)
        
        for param, change in scenario_params.items():
            if param.startswith("financial."):
                field = param.split(".", 1)[1]
                if hasattr(modified, field):
                    current_value = getattr(modified, field)
                    if isinstance(change, dict) and "percentage_change" in change:
                        new_value = current_value * (1 + change["percentage_change"] / 100)
                        setattr(modified, field, max(0, new_value))  # Ensure non-negative
        
        return modified
    
    def _calculate_modified_reputation_metrics(
        self, 
        base_reputation: DigitalReputationData, 
        scenario_params: Dict[str, Any]
    ) -> DigitalReputationData:
        """Calculate modified reputation metrics based on scenario."""
        modified = base_reputation.copy(deep=True)
        
        for param, change in scenario_params.items():
            if param.startswith("reputation."):
                field = param.split(".", 1)[1]
                if hasattr(modified, field):
                    current_value = getattr(modified, field)
                    if isinstance(change, dict) and "percentage_change" in change:
                        new_value = current_value * (1 + change["percentage_change"] / 100)
                        setattr(modified, field, max(0, new_value))
        
        return modified
    
    def _estimate_scenario_score(
        self,
        base_request: ScoringRequest,
        modified_financial: FinancialData,
        modified_reputation: DigitalReputationData,
        scenario_params: Dict[str, Any]
    ) -> float:
        """Estimate new score for scenario (simplified calculation)."""
        # This is a simplified estimation - in a real system, you'd use the full ML pipeline
        base_score = 50  # Starting point
        
        # Financial impact
        if modified_financial.revenue > base_request.financial_data.revenue:
            base_score += min(10, (modified_financial.revenue / base_request.financial_data.revenue - 1) * 20)
        
        profit_margin = (modified_financial.revenue - modified_financial.expenses) / modified_financial.revenue if modified_financial.revenue > 0 else -1
        if profit_margin > 0.1:
            base_score += 15
        elif profit_margin > 0:
            base_score += 5
        else:
            base_score -= 10
        
        # Reputation impact
        if modified_reputation.web_presence_score > 70:
            base_score += 10
        if modified_reputation.average_rating > 4.0:
            base_score += 5
        
        # Payment history impact
        base_score += (modified_financial.payment_history_score - 70) * 0.3
        
        return max(0, min(100, base_score))
    
    def _format_scenarios_for_analysis(self, scenarios: Dict[str, Any]) -> str:
        """Format scenarios for LLM analysis."""
        formatted = []
        for scenario_name, params in scenarios.items():
            formatted.append(f"\n{scenario_name}:")
            for param, change in params.items():
                if isinstance(change, dict) and "percentage_change" in change:
                    formatted.append(f"  - {param}: {change['percentage_change']:+.1f}%")
                else:
                    formatted.append(f"  - {param}: {change}")
        return "\n".join(formatted)
    
    def _calculate_comparisons(
        self, 
        base_score: Dict[str, Any], 
        scenario_results: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate comparisons between base and scenario scores."""
        comparisons = {}
        base_score_value = base_score.get("score", 0)
        
        for scenario_name, scenario_result in scenario_results.items():
            if "estimated_score" in scenario_result:
                scenario_score = scenario_result["estimated_score"]
                difference = scenario_score - base_score_value
                comparisons[scenario_name] = round(difference, 2)
        
        return comparisons
    
    def _generate_simulation_insights(
        self,
        base_score: Dict[str, Any],
        scenario_results: Dict[str, Any],
        comparisons: Dict[str, float]
    ) -> Dict[str, Any]:
        """Generate insights from simulation results."""
        insights = {
            "best_scenario": None,
            "worst_scenario": None,
            "highest_impact_factor": None,
            "recommendations": []
        }
        
        if comparisons:
            best_scenario = max(comparisons, key=comparisons.get)
            worst_scenario = min(comparisons, key=comparisons.get)
            
            insights["best_scenario"] = {
                "name": best_scenario,
                "score_improvement": comparisons[best_scenario]
            }
            insights["worst_scenario"] = {
                "name": worst_scenario,
                "score_change": comparisons[worst_scenario]
            }
        
        # Generate recommendations
        for scenario_name, improvement in comparisons.items():
            if improvement > 5:
                insights["recommendations"].append(
                    f"Consider implementing {scenario_name} for potential {improvement:+.1f} point improvement"
                )
        
        return insights
    
    def _assess_scenario_feasibility(self, scenario_params: Dict[str, Any]) -> str:
        """Assess the feasibility of implementing a scenario."""
        # Simplified feasibility assessment
        total_changes = len(scenario_params)
        
        if total_changes <= 2:
            return "High"
        elif total_changes <= 4:
            return "Medium"
        else:
            return "Low"
    
    def _estimate_implementation_timeline(self, scenario_params: Dict[str, Any]) -> str:
        """Estimate timeline for scenario implementation."""
        # Simplified timeline estimation
        if any("revenue" in param for param in scenario_params):
            return "6-12 months"
        elif any("reputation" in param for param in scenario_params):
            return "3-6 months"
        else:
            return "1-3 months"

    async def run_simulation_with_dynamic_scoring(
        self,
        base_request: ScoringRequest,
        scenarios: Dict[str, Any],
        base_score: Dict[str, Any],
        scoring_function: callable
    ) -> Dict[str, Any]:
        """
        Run what-if simulations using dynamic scoring function.
        
        This method provides REAL dynamic scoring by using the actual scoring
        logic passed from scoring_routes.py, ensuring consistent results.
        
        Args:
            base_request: Original scoring request
            scenarios: Dictionary of scenarios to simulate
            base_score: Base score data for comparison
            scoring_function: Dynamic scoring function from scoring_routes
            
        Returns:
            Dictionary with scenario results and comparisons
        """
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("🔄 Starting DYNAMIC simulation with real scoring logic", 
                       company=base_request.company_info.name,
                       scenarios_count=len(scenarios),
                       run_id=self.run_id)
            
            scenario_results = {}
            comparisons = {}
            
            # Process each scenario with REAL dynamic scoring
            for scenario_name, scenario_params in scenarios.items():
                logger.info(f"Processing scenario: {scenario_name}", run_id=self.run_id)
                
                try:
                    # Create modified request based on scenario parameters
                    modified_request = self._apply_scenario_changes(base_request, scenario_params)
                    
                    # Use REAL scoring function for dynamic results
                    scenario_score = await scoring_function(
                        modified_request, 
                        run_id=f"{self.run_id}-{scenario_name}",
                        for_simulation=True
                    )
                    
                    # Convert ScoringResult to dict format
                    scenario_results[scenario_name] = {
                        "score": scenario_score.score,
                        "risk_level": scenario_score.risk_level,
                        "confidence": scenario_score.confidence,
                        "recommended_credit_amount": scenario_score.recommended_credit_amount,
                        "factors": scenario_score.factors,
                        "explanation": f"📊 {scenario_name}: {scenario_score.explanation}",
                        "run_id": scenario_score.run_id,
                        "scenario_changes": scenario_params
                    }
                    
                    # Calculate real comparison
                    score_change = scenario_score.score - base_score["score"]
                    comparisons[scenario_name] = round(score_change, 2)
                    
                    logger.info(f"Scenario {scenario_name} completed: {scenario_score.score:.1f} ({score_change:+.1f})", 
                               run_id=self.run_id)
                    
                except Exception as scenario_error:
                    logger.error(f"Scenario {scenario_name} failed: {scenario_error}", run_id=self.run_id)
                    
                    # Use fallback scoring for this scenario
                    fallback_score = self._calculate_fallback_scenario_score(base_request, scenario_params, base_score)
                    scenario_results[scenario_name] = fallback_score
                    comparisons[scenario_name] = fallback_score["score"] - base_score["score"]
            
            # Generate insights using real score comparisons
            insights = self._generate_dynamic_insights(base_score, scenario_results, comparisons)
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            logger.info("🔄 Dynamic simulation completed successfully", 
                       company=base_request.company_info.name,
                       scenarios_processed=len(scenario_results),
                       execution_time=execution_time,
                       run_id=self.run_id)
            
            return {
                "scenario_results": scenario_results,
                "comparisons": comparisons,
                "insights": insights,
                "execution_time": execution_time,
                "run_id": self.run_id
            }
            
        except Exception as e:
            logger.error("Dynamic simulation failed", 
                        company=base_request.company_info.name,
                        error=str(e),
                        run_id=self.run_id)
            raise SimulationError(f"Dynamic simulation failed: {str(e)}")

    def _apply_scenario_changes(self, base_request: ScoringRequest, scenario_params: Dict[str, Any]) -> ScoringRequest:
        """Apply scenario changes to create modified scoring request."""
        # Create a copy of the base request
        modified_data = base_request.dict()
        
        for param_path, change_info in scenario_params.items():
            if isinstance(change_info, dict) and "percentage_change" in change_info:
                percentage_change = change_info["percentage_change"]
                
                # Parse the parameter path (e.g., "financial.revenue")
                path_parts = param_path.split(".")
                
                if len(path_parts) == 2:
                    section, field = path_parts
                    
                    if section == "financial" and field in modified_data["financial_data"]:
                        current_value = modified_data["financial_data"][field]
                        new_value = current_value * (1 + percentage_change / 100)
                        modified_data["financial_data"][field] = max(0, new_value)  # Ensure non-negative
                        
                        logger.debug(f"Applied change to {param_path}: {current_value} -> {new_value}")
                    
                    elif section == "reputation" and modified_data.get("digital_reputation"):
                        if field in modified_data["digital_reputation"]:
                            current_value = modified_data["digital_reputation"][field]
                            new_value = current_value * (1 + percentage_change / 100)
                            
                            # Apply field-specific constraints
                            if field == "average_rating":
                                new_value = max(0, min(5, new_value))
                            elif field == "sentiment_score":
                                new_value = max(-1, min(1, new_value))
                            elif field in ["web_presence_score"]:
                                new_value = max(0, min(100, new_value))
                            else:
                                new_value = max(0, new_value)
                            
                            modified_data["digital_reputation"][field] = new_value
                            logger.debug(f"Applied change to {param_path}: {current_value} -> {new_value}")
        
        # Recreate the ScoringRequest with modified data
        return ScoringRequest(**modified_data)

    def _calculate_fallback_scenario_score(self, base_request: ScoringRequest, scenario_params: Dict[str, Any], base_score: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate fallback score when dynamic scoring fails."""
        logger.warning("Using fallback scenario scoring", run_id=self.run_id)
        
        # Apply simple percentage-based adjustments to base score
        score_adjustment = 0
        
        for param_path, change_info in scenario_params.items():
            if isinstance(change_info, dict) and "percentage_change" in change_info:
                percentage_change = change_info["percentage_change"]
                
                # Simple impact estimation
                if "revenue" in param_path:
                    score_adjustment += percentage_change * 0.3  # Revenue has 30% impact
                elif "expenses" in param_path:
                    score_adjustment -= percentage_change * 0.2  # Lower expenses = better score
                elif "liabilities" in param_path:
                    score_adjustment -= percentage_change * 0.15  # Lower debt = better score
                elif "payment_history" in param_path:
                    score_adjustment += percentage_change * 0.25  # Payment history important
                elif "rating" in param_path:
                    score_adjustment += percentage_change * 0.1  # Reputation impact
        
        # Apply the adjustment
        new_score = max(0, min(100, base_score["score"] + score_adjustment))
        
        # Determine new risk level
        if new_score >= 75:
            risk_level = "low"
        elif new_score >= 45:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        return {
            "score": round(new_score, 1),
            "risk_level": risk_level,
            "confidence": 0.70,  # Lower confidence for fallback
            "recommended_credit_amount": base_score["recommended_credit_amount"],
            "factors": base_score["factors"],
            "explanation": f"Fallback scoring adjustment: {score_adjustment:+.1f} points",
            "run_id": f"{self.run_id}-fallback",
            "scenario_changes": scenario_params
        }

    def _generate_dynamic_insights(self, base_score: Dict[str, Any], scenario_results: Dict[str, Any], comparisons: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights from dynamic scenario results."""
        insights = {
            "best_scenario": None,
            "worst_scenario": None,
            "highest_impact_factor": None,
            "recommendations": [],
            "risk_sensitivity": "medium"
        }
        
        if comparisons:
            # Find best and worst scenarios
            best_scenario = max(comparisons.items(), key=lambda x: x[1])
            worst_scenario = min(comparisons.items(), key=lambda x: x[1])
            
            insights["best_scenario"] = {
                "name": best_scenario[0],
                "score_improvement": best_scenario[1],
                "new_score": base_score["score"] + best_scenario[1]
            }
            
            insights["worst_scenario"] = {
                "name": worst_scenario[0],
                "score_decline": worst_scenario[1],
                "new_score": base_score["score"] + worst_scenario[1]
            }
            
            # Assess risk sensitivity
            score_range = best_scenario[1] - worst_scenario[1]
            if score_range > 20:
                insights["risk_sensitivity"] = "high"
            elif score_range > 10:
                insights["risk_sensitivity"] = "medium"
            else:
                insights["risk_sensitivity"] = "low"
            
            # Generate dynamic recommendations
            for scenario_name, improvement in comparisons.items():
                if improvement > 3:  # Only recommend scenarios with meaningful improvement
                    insights["recommendations"].append({
                        "scenario": scenario_name,
                        "expected_improvement": f"{improvement:+.1f} points",
                        "priority": "high" if improvement > 10 else "medium"
                    })
        
        return insights

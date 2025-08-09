import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*LangChain.*")

import asyncio
import uuid
from typing import Dict, Any
from datetime import datetime
from crewai import Agent, Task, Crew
from langchain.memory import ConversationBufferMemory
from app.core.config import settings
from app.core.logger import get_logger
from app.core.exceptions import ScoringError
from app.models.schemas import FinancialData, DigitalReputationData, RiskLevel
from app.services.ml_service import MLService
from app.services.crewai_config import CrewAIConfigService

logger = get_logger(__name__)


class ScoringAgent:
    """Agent responsible for generating risk scores and credit recommendations using GitHub Models."""
    
    def __init__(self):
        self.memory = ConversationBufferMemory(return_messages=True)
        self.ml_service = MLService()
        self.run_id = None
        
        # Configurar CrewAI para usar GitHub Models exclusivamente
        CrewAIConfigService.setup_github_models()
        
        # Define the CrewAI agent with GitHub Models LLM
        self.agent = CrewAIConfigService.create_demo_compatible_agent(
            role="Risk Scoring Specialist",
            goal="Generate accurate risk scores and credit recommendations for SMEs",
            backstory="""You are a senior risk analyst with expertise in SME credit 
            evaluation. You combine traditional financial analysis with alternative 
            data sources to create comprehensive risk assessments. You understand 
            the unique challenges facing SMEs in Ecuador and the importance of 
            financial inclusion.""",
            verbose=True
        )
        
        logger.info(f"ScoringAgent initialized with GitHub Models (NO OpenAI)")
    
    async def generate_risk_score(
        self,
        company_info: Dict[str, Any],
        financial_data: FinancialData,
        reputation_data: DigitalReputationData,
        financial_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive risk score and recommendations."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting risk scoring", 
                       company=company_info.get("name", "Unknown"),
                       run_id=self.run_id)
            
            # Get ML-based score
            ml_result = await self.ml_service.predict_risk_score(
                financial_data=financial_data,
                reputation_data=reputation_data,
                years_in_business=company_info.get("years_in_business", 0),
                employee_count=company_info.get("employee_count", 1)
            )
            
            # Create scoring task for LLM analysis
            task = Task(
                description=f"""
                Generate comprehensive risk assessment for company: {company_info.get('name', 'Unknown')}
                
                Company Profile:
                - Industry: {company_info.get('industry', 'Unknown')}
                - Years in business: {company_info.get('years_in_business', 0)}
                - Employee count: {company_info.get('employee_count', 1)}
                - Location: {company_info.get('location', 'Unknown')}
                
                Financial Health Score: {financial_analysis.get('health_score', 0)}/100
                ML Risk Score: {ml_result['score']}/100
                Risk Level: {ml_result['risk_level']}
                
                Key Financial Ratios:
                {self._format_financial_ratios(financial_analysis.get('financial_ratios', {}))}
                
                Digital Reputation:
                - Web Presence Score: {reputation_data.web_presence_score}/100
                - Average Rating: {reputation_data.average_rating}/5
                - Review Count: {reputation_data.online_reviews_count}
                - Sentiment Score: {reputation_data.sentiment_score}
                
                Risk Indicators:
                {chr(10).join(f"- {risk}" for risk in financial_analysis.get('risk_indicators', []))}
                
                Analysis Tasks:
                1. Validate ML scoring results
                2. Identify key risk factors
                3. Assess credit worthiness
                4. Recommend credit terms
                5. Explain scoring rationale
                6. Suggest risk mitigation strategies
                
                Provide detailed risk assessment with clear recommendations.
                """,
                agent=self.agent,
                expected_output="Comprehensive risk assessment with credit recommendations"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Generate explanations
            explanation = self._generate_explanation(ml_result, financial_analysis, reputation_data)
            
            # Calculate factors breakdown
            factors = self._calculate_factor_breakdown(
                financial_analysis.get('financial_ratios', {}),
                reputation_data,
                ml_result.get('feature_importance', {})
            )
            
            # Compile final results
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "score": ml_result["score"],
                "risk_level": ml_result["risk_level"],
                "confidence": ml_result["confidence"],
                "recommended_credit_amount": ml_result["recommended_credit_amount"],
                "factors": factors,
                "explanation": explanation,
                "detailed_analysis": str(crew_result),
                "ml_insights": {
                    "feature_importance": ml_result.get("feature_importance", {}),
                    "risk_probabilities": ml_result.get("risk_probabilities", {})
                },
                "metadata": {
                    "run_id": self.run_id,
                    "execution_time": execution_time,
                    "agent_name": "scoring_agent",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            logger.info("Risk scoring completed successfully", 
                       company=company_info.get("name", "Unknown"),
                       score=ml_result["score"],
                       risk_level=ml_result["risk_level"],
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return result
            
        except Exception as e:
            logger.error("Risk scoring failed", 
                        company=company_info.get("name", "Unknown"),
                        error=str(e),
                        run_id=self.run_id)
            raise ScoringError(f"Risk scoring failed: {str(e)}")
    
    def _format_financial_ratios(self, ratios: Dict[str, float]) -> str:
        """Format financial ratios for analysis."""
        if not ratios:
            return "No financial ratios available"
        
        formatted = []
        for ratio_name, value in ratios.items():
            if isinstance(value, (int, float)):
                if "ratio" in ratio_name or "margin" in ratio_name:
                    formatted.append(f"- {ratio_name.replace('_', ' ').title()}: {value:.3f}")
                else:
                    formatted.append(f"- {ratio_name.replace('_', ' ').title()}: {value:,.2f}")
        
        return "\n".join(formatted) if formatted else "No valid ratios calculated"
    
    def _generate_explanation(
        self,
        ml_result: Dict[str, Any],
        financial_analysis: Dict[str, Any],
        reputation_data: DigitalReputationData
    ) -> str:
        """Generate human-readable explanation of the score."""
        score = ml_result["score"]
        risk_level = ml_result["risk_level"]
        
        explanation_parts = []
        
        # Overall assessment
        if score >= 80:
            explanation_parts.append("This company demonstrates excellent financial health and low credit risk.")
        elif score >= 60:
            explanation_parts.append("This company shows good financial stability with moderate credit risk.")
        elif score >= 40:
            explanation_parts.append("This company presents moderate credit risk with some areas of concern.")
        else:
            explanation_parts.append("This company exhibits high credit risk requiring careful consideration.")
        
        # Financial factors
        health_score = financial_analysis.get("health_score", 0)
        if health_score >= 70:
            explanation_parts.append("Strong financial metrics support creditworthiness.")
        elif health_score >= 50:
            explanation_parts.append("Financial metrics are acceptable but could be improved.")
        else:
            explanation_parts.append("Financial metrics indicate potential stress.")
        
        # Digital reputation factors
        if reputation_data.web_presence_score >= 70:
            explanation_parts.append("Strong digital presence enhances credibility.")
        elif reputation_data.average_rating >= 4.0:
            explanation_parts.append("Good customer satisfaction ratings support reputation.")
        
        # Risk factors
        risk_indicators = financial_analysis.get("risk_indicators", [])
        if risk_indicators:
            explanation_parts.append(f"Key risk factors include: {', '.join(risk_indicators[:3])}.")
        
        # Recommendations
        if ml_result["recommended_credit_amount"] > 0:
            explanation_parts.append(f"Recommended credit limit: ${ml_result['recommended_credit_amount']:,.2f}.")
        
        return " ".join(explanation_parts)
    
    def _calculate_factor_breakdown(
        self,
        financial_ratios: Dict[str, float],
        reputation_data: DigitalReputationData,
        feature_importance: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate breakdown of factors contributing to the score."""
        factors = {}
        
        # Normalize feature importance to percentages
        total_importance = sum(feature_importance.values()) if feature_importance else 1
        
        # Group related features
        financial_weight = 0
        reputation_weight = 0
        business_weight = 0
        
        for feature, importance in feature_importance.items():
            normalized_importance = (importance / total_importance) * 100
            
            if feature in ['revenue', 'profit_margin', 'debt_ratio', 'current_ratio', 'cash_flow_ratio', 'payment_history_score']:
                financial_weight += normalized_importance
            elif feature in ['web_presence_score', 'sentiment_score', 'online_reviews_count', 'average_rating']:
                reputation_weight += normalized_importance
            elif feature in ['years_in_business', 'employee_count']:
                business_weight += normalized_importance
        
        factors = {
            "financial_health": round(financial_weight, 1),
            "digital_reputation": round(reputation_weight, 1),
            "business_stability": round(business_weight, 1),
            "other_factors": round(100 - financial_weight - reputation_weight - business_weight, 1)
        }
        
        return factors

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
from app.core.exceptions import FinancialAnalysisError
from app.models.schemas import FinancialData
from app.services.crewai_config import CrewAIConfigService

logger = get_logger(__name__)


class FinancialAnalysisAgent:
    """Agent responsible for financial analysis and metrics calculation using GitHub Models."""
    
    def __init__(self):
        self.memory = ConversationBufferMemory(return_messages=True)
        self.run_id = None
        
        # Configurar CrewAI para usar GitHub Models exclusivamente
        CrewAIConfigService.setup_github_models()
        
        # Define the CrewAI agent with GitHub Models LLM
        self.agent = CrewAIConfigService.create_demo_compatible_agent(
            role="Financial Analysis Expert",
            goal="Analyze financial statements and calculate key performance indicators",
            backstory="""You are a senior financial analyst with extensive experience 
            in SME financial evaluation. You specialize in calculating financial ratios,
            identifying trends, and assessing financial health. You have deep knowledge
            of Ecuadorian business practices and financial regulations.""",
            verbose=True
        )
        
        logger.info(f"FinancialAnalysisAgent initialized with GitHub Models (NO OpenAI)")
    
    async def analyze_financial_health(self, financial_data: FinancialData, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze financial health and calculate key metrics."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting financial analysis", 
                       company=company_info.get("name", "Unknown"),
                       run_id=self.run_id)
            
            # Calculate financial ratios
            ratios = self._calculate_financial_ratios(financial_data)
            
            # Create analysis task
            task = Task(
                description=f"""
                Perform comprehensive financial analysis for company: {company_info.get('name', 'Unknown')}
                
                Financial Data:
                - Revenue: ${financial_data.revenue:,.2f}
                - Expenses: ${financial_data.expenses:,.2f}
                - Assets: ${financial_data.assets:,.2f}
                - Liabilities: ${financial_data.liabilities:,.2f}
                - Cash Flow: ${financial_data.cash_flow:,.2f}
                - Payment History Score: {financial_data.payment_history_score}
                
                Calculated Ratios:
                {self._format_ratios_for_analysis(ratios)}
                
                Analysis Tasks:
                1. Assess overall financial health
                2. Identify strengths and weaknesses
                3. Compare against industry benchmarks
                4. Evaluate liquidity and solvency
                5. Assess profitability trends
                6. Risk factors identification
                
                Provide detailed financial health assessment with recommendations.
                """,
                agent=self.agent,
                expected_output="Comprehensive financial health report with risk assessment"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Calculate financial health score
            health_score = self._calculate_financial_health_score(ratios, financial_data)
            
            # Compile results
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "financial_ratios": ratios,
                "health_score": health_score,
                "analysis_summary": str(crew_result),
                "risk_indicators": self._identify_risk_indicators(ratios, financial_data),
                "recommendations": self._generate_recommendations(ratios, financial_data),
                "metadata": {
                    "run_id": self.run_id,
                    "execution_time": execution_time,
                    "agent_name": "financial_analysis_agent",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            logger.info("Financial analysis completed successfully", 
                       company=company_info.get("name", "Unknown"),
                       health_score=health_score,
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return result
            
        except Exception as e:
            logger.error("Financial analysis failed", 
                        company=company_info.get("name", "Unknown"),
                        error=str(e),
                        run_id=self.run_id)
            raise FinancialAnalysisError(f"Financial analysis failed: {str(e)}")
    
    def _calculate_financial_ratios(self, financial_data: FinancialData) -> Dict[str, float]:
        """Calculate key financial ratios."""
        ratios = {}
        
        # Profitability ratios
        if financial_data.revenue > 0:
            ratios["profit_margin"] = (financial_data.revenue - financial_data.expenses) / financial_data.revenue
            ratios["revenue_to_assets"] = financial_data.revenue / financial_data.assets if financial_data.assets > 0 else 0
            ratios["cash_flow_to_revenue"] = financial_data.cash_flow / financial_data.revenue
        else:
            ratios["profit_margin"] = 0
            ratios["revenue_to_assets"] = 0
            ratios["cash_flow_to_revenue"] = 0
        
        # Liquidity ratios
        if financial_data.liabilities > 0:
            ratios["current_ratio"] = financial_data.assets / financial_data.liabilities
            ratios["debt_to_assets"] = financial_data.liabilities / financial_data.assets if financial_data.assets > 0 else 1
        else:
            ratios["current_ratio"] = 10  # Very good liquidity
            ratios["debt_to_assets"] = 0
        
        # Efficiency ratios
        ratios["net_profit"] = financial_data.revenue - financial_data.expenses
        ratios["return_on_assets"] = ratios["net_profit"] / financial_data.assets if financial_data.assets > 0 else 0
        
        # Payment behavior
        ratios["payment_history_normalized"] = financial_data.payment_history_score / 100
        
        return ratios
    
    def _format_ratios_for_analysis(self, ratios: Dict[str, float]) -> str:
        """Format ratios for LLM analysis."""
        formatted = []
        for ratio_name, value in ratios.items():
            if "ratio" in ratio_name or "margin" in ratio_name:
                formatted.append(f"- {ratio_name.replace('_', ' ').title()}: {value:.3f}")
            else:
                formatted.append(f"- {ratio_name.replace('_', ' ').title()}: {value:,.2f}")
        return "\n".join(formatted)
    
    def _calculate_financial_health_score(self, ratios: Dict[str, float], financial_data: FinancialData) -> float:
        """Calculate overall financial health score (0-100)."""
        score = 50  # Base score
        
        # Profitability component (30%)
        if ratios["profit_margin"] > 0.15:  # >15% profit margin
            score += 20
        elif ratios["profit_margin"] > 0.05:  # 5-15% profit margin
            score += 10
        elif ratios["profit_margin"] < 0:  # Negative profit margin
            score -= 15
        
        # Liquidity component (25%)
        if ratios["current_ratio"] > 2.0:  # Excellent liquidity
            score += 15
        elif ratios["current_ratio"] > 1.5:  # Good liquidity
            score += 10
        elif ratios["current_ratio"] < 1.0:  # Poor liquidity
            score -= 20
        
        # Debt management component (20%)
        if ratios["debt_to_assets"] < 0.3:  # Low debt
            score += 15
        elif ratios["debt_to_assets"] < 0.6:  # Moderate debt
            score += 5
        elif ratios["debt_to_assets"] > 0.8:  # High debt
            score -= 20
        
        # Payment history component (15%)
        score += (financial_data.payment_history_score - 70) * 0.2
        
        # Cash flow component (10%)
        if financial_data.cash_flow > 0 and ratios["cash_flow_to_revenue"] > 0.1:
            score += 10
        elif financial_data.cash_flow < 0:
            score -= 15
        
        return max(0, min(100, score))
    
    def _identify_risk_indicators(self, ratios: Dict[str, float], financial_data: FinancialData) -> list:
        """Identify financial risk indicators."""
        risks = []
        
        if ratios["profit_margin"] < 0:
            risks.append("Negative profit margin")
        
        if ratios["current_ratio"] < 1.0:
            risks.append("Poor liquidity position")
        
        if ratios["debt_to_assets"] > 0.7:
            risks.append("High debt burden")
        
        if financial_data.cash_flow < 0:
            risks.append("Negative cash flow")
        
        if financial_data.payment_history_score < 60:
            risks.append("Poor payment history")
        
        if ratios["revenue_to_assets"] < 0.5:
            risks.append("Low asset utilization")
        
        return risks
    
    def _generate_recommendations(self, ratios: Dict[str, float], financial_data: FinancialData) -> list:
        """Generate improvement recommendations."""
        recommendations = []
        
        if ratios["profit_margin"] < 0.05:
            recommendations.append("Focus on cost reduction and revenue optimization")
        
        if ratios["current_ratio"] < 1.5:
            recommendations.append("Improve liquidity by increasing current assets or reducing current liabilities")
        
        if ratios["debt_to_assets"] > 0.6:
            recommendations.append("Consider debt reduction strategies")
        
        if financial_data.cash_flow < 0:
            recommendations.append("Implement cash flow management strategies")
        
        if financial_data.payment_history_score < 80:
            recommendations.append("Improve payment timing to build credit history")
        
        return recommendations

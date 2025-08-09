import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*LangChain.*")

import asyncio
import uuid
from typing import Dict, Any, List
from datetime import datetime
from crewai import Agent, Task, Crew
from langchain.memory import ConversationBufferMemory
from app.core.config import settings
from app.core.logger import get_logger
from app.core.exceptions import DataIngestionError
from app.models.schemas import CompanyInfo
from app.services.scraping_service import ScrapingService
from app.services.crewai_config import CrewAIConfigService

logger = get_logger(__name__)


class DataIngestAgent:
    """Agent responsible for data ingestion and normalization using GitHub Models."""
    
    def __init__(self):
        self.memory = ConversationBufferMemory(return_messages=True)
        self.scraping_service = ScrapingService()
        self.run_id = None
        
        # Configurar CrewAI para usar GitHub Models exclusivamente
        CrewAIConfigService.setup_github_models()
        
        # Define the CrewAI agent with GitHub Models LLM
        self.agent = CrewAIConfigService.create_demo_compatible_agent(
            role="Data Ingestion Specialist",
            goal="Collect and normalize financial and digital data from various sources",
            backstory="""You are an expert in data collection and processing for SME 
            financial analysis. You specialize in gathering information from multiple 
            sources including financial documents, web scraping, and social media APIs. 
            You ensure data quality and consistency across different data sources.""",
            verbose=True
        )
        
        logger.info(f"DataIngestAgent initialized with GitHub Models (NO OpenAI)")
    
    async def ingest_company_data(self, company_info: CompanyInfo) -> Dict[str, Any]:
        """Ingest and process company data from multiple sources."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting data ingestion", 
                       company=company_info.name, 
                       run_id=self.run_id)
            
            # Create ingestion task
            task = Task(
                description=f"""
                Collect and process data for company: {company_info.name}
                
                Company Details:
                - Name: {company_info.name}
                - RUC: {company_info.ruc}
                - Industry: {company_info.industry}
                - Years in business: {company_info.years_in_business}
                - Employee count: {company_info.employee_count}
                - Location: {company_info.location}
                - Website: {company_info.website}
                
                Tasks:
                1. Validate and normalize company information
                2. Collect digital reputation data from web sources
                3. Identify data quality issues
                4. Prepare data for financial analysis
                
                Return a structured summary of data collection results.
                """,
                agent=self.agent,
                expected_output="Structured data collection report with quality metrics"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Collect digital reputation data
            reputation_data = await self.scraping_service.scrape_company_reputation(
                company_info.name, 
                company_info.website
            )
            
            # Compile results
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "company_info": company_info.dict(),
                "digital_reputation": reputation_data,
                "data_quality": {
                    "completeness_score": self._calculate_completeness_score(company_info, reputation_data),
                    "data_sources": reputation_data.get("sources", []),
                    "missing_fields": self._identify_missing_fields(company_info)
                },
                "crew_analysis": str(crew_result),
                "metadata": {
                    "run_id": self.run_id,
                    "execution_time": execution_time,
                    "agent_name": "data_ingest_agent",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            logger.info("Data ingestion completed successfully", 
                       company=company_info.name,
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return result
            
        except Exception as e:
            logger.error("Data ingestion failed", 
                        company=company_info.name, 
                        error=str(e),
                        run_id=self.run_id)
            raise DataIngestionError(f"Failed to ingest data for {company_info.name}: {str(e)}")
    
    def _calculate_completeness_score(self, company_info: CompanyInfo, reputation_data: Dict[str, Any]) -> float:
        """Calculate data completeness score (0-100)."""
        total_fields = 10
        complete_fields = 0
        
        # Check company info completeness
        if company_info.name:
            complete_fields += 1
        if company_info.ruc:
            complete_fields += 1
        if company_info.industry:
            complete_fields += 1
        if company_info.years_in_business > 0:
            complete_fields += 1
        if company_info.employee_count > 0:
            complete_fields += 1
        if company_info.location:
            complete_fields += 1
        if company_info.website:
            complete_fields += 1
        
        # Check reputation data completeness
        if reputation_data.get("online_reviews_count", 0) > 0:
            complete_fields += 1
        if reputation_data.get("average_rating", 0) > 0:
            complete_fields += 1
        if reputation_data.get("web_presence_score", 0) > 0:
            complete_fields += 1
        
        return (complete_fields / total_fields) * 100
    
    def _identify_missing_fields(self, company_info: CompanyInfo) -> list:
        """Identify missing or incomplete fields."""
        missing = []
        
        if not company_info.ruc:
            missing.append("ruc")
        if not company_info.website:
            missing.append("website")
        if not company_info.social_media:
            missing.append("social_media")
        if company_info.years_in_business <= 0:
            missing.append("years_in_business")
        if company_info.employee_count <= 0:
            missing.append("employee_count")
        
        return missing
    
    async def validate_financial_documents(self, file_path: str) -> Dict[str, Any]:
        """Validate and extract data from financial documents."""
        try:
            # In a real implementation, this would use OCR and document parsing
            # For demo purposes, we'll simulate the process
            
            task = Task(
                description=f"""
                Analyze financial document at: {file_path}
                
                Tasks:
                1. Extract key financial metrics
                2. Validate data consistency
                3. Identify potential errors or anomalies
                4. Convert to standardized format
                
                Return structured financial data extraction results.
                """,
                agent=self.agent,
                expected_output="Structured financial data with validation report"
            )
            
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            result = await asyncio.to_thread(crew.kickoff)
            
            return {
                "status": "success",
                "extracted_data": "Simulated financial data extraction",
                "validation_results": str(result),
                "run_id": self.run_id
            }
            
        except Exception as e:
            logger.error("Financial document validation failed", 
                        file_path=file_path, 
                        error=str(e))
            raise DataIngestionError(f"Failed to validate financial document: {str(e)}")

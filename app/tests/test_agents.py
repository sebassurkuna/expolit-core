import pytest
import asyncio
from unittest.mock import Mock, patch
from app.agents.data_ingest_agent import DataIngestAgent
from app.agents.financial_analysis_agent import FinancialAnalysisAgent
from app.agents.reputation_agent import ReputationAgent
from app.agents.scoring_agent import ScoringAgent
from app.agents.simulation_agent import SimulationAgent
from app.agents.qa_agent import QAAgent
from app.models.schemas import (
    CompanyInfo, FinancialData, DigitalReputationData, 
    ScoringRequest, QARequest, SimulationRequest
)
from app.core.exceptions import (
    DataIngestionError, FinancialAnalysisError, 
    ReputationAnalysisError, ScoringError, SimulationError, LLMError
)


@pytest.fixture
def sample_company_info():
    """Sample company info for testing."""
    return CompanyInfo(
        name="Test Company",
        ruc="1234567890001",
        industry="technology",
        years_in_business=5,
        employee_count=15,
        location="Quito",
        website="www.testcompany.com",
        social_media={"facebook": "facebook.com/testcompany"}
    )


@pytest.fixture
def sample_financial_data():
    """Sample financial data for testing."""
    return FinancialData(
        revenue=500000.0,
        expenses=400000.0,
        assets=600000.0,
        liabilities=300000.0,
        cash_flow=100000.0,
        payment_history_score=85.0
    )


@pytest.fixture
def sample_reputation_data():
    """Sample reputation data for testing."""
    return DigitalReputationData(
        online_reviews_count=25,
        average_rating=4.2,
        social_media_followers=500,
        web_presence_score=75.0,
        sentiment_score=0.7
    )


class TestDataIngestAgent:
    """Test Data Ingestion Agent functionality."""
    
    @pytest.mark.asyncio
    async def test_ingest_company_data_success(self, sample_company_info):
        """Test successful data ingestion."""
        agent = DataIngestAgent()
        
        with patch.object(agent.scraping_service, 'scrape_company_reputation') as mock_scrape:
            mock_scrape.return_value = {
                "online_reviews_count": 25,
                "average_rating": 4.2,
                "web_presence_score": 75.0,
                "sources": ["test"]
            }
            
            result = await agent.ingest_company_data(sample_company_info)
            
            assert result is not None
            assert "company_info" in result
            assert "digital_reputation" in result
            assert "data_quality" in result
            assert result["company_info"]["name"] == "Test Company"
    
    @pytest.mark.asyncio
    async def test_ingest_company_data_failure(self, sample_company_info):
        """Test data ingestion failure handling."""
        agent = DataIngestAgent()
        
        with patch.object(agent.scraping_service, 'scrape_company_reputation') as mock_scrape:
            mock_scrape.side_effect = Exception("Scraping failed")
            
            with pytest.raises(DataIngestionError):
                await agent.ingest_company_data(sample_company_info)
    
    def test_calculate_completeness_score(self, sample_company_info):
        """Test completeness score calculation."""
        agent = DataIngestAgent()
        reputation_data = {
            "online_reviews_count": 25,
            "average_rating": 4.2,
            "web_presence_score": 75.0
        }
        
        score = agent._calculate_completeness_score(sample_company_info, reputation_data)
        assert 0 <= score <= 100
        assert isinstance(score, float)


class TestFinancialAnalysisAgent:
    """Test Financial Analysis Agent functionality."""
    
    @pytest.mark.asyncio
    async def test_analyze_financial_health_success(self, sample_financial_data, sample_company_info):
        """Test successful financial analysis."""
        agent = FinancialAnalysisAgent()
        company_info_dict = sample_company_info.dict()
        
        result = await agent.analyze_financial_health(sample_financial_data, company_info_dict)
        
        assert result is not None
        assert "financial_ratios" in result
        assert "health_score" in result
        assert "risk_indicators" in result
        assert "recommendations" in result
        assert 0 <= result["health_score"] <= 100
    
    def test_calculate_financial_ratios(self, sample_financial_data):
        """Test financial ratios calculation."""
        agent = FinancialAnalysisAgent()
        ratios = agent._calculate_financial_ratios(sample_financial_data)
        
        assert "profit_margin" in ratios
        assert "current_ratio" in ratios
        assert "debt_to_assets" in ratios
        assert ratios["profit_margin"] == 0.2  # (500000 - 400000) / 500000
    
    def test_calculate_financial_health_score(self, sample_financial_data):
        """Test financial health score calculation."""
        agent = FinancialAnalysisAgent()
        ratios = agent._calculate_financial_ratios(sample_financial_data)
        score = agent._calculate_financial_health_score(ratios, sample_financial_data)
        
        assert 0 <= score <= 100
        assert isinstance(score, float)


class TestScoringAgent:
    """Test Scoring Agent functionality."""
    
    @pytest.mark.asyncio
    async def test_generate_risk_score_success(self, sample_company_info, sample_financial_data, sample_reputation_data):
        """Test successful risk score generation."""
        agent = ScoringAgent()
        
        company_info_dict = sample_company_info.dict()
        financial_analysis = {
            "financial_ratios": {"profit_margin": 0.2, "current_ratio": 2.0},
            "health_score": 75.0,
            "risk_indicators": []
        }
        
        with patch.object(agent.ml_service, 'predict_risk_score') as mock_ml:
            mock_ml.return_value = {
                "score": 75.0,
                "risk_level": "medium",
                "confidence": 0.8,
                "recommended_credit_amount": 50000.0,
                "feature_importance": {}
            }
            
            result = await agent.generate_risk_score(
                company_info_dict, sample_financial_data, 
                sample_reputation_data, financial_analysis
            )
            
            assert result is not None
            assert "score" in result
            assert "risk_level" in result
            assert "confidence" in result
            assert "explanation" in result
            assert 0 <= result["score"] <= 100
    
    def test_calculate_factor_breakdown(self, sample_financial_data, sample_reputation_data):
        """Test factor breakdown calculation."""
        agent = ScoringAgent()
        financial_ratios = {"profit_margin": 0.2, "current_ratio": 2.0}
        feature_importance = {
            "revenue": 0.2, "profit_margin": 0.15, 
            "web_presence_score": 0.1, "sentiment_score": 0.05
        }
        
        factors = agent._calculate_factor_breakdown(
            financial_ratios, sample_reputation_data, feature_importance
        )
        
        assert "financial_health" in factors
        assert "digital_reputation" in factors
        assert "business_stability" in factors
        assert sum(factors.values()) <= 100.1  # Allow for rounding


class TestSimulationAgent:
    """Test Simulation Agent functionality."""
    
    @pytest.mark.asyncio
    async def test_run_simulation_success(self, sample_company_info, sample_financial_data):
        """Test successful simulation run."""
        agent = SimulationAgent()
        
        base_request = ScoringRequest(
            company_info=sample_company_info,
            financial_data=sample_financial_data
        )
        
        scenarios = {
            "revenue_growth": {
                "financial.revenue": {"percentage_change": 20}
            }
        }
        
        base_score = {
            "score": 75.0,
            "risk_level": "medium",
            "recommended_credit_amount": 50000.0
        }
        
        result = await agent.run_simulation(base_request, scenarios, base_score)
        
        assert result is not None
        assert "scenario_results" in result
        assert "comparisons" in result
        assert "insights" in result
        assert "revenue_growth" in result["scenario_results"]
    
    def test_estimate_scenario_score(self, sample_company_info, sample_financial_data, sample_reputation_data):
        """Test scenario score estimation."""
        agent = SimulationAgent()
        
        base_request = ScoringRequest(
            company_info=sample_company_info,
            financial_data=sample_financial_data,
            digital_reputation=sample_reputation_data
        )
        
        # Increase revenue by 20%
        modified_financial = sample_financial_data.copy()
        modified_financial.revenue *= 1.2
        
        scenario_params = {"financial.revenue": {"percentage_change": 20}}
        
        score = agent._estimate_scenario_score(
            base_request, modified_financial, sample_reputation_data, scenario_params
        )
        
        assert 0 <= score <= 100
        assert isinstance(score, float)


class TestQAAgent:
    """Test Q&A Agent functionality."""
    
    @pytest.mark.asyncio
    async def test_answer_question_success(self):
        """Test successful question answering."""
        agent = QAAgent()
        
        qa_request = QARequest(
            question="What does my current ratio mean?",
            scoring_result={
                "score": 75.0,
                "risk_level": "medium",
                "factors": {"financial_health": 40.0}
            }
        )
        
        response = await agent.answer_question(qa_request)
        
        assert response is not None
        assert response.answer
        assert response.conversation_id
        assert 0 <= response.confidence <= 1
        assert isinstance(response.sources, list)
    
    def test_calculate_answer_confidence(self):
        """Test answer confidence calculation."""
        agent = QAAgent()
        
        question = "What is my risk score?"
        scoring_result = {"score": 75.0, "risk_level": "medium"}
        context = "Financial analysis shows moderate risk factors..."
        
        confidence = agent._calculate_answer_confidence(question, scoring_result, context)
        
        assert 0 <= confidence <= 1
        assert isinstance(confidence, float)


class TestExceptionHandling:
    """Test exception handling across agents."""
    
    def test_sme_scoring_exception_creation(self):
        """Test SME scoring exception creation."""
        from app.core.exceptions import SMEScoringException
        
        exc = SMEScoringException(
            message="Test error",
            error_code="TEST_ERROR",
            details={"field": "value"}
        )
        
        assert exc.message == "Test error"
        assert exc.error_code == "TEST_ERROR"
        assert exc.details == {"field": "value"}
        assert exc.error_id is not None
        assert exc.timestamp is not None
    
    def test_specific_exceptions(self):
        """Test specific exception types."""
        from app.core.exceptions import (
            DataIngestionError, FinancialAnalysisError,
            ReputationAnalysisError, ScoringError,
            SimulationError, LLMError
        )
        
        exceptions = [
            DataIngestionError("Data ingestion failed"),
            FinancialAnalysisError("Financial analysis failed"),
            ReputationAnalysisError("Reputation analysis failed"),
            ScoringError("Scoring failed"),
            SimulationError("Simulation failed"),
            LLMError("LLM error")
        ]
        
        for exc in exceptions:
            assert exc.message
            assert exc.error_code
            assert exc.error_id


# Integration tests
class TestIntegration:
    """Integration tests for multi-agent workflows."""
    
    @pytest.mark.asyncio
    async def test_full_scoring_workflow(self, sample_company_info, sample_financial_data):
        """Test complete scoring workflow."""
        # This would test the full workflow but requires all dependencies
        # In a real implementation, you'd mock external services
        pass
    
    @pytest.mark.asyncio
    async def test_simulation_workflow(self, sample_company_info, sample_financial_data):
        """Test complete simulation workflow."""
        # This would test the full simulation workflow
        pass


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])

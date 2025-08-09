import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Configuration
    api_title: str = "SME Scoring Backend"
    api_version: str = "1.0.0"
    api_description: str = "Multi-agent system for SME financial risk scoring in Ecuador"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # Demo Mode
    demo_mode: bool = True
    
    # GitHub Models LLM Configuration
    github_token: Optional[str] = None
    github_models_endpoint: str = "https://models.inference.ai.azure.com"
    llm_model: str = "gpt-4o"
    llm_temperature: float = 0.0
    max_retries: int = 3
    
    # Database Configuration
    database_url: str = "postgresql://postgres:password@localhost:5432/sme_scoring"
    
    # Vector Database Configuration
    vector_db_path: str = "./data/vector_db"
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379/0"
    
    # Security Configuration
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: str = "./logs/app.log"
    
    # External Services
    enable_real_scraping: bool = False
    scraping_timeout: int = 30
    
    # ML Model Configuration
    model_path: str = "./app/models/financial_model.pkl"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def has_llm_credentials(self) -> bool:
        """Check if we have valid LLM credentials."""
        return bool(self.github_token and self.github_token != "your-github-token-here")
    
    @property
    def active_llm_provider(self) -> str:
        """Determine which LLM provider to use."""
        if self.github_token and self.github_token != "your-github-token-here":
            return "github"
        else:
            return "demo"


settings = Settings()

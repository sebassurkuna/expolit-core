import asyncio
import aiohttp
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from app.core.logger import get_logger
from app.core.exceptions import ScrapingError
from app.core.config import settings

logger = get_logger(__name__)


class ScrapingService:
    """Service for web scraping and data collection."""
    
    def __init__(self):
        self.timeout = settings.scraping_timeout
        
    async def scrape_company_reputation(self, company_name: str, website: Optional[str] = None) -> Dict[str, Any]:
        """Scrape company reputation data from various sources."""
        try:
            if settings.demo_mode:
                return await self._get_synthetic_reputation_data(company_name)
                
            reputation_data = {
                "online_reviews_count": 0,
                "average_rating": 0.0,
                "social_media_followers": 0,
                "web_presence_score": 0.0,
                "sentiment_score": 0.0,
                "sources": []
            }
            
            # Scrape Google Reviews (simulated)
            google_data = await self._scrape_google_reviews(company_name)
            reputation_data.update(google_data)
            
            # Scrape social media presence
            if website:
                social_data = await self._scrape_social_media_presence(website)
                reputation_data.update(social_data)
            
            # Calculate web presence score
            reputation_data["web_presence_score"] = self._calculate_web_presence_score(reputation_data)
            
            logger.info("Successfully scraped reputation data", company=company_name)
            return reputation_data
            
        except Exception as e:
            logger.error("Error scraping reputation data", company=company_name, error=str(e))
            if settings.demo_mode:
                return await self._get_synthetic_reputation_data(company_name)
            raise ScrapingError(f"Failed to scrape reputation data: {str(e)}")
    
    async def _scrape_google_reviews(self, company_name: str) -> Dict[str, Any]:
        """Scrape Google Reviews data (simulated for demo)."""
        async with aiohttp.ClientSession() as session:
            try:
                # In a real implementation, this would scrape Google My Business
                # For demo purposes, we return simulated data
                await asyncio.sleep(0.1)  # Simulate network delay
                
                return {
                    "online_reviews_count": 45,
                    "average_rating": 4.2,
                    "sources": ["Google Reviews"]
                }
            except Exception as e:
                logger.warning("Google Reviews scraping failed", error=str(e))
                return {"online_reviews_count": 0, "average_rating": 0.0}
    
    async def _scrape_social_media_presence(self, website: str) -> Dict[str, Any]:
        """Scrape social media presence from company website."""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                await page.goto(website, timeout=self.timeout * 1000)
                content = await page.content()
                await browser.close()
                
                soup = BeautifulSoup(content, 'html.parser')
                
                # Look for social media links
                social_links = []
                for link in soup.find_all('a', href=True):
                    href = link['href'].lower()
                    if any(platform in href for platform in ['facebook', 'twitter', 'instagram', 'linkedin']):
                        social_links.append(href)
                
                return {
                    "social_media_followers": len(social_links) * 100,  # Simulated
                    "sources": social_links
                }
                
        except Exception as e:
            logger.warning("Social media scraping failed", website=website, error=str(e))
            return {"social_media_followers": 0}
    
    async def _get_synthetic_reputation_data(self, company_name: str) -> Dict[str, Any]:
        """Generate synthetic reputation data for demo mode."""
        import random
        
        # Simulate different reputation profiles based on company name hash
        seed = hash(company_name) % 1000
        random.seed(seed)
        
        return {
            "online_reviews_count": random.randint(10, 100),
            "average_rating": round(random.uniform(3.0, 5.0), 1),
            "social_media_followers": random.randint(50, 1000),
            "web_presence_score": round(random.uniform(60, 95), 1),
            "sentiment_score": round(random.uniform(0.2, 0.9), 2),
            "sources": ["Synthetic Data (Demo Mode)"]
        }
    
    def _calculate_web_presence_score(self, data: Dict[str, Any]) -> float:
        """Calculate web presence score based on scraped data."""
        score = 0.0
        
        # Reviews contribution (40%)
        if data.get("online_reviews_count", 0) > 0:
            score += min(40, data["online_reviews_count"] * 0.8)
        
        # Rating contribution (30%)
        if data.get("average_rating", 0) > 0:
            score += (data["average_rating"] / 5.0) * 30
        
        # Social media contribution (30%)
        if data.get("social_media_followers", 0) > 0:
            score += min(30, data["social_media_followers"] * 0.03)
        
        return round(min(100, score), 1)

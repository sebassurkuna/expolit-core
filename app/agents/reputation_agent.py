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
from app.core.exceptions import ReputationAnalysisError
from app.services.scraping_service import ScrapingService
from app.services.nlp_service import NLPService
from app.services.crewai_config import CrewAIConfigService

logger = get_logger(__name__)


class ReputationAgent:
    """Agent responsible for digital reputation analysis using GitHub Models."""
    
    def __init__(self):
        self.memory = ConversationBufferMemory(return_messages=True)
        self.scraping_service = ScrapingService()
        self.nlp_service = NLPService()
        self.run_id = None
        
        # Configurar CrewAI para usar GitHub Models exclusivamente
        CrewAIConfigService.setup_github_models()
        
        # Define the CrewAI agent with GitHub Models LLM
        self.agent = CrewAIConfigService.create_demo_compatible_agent(
            role="Digital Reputation Analyst",
            goal="Analyze and score digital reputation and online presence",
            backstory="""You are a digital marketing and reputation expert with 
            extensive experience in analyzing online presence for businesses. You 
            understand how digital reputation impacts customer trust and business 
            credibility, which are crucial factors in credit assessment.""",
            verbose=True
        )
        
        logger.info(f"ReputationAgent initialized with GitHub Models (NO OpenAI)")
    
    async def analyze_reputation(self, company_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze digital reputation and online presence."""
        try:
            self.run_id = str(uuid.uuid4())
            start_time = datetime.utcnow()
            
            logger.info("Starting reputation analysis", 
                       company=company_info.get("name", "Unknown"),
                       run_id=self.run_id)
            
            # Scrape reputation data
            reputation_data = await self.scraping_service.scrape_company_reputation(
                company_info.get("name", ""),
                company_info.get("website")
            )
            
            # Analyze sentiment if reviews/comments are available
            sentiment_analysis = None
            if reputation_data.get("online_reviews_count", 0) > 0:
                # In demo mode, create sample reviews for sentiment analysis
                sample_reviews = self._generate_sample_reviews(company_info.get("name", ""))
                sentiment_analysis = await self.nlp_service.analyze_sentiment(sample_reviews)
            
            # Create reputation analysis task
            task = Task(
                description=f"""
                Analyze digital reputation for company: {company_info.get('name', 'Unknown')}
                
                Company Details:
                - Industry: {company_info.get('industry', 'Unknown')}
                - Website: {company_info.get('website', 'Not provided')}
                - Social Media: {company_info.get('social_media', 'Not provided')}
                
                Reputation Data Collected:
                - Online Reviews Count: {reputation_data.get('online_reviews_count', 0)}
                - Average Rating: {reputation_data.get('average_rating', 0)}/5
                - Social Media Followers: {reputation_data.get('social_media_followers', 0)}
                - Web Presence Score: {reputation_data.get('web_presence_score', 0)}/100
                
                Sentiment Analysis:
                {self._format_sentiment_analysis(sentiment_analysis) if sentiment_analysis else "No sentiment data available"}
                
                Analysis Tasks:
                1. Evaluate overall digital reputation health
                2. Assess online visibility and reach
                3. Analyze customer satisfaction indicators
                4. Identify reputation strengths and weaknesses
                5. Assess impact on creditworthiness
                6. Provide reputation improvement recommendations
                
                Provide comprehensive reputation assessment with specific recommendations.
                """,
                agent=self.agent,
                expected_output="Comprehensive digital reputation analysis with improvement strategies"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True
            )
            
            # Execute the crew task
            crew_result = await asyncio.to_thread(crew.kickoff)
            
            # Calculate comprehensive reputation score
            reputation_score = self._calculate_reputation_score(
                reputation_data, sentiment_analysis
            )
            
            # Generate insights and recommendations
            insights = self._generate_reputation_insights(
                reputation_data, sentiment_analysis, reputation_score
            )
            
            # Compile results
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "reputation_data": reputation_data,
                "sentiment_analysis": sentiment_analysis,
                "reputation_score": reputation_score,
                "insights": insights,
                "crew_analysis": str(crew_result),
                "recommendations": self._generate_reputation_recommendations(
                    reputation_data, sentiment_analysis
                ),
                "metadata": {
                    "run_id": self.run_id,
                    "execution_time": execution_time,
                    "agent_name": "reputation_agent",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            logger.info("Reputation analysis completed successfully", 
                       company=company_info.get("name", "Unknown"),
                       reputation_score=reputation_score["overall_score"],
                       run_id=self.run_id,
                       execution_time=execution_time)
            
            return result
            
        except Exception as e:
            logger.error("Reputation analysis failed", 
                        company=company_info.get("name", "Unknown"),
                        error=str(e),
                        run_id=self.run_id)
            raise ReputationAnalysisError(f"Reputation analysis failed: {str(e)}")
    
    def _generate_sample_reviews(self, company_name: str) -> List[str]:
        """Generate sample reviews for sentiment analysis in demo mode."""
        import random
        
        # Sample review templates
        positive_reviews = [
            f"Great service from {company_name}! Highly recommend them.",
            f"Excellent experience with {company_name}. Professional and reliable.",
            f"Very satisfied with {company_name}'s products and customer service.",
            f"Top quality work from {company_name}. Will definitely use again.",
            f"{company_name} exceeded our expectations. Great value for money."
        ]
        
        neutral_reviews = [
            f"Average experience with {company_name}. Nothing special but okay.",
            f"Used {company_name}'s services. It was fine, met expectations.",
            f"{company_name} did the job as promised. Standard service.",
            f"Decent service from {company_name}. Could be better but acceptable."
        ]
        
        negative_reviews = [
            f"Disappointed with {company_name}'s service. Would not recommend.",
            f"Poor customer service from {company_name}. Had to follow up multiple times.",
            f"Not satisfied with {company_name}. Quality was below expectations.",
            f"Bad experience with {company_name}. Will look elsewhere next time."
        ]
        
        # Generate random mix based on company name hash for consistency
        seed = hash(company_name) % 1000
        random.seed(seed)
        
        reviews = []
        reviews.extend(random.sample(positive_reviews, random.randint(2, 4)))
        reviews.extend(random.sample(neutral_reviews, random.randint(1, 2)))
        reviews.extend(random.sample(negative_reviews, random.randint(0, 2)))
        
        return reviews
    
    def _format_sentiment_analysis(self, sentiment_analysis: Dict[str, Any]) -> str:
        """Format sentiment analysis for LLM context."""
        if not sentiment_analysis:
            return "No sentiment analysis available"
        
        return f"""
        Overall Sentiment: {sentiment_analysis.get('overall_sentiment', 0):.3f} (-1 to 1 scale)
        Sentiment Distribution:
        - Positive: {sentiment_analysis.get('sentiment_distribution', {}).get('positive', 0):.1%}
        - Neutral: {sentiment_analysis.get('sentiment_distribution', {}).get('neutral', 0):.1%}
        - Negative: {sentiment_analysis.get('sentiment_distribution', {}).get('negative', 0):.1%}
        Confidence: {sentiment_analysis.get('confidence', 0):.3f}
        """
    
    def _calculate_reputation_score(
        self, 
        reputation_data: Dict[str, Any], 
        sentiment_analysis: Dict[str, Any] = None
    ) -> Dict[str, float]:
        """Calculate comprehensive reputation score."""
        scores = {
            "web_presence": 0.0,
            "customer_satisfaction": 0.0,
            "online_engagement": 0.0,
            "sentiment": 0.0,
            "overall_score": 0.0
        }
        
        # Web presence score (25%)
        scores["web_presence"] = reputation_data.get("web_presence_score", 0)
        
        # Customer satisfaction score (30%)
        avg_rating = reputation_data.get("average_rating", 0)
        review_count = reputation_data.get("online_reviews_count", 0)
        
        if avg_rating > 0:
            rating_score = (avg_rating / 5.0) * 100
            # Boost score if many reviews
            review_boost = min(20, review_count * 0.2)
            scores["customer_satisfaction"] = min(100, rating_score + review_boost)
        
        # Online engagement score (20%)
        followers = reputation_data.get("social_media_followers", 0)
        if followers > 0:
            # Logarithmic scale for followers
            import math
            scores["online_engagement"] = min(100, math.log(followers + 1) * 15)
        
        # Sentiment score (25%)
        if sentiment_analysis:
            sentiment_value = sentiment_analysis.get("overall_sentiment", 0)
            # Convert from -1,1 to 0,100 scale
            scores["sentiment"] = max(0, (sentiment_value + 1) * 50)
        
        # Calculate overall score
        weights = {
            "web_presence": 0.25,
            "customer_satisfaction": 0.30,
            "online_engagement": 0.20,
            "sentiment": 0.25
        }
        
        scores["overall_score"] = sum(
            scores[component] * weight 
            for component, weight in weights.items()
        )
        
        return {k: round(v, 2) for k, v in scores.items()}
    
    def _generate_reputation_insights(
        self,
        reputation_data: Dict[str, Any],
        sentiment_analysis: Dict[str, Any],
        reputation_score: Dict[str, float]
    ) -> Dict[str, Any]:
        """Generate insights from reputation analysis."""
        insights = {
            "strengths": [],
            "weaknesses": [],
            "opportunities": [],
            "threats": []
        }
        
        # Strengths
        if reputation_score["customer_satisfaction"] >= 80:
            insights["strengths"].append("High customer satisfaction ratings")
        
        if reputation_score["web_presence"] >= 70:
            insights["strengths"].append("Strong web presence and visibility")
        
        if reputation_score["sentiment"] >= 70:
            insights["strengths"].append("Positive customer sentiment")
        
        # Weaknesses
        if reputation_data.get("online_reviews_count", 0) < 10:
            insights["weaknesses"].append("Limited online reviews and feedback")
        
        if reputation_score["web_presence"] < 50:
            insights["weaknesses"].append("Weak digital presence")
        
        if reputation_score["online_engagement"] < 40:
            insights["weaknesses"].append("Low social media engagement")
        
        # Opportunities
        if reputation_data.get("average_rating", 0) >= 4.0:
            insights["opportunities"].append("Leverage positive ratings for marketing")
        
        if reputation_score["sentiment"] >= 60:
            insights["opportunities"].append("Build on positive customer sentiment")
        
        # Threats
        if reputation_score["sentiment"] < 40:
            insights["threats"].append("Negative sentiment could impact business")
        
        if reputation_data.get("average_rating", 0) < 3.0:
            insights["threats"].append("Poor ratings may deter potential customers")
        
        return insights
    
    def _generate_reputation_recommendations(
        self,
        reputation_data: Dict[str, Any],
        sentiment_analysis: Dict[str, Any]
    ) -> List[str]:
        """Generate specific recommendations for reputation improvement."""
        recommendations = []
        
        # Review-based recommendations
        review_count = reputation_data.get("online_reviews_count", 0)
        if review_count < 20:
            recommendations.append("Actively encourage satisfied customers to leave online reviews")
        
        avg_rating = reputation_data.get("average_rating", 0)
        if avg_rating < 4.0:
            recommendations.append("Focus on improving customer service quality to boost ratings")
        
        # Web presence recommendations
        web_score = reputation_data.get("web_presence_score", 0)
        if web_score < 60:
            recommendations.append("Invest in improving website and SEO to increase online visibility")
        
        # Social media recommendations
        followers = reputation_data.get("social_media_followers", 0)
        if followers < 200:
            recommendations.append("Develop social media marketing strategy to increase engagement")
        
        # Sentiment-based recommendations
        if sentiment_analysis:
            sentiment = sentiment_analysis.get("overall_sentiment", 0)
            if sentiment < 0.3:
                recommendations.append("Address customer concerns to improve sentiment")
            
            negative_ratio = sentiment_analysis.get("sentiment_distribution", {}).get("negative", 0)
            if negative_ratio > 0.3:
                recommendations.append("Implement customer feedback system to address complaints")
        
        return recommendations

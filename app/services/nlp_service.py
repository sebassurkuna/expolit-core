import asyncio
from typing import Dict, Any, List
from textblob import TextBlob
import re
from app.core.logger import get_logger
from app.core.exceptions import LLMError
from app.core.config import settings

logger = get_logger(__name__)


class NLPService:
    """Service for natural language processing and sentiment analysis."""
    
    def __init__(self):
        self.sentiment_threshold_positive = 0.1
        self.sentiment_threshold_negative = -0.1
    
    async def analyze_sentiment(self, texts: List[str]) -> Dict[str, Any]:
        """Analyze sentiment of a list of texts."""
        try:
            if not texts:
                return {
                    "overall_sentiment": 0.0,
                    "sentiment_distribution": {"positive": 0, "neutral": 0, "negative": 0},
                    "confidence": 0.0
                }
            
            sentiments = []
            sentiment_scores = []
            
            for text in texts:
                if not text or not text.strip():
                    continue
                    
                # Clean text
                cleaned_text = self._clean_text(text)
                
                # Analyze sentiment using TextBlob
                blob = TextBlob(cleaned_text)
                polarity = blob.sentiment.polarity
                sentiment_scores.append(polarity)
                
                # Classify sentiment
                if polarity > self.sentiment_threshold_positive:
                    sentiments.append("positive")
                elif polarity < self.sentiment_threshold_negative:
                    sentiments.append("negative")
                else:
                    sentiments.append("neutral")
            
            if not sentiments:
                return {
                    "overall_sentiment": 0.0,
                    "sentiment_distribution": {"positive": 0, "neutral": 0, "negative": 0},
                    "confidence": 0.0
                }
            
            # Calculate overall sentiment
            overall_sentiment = sum(sentiment_scores) / len(sentiment_scores)
            
            # Calculate distribution
            total_count = len(sentiments)
            distribution = {
                "positive": sentiments.count("positive") / total_count,
                "neutral": sentiments.count("neutral") / total_count,
                "negative": sentiments.count("negative") / total_count
            }
            
            # Calculate confidence based on consistency
            confidence = self._calculate_sentiment_confidence(sentiment_scores)
            
            logger.info("Sentiment analysis completed", 
                       texts_count=len(texts), 
                       overall_sentiment=overall_sentiment)
            
            return {
                "overall_sentiment": round(overall_sentiment, 3),
                "sentiment_distribution": distribution,
                "confidence": round(confidence, 3),
                "individual_scores": sentiment_scores
            }
            
        except Exception as e:
            logger.error("Error in sentiment analysis", error=str(e))
            raise LLMError(f"Sentiment analysis failed: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text for analysis."""
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\!\?\,\;\:]', ' ', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _calculate_sentiment_confidence(self, scores: List[float]) -> float:
        """Calculate confidence based on sentiment score consistency."""
        if not scores:
            return 0.0
        
        # Calculate standard deviation
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        std_dev = variance ** 0.5
        
        # Convert to confidence (lower std_dev = higher confidence)
        # Normalize to 0-1 range
        confidence = max(0, 1 - (std_dev / 2))  # Assuming sentiment range is -1 to 1
        
        return confidence
    
    async def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract keywords from text."""
        try:
            if not text:
                return []
            
            # Clean text
            cleaned_text = self._clean_text(text)
            
            # Simple keyword extraction using noun phrases
            blob = TextBlob(cleaned_text)
            noun_phrases = blob.noun_phrases
            
            # Filter and rank keywords
            keywords = []
            for phrase in noun_phrases:
                if len(phrase) > 2 and phrase.lower() not in ['the', 'and', 'for', 'are', 'but', 'not', 'you', 'all']:
                    keywords.append(phrase.lower())
            
            # Remove duplicates and limit results
            unique_keywords = list(dict.fromkeys(keywords))[:max_keywords]
            
            logger.info("Keywords extracted", count=len(unique_keywords))
            return unique_keywords
            
        except Exception as e:
            logger.error("Error extracting keywords", error=str(e))
            return []
    
    async def classify_business_category(self, description: str) -> str:
        """Classify business category based on description."""
        try:
            if not description:
                return "other"
            
            description_lower = description.lower()
            
            # Simple rule-based classification
            categories = {
                "retail": ["store", "shop", "retail", "sell", "market", "commerce", "customer"],
                "manufacturing": ["manufacture", "produce", "factory", "industrial", "production"],
                "services": ["service", "consulting", "professional", "support", "assistance"],
                "technology": ["tech", "software", "digital", "it", "computer", "app", "web"],
                "agriculture": ["farm", "agriculture", "crop", "livestock", "rural", "agricultural"]
            }
            
            scores = {}
            for category, keywords in categories.items():
                score = sum(1 for keyword in keywords if keyword in description_lower)
                scores[category] = score
            
            # Return category with highest score, or "other" if no matches
            best_category = max(scores, key=scores.get)
            return best_category if scores[best_category] > 0 else "other"
            
        except Exception as e:
            logger.error("Error classifying business category", error=str(e))
            return "other"

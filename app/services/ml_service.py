import pickle
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from app.core.logger import get_logger
from app.core.exceptions import ScoringError
from app.core.config import settings
from app.models.schemas import FinancialData, DigitalReputationData, RiskLevel

logger = get_logger(__name__)


class MLService:
    """Service for machine learning operations and scoring."""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = [
            'revenue', 'profit_margin', 'debt_ratio', 'current_ratio',
            'cash_flow_ratio', 'payment_history_score', 'years_in_business',
            'employee_count', 'web_presence_score', 'sentiment_score',
            'online_reviews_count', 'average_rating'
        ]
        self._load_or_create_model()
    
    def _load_or_create_model(self):
        """Load existing model or create a new one."""
        try:
            # Try to load existing model
            with open(settings.model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.model = model_data['model']
                self.scaler = model_data['scaler']
            logger.info("Loaded existing ML model")
        except FileNotFoundError:
            # Create and train a new model with synthetic data
            self._create_and_train_model()
            logger.info("Created new ML model")
    
    def _create_and_train_model(self):
        """Create and train a new ML model with synthetic data."""
        try:
            # Generate synthetic training data
            X, y = self._generate_synthetic_training_data(1000)
            
            # Create and train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            self.scaler = StandardScaler()
            
            X_scaled = self.scaler.fit_transform(X)
            self.model.fit(X_scaled, y)
            
            # Save model
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names
            }
            
            import os
            os.makedirs(os.path.dirname(settings.model_path), exist_ok=True)
            with open(settings.model_path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info("Model trained and saved successfully")
            
        except Exception as e:
            logger.error("Error creating ML model", error=str(e))
            raise ScoringError(f"Failed to create ML model: {str(e)}")
    
    def _generate_synthetic_training_data(self, n_samples: int) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic training data for the model."""
        np.random.seed(42)
        
        data = []
        labels = []
        
        for _ in range(n_samples):
            # Generate correlated features that make business sense
            years_in_business = np.random.randint(1, 20)
            employee_count = np.random.randint(1, 100)
            
            revenue = np.random.uniform(10000, 1000000)
            profit_margin = np.random.uniform(-0.1, 0.3)
            
            # Debt ratio (higher = riskier)
            debt_ratio = np.random.uniform(0.1, 0.9)
            
            # Current ratio (lower = riskier)
            current_ratio = np.random.uniform(0.5, 3.0)
            
            # Cash flow ratio
            cash_flow_ratio = np.random.uniform(-0.2, 0.4)
            
            # Payment history (0-100)
            payment_history = np.random.uniform(50, 100)
            
            # Digital reputation metrics
            web_presence = np.random.uniform(20, 100)
            sentiment = np.random.uniform(-0.5, 1.0)
            reviews_count = np.random.randint(0, 200)
            avg_rating = np.random.uniform(1.0, 5.0)
            
            features = [
                revenue, profit_margin, debt_ratio, current_ratio,
                cash_flow_ratio, payment_history, years_in_business,
                employee_count, web_presence, sentiment,
                reviews_count, avg_rating
            ]
            
            # Calculate risk level based on business logic
            risk_score = self._calculate_risk_from_features(features)
            
            if risk_score < 40:
                risk_level = 2  # Low risk
            elif risk_score < 70:
                risk_level = 1  # Medium risk
            else:
                risk_level = 0  # High risk
            
            data.append(features)
            labels.append(risk_level)
        
        return np.array(data), np.array(labels)
    
    def _calculate_risk_from_features(self, features: list) -> float:
        """Calculate risk score from features for synthetic data generation."""
        (revenue, profit_margin, debt_ratio, current_ratio,
         cash_flow_ratio, payment_history, years_in_business,
         employee_count, web_presence, sentiment,
         reviews_count, avg_rating) = features
        
        risk_score = 50  # Base risk
        
        # Financial health factors
        risk_score += (debt_ratio - 0.5) * 40  # High debt increases risk
        risk_score -= (current_ratio - 1.0) * 10  # Good liquidity decreases risk
        risk_score -= profit_margin * 30  # Profitability decreases risk
        risk_score -= (payment_history - 70) * 0.5  # Good payment history decreases risk
        
        # Business stability factors
        risk_score -= min(years_in_business * 2, 20)  # Experience decreases risk
        risk_score -= min(np.log(employee_count + 1) * 5, 15)  # Size decreases risk
        
        # Digital reputation factors
        risk_score -= (web_presence - 50) * 0.3
        risk_score -= sentiment * 20
        risk_score -= (avg_rating - 3.0) * 5
        
        return max(0, min(100, risk_score))
    
    async def predict_risk_score(
        self,
        financial_data: FinancialData,
        reputation_data: DigitalReputationData,
        years_in_business: int,
        employee_count: int
    ) -> Dict[str, Any]:
        """Predict risk score for a company."""
        try:
            # Calculate derived features
            profit_margin = (financial_data.revenue - financial_data.expenses) / financial_data.revenue if financial_data.revenue > 0 else 0
            debt_ratio = financial_data.liabilities / financial_data.assets if financial_data.assets > 0 else 1
            current_ratio = financial_data.assets / financial_data.liabilities if financial_data.liabilities > 0 else 10
            cash_flow_ratio = financial_data.cash_flow / financial_data.revenue if financial_data.revenue > 0 else 0
            
            # Prepare features
            features = [
                financial_data.revenue,
                profit_margin,
                debt_ratio,
                current_ratio,
                cash_flow_ratio,
                financial_data.payment_history_score,
                years_in_business,
                employee_count,
                reputation_data.web_presence_score,
                reputation_data.sentiment_score,
                reputation_data.online_reviews_count,
                reputation_data.average_rating
            ]
            
            # Scale features
            features_scaled = self.scaler.transform([features])
            
            # Predict
            risk_class = self.model.predict(features_scaled)[0]
            risk_probabilities = self.model.predict_proba(features_scaled)[0]
            
            # Handle variable number of classes
            n_classes = len(risk_probabilities)
            logger.info(f"Model has {n_classes} classes, probabilities: {risk_probabilities}")
            
            # Convert to risk level and score based on number of classes
            if n_classes == 3:
                risk_levels = [RiskLevel.HIGH, RiskLevel.MEDIUM, RiskLevel.LOW]
                if risk_class < len(risk_levels):
                    risk_level = risk_levels[risk_class]
                else:
                    risk_level = RiskLevel.MEDIUM
                # Calculate numerical score (0-100, where 100 is lowest risk)
                score = float(risk_probabilities[2] * 100)  # Probability of low risk * 100
            elif n_classes == 2:
                # Binary classification: 0=HIGH risk, 1=LOW risk
                risk_levels = [RiskLevel.HIGH, RiskLevel.LOW]
                if risk_class < len(risk_levels):
                    risk_level = risk_levels[risk_class]
                else:
                    risk_level = RiskLevel.MEDIUM
                # For binary: use probability of low risk class
                if risk_class == 1:
                    score = float(risk_probabilities[1] * 100)
                else:
                    score = float((1 - risk_probabilities[0]) * 100)
            else:
                # Fallback for unexpected number of classes
                logger.warning(f"Unexpected number of classes: {n_classes}")
                risk_level = RiskLevel.MEDIUM
                score = 50.0  # Default medium score
            
            # Calculate confidence as max probability
            confidence = float(np.max(risk_probabilities))
            
            # Get feature importance
            feature_importance = dict(zip(self.feature_names, self.model.feature_importances_))
            
            # Calculate recommended credit amount
            credit_amount = self._calculate_recommended_credit(score, financial_data.revenue)
            
            # Build risk probabilities dict based on number of classes
            if n_classes == 3:
                risk_probs = {
                    "high": float(risk_probabilities[0]),
                    "medium": float(risk_probabilities[1]),
                    "low": float(risk_probabilities[2])
                }
            elif n_classes == 2:
                risk_probs = {
                    "high": float(risk_probabilities[0]),
                    "medium": 0.0,  # No medium class in binary
                    "low": float(risk_probabilities[1])
                }
            else:
                risk_probs = {
                    "high": 0.33,
                    "medium": 0.34,
                    "low": 0.33
                }
            
            logger.info("Risk prediction completed", 
                       score=score, 
                       risk_level=risk_level,
                       confidence=confidence)
            
            return {
                "score": round(score, 2),
                "risk_level": risk_level,
                "confidence": round(confidence, 3),
                "recommended_credit_amount": credit_amount,
                "feature_importance": feature_importance,
                "risk_probabilities": risk_probs
            }
            
        except Exception as e:
            logger.error("Error in risk prediction", error=str(e))
            raise ScoringError(f"Risk prediction failed: {str(e)}")
    
    def _calculate_recommended_credit(self, score: float, revenue: float) -> float:
        """Calculate recommended credit amount based on score and revenue."""
        # Base credit as percentage of revenue
        base_percentage = 0.1  # 10% of revenue
        
        # Adjust based on risk score
        if score >= 80:
            multiplier = 2.0  # Low risk
        elif score >= 60:
            multiplier = 1.5  # Medium-low risk
        elif score >= 40:
            multiplier = 1.0  # Medium risk
        elif score >= 20:
            multiplier = 0.5  # Medium-high risk
        else:
            multiplier = 0.2  # High risk
        
        credit_amount = revenue * base_percentage * multiplier
        
        # Apply reasonable limits
        min_credit = 1000
        max_credit = 500000
        
        return max(min_credit, min(max_credit, credit_amount))

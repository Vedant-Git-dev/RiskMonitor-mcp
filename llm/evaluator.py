"""
ML Evaluation Module
Uses Hugging Face Transformers for zero-shot classification
Model is loaded once and cached for performance
"""

from transformers import pipeline
from typing import Dict
import warnings

warnings.filterwarnings('ignore')


class RiskEvaluator:
    """Zero-shot classifier for cybersecurity risk evaluation"""
    
    LABELS = [
        "critical cybersecurity incident",
        "high risk vulnerability",
        "moderate security issue",
        "informational news"
    ]
    
    MODEL_NAME = "typeform/distilbert-base-uncased-mnli"
    
    def __init__(self):
        """Initialize and cache the classification model"""
        print("Loading risk evaluation model...")
        self.classifier = pipeline(
            "zero-shot-classification",
            model=self.MODEL_NAME,
            device=-1
        )
        print("Model loaded successfully")
    
    def evaluate(self, text: str) -> Dict[str, float]:
        """
        Evaluate text and return probability scores for each risk level
        
        Args:
            text: Article text to evaluate
            
        Returns:
            Dictionary mapping labels to probability scores
        """
        try:
            text = text[:640]
            
            result = self.classifier(
                text,
                candidate_labels=self.LABELS,
                multi_label=False
            )
            
            scores = {}
            for label, score in zip(result['labels'], result['scores']):
                scores[label] = float(score)
            
            return scores
            
        except Exception as e:
            print(f"Evaluation error: {str(e)}")
            return {label: 0.25 for label in self.LABELS}
    
    def get_top_classification(self, scores: Dict[str, float]) -> tuple:
        """
        Get the highest scoring classification
        
        Args:
            scores: Dictionary of label scores
            
        Returns:
            Tuple of (label, score)
        """
        top_label = max(scores, key=scores.get)
        return top_label, scores[top_label]
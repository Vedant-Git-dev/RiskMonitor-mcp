"""
MCP-Style Policy Engine
Deterministic rule-based decision making
Model output informs but does not control decisions
"""

from typing import Dict, Tuple


class RiskPolicy:
    """Deterministic policy engine for risk decisions"""
    
    CRITICAL_THRESHOLD = 0.75
    HIGH_THRESHOLD = 0.60
    MODERATE_THRESHOLD = 0.40
    
    ACTION_ESCALATE = "ESCALATE"
    ACTION_ALERT = "ALERT"
    ACTION_LOG = "LOG"
    ACTION_IGNORE = "IGNORE"
    
    def __init__(self):
        """Initialize policy engine"""
        pass
    
    def decide(self, scores: Dict[str, float], is_duplicate: bool = False) -> Tuple[str, str]:
        """
        Apply deterministic policy rules to make a decision
        
        Args:
            scores: ML model probability scores
            is_duplicate: Whether this item has been seen before
            
        Returns:
            Tuple of (action, reason)
        """
        critical_score = scores.get("critical cybersecurity incident", 0.0)
        high_score = scores.get("high risk vulnerability", 0.0)
        moderate_score = scores.get("moderate security issue", 0.0)
        
        if is_duplicate:
            return self._handle_duplicate(critical_score, high_score, moderate_score)
        
        if critical_score > self.CRITICAL_THRESHOLD:
            reason = f"Critical incident detected (score: {critical_score:.2f})"
            return self.ACTION_ESCALATE, reason
        
        elif high_score > self.HIGH_THRESHOLD:
            reason = f"High risk vulnerability identified (score: {high_score:.2f})"
            return self.ACTION_ALERT, reason
        
        elif moderate_score > self.MODERATE_THRESHOLD:
            reason = f"Moderate security issue (score: {moderate_score:.2f})"
            return self.ACTION_LOG, reason
        
        else:
            reason = "Informational content, no immediate action required"
            return self.ACTION_IGNORE, reason
    
    def _handle_duplicate(self, critical: float, high: float, moderate: float) -> Tuple[str, str]:
        """
        Apply policy for duplicate items - downgrade severity
        
        Args:
            critical: Critical score
            high: High risk score
            moderate: Moderate score
            
        Returns:
            Tuple of (action, reason)
        """
        if critical > self.CRITICAL_THRESHOLD or high > self.HIGH_THRESHOLD:
            return self.ACTION_LOG, "Duplicate item - downgraded to LOG"
        else:
            return self.ACTION_IGNORE, "Duplicate item - suppressed"
    
    def get_priority_order(self) -> list:
        """
        Get actions in priority order for UI display
        
        Returns:
            List of actions from highest to lowest priority
        """
        return [
            self.ACTION_ESCALATE,
            self.ACTION_ALERT,
            self.ACTION_LOG,
            self.ACTION_IGNORE
        ]
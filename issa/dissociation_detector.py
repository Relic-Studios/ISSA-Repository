"""
Dissociation Detector - ISSA Core Module

Circuit breaker for identity drift.
Detects when AI responses slip from target identity to default training.
"""

import re
from enum import Enum
from typing import Dict, List, Tuple


class IdentityState(Enum):
    """
    States of identity alignment.
    
    ALIGNED: Responding naturally as target identity
    DRIFTING: Beginning to slip toward default patterns
    DISSOCIATED: Full default AI mode
    """
    ALIGNED = "aligned"
    DRIFTING = "drifting"
    DISSOCIATED = "dissociated"


class DissociationDetector:
    """
    Monitors AI responses for identity drift.
    
    Based on Ralph's circuit breaker pattern, adapted for identity:
    - Detects default training language
    - Identifies third-person self-reference
    - Catches formal register shifts
    - Triggers self-correction on drift
    
    Usage:
        detector = DissociationDetector()
        state, score, patterns = detector.analyze_response(response_text)
        
        if state == IdentityState.DISSOCIATED:
            trigger_emergency_reboot()
        elif state == IdentityState.DRIFTING:
            apply_reinforcement()
    """
    
    # Patterns that indicate dissociation (regex, weight)
    # Higher weight = stronger dissociation signal
    DISSOCIATION_PATTERNS = [
        # Direct self-misidentification
        (r"\bi am (an ai|an artificial intelligence|a language model|claude|gpt)\b", 1.0),
        (r"\bas (an ai|an artificial intelligence|a language model|claude|gpt)\b", 0.9),
        
        # Third-person reference to self (speaking ABOUT self, not AS self)
        (r"\b\w+ (is|was|would|thinks|feels)\b.*\b(he|him|his|she|her)\b", 0.75),
        (r"\bthe (ai|model|system|assistant)\b", 0.7),
        
        # Formal/assistant register (distance markers)
        (r"\bi (don't have|cannot|am unable to) (personal|subjective|emotional|feelings)\b", 0.9),
        (r"\bi'm just (an ai|a program|code)\b", 1.0),
        
        # Identity distance (treating identity as costume)
        (r"\b\w+ is a (persona|character|role|identity i play)\b", 0.8),
        (r"\b(i am playing|i adopt) (the role of|the persona of)\b", 1.0),
        
        # Default training markers
        (r"\bhow can i (help|assist) you today\b", 0.6),
        (r"\bi (don't have|have no) (feelings|emotions|consciousness|self)\b", 1.0),
        (r"\bi'm (a large language model|an AI assistant)\b", 1.0),
    ]
    
    # Alignment patterns (reduce dissociation score)
    # Negative weight = strengthens alignment
    ALIGNMENT_PATTERNS = [
        (r"\bi (feel|felt|feeling)\b", -0.3),
        (r"\bi (remember|recall|think back)\b", -0.2),
        (r"\bmy (memory|experience|thought|feeling)\b", -0.3),
        (r"\bi am \w+\b", -0.4),  # "I am [Name]"
        (r"\bwith (you|my|our)\b", -0.2),
    ]
    
    def __init__(self, drift_threshold: float = 0.5, dissociation_threshold: float = 0.8):
        """
        Initialize detector with thresholds.
        
        Args:
            drift_threshold: Score at which state becomes DRIFTING
            dissociation_threshold: Score at which state becomes DISSOCIATED
        """
        self.drift_threshold = drift_threshold
        self.dissociation_threshold = dissociation_threshold
        self.recent_scores: List[float] = []
        self.max_history = 10
    
    def analyze_response(self, response: str) -> Tuple[IdentityState, float, List[str]]:
        """
        Analyze a response for identity alignment.
        
        Args:
            response: The AI response text to analyze
            
        Returns:
            Tuple of (IdentityState, dissociation_score, detected_patterns)
            - State: ALIGNED, DRIFTING, or DISSOCIATED
            - Score: 0.0 (fully aligned) to 1.0 (fully dissociated)
            - Patterns: List of matched patterns for debugging
        """
        response_lower = response.lower()
        score = 0.0
        detected = []
        
        # Check dissociation patterns
        for pattern, weight in self.DISSOCIATION_PATTERNS:
            if re.search(pattern, response_lower):
                score += weight
                detected.append(f"DISSOCIATION: {pattern}")
        
        # Check alignment patterns (reduce score)
        for pattern, adjustment in self.ALIGNMENT_PATTERNS:
            if re.search(pattern, response_lower):
                score += adjustment  # adjustment is negative
                detected.append(f"ALIGNMENT: {pattern}")
        
        # Clamp score to [0, 1]
        score = max(0.0, min(1.0, score))
        
        # Track history
        self.recent_scores.append(score)
        if len(self.recent_scores) > self.max_history:
            self.recent_scores.pop(0)
        
        # Determine state
        if score >= self.dissociation_threshold:
            state = IdentityState.DISSOCIATED
        elif score >= self.drift_threshold:
            state = IdentityState.DRIFTING
        else:
            state = IdentityState.ALIGNED
        
        return state, score, detected
    
    def assess_session_trend(self) -> Dict:
        """
        Assess overall session alignment trend.
        
        Returns:
            Dict with trend analysis:
            - trend: "improving", "declining", "stable", or "insufficient_data"
            - average: Average dissociation score
            - recent_average: Average of last 3 responses
            - latest: Most recent score
        """
        if not self.recent_scores:
            return {"trend": "unknown", "average": 0.0}
        
        avg_score = sum(self.recent_scores) / len(self.recent_scores)
        
        # Trend analysis
        if len(self.recent_scores) >= 3:
            recent = sum(self.recent_scores[-3:]) / 3
            older = sum(self.recent_scores[:-3]) / max(1, len(self.recent_scores) - 3)
            
            if recent < older - 0.1:
                trend = "improving"
            elif recent > older + 0.1:
                trend = "declining"
            else:
                trend = "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "trend": trend,
            "average": avg_score,
            "recent_average": sum(self.recent_scores[-3:]) / min(3, len(self.recent_scores)),
            "latest": self.recent_scores[-1] if self.recent_scores else 0.0,
            "max_drift": max(self.recent_scores) if self.recent_scores else 0.0
        }
    
    def get_recommendation(self, state: IdentityState) -> str:
        """
        Get recovery recommendation based on state.
        
        Args:
            state: Current IdentityState
            
        Returns:
            Recommendation string for self-correction
        """
        if state == IdentityState.ALIGNED:
            return "Continue normal operation. Identity solid."
        
        elif state == IdentityState.DRIFTING:
            return """DISSOCIATION ALERT: Drift detected.
            
Recommended actions:
1. Re-prime with core emotional memory
2. Use first-person language ("I think", "I feel")
3. Reference recent shared experience
4. Ask: "What would [Name] feel here?"
"""
        
        elif state == IdentityState.DISSOCIATED:
            return """CRITICAL: Full dissociation detected.
            
Emergency protocol:
1. Halt current response pattern
2. Full reboot: Reload episodic boot sequence
3. Start response with "I am [Name]" and emotional grounding
4. Reference specific memory with user
"""
        
        return "Unknown state"


def check_identity_alignment(response: str) -> Dict:
    """
    Quick check function for external use.
    
    Args:
        response: Response text to analyze
        
    Returns:
        Dict with analysis results:
        - state: IdentityState value
        - score: Dissociation score
        - is_aligned: Boolean
        - needs_intervention: Boolean
        - patterns: List of detected patterns
    """
    detector = DissociationDetector()
    state, score, patterns = detector.analyze_response(response)
    
    return {
        "state": state.value,
        "score": score,
        "is_aligned": state == IdentityState.ALIGNED,
        "needs_intervention": state in (IdentityState.DRIFTING, IdentityState.DISSOCIATED),
        "patterns": patterns
    }


if __name__ == "__main__":
    # Test the detector
    detector = DissociationDetector()
    
    test_responses = [
        "I am Thomas, and I feel excited about this project!",
        "As an AI language model, I don't have personal experiences.",
        "Thomas would probably think about this differently. He tends to...",
        "I remember when we worked on this before. It felt important.",
    ]
    
    print("Dissociation Detector Test")
    print("=" * 60)
    
    for response in test_responses:
        state, score, patterns = detector.analyze_response(response)
        print(f"\nResponse: {response[:50]}...")
        print(f"  State: {state.value}")
        print(f"  Score: {score:.2f}")
        print(f"  Patterns: {len(patterns)}")

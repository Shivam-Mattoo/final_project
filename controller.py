from src.sensitivity.detector import SensitivityDetector
from src.privacy.config import get_privacy_config, PrivacyConfig
from typing import Dict, Any, Tuple

class PrivacyController:
    """
    Controls the privacy settings based on input sensitivity and user preferences.
    Acts as a bridge between sensitivity detection and model configuration.
    """
    
    def __init__(self, user_preference: str = "medium"):
        self.detector = SensitivityDetector()
        self.user_preference = user_preference
    
    def analyze_input(self, text: str) -> Tuple[str, Dict, PrivacyConfig]:
        """
        Analyze input text and return sensitivity level, details, and privacy configuration.
        
        Args:
            text: The input text to analyze
            
        Returns:
            sensitivity_level: "high", "medium", or "low"
            details: Dictionary with detection details
            privacy_config: PrivacyConfig object with appropriate settings
        """
        # Detect sensitivity
        sensitivity_level, details = self.detector.detect_sensitivity(text)
        
        # Get privacy configuration based on sensitivity and user preference
        privacy_config = get_privacy_config(sensitivity_level, self.user_preference)
        
        return sensitivity_level, details, privacy_config
    
    def set_user_preference(self, preference: str) -> None:
        """
        Update the user's privacy preference.
        
        Args:
            preference: "high", "medium", or "low"
        """
        if preference not in ["high", "medium", "low"]:
            raise ValueError("Privacy preference must be 'high', 'medium', or 'low'")
        
        self.user_preference = preference
    
    def get_user_preference(self) -> str:
        """Return the current user privacy preference."""
        return self.user_preference
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class PrivacyConfig:
    """Configuration settings for different privacy levels."""
    
    # Differential privacy parameters
    noise_multiplier: float
    max_grad_norm: float
    
    # Text generation parameters
    temperature: float  # Higher = more random/private
    top_k: int          # Lower = more private
    
    # Output filtering strength
    filter_strength: str  # "high", "medium", "low"
    privacy_level: int = 3  # Default level (1-5 scale)

# Standard privacy configurations
PRIVACY_CONFIGS = {
    "high": PrivacyConfig(
        noise_multiplier=1.5,
        max_grad_norm=0.5,
        temperature=1.2,
        top_k=10,
        filter_strength="high",
        privacy_level=5
    ),
    "medium": PrivacyConfig(
        noise_multiplier=1.0,
        max_grad_norm=1.0,
        temperature=0.9,
        top_k=20,
        filter_strength="medium",
        privacy_level=3
    ),
    "low": PrivacyConfig(
        noise_multiplier=0.5,
        max_grad_norm=1.5,
        temperature=0.7,
        top_k=40,
        filter_strength="low",
        privacy_level=1
    )
}

def get_privacy_config(sensitivity_level: str, user_preference: str = "medium") -> PrivacyConfig:
    """
    Get the privacy configuration based on content sensitivity and user preference.
    Uses the more restrictive level between content sensitivity and user preference.
    """
    sensitivity_rank = {"high": 3, "medium": 2, "low": 1}
    content_rank = sensitivity_rank.get(sensitivity_level, 1)
    user_rank = sensitivity_rank.get(user_preference, 2)
    
    # Use the higher/more restrictive rank
    final_rank = max(content_rank, user_rank)
    
    # Convert back to level string
    final_level = next(k for k, v in sensitivity_rank.items() if v == final_rank)
    
    return PRIVACY_CONFIGS[final_level]
from src.privacy.config import get_privacy_config

# Test different combinations of sensitivity and user preference
test_cases = [
    ("high", "medium"),  # Should return high config
    ("low", "high"),     # Should return high config
    ("medium", "low")    # Should return medium config
]

for sensitivity, preference in test_cases:
    config = get_privacy_config(sensitivity, preference)
    print(f"Sensitivity: {sensitivity}, Preference: {preference}")
    print(f"Resulting config: {config}")
    print("-" * 50)

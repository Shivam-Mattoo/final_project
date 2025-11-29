from src.sensitivity.detector import SensitivityDetector

def test_sensitivity_detection():
    """Test the sensitivity detection functionality."""
    detector = SensitivityDetector()
    
    print("=== PRIVACY-PRESERVING GENAI DEMO ===")
    print("Testing sensitivity detection module...")
    print("\nSample text analysis:")
    
    test_cases = [
        "My name is John Smith and I work at Microsoft.",
        "My credit card number is 4111-1111-1111-1111.",
        "I was born on January 15, 1985.",
        "My email is john.smith@example.com and my phone is 555-123-4567.",
        "I need help with my computer, it's running slow."
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"Input: {text}")
        
        level, details = detector.detect_sensitivity(text)
        
        print(f"Sensitivity Level: {level.upper()}")
        print(f"Reason: {details['level_reason']}")
        
        if details['entities']:
            print("Detected entities:")
            for entity in details['entities']:
                print(f"  - {entity}")
        else:
            print("No sensitive entities detected.")
        
        print("-" * 50)
    
    print("\nSensitivity detection test completed.")

if __name__ == "__main__":
    test_sensitivity_detection()
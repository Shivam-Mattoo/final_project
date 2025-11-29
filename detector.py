from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider
from typing import Dict, List, Tuple

class SensitivityDetector:
    """Detects sensitive information in text and assigns sensitivity levels."""
    
    def __init__(self):
        # Initialize Presidio for PII detection
        self.analyzer = AnalyzerEngine()
        
        # Define sensitivity categories
        self.high_sensitivity = ["CREDIT_CARD", "US_SSN", "US_BANK_NUMBER", "PHONE_NUMBER", 
                                "EMAIL_ADDRESS", "PASSWORD", "MEDICAL_LICENSE"]
        
        self.medium_sensitivity = ["PERSON", "LOCATION", "DATE_TIME", "US_DRIVER_LICENSE", 
                                  "AGE", "URL", "IP_ADDRESS"]
        
        self.low_sensitivity = ["ORGANIZATION", "NATIONALITY", "TITLE", "PROFESSION"]
        
        # Additional custom keywords for sensitivity detection
        self.high_keywords = ["password", "secret", "confidential", "private", 
                             "medical condition", "diagnosis", "symptoms", 
                             "disease", "treatment", "credit card"]
        
        self.medium_keywords = ["address", "birthday", "born", "age", "phone", "contact"]
    
    def detect_sensitivity(self, text: str) -> Tuple[str, Dict]:
        """
        Analyze text and determine sensitivity level.
        
        Returns:
        - sensitivity level ("high", "medium", "low")
        - detected entities
        """
        # Get PII entities from Presidio
        results = self.analyzer.analyze(text=text, language="en")
        entities = [result.entity_type for result in results]
        
        # Check for high sensitivity entities
        for entity_type in entities:
            if entity_type in self.high_sensitivity:
                return "high", {"entities": entities, "level_reason": f"Contains {entity_type}"}
        
        # Check for high sensitivity keywords
        for keyword in self.high_keywords:
            if keyword.lower() in text.lower():
                return "high", {"entities": entities, "level_reason": f"Contains keyword: {keyword}"}
        
        # Check for medium sensitivity entities
        for entity_type in entities:
            if entity_type in self.medium_sensitivity:
                return "medium", {"entities": entities, "level_reason": f"Contains {entity_type}"}
        
        # Check for medium sensitivity keywords
        for keyword in self.medium_keywords:
            if keyword.lower() in text.lower():
                return "medium", {"entities": entities, "level_reason": f"Contains keyword: {keyword}"}
        
        # If some entities detected but not high/medium, assign low
        if entities:
            return "low", {"entities": entities, "level_reason": "Contains non-sensitive entities"}
        
        # Default: no sensitive information detected
        return "low", {"entities": [], "level_reason": "No sensitive information detected"}

# Simple test
if __name__ == "__main__":
    detector = SensitivityDetector()
    test_texts = [
        "My name is John Smith and I live in New York.",
        "My credit card number is 4111-1111-1111-1111.",
        "I'm having trouble with my computer."
    ]
    
    for text in test_texts:
        level, details = detector.detect_sensitivity(text)
        print(f"Text: {text}")
        print(f"Sensitivity Level: {level}")
        print(f"Details: {details}")
        print("-" * 50)
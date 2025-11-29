from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider
from typing import Dict, List, Tuple
import spacy
from src.privacy.phi_manager import PHIManager

# Define custom recognizers (e.g., for passwords)
# Simple pattern for demo purposes - might need refinement
password_pattern = Pattern(
    name="password_pattern", 
    regex=r"\b(?:password|passwd|secret|pw|pass)\b\s*(?:is|=|:)?\s*([\S]+)", # More flexible pattern
    score=0.9  # Increased confidence
)

password_recognizer = PatternRecognizer(
    supported_entity="PASSWORD",
    name="PasswordRecognizer",
    patterns=[password_pattern]
)

class SensitivityAnalyzer:
    def __init__(self):
        # Initialize PHI Manager
        self.phi_manager = PHIManager()
        
        # Initialize spaCy and Presidio
        # Create NLP engine configuration
        nlp_configuration = {
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}]
        }
        
        # Initialize NLP engine provider with configuration
        try:
            self.nlp_engine = NlpEngineProvider(nlp_configuration=nlp_configuration).create_engine()
            self.analyzer = AnalyzerEngine(nlp_engine=self.nlp_engine)
            # Add custom recognizers
            self.analyzer.registry.add_recognizer(password_recognizer)
            # Add PHI recognizer
            self.analyzer.registry.add_recognizer(self.phi_manager.recognizer)
        except Exception as e:
            # Fallback or specific error handling for NLP engine loading
            print(f"Warning: Failed to load spaCy model. Using default AnalyzerEngine. Error: {e}")
            self.nlp_engine = None # Indicate NLP engine failed
            self.analyzer = AnalyzerEngine()
            self.analyzer.registry.add_recognizer(password_recognizer)
            # Add PHI recognizer
            self.analyzer.registry.add_recognizer(self.phi_manager.recognizer)
        
        # Define sensitivity weights for different entity types
        self.sensitivity_weights = {
            "PERSON": 1.0,            # Maximum weight for personal names
            "CREDIT_CARD": 1.0,       # Maximum for financial data
            "PHONE_NUMBER": 0.9,      # Increased from 0.8
            "EMAIL_ADDRESS": 0.9,     # Increased from 0.8
            "LOCATION": 0.8,          # Increased from 0.6
            "DATE_TIME": 0.6,         # Increased from 0.4
            "NRP": 1.0,              # National Registration Product (e.g., SSN)
            "ORGANIZATION": 0.7,      # Increased from 0.5
            "PASSWORD": 1.0,          # Maximum for passwords
            "US_SSN": 1.0,           # Added explicit weight for SSN
            "PHI": 0.98,             # PHI general weight
            "MRN": 0.99,             # Medical Record Number
            "PATIENT_ID": 0.99,      # Patient ID
            "INSURANCE_ID": 0.98,    # Insurance ID
            "DOCTOR_NAME": 0.95,     # Doctor name
            "HOSPITAL_NAME": 0.95,   # Hospital name
            "DIAGNOSIS": 0.94,       # Diagnosis
            "MEDICATION": 0.93,      # Medication
            "PRESCRIPTION": 0.96,    # Prescription
            "LAB_RESULT": 0.92,      # Lab result
            "INSURANCE_PROVIDER": 0.94,  # Insurance provider
            "ROOM_NUMBER": 0.90,     # Room number
            "VISIT_DATE": 0.91,      # Visit date
            "BLOOD_TYPE": 0.92,      # Blood type
            "DEFAULT": 0.7            # Default for unknown types
        }

        # Keywords that indicate sensitive content
        self.high_sensitivity_keywords = list(set([
            "confidential", "secret", "private", "ssn", "social security",
            "password", "secure", "classified", "restricted", "sensitive",
            "personal", "protected", "internal", "proprietary", "privileged",
            "not for distribution", "do not share", "confidentiality",
            "pass", "pw", "passwd"  # Added more password-related keywords
        ] + self.phi_manager.get_phi_keywords()))  # Add PHI keywords
    
    def _calculate_score(self, text: str, analyzer_results: List) -> float:
        """Calculates sensitivity score based on detected entities and keywords."""
        # Debug print
        print("\nDEBUG: Sensitivity Analysis")
        print(f"Input text: {text}")
        print(f"Detected entities: {len(analyzer_results)}")
        
        # Base score for any non-empty text
        base_score = 0.1 if text.strip() else 0.0
        print(f"Base score: {base_score}")
        
        # If no entities and no keywords, return base score
        if not analyzer_results and not any(keyword in text.lower() for keyword in self.high_sensitivity_keywords):
            print("No entities or keywords found")
            return base_score

        total_weight = 0.0
        entity_count = len(analyzer_results)
        text_lower = text.lower()

        # Score from detected entities
        print("\nEntity Analysis:")
        for result in analyzer_results:
            entity_type = result.entity_type
            score = result.score
            weight = self.sensitivity_weights.get(entity_type, self.sensitivity_weights.get("DEFAULT", 0.5))
            print(f"Entity: {entity_type}")
            print(f"  Text: {text[result.start:result.end]}")
            print(f"  Score: {score}")
            print(f"  Weight: {weight}")
            
            # Boost score for exact matches of sensitive terms
            if entity_type in ["PASSWORD", "US_SSN", "CREDIT_CARD"]:
                score = min(1.0, score + 0.2)
                print(f"  Boosted score: {score}")
            
            contribution = weight * score
            print(f"  Contribution: {contribution}")
            total_weight += contribution

        # Calculate keyword boost
        keyword_boost = 0.0
        keyword_count = 0
        print("\nKeyword Analysis:")
        for keyword in self.high_sensitivity_keywords:
            if keyword in text_lower:
                keyword_count += 1
                print(f"Found keyword: {keyword}")
                # More keywords = higher boost
                keyword_boost = min(0.5, keyword_boost + 0.1)
        print(f"Keyword boost: {keyword_boost}")

        # Length-based adjustment
        length_factor = min(0.2, len(text.split()) / 500)
        print(f"\nLength factor: {length_factor}")

        # Combine scores
        if entity_count > 0:
            normalized_entity_score = (total_weight / entity_count)
        else:
            normalized_entity_score = 0.0
        print(f"Normalized entity score: {normalized_entity_score}")

        # Final score combines all factors
        final_score = min(1.0, base_score + normalized_entity_score + keyword_boost + length_factor)
        print(f"\nFinal score calculation:")
        print(f"  Base score: {base_score}")
        print(f"  Entity score: {normalized_entity_score}")
        print(f"  Keyword boost: {keyword_boost}")
        print(f"  Length factor: {length_factor}")
        print(f"  Final score: {final_score}")
        
        return final_score

    def analyze_score(self, text: str) -> float:
        """
        Convenience method to return the sensitivity score for text.
        """
        try:
            analyzer_results = self.analyzer.analyze(text=text, language="en")
            return self._calculate_score(text, analyzer_results)
        except Exception as e:
            print(f"Error during sensitivity analysis (score): {str(e)}")
            return 0.0

    def analyze(self, text: str):
        """
        Analyze text for sensitive information and return the raw analyzer results
        (list of detected entities). This keeps backward-compatibility with the
        UI which expects entity result objects from Presidio.

        Args:
            text (str): The input text to analyze

        Returns:
            list: Analyzer result objects (may be empty list on error)
        """
        try:
            analyzer_results = self.analyzer.analyze(text=text, language="en")
            return analyzer_results
        except Exception as e:
            print(f"Error during sensitivity analysis: {str(e)}")
            return []
    
    def get_entities(self, text: str) -> List[Dict]:
        """
        Get all identified PII entities in the text, including custom ones.
        Handles potential NLP engine loading issues.
        
        Args:
            text (str): The input text to analyze
            
        Returns:
            List[Dict]: List of identified entities with their types and positions
        """
        try:
            results = self.analyzer.analyze(text=text, language="en")
            entities = []
            
            for result in results:
                entities.append({
                    'entity_type': result.entity_type,
                    'start': result.start,
                    'end': result.end,
                    'score': result.score,
                    'text': text[result.start:result.end] # Include matched text for easier debugging/display
                })
            
            return entities
        except Exception as e:
            print(f"Error getting entities: {str(e)}")
            return []
    
    def get_sensitivity_breakdown(self, text: str) -> Dict[str, int]:
        """
        Get a breakdown of different types of sensitive information found.
        
        Args:
            text (str): The input text to analyze
            
        Returns:
            Dict[str, int]: Count of each type of sensitive information
        """
        entities = self.get_entities(text)
        breakdown = {}
        
        for entity in entities:
            entity_type = entity['entity_type']
            breakdown[entity_type] = breakdown.get(entity_type, 0) + 1
            
        return breakdown 
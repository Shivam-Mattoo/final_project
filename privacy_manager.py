from presidio_anonymizer import AnonymizerEngine
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, EntityRecognizer
from presidio_anonymizer.entities import OperatorConfig
from typing import Dict, Any, List
import re

class PrivacyManager:
    def __init__(self, privacy_settings: Dict[str, Any] = None):
        """Initialize the PrivacyManager with privacy settings."""
        self.anonymizer = AnonymizerEngine()
        self.analyzer = AnalyzerEngine()
        self.privacy_settings = privacy_settings or {}
        
        # Define fixed operator mapping
        self.operator_mapping = {
            1: 'mask',     # Level 1: Partial masking
            2: 'replace',  # Level 2: Replace with type
            3: 'hash',     # Level 3: Short hash
            4: 'mask',     # Level 4: Full masking
            5: 'redact'    # Level 5: Complete redaction
        }
        
        # Add custom recognizers for better detection
        self._add_custom_recognizers()

    def _add_custom_recognizers(self):
        """Add custom recognizers for better detection of sensitive information."""
        # Email pattern
        email_pattern = Pattern(
            name="email_address",
            regex=r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            score=0.95
        )
        email_recognizer = PatternRecognizer(
            supported_entity="EMAIL_ADDRESS",
            patterns=[email_pattern]
        )

        # SSN pattern
        ssn_pattern = Pattern(
            name="ssn",
            regex=r"\b\d{3}[-.]?\d{2}[-.]?\d{4}\b",
            score=0.95
        )
        ssn_recognizer = PatternRecognizer(
            supported_entity="US_SSN",
            patterns=[ssn_pattern]
        )

        # Password pattern
        password_pattern = Pattern(
            name="password",
            regex=r"\b(?:password|pwd)\s+(?:is\s+)?[A-Za-z0-9!@#$%^&*()_+]{6,}\b",
            score=0.95
        )
        password_recognizer = PatternRecognizer(
            supported_entity="PASSWORD",
            patterns=[password_pattern]
        )

        # Phone number pattern
        phone_pattern = Pattern(
            name="phone",
            regex=r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            score=0.95
        )
        phone_recognizer = PatternRecognizer(
            supported_entity="PHONE_NUMBER",
            patterns=[phone_pattern]
        )

        # Add all recognizers
        self.analyzer.registry.add_recognizer(email_recognizer)
        self.analyzer.registry.add_recognizer(ssn_recognizer)
        self.analyzer.registry.add_recognizer(password_recognizer)
        self.analyzer.registry.add_recognizer(phone_recognizer)

        # Add existing person and location recognizers
        # Person name pattern
        name_patterns = [
            Pattern(
                name="full_name",
                regex="\\b[A-Z][a-z]+\\s+[A-Z][a-z]+\\b",
                score=0.95
            ),
            Pattern(
                name="name_prefix",
                regex="\\b(Mr\\.|Mrs\\.|Ms\\.|Dr\\.)\\s+[A-Z][a-z]+\\b",
                score=0.95
            )
        ]
        name_recognizer = PatternRecognizer(
            supported_entity="PERSON",
            patterns=name_patterns
        )

        # Location pattern
        location_patterns = [
            Pattern(
                name="city",
                regex="\\b(in|at|from)\\s+[A-Z][a-z]+\\b",
                score=0.85
            ),
            Pattern(
                name="location_word",
                regex="\\b[A-Z][a-z]+(\\s+City|\\s+Town)?\\b",
                score=0.7
            )
        ]
        location_recognizer = PatternRecognizer(
            supported_entity="LOCATION",
            patterns=location_patterns
        )

        # Add recognizers
        self.analyzer.registry.add_recognizer(name_recognizer)
        self.analyzer.registry.add_recognizer(location_recognizer)

    def _get_operator_config_for_level(self, privacy_level: float) -> Dict[str, OperatorConfig]:
        """Gets the appropriate operator configurations based on privacy level."""
        level = max(1, min(5, round(privacy_level)))
        operators = {}
        
        if level == 1:  # Level 1: Partial masking
            mask_config = {
                "masking_char": "*",
                "chars_to_mask": 3,
                "from_end": True
            }
            operators = {
                "EMAIL_ADDRESS": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": -1, "from_end": False}),
                "US_SSN": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 5, "from_end": True}),
                "PHONE_NUMBER": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 4, "from_end": True}),
                "PASSWORD": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": -1, "from_end": False}),
                "PERSON": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 3, "from_end": True}),
                "LOCATION": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 3, "from_end": True})
            }
            
        elif level == 2:  # Level 2: Replace with type
            operators = {
                "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL>"}),
                "US_SSN": OperatorConfig("replace", {"new_value": "<SSN>"}),
                "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "<PHONE>"}),
                "PASSWORD": OperatorConfig("replace", {"new_value": "<PASSWORD>"}),
                "PERSON": OperatorConfig("replace", {"new_value": "<PERSON>"}),
                "LOCATION": OperatorConfig("replace", {"new_value": "<LOCATION>"})
            }
            
        elif level == 3:  # Level 3: Hash
            hash_config = {
                "hash_type": "md5",
                "hash_length": 8
            }
            operators = {entity: OperatorConfig("hash", hash_config) for entity in 
                       ["EMAIL_ADDRESS", "US_SSN", "PHONE_NUMBER", "PASSWORD", "PERSON", "LOCATION"]}
            
        elif level == 4:  # Level 4: Full masking
            full_mask_config = {
                "masking_char": "*",
                "chars_to_mask": -1,
                "from_end": False
            }
            operators = {entity: OperatorConfig("mask", full_mask_config) for entity in 
                       ["EMAIL_ADDRESS", "US_SSN", "PHONE_NUMBER", "PASSWORD", "PERSON", "LOCATION"]}
            
        else:  # Level 5: Complete redaction
            operators = {entity: OperatorConfig("redact", {"new_value": "[REDACTED]"}) for entity in 
                       ["EMAIL_ADDRESS", "US_SSN", "PHONE_NUMBER", "PASSWORD", "PERSON", "LOCATION"]}
        
        # Add default operator for any unrecognized entity types
        operators["DEFAULT"] = operators.get(list(operators.keys())[0])
        return operators

    def apply_privacy_measures(self, text: str, privacy_level: float, analyzer_results: List = None) -> str:
        """Apply privacy preservation measures to the text."""
        try:
            if not text:
                return text

            level = round(privacy_level)
            processed_text = text

            # First pass: Process specific patterns
            patterns = {
                "EMAIL": (r'\S+@\S+\.\S+', "email"),
                "SSN": (r'\d{3}[-.]?\d{2}[-.]?\d{4}', "SSN"),
                "PHONE": (r'\d{3}[-.]?\d{3}[-.]?\d{4}', "phone"),
                "PASSWORD": (r'(?i)(?:password\s+is\s+)(\S+)', "password"),
                "PERSON": (r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b', "person"),
                "LOCATION": (r'\b(?:in|at|from)\s+[A-Z][a-z]+(?:\s+(?:City|Town))?\b', "location")
            }

            # Process specific patterns first
            import re
            for entity_type, (pattern, label) in patterns.items():
                matches = list(re.finditer(pattern, processed_text))
                for match in reversed(matches):
                    start, end = match.span()
                    text_to_protect = match.group()
                    
                    # Handle password pattern specially
                    if entity_type == "PASSWORD" and len(match.groups()) > 0:
                        text_to_protect = match.group(1)
                        start = match.start(1)
                        end = match.end(1)

                    if level >= 5:
                        replacement = "[REDACTED]"
                    elif level >= 4:
                        replacement = "*" * len(text_to_protect)
                    elif level >= 3:
                        import hashlib
                        replacement = hashlib.md5(text_to_protect.encode()).hexdigest()[:8]
                    elif level >= 2:
                        replacement = f"<{entity_type}>"
                    else:  # Level 1
                        mask_length = max(3, len(text_to_protect) // 3)
                        replacement = text_to_protect[:-mask_length] + "*" * mask_length

                    processed_text = processed_text[:start] + replacement + processed_text[end:]

            # Second pass: Process analyzer results
            if analyzer_results:
                for entity in analyzer_results:
                    start = entity.start
                    end = entity.end
                    if start >= len(processed_text) or end > len(processed_text):
                        continue

                    text_to_protect = text[start:end]
                    entity_type = entity.entity_type

                    if level >= 5:
                        replacement = "[REDACTED]"
                    elif level >= 4:
                        replacement = "*" * len(text_to_protect)
                    elif level >= 3:
                        import hashlib
                        replacement = hashlib.md5(text_to_protect.encode()).hexdigest()[:8]
                    elif level >= 2:
                        replacement = f"<{entity_type}>"
                    else:
                        mask_length = max(3, len(text_to_protect) // 3)
                        replacement = text_to_protect[:-mask_length] + "*" * mask_length

                    processed_text = processed_text[:start] + replacement + processed_text[end:]

            # Third pass: Handle general text protection based on privacy level
            if level >= 4:  # High privacy levels should protect everything
                words = processed_text.split()
                protected_words = []
                for word in words:
                    if len(word) > 3 and not word.startswith(('<', '[')) and not word.endswith((']', '>')):
                        if level >= 5:
                            protected_words.append("[REDACTED]")
                        else:
                            protected_words.append("*" * len(word))
                    else:
                        protected_words.append(word)
                processed_text = ' '.join(protected_words)
            elif level >= 2:  # Medium privacy levels should protect longer words
                words = processed_text.split()
                protected_words = []
                for word in words:
                    if len(word) > 5 and not word.startswith(('<', '[')) and not word.endswith((']', '>')):
                        if level >= 3:
                            import hashlib
                            protected_words.append(hashlib.md5(word.encode()).hexdigest()[:8])
                        else:
                            protected_words.append(f"<WORD>")
                    else:
                        protected_words.append(word)
                processed_text = ' '.join(protected_words)

            return processed_text

        except Exception as e:
            print(f"[ERROR] Failed to apply privacy measures: {str(e)}")
            import traceback
            print(traceback.format_exc())
            
            # Fallback protection
            if level >= 5:
                return "[REDACTED]"
            elif level >= 4:
                return "*" * len(text)
            elif level >= 3:
                import hashlib
                return hashlib.md5(text.encode()).hexdigest()[:8]
            elif level >= 2:
                return "<PROTECTED>"
            else:
                mask_length = max(3, len(text) // 3)
                return text[:-mask_length] + "*" * mask_length

    def calculate_adaptive_privacy(self, user_privacy_level: int, sensitivity_score: float) -> float:
        """Calculate adaptive privacy level."""
        user_pref_normalized = (user_privacy_level - 1) / 4.0
        sensitivity_weight = 0.7
        user_weight = 0.3
        
        weighted_score = (sensitivity_score * sensitivity_weight) + (user_pref_normalized * user_weight)
        final_level = 1 + (weighted_score * 4)
        
        return max(1.0, min(5.0, final_level))

    def get_privacy_metrics(self, original_text: str, processed_text: str, analyzer_results: List) -> Dict[str, Any]:
        """Calculate privacy preservation metrics."""
        try:
            if not analyzer_results:
                analyzer_results = self.analyzer.analyze(text=original_text, language="en")

            if not analyzer_results:
                return {
                    "entities_found": 0,
                    "entities_modified": 0,
                    "effectiveness_percentage": 100.0,
                    "modification_ratio": 0.0,
                    "redaction_percentage": 0.0
                }

            entities_found = len(analyzer_results)
            entities_modified = 0
            
            for entity in analyzer_results:
                start, end = entity.start, entity.end
                if start >= len(original_text) or end > len(original_text):
                    continue
                    
                original_part = original_text[start:end]
                processed_part = processed_text[start:min(end, len(processed_text))]
                
                if original_part != processed_part:
                    entities_modified += 1

            effectiveness = (entities_modified / entities_found * 100) if entities_found > 0 else 100.0
            chars_changed = sum(1 for a, b in zip(original_text, processed_text) if a != b)
            mod_ratio = chars_changed / len(original_text) if original_text else 0.0
            redaction_percentage = ((len(original_text) - len(processed_text)) / len(original_text) * 100) if original_text else 0.0

            return {
                "entities_found": entities_found,
                "entities_modified": entities_modified,
                "effectiveness_percentage": round(effectiveness, 1),
                "modification_ratio": round(mod_ratio, 3),
                "redaction_percentage": round(redaction_percentage, 1)
            }
        except Exception as e:
            print(f"[ERROR] Failed to calculate metrics: {str(e)}")
            return {
                "entities_found": 0,
                "entities_modified": 0,
                "effectiveness_percentage": 0.0,
                "modification_ratio": 0.0,
                "redaction_percentage": 0.0
            }

    # Remove placeholder private methods if not implemented
    # def _calculate_privacy_score(self, text: str) -> float: ...
    # def _calculate_information_retention(self, original: str, processed: str) -> float: ... 
"""PHI (Protected Health Information) Manager for detecting sensitive medical data."""

from typing import List, Dict, Any
from presidio_analyzer import PatternRecognizer, Pattern


class PHIRecognizer(PatternRecognizer):
    """Custom recognizer for PHI entities."""

    def __init__(self):
        patterns = [
            # Medical Record Number
            Pattern(
                name="MRN",
                regex=r"\b(?:MRN|Medical\s+Record(?:\s+Number)?)\s*[\#:]*\s*([0-9]{6,10})\b",
                score=0.98
            ),
            # Patient ID
            Pattern(
                name="PATIENT_ID",
                regex=r"\b(?:Patient\s+ID|PID|Patient\s+Number)\s*[\#:]*\s*([A-Z0-9]{4,})\b",
                score=0.98
            ),
            # Insurance ID
            Pattern(
                name="INSURANCE_ID",
                regex=r"\b(?:Insurance|Policy|Member)\s+(?:ID|Number)\s*[\#:]*\s*([0-9\-]{8,})\b",
                score=0.97
            ),
            # Doctor/Provider Name
            Pattern(
                name="DOCTOR_NAME",
                regex=r"\b(?:Dr\.|Doctor|Physician|Provider)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b",
                score=0.95
            ),
            # Hospital/Clinic Name
            Pattern(
                name="HOSPITAL_NAME",
                regex=r"\b(?:Hospital|Medical\s+Center|Clinic|Health\s+System|Medical\s+Practice)\s+([A-Za-z\s&]+)\b",
                score=0.95
            ),
            # Diagnosis
            Pattern(
                name="DIAGNOSIS",
                regex=r"\b(?:Diagnosis|Dx|Presenting\s+Problem)\s*[\#:]*\s*([A-Za-z0-9\s\(\)\-,]+)(?:Treatment|Medications|Plan|$)",
                score=0.92
            ),
            # Medication
            Pattern(
                name="MEDICATION",
                regex=r"\b(?:Medication|Drug|Medicine|Prescribed)\s*[\#:]*\s*([A-Za-z0-9\s\-]+)\s*(?:mg|ml|tab|capsule|injection|IV)\b",
                score=0.90
            ),
            # Prescription
            Pattern(
                name="PRESCRIPTION",
                regex=r"\bRx\s*[\#:]*\s*([A-Za-z0-9\s\-,]+)\b",
                score=0.95
            ),
            # Lab Result Values
            Pattern(
                name="LAB_RESULT",
                regex=r"\b(?:Blood\s+(?:Sugar|Glucose)|HbA1c|Cholesterol|White\s+Blood\s+Cell|RBC|Hemoglobin)\s*[\#:]*\s*([0-9]+\.?[0-9]*\s*(?:mg/dL|mmol/L|g/dL|cells/μL|g/100mL))\b",
                score=0.93
            ),
            # Health Insurance Provider
            Pattern(
                name="INSURANCE_PROVIDER",
                regex=r"\b(?:Insurance\s+Provider|Insurer|Insurance\s+Company)\s*[\#:]*\s*([A-Za-z\s&]+?)(?:\s+(?:ID|Number)|Plan|Address|$)",
                score=0.90
            ),
            # Room/Bed Number
            Pattern(
                name="ROOM_NUMBER",
                regex=r"\b(?:Room|Bed|Unit)\s+(?:Number|No\.?|#)\s*[\#:]*\s*([A-Z0-9\-]+)\b",
                score=0.88
            ),
            # Admission/Visit Date
            Pattern(
                name="VISIT_DATE",
                regex=r"\b(?:Admission|Visit|Appointment)\s+(?:Date|Time)\s*[\#:]*\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2})?)\b",
                score=0.92
            ),
            # Blood Type
            Pattern(
                name="BLOOD_TYPE",
                regex=r"\b(?:Blood\s+Type|Blood\s+Group)\s*[\#:]*\s*([OAB]{1,2}[+-])\b",
                score=0.96
            ),
        ]

        super().__init__(
            supported_entity="PHI",
            name="PHIRecognizer",
            patterns=patterns
        )


class PHIManager:
    """Manager for PHI detection and handling."""

    # PHI-specific sensitivity weights
    PHI_WEIGHTS = {
        "MRN": 0.99,
        "PATIENT_ID": 0.99,
        "INSURANCE_ID": 0.98,
        "DOCTOR_NAME": 0.95,
        "HOSPITAL_NAME": 0.95,
        "DIAGNOSIS": 0.94,
        "MEDICATION": 0.93,
        "PRESCRIPTION": 0.96,
        "LAB_RESULT": 0.92,
        "INSURANCE_PROVIDER": 0.94,
        "ROOM_NUMBER": 0.90,
        "VISIT_DATE": 0.91,
        "BLOOD_TYPE": 0.92,
    }

    # PHI-specific keywords
    PHI_KEYWORDS = [
        "patient", "diagnosis", "treatment", "medication", "prescription",
        "hospital", "clinic", "doctor", "physician", "nurse", "provider",
        "medical", "health", "condition", "disease", "symptom", "blood",
        "lab", "test", "result", "infection", "surgery", "procedure",
        "therapy", "vaccination", "immunization", "allergy", "adverse",
        "admission", "discharge", "emergency", "icu", "intensive care",
        "anesthesia", "injection", "injection site", "mrn", "patient id",
        "insurance", "policy", "coverage", "claim", "authorization"
    ]

    def __init__(self):
        self.recognizer = PHIRecognizer()

    def get_phi_keywords(self) -> List[str]:
        """Get list of PHI-related keywords."""
        return self.PHI_KEYWORDS

    def get_phi_weights(self) -> Dict[str, float]:
        """Get PHI entity sensitivity weights."""
        return self.PHI_WEIGHTS

    def analyze_phi_content(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for PHI content.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with PHI analysis results
        """
        phi_entities = []
        phi_score = 0.0

        # Count PHI keywords
        text_lower = text.lower()
        keyword_count = sum(1 for keyword in self.PHI_KEYWORDS if keyword in text_lower)

        # Calculate PHI presence score
        if keyword_count > 0:
            phi_score = min(0.95, 0.5 + (keyword_count * 0.05))

        return {
            "phi_score": phi_score,
            "keyword_count": keyword_count,
            "has_phi": phi_score > 0.3,
            "phi_keywords_found": [kw for kw in self.PHI_KEYWORDS if kw in text_lower]
        }

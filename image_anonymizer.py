"""Image Anonymizer for redacting sensitive text and regions in images."""

import cv2
import numpy as np
from typing import Dict, List, Any, Tuple
from src.images.face_detector import FaceDetector
from src.images.ocr_processor import OCRProcessor


class ImageAnonymizer:
    """Handles image anonymization and redaction."""

    def __init__(self):
        """Initialize anonymizer with face detector and OCR."""
        self.face_detector = FaceDetector()
        self.ocr_processor = OCRProcessor()

    def redact_sensitive_regions(
        self,
        image_path: str,
        sensitive_regions: List[Dict[str, Any]],
        output_path: str = None,
        redaction_color: Tuple = (0, 0, 0)
    ) -> Dict[str, Any]:
        """
        Redact sensitive regions in an image.

        Args:
            image_path: Path to input image
            sensitive_regions: List of region dictionaries with 'x', 'y', 'width', 'height'
            output_path: Path to save redacted image
            redaction_color: BGR color for redaction

        Returns:
            Dictionary with redaction result
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "regions_redacted": 0,
                    "error": "Could not read image"
                }

            # Apply redaction to each region
            redacted_image = image.copy()
            for region in sensitive_regions:
                x = region.get('x', 0)
                y = region.get('y', 0)
                w = region.get('width', 0)
                h = region.get('height', 0)

                if w > 0 and h > 0:
                    # Draw filled rectangle
                    cv2.rectangle(
                        redacted_image,
                        (x, y),
                        (x + w, y + h),
                        redaction_color,
                        -1
                    )
                    # Add REDACTED text
                    cv2.putText(
                        redacted_image,
                        "REDACTED",
                        (x + 5, y + h // 2),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.4,
                        (255, 255, 255),
                        1
                    )

            # Save result
            if output_path is None:
                output_path = image_path.replace('.', '_anonymized.')
            
            cv2.imwrite(output_path, redacted_image)

            return {
                "success": True,
                "output_path": output_path,
                "regions_redacted": len(sensitive_regions),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "regions_redacted": 0,
                "error": str(e)
            }

    def anonymize_image_comprehensive(
        self,
        image_path: str,
        output_path: str = None,
        blur_faces: bool = True,
        redact_text: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensively anonymize an image (blur faces and redact text).

        Args:
            image_path: Path to input image
            output_path: Path to save anonymized image
            blur_faces: Whether to blur detected faces
            redact_text: Whether to redact text regions

        Returns:
            Dictionary with anonymization result
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "faces_blurred": 0,
                    "text_regions_redacted": 0,
                    "error": "Could not read image"
                }

            anonymized_image = image.copy()
            faces_blurred = 0
            text_regions = 0

            # Step 1: Blur faces
            if blur_faces:
                face_result = self.face_detector.detect_faces(anonymized_image)
                if face_result["success"]:
                    gray = cv2.cvtColor(anonymized_image, cv2.COLOR_BGR2GRAY)
                    faces = self.face_detector.face_cascade.detectMultiScale(
                        gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                    )
                    
                    for (x, y, w, h) in faces:
                        face_region = anonymized_image[y:y+h, x:x+w]
                        blurred_face = cv2.blur(face_region, (51, 51))
                        anonymized_image[y:y+h, x:x+w] = blurred_face
                        faces_blurred += 1

            # Step 2: Redact text regions
            if redact_text:
                ocr_result = self.ocr_processor.extract_text_with_regions(anonymized_image)
                if ocr_result["success"]:
                    bboxes = ocr_result.get("bounding_boxes", [])
                    for bbox_info in bboxes:
                        bbox = bbox_info.get("bbox", [])
                        confidence = bbox_info.get("confidence", 0.0)
                        
                        # Only redact high confidence text
                        if confidence > 0.5 and len(bbox) >= 4:
                            # Convert bbox to integer coordinates
                            pts = np.array(bbox, dtype=np.int32)
                            
                            # Get bounding rectangle
                            x, y, w, h = cv2.boundingRect(pts)
                            
                            if w > 0 and h > 0:
                                # Draw redaction box
                                cv2.rectangle(anonymized_image, (x, y), (x+w, y+h), (0, 0, 0), -1)
                                text_regions += 1

            # Save result
            if output_path is None:
                output_path = image_path.replace('.', '_anonymized.')
            
            cv2.imwrite(output_path, anonymized_image)

            return {
                "success": True,
                "output_path": output_path,
                "faces_blurred": faces_blurred,
                "text_regions_redacted": text_regions,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "faces_blurred": 0,
                "text_regions_redacted": 0,
                "error": str(e)
            }

    def blur_text_regions(
        self,
        image_path: str,
        output_path: str = None,
        blur_strength: int = 50
    ) -> Dict[str, Any]:
        """
        Blur text regions detected in image.

        Args:
            image_path: Path to input image
            output_path: Path to save blurred image
            blur_strength: Blur intensity

        Returns:
            Dictionary with result
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "regions_blurred": 0,
                    "error": "Could not read image"
                }

            blurred_image = image.copy()
            
            # Extract text regions using OCR
            ocr_result = self.ocr_processor.extract_text_with_regions(image_path)
            regions_blurred = 0

            if ocr_result["success"]:
                bboxes = ocr_result.get("bounding_boxes", [])
                
                for bbox_info in bboxes:
                    bbox = bbox_info.get("bbox", [])
                    confidence = bbox_info.get("confidence", 0.0)
                    
                    if confidence > 0.5 and len(bbox) >= 4:
                        pts = np.array(bbox, dtype=np.int32)
                        x, y, w, h = cv2.boundingRect(pts)
                        
                        if w > 0 and h > 0:
                            # Extract and blur region
                            region = blurred_image[y:y+h, x:x+w]
                            blur_str = blur_strength if blur_strength % 2 == 1 else blur_strength + 1
                            blurred_region = cv2.blur(region, (blur_str, blur_str))
                            blurred_image[y:y+h, x:x+w] = blurred_region
                            regions_blurred += 1

            if output_path is None:
                output_path = image_path.replace('.', '_text_blurred.')
            
            cv2.imwrite(output_path, blurred_image)

            return {
                "success": True,
                "output_path": output_path,
                "regions_blurred": regions_blurred,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "regions_blurred": 0,
                "error": str(e)
            }

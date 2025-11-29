"""OCR Processor for extracting text from images using EasyOCR."""

import cv2
import numpy as np
from typing import Dict, List, Any, Tuple
import io
from PIL import Image
import easyocr


class OCRProcessor:
    """Handles OCR processing for images and documents."""

    def __init__(self, languages: List[str] = None):
        """
        Initialize OCR processor.

        Args:
            languages: List of language codes (default: ['en'])
        """
        if languages is None:
            languages = ['en']
        
        self.languages = languages
        try:
            self.reader = easyocr.Reader(languages, gpu=False)
        except Exception as e:
            print(f"Warning: Could not initialize GPU for OCR: {e}. Using CPU instead.")
            self.reader = easyocr.Reader(languages, gpu=False)

    def extract_text_from_image(self, image_path_or_bytes: Any) -> Dict[str, Any]:
        """
        Extract text from an image file or bytes.

        Args:
            image_path_or_bytes: Path to image file or bytes object

        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Normalize input: accept file path, bytes, PIL Image, numpy array, or file-like
            image = None

            # Path string
            if isinstance(image_path_or_bytes, str):
                image = cv2.imread(image_path_or_bytes)
                if image is None:
                    return {"success": False, "text": "", "confidence": 0.0, "error": "Could not read image file"}

            # Bytes or bytearray
            elif isinstance(image_path_or_bytes, (bytes, bytearray)):
                image_array = np.frombuffer(image_path_or_bytes, np.uint8)
                image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                if image is None:
                    # Try PIL fallback
                    try:
                        pil_img = Image.open(io.BytesIO(image_path_or_bytes)).convert('RGB')
                        image = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                    except Exception:
                        return {"success": False, "text": "", "confidence": 0.0, "error": "Could not decode image bytes"}

            # File-like object (has read)
            elif hasattr(image_path_or_bytes, 'read'):
                try:
                    raw = image_path_or_bytes.read()
                    image_array = np.frombuffer(raw, np.uint8)
                    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                except Exception:
                    try:
                        pil_img = Image.open(image_path_or_bytes).convert('RGB')
                        image = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                    except Exception:
                        return {"success": False, "text": "", "confidence": 0.0, "error": "Could not read file-like image"}

            # PIL Image instance
            elif isinstance(image_path_or_bytes, Image.Image):
                image = cv2.cvtColor(np.array(image_path_or_bytes.convert('RGB')), cv2.COLOR_RGB2BGR)

            # numpy array
            elif isinstance(image_path_or_bytes, np.ndarray):
                image = image_path_or_bytes

            else:
                return {"success": False, "text": "", "confidence": 0.0, "error": "Unsupported image input type"}

            # At this point `image` should be a valid BGR numpy array
            if image is None:
                return {"success": False, "text": "", "confidence": 0.0, "error": "Could not decode image input"}

            # Perform OCR
            results = self.reader.readtext(image, detail=1)

            # Extract and combine text
            extracted_text = ""
            confidences = []
            bounding_boxes = []

            for (bbox, text, confidence) in results:
                extracted_text += text + " "
                confidences.append(confidence)
                bounding_boxes.append({
                    "bbox": bbox,
                    "text": text,
                    "confidence": confidence
                })

            avg_confidence = np.mean(confidences) if confidences else 0.0

            return {
                "success": True,
                "text": extracted_text.strip(),
                "confidence": float(avg_confidence),
                "bounding_boxes": bounding_boxes,
                "text_count": len(results),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "text": "",
                "confidence": 0.0,
                "error": str(e)
            }

    def extract_text_from_pdf_page(self, pdf_bytes: bytes, page_num: int) -> Dict[str, Any]:
        """
        Extract text from a specific PDF page (requires pdf2image).

        Args:
            pdf_bytes: PDF file as bytes
            page_num: Page number (1-indexed)

        Returns:
            Dictionary with extracted text
        """
        try:
            from pdf2image import convert_from_bytes
            
            # Convert PDF page to image
            images = convert_from_bytes(pdf_bytes, first_page=page_num, last_page=page_num)
            
            if not images:
                return {
                    "success": False,
                    "text": "",
                    "confidence": 0.0,
                    "error": f"Could not extract page {page_num}"
                }
            
            # Convert PIL Image to bytes for OCR
            image = images[0]
            image_bytes = io.BytesIO()
            image.save(image_bytes, format='PNG')
            image_bytes.seek(0)
            
            return self.extract_text_from_image(image_bytes.read())

        except Exception as e:
            return {
                "success": False,
                "text": "",
                "confidence": 0.0,
                "error": str(e)
            }

    def extract_text_from_all_pdf_pages(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Extract text from all PDF pages.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Dictionary with results from all pages
        """
        try:
            from pdf2image import convert_from_bytes
            
            # Convert all PDF pages to images
            images = convert_from_bytes(pdf_bytes)
            
            all_results = []
            combined_text = ""

            for page_num, image in enumerate(images, 1):
                # Convert PIL Image to bytes for OCR
                image_bytes = io.BytesIO()
                image.save(image_bytes, format='PNG')
                image_bytes.seek(0)
                
                result = self.extract_text_from_image(image_bytes.read())
                result["page_number"] = page_num
                
                all_results.append(result)
                if result["success"]:
                    combined_text += f"\n--- Page {page_num} ---\n{result['text']}"

            avg_confidence = np.mean(
                [r["confidence"] for r in all_results if r["success"]]
            ) if all_results else 0.0

            return {
                "success": True,
                "combined_text": combined_text.strip(),
                "average_confidence": float(avg_confidence),
                "page_results": all_results,
                "total_pages": len(images),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "combined_text": "",
                "average_confidence": 0.0,
                "page_results": [],
                "total_pages": 0,
                "error": str(e)
            }

    def extract_text_with_regions(self, image_path_or_bytes: Any) -> Dict[str, Any]:
        """
        Extract text with bounding box information for redaction.

        Args:
            image_path_or_bytes: Path to image or bytes

        Returns:
            Dictionary with text regions
        """
        return self.extract_text_from_image(image_path_or_bytes)

    def get_text_regions_for_redaction(self, ocr_result: Dict[str, Any]) -> List[Tuple]:
        """
        Get text regions suitable for redaction from OCR result.

        Args:
            ocr_result: Result from extract_text_from_image or similar

        Returns:
            List of bounding boxes
        """
        if not ocr_result.get("success"):
            return []

        return ocr_result.get("bounding_boxes", [])

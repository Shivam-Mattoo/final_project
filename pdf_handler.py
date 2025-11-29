"""PDF Document Handler for processing and analyzing PDF documents."""

from typing import Dict, List, Any
import io
from pdf2image import convert_from_bytes
from src.images.ocr_processor import OCRProcessor
from PyPDF2 import PdfReader


class PDFHandler:
    """Handles PDF document processing."""

    def __init__(self):
        """Initialize PDF handler with OCR processor."""
        self.ocr_processor = OCRProcessor()

    def extract_text(self, pdf_input) -> Dict[str, Any]:
        """
        Extract text from PDF - handles both file objects and bytes.

        Args:
            pdf_input: Either a bytes object or a file-like object (e.g., Streamlit UploadedFile)

        Returns:
            Dictionary with extracted text and metadata
        """
        # Convert to bytes if necessary
        if hasattr(pdf_input, 'read'):
            # It's a file-like object (Streamlit UploadedFile, BytesIO, etc.)
            pdf_bytes = pdf_input.read()
        else:
            # It's already bytes
            pdf_bytes = pdf_input
        
        # Call the main extraction method
        result = self.extract_text_from_pdf(pdf_bytes)
        
        # Rename 'combined_text' to 'text' for consistency with expected API
        if result.get('success'):
            result['text'] = result.pop('combined_text', '')
            result['page_count'] = result.pop('total_pages', 0)
        
        return result

    def get_pdf_page_count(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Get the total number of pages in a PDF.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Dictionary with page count
        """
        # Try using pdf2image (requires poppler). If that fails, fall back to PyPDF2 for page count.
        try:
            images = convert_from_bytes(pdf_bytes)
            return {"success": True, "page_count": len(images), "error": None}
        except Exception:
            try:
                reader = PdfReader(io.BytesIO(pdf_bytes))
                page_count = len(reader.pages)
                return {"success": True, "page_count": page_count, "error": None}
            except Exception as e:
                return {"success": False, "page_count": 0, "error": str(e)}

    def extract_text_from_pdf(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Extract all text from PDF document.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Dictionary with extracted text and metadata
        """
        # Try OCR via pdf2image -> EasyOCR. If pdf2image/poppler not available,
        # fall back to PyPDF2 text extraction (non-OCR, best-effort).
        try:
            images = convert_from_bytes(pdf_bytes)

            all_text = ""
            page_results = []
            confidences = []

            for page_num, image in enumerate(images, 1):
                # Convert PIL Image to bytes
                image_bytes = io.BytesIO()
                image.save(image_bytes, format='PNG')
                image_bytes.seek(0)

                # Extract text via OCR
                ocr_result = self.ocr_processor.extract_text_from_image(image_bytes.read())

                page_data = {
                    "page_number": page_num,
                    "text": ocr_result.get("text", ""),
                    "confidence": ocr_result.get("confidence", 0.0),
                    "success": ocr_result.get("success", False)
                }

                page_results.append(page_data)

                if ocr_result.get("success"):
                    all_text += f"\n--- Page {page_num} ---\n{ocr_result.get('text', '')}"
                    confidences.append(ocr_result.get("confidence", 0.0))

            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

            return {
                "success": True,
                "combined_text": all_text.strip(),
                "average_confidence": avg_confidence,
                "total_pages": len(images),
                "page_results": page_results,
                "error": None
            }

        except Exception:
            # Fallback: use PyPDF2 to extract any embedded text (no OCR)
            try:
                reader = PdfReader(io.BytesIO(pdf_bytes))
                all_text = ""
                page_results = []
                for idx, page in enumerate(reader.pages, 1):
                    try:
                        txt = page.extract_text() or ""
                    except Exception:
                        txt = ""
                    page_results.append({"page_number": idx, "text": txt, "confidence": 0.0, "success": bool(txt)})
                    if txt:
                        all_text += f"\n--- Page {idx} ---\n{txt}"

                return {"success": True, "combined_text": all_text.strip(), "average_confidence": 0.0, "total_pages": len(reader.pages), "page_results": page_results, "error": None}
            except Exception as e:
                return {"success": False, "combined_text": "", "average_confidence": 0.0, "total_pages": 0, "page_results": [], "error": str(e)}

    def extract_text_from_specific_page(
        self,
        pdf_bytes: bytes,
        page_number: int
    ) -> Dict[str, Any]:
        """
        Extract text from a specific page in PDF.

        Args:
            pdf_bytes: PDF file as bytes
            page_number: Page number (1-indexed)

        Returns:
            Dictionary with page text and metadata
        """
        try:
            images = convert_from_bytes(pdf_bytes)
            
            if page_number < 1 or page_number > len(images):
                return {
                    "success": False,
                    "text": "",
                    "confidence": 0.0,
                    "error": f"Invalid page number. PDF has {len(images)} pages."
                }
            
            image = images[page_number - 1]
            
            # Convert PIL Image to bytes
            image_bytes = io.BytesIO()
            image.save(image_bytes, format='PNG')
            image_bytes.seek(0)
            
            # Extract text
            ocr_result = self.ocr_processor.extract_text_from_image(image_bytes.read())
            
            return {
                "success": ocr_result.get("success", False),
                "page_number": page_number,
                "text": ocr_result.get("text", ""),
                "confidence": ocr_result.get("confidence", 0.0),
                "error": ocr_result.get("error", None)
            }

        except Exception as e:
            return {
                "success": False,
                "page_number": page_number,
                "text": "",
                "confidence": 0.0,
                "error": str(e)
            }

    def get_pdf_images(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Convert PDF pages to images.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Dictionary with image data
        """
        try:
            images = convert_from_bytes(pdf_bytes)
            
            image_list = []
            for page_num, image in enumerate(images, 1):
                # Convert to bytes
                image_bytes = io.BytesIO()
                image.save(image_bytes, format='PNG')
                image_bytes.seek(0)
                
                image_list.append({
                    "page_number": page_num,
                    "image_bytes": image_bytes.getvalue(),
                    "width": image.width,
                    "height": image.height
                })

            return {
                "success": True,
                "total_pages": len(images),
                "images": image_list,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "total_pages": 0,
                "images": [],
                "error": str(e)
            }

    def get_pdf_metadata(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Get basic metadata about PDF.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Dictionary with metadata
        """
        try:
            images = convert_from_bytes(pdf_bytes)
            
            return {
                "success": True,
                "page_count": len(images),
                "first_page_width": images[0].width if images else 0,
                "first_page_height": images[0].height if images else 0,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "page_count": 0,
                "first_page_width": 0,
                "first_page_height": 0,
                "error": str(e)
            }

"""Face Detector for identifying and blurring faces in images."""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Any
import os


class FaceDetector:
    """Handles face detection in images."""

    def __init__(self):
        """Initialize face detector with cascade classifiers."""
        # Load pre-trained cascade classifiers
        cascade_path = cv2.data.haarcascades
        
        self.face_cascade = cv2.CascadeClassifier(
            os.path.join(cascade_path, 'haarcascade_frontalface_default.xml')
        )
        
        self.eye_cascade = cv2.CascadeClassifier(
            os.path.join(cascade_path, 'haarcascade_eye.xml')
        )

        if self.face_cascade.empty():
            print("Warning: Could not load face cascade classifier")

    def detect_faces(self, image_path_or_array: Any) -> Dict[str, Any]:
        """
        Detect faces in an image.

        Args:
            image_path_or_array: Path to image file or numpy array

        Returns:
            Dictionary with detected faces and their locations
        """
        try:
            # Read image
            if isinstance(image_path_or_array, str):
                image = cv2.imread(image_path_or_array)
                if image is None:
                    return {
                        "success": False,
                        "faces": [],
                        "face_count": 0,
                        "error": "Could not read image"
                    }
            else:
                image = image_path_or_array

            # Convert to grayscale for detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            face_list = []
            for (x, y, w, h) in faces:
                face_list.append({
                    "x": int(x),
                    "y": int(y),
                    "width": int(w),
                    "height": int(h),
                    "area": int(w * h)
                })

            return {
                "success": True,
                "faces": face_list,
                "face_count": len(faces),
                "image_shape": image.shape,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "faces": [],
                "face_count": 0,
                "error": str(e)
            }

    def blur_faces(
        self,
        image_path: str,
        output_path: str = None,
        blur_strength: int = 50
    ) -> Dict[str, Any]:
        """
        Blur all detected faces in an image.

        Args:
            image_path: Path to input image
            output_path: Path to save anonymized image
            blur_strength: Blur intensity (must be odd number)

        Returns:
            Dictionary with result information
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "faces_blurred": 0,
                    "error": "Could not read image"
                }

            # Detect faces
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            # Blur each face
            blurred_image = image.copy()
            for (x, y, w, h) in faces:
                # Extract face region
                face_region = blurred_image[y:y+h, x:x+w]
                
                # Ensure blur_strength is odd
                blur_strength_odd = blur_strength if blur_strength % 2 == 1 else blur_strength + 1
                
                # Apply blur
                blurred_face = cv2.blur(face_region, (blur_strength_odd, blur_strength_odd))
                
                # Replace region
                blurred_image[y:y+h, x:x+w] = blurred_face

            # Save result
            if output_path is None:
                output_path = image_path.replace('.', '_blurred.')
            
            cv2.imwrite(output_path, blurred_image)

            return {
                "success": True,
                "output_path": output_path,
                "faces_blurred": len(faces),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "faces_blurred": 0,
                "error": str(e)
            }

    def pixelate_faces(
        self,
        image_path: str,
        output_path: str = None,
        pixel_size: int = 15
    ) -> Dict[str, Any]:
        """
        Pixelate detected faces in an image.

        Args:
            image_path: Path to input image
            output_path: Path to save anonymized image
            pixel_size: Size of pixels for pixelation

        Returns:
            Dictionary with result information
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "faces_pixelated": 0,
                    "error": "Could not read image"
                }

            # Detect faces
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            # Pixelate each face
            pixelated_image = image.copy()
            for (x, y, w, h) in faces:
                # Extract face region
                face_region = pixelated_image[y:y+h, x:x+w]
                
                # Resize down and up for pixelation effect
                temp = cv2.resize(face_region, (pixel_size, pixel_size))
                pixelated_face = cv2.resize(temp, (w, h), interpolation=cv2.INTER_NEAREST)
                
                # Replace region
                pixelated_image[y:y+h, x:x+w] = pixelated_face

            # Save result
            if output_path is None:
                output_path = image_path.replace('.', '_pixelated.')
            
            cv2.imwrite(output_path, pixelated_image)

            return {
                "success": True,
                "output_path": output_path,
                "faces_pixelated": len(faces),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "faces_pixelated": 0,
                "error": str(e)
            }

    def redact_faces_with_boxes(
        self,
        image_path: str,
        output_path: str = None,
        color: Tuple = (0, 0, 0),
        thickness: int = -1
    ) -> Dict[str, Any]:
        """
        Draw redaction boxes over detected faces.

        Args:
            image_path: Path to input image
            output_path: Path to save anonymized image
            color: BGR color for redaction box
            thickness: -1 to fill, positive for outline

        Returns:
            Dictionary with result information
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {
                    "success": False,
                    "output_path": None,
                    "faces_redacted": 0,
                    "error": "Could not read image"
                }

            # Detect faces
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            # Draw redaction boxes
            redacted_image = image.copy()
            for (x, y, w, h) in faces:
                cv2.rectangle(redacted_image, (x, y), (x+w, y+h), color, thickness)
                # Add "REDACTED" text
                cv2.putText(
                    redacted_image,
                    "REDACTED",
                    (x + 5, y + 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )

            # Save result
            if output_path is None:
                output_path = image_path.replace('.', '_redacted.')
            
            cv2.imwrite(output_path, redacted_image)

            return {
                "success": True,
                "output_path": output_path,
                "faces_redacted": len(faces),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "faces_redacted": 0,
                "error": str(e)
            }

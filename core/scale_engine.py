import pytesseract
import re
import cv2
import numpy as np


class ScaleEngine:
    def __init__(self):
        pass

    def detect_scale(self, image: np.ndarray):
        """
        Detect scale information from floor plan using OCR.

        Returns:
        {
            "scale_ratio": float or None,
            "pixels_per_meter": float or None,
            "confidence": float,
            "raw_text": extracted_text
        }
        """

        # Convert to grayscale for OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # OCR extraction
        extracted_text = pytesseract.image_to_string(gray)

        # Try to detect standard scale patterns
        scale_ratio = self._extract_ratio_scale(extracted_text)

        if scale_ratio:
            # For architectural drawings:
            # 1:100 means 1 unit on drawing = 100 real units
            pixels_per_meter = None  # Will compute later if reference length found

            return {
                "scale_ratio": scale_ratio,
                "pixels_per_meter": pixels_per_meter,
                "confidence": 0.7,
                "raw_text": extracted_text
            }

        # Try to detect dimension references like 3000mm
        dimension_value = self._extract_dimension_reference(extracted_text)

        if dimension_value:
            return {
                "scale_ratio": None,
                "pixels_per_meter": None,
                "confidence": 0.5,
                "raw_text": extracted_text
            }

        return {
            "scale_ratio": None,
            "pixels_per_meter": None,
            "confidence": 0.0,
            "raw_text": extracted_text
        }

    def _extract_ratio_scale(self, text: str):
        """
        Extract patterns like:
        1:100
        1/100
        Scale 1:50
        """

        pattern = r"1\s*[:/]\s*(\d+)"
        match = re.search(pattern, text)

        if match:
            try:
                ratio = int(match.group(1))
                return ratio
            except:
                return None

        return None

    def _extract_dimension_reference(self, text: str):
        """
        Extract dimension references like:
        3000mm
        4500 mm
        """

        pattern = r"(\d{3,5})\s*mm"
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            try:
                value_mm = int(match.group(1))
                return value_mm
            except:
                return None

        return None
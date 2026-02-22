import cv2
import numpy as np


class PreprocessEngine:
    def __init__(self):
        pass

    def preprocess(self, image: np.ndarray) -> dict:
        """
        Preprocess floor plan image for robust structural detection.

        Returns dictionary containing:
        - original
        - gray
        - binary
        - cleaned
        - edges
        """

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Bilateral filter (preserve edges while removing noise)
        blurred = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)

        # Adaptive threshold (better for uneven lighting)
        binary = cv2.adaptiveThreshold(
            blurred,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            15,
            4
        )

        # Morphological closing (connect broken walls)
        # Stronger structural closing to seal door gaps
        kernel = np.ones((9, 9), np.uint8)
        closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=3)

        # Additional dilation to strengthen walls
        dilation_kernel = np.ones((3, 3), np.uint8)
        closed = cv2.dilate(closed, dilation_kernel, iterations=1)

        # Remove small noise components
        cleaned = self._remove_small_components(closed, min_area=150)

        # Edge detection for structural lines
        edges = cv2.Canny(cleaned, threshold1=50, threshold2=150)

        return {
            "original": image,
            "gray": gray,
            "binary": binary,
            "cleaned": cleaned,
            "edges": edges
        }

    def _remove_small_components(self, image: np.ndarray, min_area: int):
        """
        Remove small connected components that are not structural.
        """

        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            image, connectivity=8
        )

        filtered = np.zeros_like(image)

        for i in range(1, num_labels):  # skip background
            area = stats[i, cv2.CC_STAT_AREA]
            if area >= min_area:
                filtered[labels == i] = 255

        return filtered
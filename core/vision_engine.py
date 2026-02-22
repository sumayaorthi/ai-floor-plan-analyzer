import cv2
import numpy as np


class VisionEngine:
    def __init__(self):
        pass

    def detect_rooms(self, processed_data: dict):
        """
        Segment rooms using connected component analysis instead of contour detection.
        """

        binary = processed_data["cleaned"]

        # Strengthen walls (dilate slightly)
        kernel = np.ones((3, 3), np.uint8)
        walls = cv2.dilate(binary, kernel, iterations=2)

        # Invert image so rooms become white regions
        inverted = cv2.bitwise_not(walls)

        # Remove outer border (important)
        h, w = inverted.shape
        mask = np.zeros((h + 2, w + 2), np.uint8)
        cv2.floodFill(inverted, mask, (0, 0), 0)

        # Connected Components
        num_labels, labels = cv2.connectedComponents(inverted)

        rooms = []

        image_area = h * w
        min_area = image_area * 0.01
        max_area = image_area * 0.8  # avoid entire building

        for label in range(1, num_labels):
            region_mask = np.uint8(labels == label) * 255
            area = cv2.countNonZero(region_mask)

            if area < min_area or area > max_area:
                continue

            contours, _ = cv2.findContours(
                region_mask,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            if not contours:
                continue

            contour = max(contours, key=cv2.contourArea)
            perimeter = cv2.arcLength(contour, True)

            rooms.append({
                "contour": contour,
                "area_pixels": area,
                "perimeter_pixels": perimeter,
                "rectangularity_score": self._rectangularity_score(contour, area)
            })

        return rooms

    def _rectangularity_score(self, contour, area):
        x, y, w, h = cv2.boundingRect(contour)
        rect_area = w * h

        if rect_area == 0:
            return 0

        ratio = area / rect_area
        return min(max(ratio, 0), 1)
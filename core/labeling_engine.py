import pytesseract
import cv2
import numpy as np


class LabelingEngine:
    def __init__(self):
        pass

    def label_rooms(self, image: np.ndarray, rooms: list):
        """
        Assign labels to detected rooms using OCR text bounding boxes.

        Updates each room with:
        - label
        - updated confidence
        """

        # Get OCR data with bounding boxes
        ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

        text_boxes = []

        for i in range(len(ocr_data["text"])):
            text = ocr_data["text"][i].strip()

            if text == "":
                continue

            x = ocr_data["left"][i]
            y = ocr_data["top"][i]
            w = ocr_data["width"][i]
            h = ocr_data["height"][i]

            cx = x + w // 2
            cy = y + h // 2

            text_boxes.append({
                "text": text,
                "center": (cx, cy)
            })

        # Assign labels to rooms
        for room in rooms:

            contour = room["contour"]
            best_label = None

            for box in text_boxes:
                point = box["center"]

                # Check if text center lies inside contour
                inside = cv2.pointPolygonTest(contour, point, False)

                if inside >= 0:
                    best_label = box["text"]
                    break

            if best_label:
                room["label"] = best_label
                room["confidence"] = min(room["confidence"] + 0.2, 1.0)
            else:
                room["label"] = room["room_id"]

        return rooms
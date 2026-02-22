import math


class GeometryEngine:
    def __init__(self):
        pass

    def compute_room_metrics(
        self,
        rooms: list,
        pixel_reference: float,
        real_reference: float
    ):
        """
        Computes real-world measurements using a stable manual calibration.

        pixel_reference:
            Length of known wall in pixels

        real_reference:
            Real-world length of that wall in meters

        Returns:
            Updated rooms with:
            - area_m2
            - perimeter_m
            - confidence
        """

        if pixel_reference <= 0 or real_reference <= 0:
            raise ValueError("Pixel and real references must be positive values.")

        pixels_per_meter = pixel_reference / real_reference

        results = []

        for idx, room in enumerate(rooms):

            contour = room["contour"]
            area_pixels = room["area_pixels"]
            perimeter_pixels = room["perimeter_pixels"]

            # Convert to real-world values
            area_m2 = area_pixels / (pixels_per_meter ** 2)
            perimeter_m = perimeter_pixels / pixels_per_meter

            # ---------- Confidence Logic ----------
            confidence = 0.5  # base

            rectangularity = room.get("rectangularity_score", 0)

            # Rectangularity boost
            confidence += rectangularity * 0.3

            # Area sanity (ignore tiny noise)
            if area_m2 > 1.0:
                confidence += 0.1

            # Perimeter sanity
            if perimeter_m > 3:
                confidence += 0.1

            confidence = round(min(confidence, 1.0), 2)

            updated_room = {
                "room_id": f"Room_{idx + 1}",
                "contour": contour,
                "area_pixels": area_pixels,
                "perimeter_pixels": perimeter_pixels,
                "area_m2": round(area_m2, 2),
                "perimeter_m": round(perimeter_m, 2),
                "confidence": confidence
            }

            results.append(updated_room)

        return results
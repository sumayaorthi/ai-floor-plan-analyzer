import io
from typing import Dict, Any

from core.pdf_engine import PDFEngine
from core.preprocess_engine import PreprocessEngine
from core.vision_engine import VisionEngine
from core.geometry_engine import GeometryEngine
from core.labeling_engine import LabelingEngine
from core.cost_engine import CostEngine


def process_floorplan(
    file_bytes: bytes,
    pixel_reference: float,
    real_reference: float,
    cost_per_m2: float,
    wall_cost_per_meter: float
) -> Dict[str, Any]:
    """
    Full backend processing pipeline.

    This function is UI-independent.
    It can be called by:
    - Streamlit
    - FastAPI
    - Tests
    - Future clients

    Returns structured JSON-ready dictionary.
    """

    # Initialize engines
    pdf_engine = PDFEngine()
    preprocess_engine = PreprocessEngine()
    vision_engine = VisionEngine()
    geometry_engine = GeometryEngine()
    labeling_engine = LabelingEngine()
    cost_engine = CostEngine()

    # Convert raw bytes into file-like object
    file_like = io.BytesIO(file_bytes)

    # Step 1: PDF → Image
    image = pdf_engine.pdf_to_image(file_like)

    # Step 2: Preprocess
    processed = preprocess_engine.preprocess(image)

    # Step 3: Detect Rooms
    rooms = vision_engine.detect_rooms(processed)

    # Step 4: Compute Geometry (manual calibration)
    rooms = geometry_engine.compute_room_metrics(
        rooms,
        pixel_reference=pixel_reference,
        real_reference=real_reference
    )

    # Step 5: Label Rooms
    rooms = labeling_engine.label_rooms(image, rooms)

    # Step 6: Cost Calculation
    cost_data = cost_engine.calculate_costs(
        rooms,
        cost_per_m2=cost_per_m2,
        wall_cost_per_meter=wall_cost_per_meter
    )

    rooms = cost_data["rooms"]
    project_total = cost_data["project_total"]

    # Prepare JSON-safe output
    room_results = []

    for room in rooms:
        room_results.append({
            "label": room.get("label"),
            "area_m2": room.get("area_m2"),
            "perimeter_m": room.get("perimeter_m"),
            "confidence": room.get("confidence"),
            "room_cost": room.get("room_cost"),
            "wall_cost": room.get("wall_cost"),
            "total_cost": room.get("total_cost")
        })

    return {
        "rooms": room_results,
        "project_total": project_total
    }
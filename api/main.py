from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from service.pipeline import process_floorplan
import uvicorn


app = FastAPI(
    title="Floor Plan Analysis API",
    description="REST API for AI-powered floor plan quantity takeoff",
    version="1.0.0"
)


@app.post("/analyze")
async def analyze_floorplan(
    file: UploadFile = File(...),
    pixel_reference: float = Form(...),
    real_reference: float = Form(...),
    cost_per_m2: float = Form(0.0),
    wall_cost_per_meter: float = Form(0.0),
):
    """
    Analyze uploaded floor plan PDF.

    Returns structured JSON containing:
    - Room measurements
    - Cost estimates
    - Project total
    """

    try:
        file_bytes = await file.read()

        result = process_floorplan(
            file_bytes=file_bytes,
            pixel_reference=pixel_reference,
            real_reference=real_reference,
            cost_per_m2=cost_per_m2,
            wall_cost_per_meter=wall_cost_per_meter
        )

        return JSONResponse(content=result)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


# For local testing
if __name__ == "__main__":
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000, reload=True)
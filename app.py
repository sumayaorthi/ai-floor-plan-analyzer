import streamlit as st
import requests
import math
from PIL import Image
from streamlit_drawable_canvas import st_canvas
from core.pdf_engine import PDFEngine
from core.chat_engine import ChatEngine

st.set_page_config(layout="wide")
st.title("AI Floor Plan Analyzer")

# -----------------------------
# Sidebar Configuration
# -----------------------------

st.sidebar.header("Cost Configuration")
cost_per_m2 = st.sidebar.number_input("Cost per m²", value=0.0)
wall_cost_per_meter = st.sidebar.number_input("Wall Cost per Meter", value=0.0)

st.sidebar.header("Scale Calibration")
real_reference = st.sidebar.number_input(
    "Real Length of Selected Wall (meters)",
    value=3.0,
    min_value=0.1
)

# -----------------------------
# File Upload
# -----------------------------

uploaded_file = st.file_uploader("Upload Floor Plan PDF", type=["pdf"])

pixel_reference = None

if uploaded_file:

    # Convert PDF → Image
    pdf_engine = PDFEngine()
    image = pdf_engine.pdf_to_image(uploaded_file)

    # Convert OpenCV (BGR) → PIL (RGB)
    image_rgb = image[:, :, ::-1]
    pil_image = Image.fromarray(image_rgb)

    st.subheader("Calibration: Select Two Points on a Known Wall")

    # Resize image for screen display
    max_width = 900

    ratio = pil_image.height / pil_image.width
    display_width = min(max_width, pil_image.width)
    display_height = int(display_width * ratio)

    resized_image = pil_image.resize((display_width, display_height))

    # Resize image for screen display
    max_width = 900

    ratio = pil_image.height / pil_image.width
    display_width = min(max_width, pil_image.width)
    display_height = int(display_width * ratio)

    resized_image = pil_image.resize((display_width, display_height))

    # Resize image for screen display
    max_width = 900

    ratio = pil_image.height / pil_image.width
    display_width = min(max_width, pil_image.width)
    display_height = int(display_width * ratio)

    resized_image = pil_image.resize((display_width, display_height))

    canvas_result = st_canvas(
      fill_color="rgba(255, 0, 0, 0.3)",
      stroke_width=4,
      stroke_color="#FF0000",
      background_image=resized_image,
      update_streamlit=True,
      height=display_height,
      width=display_width,
      drawing_mode="point",
      key="canvas",
    )



# -----------------------------
# Measure Pixel Distance
# -----------------------------

    if canvas_result.json_data is not None:
        objects = canvas_result.json_data.get("objects", [])

        if len(objects) >= 2:
            x1 = objects[-2]["left"]
            y1 = objects[-2]["top"]
            x2 = objects[-1]["left"]
            y2 = objects[-1]["top"]

            measured_pixels = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

            scale_factor = pil_image.width / display_width
            pixel_reference = measured_pixels * scale_factor

            st.success(f"Measured Pixel Distance: {round(pixel_reference, 2)} px")

# -----------------------------
# Call Backend Only After Calibration
# -----------------------------

    if pixel_reference is not None and real_reference > 0:

        st.info("Sending request to backend API...")

        uploaded_file.seek(0)
        file_bytes = uploaded_file.read()

        files = {
            "file": (uploaded_file.name, file_bytes, "application/pdf")
        }

        data = {
            "pixel_reference": pixel_reference,
            "real_reference": real_reference,
            "cost_per_m2": cost_per_m2,
            "wall_cost_per_meter": wall_cost_per_meter
        }

        try:
            response = requests.post(
                "http://127.0.0.1:8000/analyze",
                files=files,
                data=data
            )

            if response.status_code == 200:
                result = response.json()

                rooms = result.get("rooms", [])
                project_total = result.get("project_total", 0)

                # Store analysis in session state
                st.session_state["rooms"] = rooms
                st.session_state["project_total"] = project_total

                st.subheader("Detected Spaces & Measurements")
                st.dataframe(rooms)

                st.subheader("Estimated Project Metrics")
                st.write(f"**Total Estimated Project Cost:** {round(project_total, 2)}")

            else:
                st.error(f"API Error: {response.text}")

        except Exception as e:
            st.error(f"Connection error: {e}")

# -----------------------------
# AI Assistant Section
# -----------------------------

if "rooms" in st.session_state and st.session_state["rooms"]:

    st.markdown("---")
    st.subheader("AI Floor Plan Assistant")

    chat_engine = ChatEngine()

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display previous messages
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input box
    prompt = st.chat_input("Ask something about this floor plan...")

    if prompt:

        # Store user message
        st.session_state.chat_history.append(
            {"role": "user", "content": prompt}
        )

        # Generate response
        response = chat_engine.respond(
            prompt,
            st.session_state["rooms"],
            st.session_state["project_total"]
        )

        # Store assistant response
        st.session_state.chat_history.append(
            {"role": "assistant", "content": response}
        )

        # Display assistant message immediately
        with st.chat_message("assistant"):
            st.markdown(response)
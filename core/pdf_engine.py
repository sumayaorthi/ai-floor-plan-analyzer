from pdf2image import convert_from_path
import numpy as np
import cv2
from PIL import Image
import tempfile
import os


class PDFEngine:
    def __init__(self, dpi: int = 400):
        """
        PDF processing engine.
        Higher DPI improves detection accuracy.
        """
        self.dpi = dpi

    def pdf_to_image(self, uploaded_file) -> np.ndarray:
        """
        Convert uploaded PDF to high-resolution OpenCV image.
        Returns first page as numpy array (BGR format).
        """

        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            temp_path = tmp.name

        # Convert PDF to images
        pages = convert_from_path(temp_path, dpi=self.dpi)

        # Remove temp file
        os.remove(temp_path)

        if not pages:
            raise ValueError("No pages found in PDF.")

        # Take first page
        pil_image = pages[0]

        # Convert PIL → OpenCV format (BGR)
        image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

        return image
import cv2
import numpy as np
from PIL import Image

def enhance_image(pil_img):
    """
    Light enhancement: denoise + CLAHE (contrast)
    Suitable for technical/engineering PDFs.
    """
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    # Denoise
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

    # Contrast enhancement (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(denoised)

    return Image.fromarray(enhanced)

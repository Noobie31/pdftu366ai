from pdf2image import convert_from_path
from pathlib import Path

def pdf_to_images(pdf_path, dpi=300):
    """
    Converts a PDF file into a list of PIL images at given DPI.
    """
    pdf_path = Path(pdf_path)
    pages = convert_from_path(pdf_path, dpi=dpi)
    return pages

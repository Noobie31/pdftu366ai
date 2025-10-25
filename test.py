import fitz  # PyMuPDF

pdf_path = "aa.pdf"
doc = fitz.open(pdf_path)
page = doc[0]  # first page

# Get page size in points (1 point = 1/72 inch)
width_pt, height_pt = page.rect.width, page.rect.height
print(f"Page size in points: {width_pt} x {height_pt}")

# Convert to pixels at 300 DPI
dpi = 300
width_px = int(width_pt * dpi / 72)
height_px = int(height_pt * dpi / 72)
print(f"Page size in pixels at {dpi} DPI: {width_px} x {height_px}")

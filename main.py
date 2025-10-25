import sys
from pathlib import Path
from src.pdf_to_img import pdf_to_images
from src.enhancer import enhance_image
from src.preprocess import preprocess_image
from src.utils import save_image

def process_pdf(pdf_path, output_dir):
    pages = pdf_to_images(pdf_path)
    for idx, page in enumerate(pages):
        enhanced = enhance_image(page)
        tensor, resized = preprocess_image(enhanced)
        save_path = save_image(resized, output_dir, f"{Path(pdf_path).stem}_p{idx+1}")
        print(f"[✓] Saved: {save_path}")
    print("✅ Conversion complete.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python main.py <input_pdf_path> <output_dir>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    output_dir = sys.argv[2]
    process_pdf(pdf_path, output_dir)

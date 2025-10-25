from pathlib import Path
from PIL import Image

def save_image(pil_img, output_dir, name):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"{name}.png"
    pil_img.save(out_path)
    return out_path

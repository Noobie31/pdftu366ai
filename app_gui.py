import tkinter as tk
from tkinter import filedialog, messagebox
from pdf2image import convert_from_path
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageTk
from torchvision import transforms

def enhance_image(pil_img):
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(denoised)
    return Image.fromarray(enhanced)

def preprocess_image(pil_img):
    transform = transforms.Compose([
        transforms.Resize((336, 336)),
        transforms.Grayscale(num_output_channels=3),
    ])
    return transform(pil_img)

def convert_pdf(pdf_path, output_dir):
    pages = convert_from_path(pdf_path, dpi=300)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for idx, page in enumerate(pages):
        enhanced = enhance_image(page)
        processed = preprocess_image(enhanced)
        out_path = output_dir / f"{Path(pdf_path).stem}_p{idx+1}.png"
        processed.save(out_path)
    messagebox.showinfo("Done", f"Saved processed images to:\n{output_dir}")

def pick_pdf():
    pdf_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if not pdf_path:
        return
    output_dir = filedialog.askdirectory()
    if not output_dir:
        return
    convert_pdf(pdf_path, output_dir)

root = tk.Tk()
root.title("PDF → AI Image Converter (MVP)")
root.geometry("400x200")

label = tk.Label(root, text="Convert technical PDF → 336×336 AI-ready images", wraplength=380)
label.pack(pady=20)

btn = tk.Button(root, text="Select PDF and Convert", command=pick_pdf, height=2, width=25)
btn.pack(pady=20)

root.mainloop()

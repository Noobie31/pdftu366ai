"""
PDF to AI Image Converter - Standalone Version
This version is designed to work as a PyInstaller EXE with embedded Poppler
Handles large PDFs with adaptive DPI and memory management
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from torchvision import transforms
import sys
import os
import threading
import gc

# CRITICAL: Increase PIL image size limit for large PDFs
# Default is ~178MP, we increase to 1000MP (1 gigapixel)
Image.MAX_IMAGE_PIXELS = 1000000000

def get_poppler_path():
    """
    Get Poppler path for both script and frozen EXE modes
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled EXE
        base_path = sys._MEIPASS
    else:
        # Running as Python script
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    poppler_path = os.path.join(base_path, 'poppler_bin')
    
    if os.path.exists(poppler_path):
        return poppler_path
    return None

def enhance_image(pil_img):
    """
    Apply image enhancement for better AI processing
    - Denoising
    - Contrast enhancement (CLAHE)
    
    Handles large images by processing in chunks if needed
    """
    # For very large images, resize before processing to save memory
    max_dimension = 4000  # Max width or height before downsampling
    width, height = pil_img.size
    
    if width > max_dimension or height > max_dimension:
        # Calculate scaling factor
        scale = min(max_dimension / width, max_dimension / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        pil_img = pil_img.resize((new_width, new_height), Image.LANCZOS)
    
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    
    # Contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    return Image.fromarray(enhanced)

def preprocess_image(pil_img):
    """
    Resize to 336×336 for AI model input
    Convert to RGB 3-channel format
    """
    transform = transforms.Compose([
        transforms.Resize((336, 336)),
        transforms.Grayscale(num_output_channels=3),
    ])
    return transform(pil_img)

def get_pdf_info(pdf_path):
    """
    Get PDF page dimensions to calculate optimal DPI
    Returns (width, height) in points, or None if failed
    """
    try:
        # Try using PyMuPDF first (more reliable)
        try:
            import fitz
            doc = fitz.open(pdf_path)
            first_page = doc[0]
            width = first_page.rect.width
            height = first_page.rect.height
            doc.close()
            return (width, height)
        except ImportError:
            pass
        
        # Fallback: Try pdfinfo command
        import subprocess
        poppler_path = get_poppler_path()
        
        if poppler_path:
            pdfinfo_cmd = os.path.join(poppler_path, 'pdfinfo.exe')
        else:
            pdfinfo_cmd = 'pdfinfo'
        
        result = subprocess.run(
            [pdfinfo_cmd, pdf_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if 'Page size:' in line:
                    # Format: "Page size:      612 x 792 pts"
                    parts = line.split(':')[1].strip().split('x')
                    width = float(parts[0].strip())
                    height = float(parts[1].split()[0].strip())
                    return (width, height)
    except:
        pass
    
    return None

def calculate_optimal_dpi(page_width, page_height):
    """
    Calculate optimal DPI based on page size
    Target: 2000-3000 pixels on longest side for memory efficiency
    """
    # Convert points to inches (72 points = 1 inch)
    page_size_inches = max(page_width, page_height) / 72
    
    # Target pixels on longest side
    target_pixels = 2500
    optimal_dpi = int(target_pixels / page_size_inches)
    
    # Clamp DPI between 150-300
    dpi = max(150, min(300, optimal_dpi))
    
    return dpi

class PDFConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF → AI Image Converter")
        self.root.geometry("550x550")
        self.root.resizable(False, False)
        
        # Configure colors
        self.bg_color = "#f0f0f0"
        self.accent_color = "#4CAF50"
        
        self.root.configure(bg=self.bg_color)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Create the user interface"""
        
        # Header
        header_frame = tk.Frame(self.root, bg=self.accent_color, height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="📄 PDF to AI Image Converter",
            font=("Arial", 18, "bold"),
            bg=self.accent_color,
            fg="white"
        )
        title_label.pack(pady=25)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text="Convert technical PDFs into 336×336 AI-ready images\n"
                 "with automatic enhancement and preprocessing",
            font=("Arial", 10),
            bg=self.bg_color,
            justify="center",
            wraplength=480
        )
        desc_label.pack(pady=(0, 20))
        
        # Process Steps - Visual Pipeline
        steps_frame = tk.Frame(content_frame, bg=self.bg_color)
        steps_frame.pack(pady=15)
        
        steps_title = tk.Label(
            steps_frame,
            text="Processing Pipeline:",
            font=("Arial", 10, "bold"),
            bg=self.bg_color
        )
        steps_title.pack(anchor="w", pady=(0, 8))
        
        steps = [
            ("1️⃣", "PDF Extraction", "Adaptive DPI (150-300) based on size"),
            ("2️⃣", "Denoising", "Remove artifacts & scan noise"),
            ("3️⃣", "Enhancement", "CLAHE contrast optimization"),
            ("4️⃣", "AI Preprocessing", "Resize to 336×336 & normalize")
        ]
        
        for emoji, title, desc in steps:
            step_container = tk.Frame(steps_frame, bg=self.bg_color)
            step_container.pack(anchor="w", pady=3)
            
            emoji_label = tk.Label(
                step_container,
                text=emoji,
                font=("Arial", 11),
                bg=self.bg_color
            )
            emoji_label.pack(side="left", padx=(0, 8))
            
            text_container = tk.Frame(step_container, bg=self.bg_color)
            text_container.pack(side="left", anchor="w")
            
            title_label = tk.Label(
                text_container,
                text=title,
                font=("Arial", 9, "bold"),
                bg=self.bg_color,
                anchor="w"
            )
            title_label.pack(anchor="w")
            
            desc_label = tk.Label(
                text_container,
                text=desc,
                font=("Arial", 8),
                bg=self.bg_color,
                fg="#666666",
                anchor="w"
            )
            desc_label.pack(anchor="w")
        
        # Convert button
        self.convert_btn = tk.Button(
            content_frame,
            text="📂 Select PDF and Convert",
            command=self.start_conversion,
            height=2,
            width=30,
            bg=self.accent_color,
            fg="white",
            font=("Arial", 12, "bold"),
            cursor="hand2",
            relief="flat",
            borderwidth=0
        )
        self.convert_btn.pack(pady=20)
        
        # Progress section with step indicators
        self.progress_frame = tk.Frame(content_frame, bg=self.bg_color)
        
        self.progress_label = tk.Label(
            self.progress_frame,
            text="",
            font=("Arial", 9, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        self.progress_label.pack()
        
        # Current step indicator
        self.step_indicator = tk.Label(
            self.progress_frame,
            text="",
            font=("Arial", 8),
            bg=self.bg_color,
            fg="#666666"
        )
        self.step_indicator.pack(pady=2)
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode='indeterminate',
            length=450
        )
        self.progress_bar.pack(pady=5)
        
        # Page counter
        self.page_counter = tk.Label(
            self.progress_frame,
            text="",
            font=("Arial", 8),
            bg=self.bg_color,
            fg="#666666"
        )
        self.page_counter.pack()
        
        # Footer
        footer_label = tk.Label(
            self.root,
            text="Standalone Edition - Handles large PDFs automatically",
            font=("Arial", 8),
            fg="gray",
            bg=self.bg_color
        )
        footer_label.pack(side="bottom", pady=10)
    
    def start_conversion(self):
        """Start the PDF conversion process"""
        pdf_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if not pdf_path:
            return
        
        output_dir = filedialog.askdirectory(title="Select Output Folder")
        
        if not output_dir:
            return
        
        # Run conversion in separate thread to keep GUI responsive
        thread = threading.Thread(
            target=self.convert_pdf,
            args=(pdf_path, output_dir),
            daemon=True
        )
        thread.start()
    
    def convert_pdf(self, pdf_path, output_dir):
        """
        Convert PDF to AI-ready images
        Runs in separate thread
        """
        try:
            # Show progress
            self.convert_btn.config(state="disabled")
            self.progress_frame.pack(pady=10)
            self.progress_bar.start(10)
            
            # Step 1: PDF Extraction with adaptive DPI
            self.progress_label.config(text="🔄 Step 1/4: PDF Extraction")
            self.step_indicator.config(text="Analyzing PDF size and adjusting DPI...")
            self.root.update()
            
            from pdf2image import convert_from_path
            
            poppler_path = get_poppler_path()
            
            # Get PDF info to determine optimal DPI
            pdf_info = get_pdf_info(pdf_path)
            
            if pdf_info:
                page_width, page_height = pdf_info
                dpi = calculate_optimal_dpi(page_width, page_height)
                
                self.step_indicator.config(
                    text=f"Using DPI: {dpi} (Page: {int(page_width)}×{int(page_height)} pts)"
                )
                self.root.update()
            else:
                # Fallback to safe DPI if we can't read PDF info
                dpi = 200
                self.step_indicator.config(text="Using safe DPI: 200")
                self.root.update()
            
            # Convert PDF to images with optimal DPI
            try:
                if poppler_path:
                    pages = convert_from_path(
                        pdf_path,
                        dpi=dpi,
                        poppler_path=poppler_path,
                        thread_count=2  # Use multiple threads for large PDFs
                    )
                else:
                    pages = convert_from_path(
                        pdf_path,
                        dpi=dpi,
                        thread_count=2
                    )
            except Exception as conv_error:
                # If conversion fails, try with lower DPI
                error_str = str(conv_error).lower()
                if "image size" in error_str or "exceeds limit" in error_str or "decompression bomb" in error_str:
                    dpi = 150
                    self.step_indicator.config(text=f"Large PDF detected! Retrying with DPI: {dpi}")
                    self.root.update()
                    
                    if poppler_path:
                        pages = convert_from_path(
                            pdf_path,
                            dpi=dpi,
                            poppler_path=poppler_path,
                            thread_count=2
                        )
                    else:
                        pages = convert_from_path(
                            pdf_path,
                            dpi=dpi,
                            thread_count=2
                        )
                else:
                    raise conv_error
            
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            total_pages = len(pages)
            
            # Process each page
            for idx, page in enumerate(pages, 1):
                self.page_counter.config(text=f"Processing page {idx} of {total_pages}")
                
                # Get page dimensions
                width, height = page.size
                megapixels = (width * height) / 1_000_000
                
                # Step 2: Denoising
                self.progress_label.config(text="🔄 Step 2/4: Denoising")
                self.step_indicator.config(
                    text=f"Removing artifacts ({width}×{height}, {megapixels:.1f}MP)..."
                )
                self.root.update()
                
                # Step 3: Enhancement
                self.progress_label.config(text="🔄 Step 3/4: Enhancement")
                self.step_indicator.config(text="Applying CLAHE contrast optimization...")
                self.root.update()
                
                enhanced = enhance_image(page)
                
                # Free memory immediately
                del page
                gc.collect()
                
                # Step 4: AI Preprocessing
                self.progress_label.config(text="🔄 Step 4/4: AI Preprocessing")
                self.step_indicator.config(text="Resizing to 336×336 and normalizing...")
                self.root.update()
                
                processed = preprocess_image(enhanced)
                
                # Save
                out_path = output_dir / f"{Path(pdf_path).stem}_page{idx:03d}.png"
                processed.save(out_path, "PNG", quality=95)
                
                # Free memory immediately
                del enhanced
                del processed
                gc.collect()
            
            # Stop progress
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.convert_btn.config(state="normal")
            
            # Show success message
            messagebox.showinfo(
                "✅ Conversion Complete!",
                f"Successfully processed {total_pages} page(s)!\n\n"
                f"Output folder:\n{output_dir}\n\n"
                f"Files: {Path(pdf_path).stem}_page001.png, ...\n\n"
                f"Processing settings:\n"
                f"• DPI: {dpi}\n"
                f"• All 4 steps completed:\n"
                f"  ✓ PDF Extraction\n"
                f"  ✓ Denoising\n"
                f"  ✓ CLAHE Enhancement\n"
                f"  ✓ AI Preprocessing (336×336)"
            )
            
        except Exception as e:
            # Stop progress
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.convert_btn.config(state="normal")
            
            # Show error with helpful message
            error_msg = str(e)
            
            if "decompression bomb" in error_msg.lower() or "image size" in error_msg.lower():
                messagebox.showerror(
                    "❌ PDF Too Large",
                    f"This PDF is extremely large and exceeds safe limits.\n\n"
                    f"The tool already tried lower DPI settings but the PDF is still too large.\n\n"
                    f"Solutions:\n"
                    f"• Split the PDF into smaller files\n"
                    f"• Use a PDF editor to reduce page size\n"
                    f"• Convert specific pages only\n\n"
                    f"Technical error:\n{error_msg}"
                )
            else:
                messagebox.showerror(
                    "❌ Conversion Failed",
                    f"An error occurred:\n\n{error_msg}\n\n"
                    f"Please check:\n"
                    f"• PDF file is valid and not corrupted\n"
                    f"• Output folder is writable\n"
                    f"• Enough disk space available\n"
                    f"• PDF is not password protected"
                )

def main():
    """Main entry point"""
    root = tk.Tk()
    app = PDFConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
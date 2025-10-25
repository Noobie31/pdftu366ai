# PDF to AI Image Converter - Build Guide

## 🎯 Building the Standalone EXE

Follow these steps to create a single, portable EXE file that users can run without any installation.

---

## 📋 Prerequisites

- **Windows OS** (for building Windows EXE)
- **Python 3.8 or higher** installed
- **Internet connection** (for downloading Poppler)
- **~3GB free disk space** (for dependencies and build)

---

## 🚀 Build Steps

### Step 1: Install Build Dependencies

Open Command Prompt or PowerShell in your project folder and run:

```bash
pip install -r requirements_build.txt
```

This will install:
- pdf2image
- opencv-python
- pillow
- torch
- torchvision
- numpy
- pyinstaller

**Expected time:** 5-10 minutes (depending on internet speed)

---

### Step 2: Run the Build Script

```bash
python build_exe.py
```

The script will automatically:
1. ✅ Download Poppler binaries (~20MB)
2. ✅ Extract and configure Poppler
3. ✅ Bundle everything with PyInstaller
4. ✅ Create the final EXE

**Expected time:** 5-10 minutes

**Console output:**
```
============================================================
🚀 PDF to AI Converter - EXE Builder
============================================================

[Step 1/2] Downloading Poppler...
📥 Downloading Poppler binaries...
✅ Download complete!
📦 Extracting Poppler...
✅ Poppler ready!

[Step 2/2] Building executable...
🔨 Building EXE with PyInstaller...
⏳ This may take 5-10 minutes...
[... PyInstaller output ...]
✅ EXE created successfully!

============================================================
✅ BUILD COMPLETE!
============================================================

📦 Your standalone EXE is ready:
   C:\path\to\pdf_to_ai_mvp\dist\PDF_to_AI_Converter.exe
```

---

### Step 3: Test the EXE

```bash
cd dist
PDF_to_AI_Converter.exe
```

The application should launch immediately with no errors!

---

## 📦 Distribution

### What to share:
- **Only the EXE file:** `dist/PDF_to_AI_Converter.exe`
- File size: ~200-250MB

### User requirements:
- ✅ Windows 10/11
- ✅ Nothing else! (No Python, no Poppler, no packages)

### How users run it:
1. Download the EXE
2. Double-click to run
3. That's it!

---

## 🔧 Troubleshooting

### Problem: "PyInstaller not found"
**Solution:**
```bash
pip install pyinstaller
```

---

### Problem: "torch installation failed"
**Solution:** Use CPU-only version:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

---

### Problem: "Build fails with import errors"
**Solution:** Clean build and try again:
```bash
# Delete build artifacts
rmdir /s build dist
del *.spec

# Rebuild
python build_exe.py
```

---

### Problem: "EXE won't run on another computer"
**Solution:** 
- Make sure the target computer is Windows 10/11
- Try running as administrator
- Check Windows Defender / antivirus (may flag the EXE)

---

## 🎨 Optional: Add Custom Icon

1. Create or download an `.ico` file
2. Save it as `icon.ico` in your project root
3. Run `python build_exe.py` again

The EXE will now have your custom icon!

---

## 📊 Build Output Structure

After building, your project will look like this:

```
pdf_to_ai_mvp/
├── dist/
│   └── PDF_to_AI_Converter.exe    ← FINAL EXE (distribute this)
├── build/                          ← Build cache (can delete)
├── PDF_to_AI_Converter.spec        ← PyInstaller config (can delete)
├── poppler_bin/                    ← Downloaded Poppler (can keep)
└── [other files...]
```

---

## 🔐 Code Signing (Optional)

To avoid Windows security warnings:

1. Get a code signing certificate
2. Sign the EXE:
```bash
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com PDF_to_AI_Converter.exe
```

---

## 📝 Notes

- **First run may be slow:** Windows Defender scans the EXE
- **Large file size:** Normal for bundled Python apps
- **Build time:** Proportional to your CPU speed
- **Rebuilding:** Delete `build`, `dist`, and `.spec` files first

---

## ✅ Quick Command Reference

```bash
# Install dependencies
pip install -r requirements_build.txt

# Build EXE
python build_exe.py

# Test EXE
cd dist
PDF_to_AI_Converter.exe

# Clean build artifacts
rmdir /s build dist
del *.spec
```

---

## 🆘 Need Help?

Check these files:
- `app_gui_standalone.py` - Main application code
- `build_exe.py` - Build script
- PyInstaller logs in `build/` folder

---

**Happy Building! 🚀**
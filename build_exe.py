"""
Build script to create standalone EXE with embedded Poppler
Run: python build_exe.py

This will:
1. Download Poppler automatically (if needed)
2. Bundle everything into one EXE
3. Create dist/PDF_to_AI_Converter.exe
"""

import sys
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_poppler():
    """Download and extract Poppler for Windows"""
    print("\n📥 Downloading Poppler binaries...")
    poppler_url = "https://github.com/oschwartz10612/poppler-windows/releases/download/v23.11.0-0/Release-23.11.0-0.zip"
    zip_path = "poppler.zip"
    
    try:
        urllib.request.urlretrieve(poppler_url, zip_path)
        print("✅ Download complete!")
    except Exception as e:
        print(f"❌ Download failed: {e}")
        sys.exit(1)
    
    print("📦 Extracting Poppler...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall("poppler_temp")
        
        # Move to correct location
        poppler_dir = Path("poppler_temp/poppler-23.11.0/Library/bin")
        target_dir = Path("poppler_bin")
        
        if target_dir.exists():
            shutil.rmtree(target_dir)
        
        shutil.copytree(poppler_dir, target_dir)
        
        # Cleanup
        Path(zip_path).unlink()
        shutil.rmtree("poppler_temp")
        
        print("✅ Poppler ready!")
    except Exception as e:
        print(f"❌ Extraction failed: {e}")
        sys.exit(1)

def build_exe():
    """Build the EXE with PyInstaller"""
    print("\n🔨 Building EXE with PyInstaller...")
    print("⏳ This may take 5-10 minutes...\n")
    
    try:
        import PyInstaller.__main__
        
        # Check if icon exists
        icon_path = Path("icon.ico")
        icon_arg = f'--icon={icon_path}' if icon_path.exists() else '--icon=NONE'
        
        PyInstaller.__main__.run([
            'app_gui_standalone.py',
            '--onefile',
            '--windowed',
            '--name=PDF_to_AI_Converter',
            icon_arg,
            '--add-data=poppler_bin;poppler_bin',
            '--hidden-import=PIL._tkinter_finder',
            '--collect-all=pdf2image',
            '--collect-all=cv2',
            '--noconsole',
            '--clean',
        ])
        
        print("\n✅ EXE created successfully!")
        print(f"📁 Location: {Path('dist/PDF_to_AI_Converter.exe').absolute()}")
        
    except Exception as e:
        print(f"\n❌ Build failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PyInstaller is installed: pip install pyinstaller")
        print("2. Check that all dependencies are installed: pip install -r requirements_build.txt")
        sys.exit(1)

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 PDF to AI Converter - EXE Builder")
    print("=" * 60)
    
    # Step 1: Check/Download Poppler
    poppler_path = Path("poppler_bin")
    if not poppler_path.exists():
        print("\n[Step 1/2] Poppler not found - downloading...")
        download_poppler()
    else:
        print("\n[Step 1/2] ✅ Poppler already exists")
    
    # Step 2: Build EXE
    print("\n[Step 2/2] Building executable...")
    build_exe()
    
    print("\n" + "=" * 60)
    print("✅ BUILD COMPLETE!")
    print("=" * 60)
    print("\n📦 Your standalone EXE is ready:")
    print(f"   {Path('dist/PDF_to_AI_Converter.exe').absolute()}")
    print("\n🎯 Distribution:")
    print("   - Just share the PDF_to_AI_Converter.exe file")
    print("   - Users can run it without any installation")
    print("   - No Python, Poppler, or packages needed!")
    print("\n" + "=" * 60)
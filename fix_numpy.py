#!/usr/bin/env python3
"""
Fix NumPy compatibility issues for the Work Tracker application
"""

import subprocess
import sys

def fix_numpy():
    """Fix NumPy compatibility by downgrading to 1.x"""
    print("Fixing NumPy compatibility issues...")
    
    try:
        print("1. Uninstalling current NumPy...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "numpy", "-y"], 
                      capture_output=True, text=True)
        
        print("2. Installing NumPy 1.26.4 (compatible with current modules)...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "--force-reinstall", "numpy==1.26.4"], 
                               capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ NumPy 1.26.4 installed successfully!")
        else:
            print(f"✗ Error installing NumPy: {result.stderr}")
            return False
            
        print("3. Reinstalling other dependencies to ensure compatibility...")
        dependencies = [
            "opencv-python==4.8.1.78",
            "matplotlib==3.7.2",
            "pygame==2.5.2",
            "Pillow==10.0.1"
        ]
        
        for dep in dependencies:
            print(f"   Installing {dep}...")
            result = subprocess.run([sys.executable, "-m", "pip", "install", dep], 
                                   capture_output=True, text=True)
            if result.returncode == 0:
                print(f"   ✓ {dep} installed")
            else:
                print(f"   ✗ Error installing {dep}: {result.stderr}")
        
        print("\n4. Verifying installation...")
        try:
            import numpy as np
            print(f"   NumPy version: {np.__version__}")
            
            import cv2
            print("   ✓ OpenCV imports successfully")
            
            import matplotlib
            print("   ✓ Matplotlib imports successfully")
            
            print("\n🎉 All dependencies fixed successfully!")
            print("You can now run the application with: python main.py")
            
        except Exception as e:
            print(f"✗ Verification failed: {e}")
            return False
            
    except Exception as e:
        print(f"✗ Error during fix: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = fix_numpy()
    if not success:
        print("\nAlternative solution:")
        print("Try running these commands manually:")
        print("pip uninstall numpy -y")
        print("pip install numpy==1.26.4")
        print("pip install -r requirements.txt")
        sys.exit(1)
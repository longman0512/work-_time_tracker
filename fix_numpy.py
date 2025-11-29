#!/usr/bin/env python3
"""
Comprehensive fix for NumPy compatibility issues for the Work Tracker application
"""

import subprocess
import sys
import os

def run_command(cmd, description, critical=True):
    """Run a command and handle errors"""
    print(f"   {description}...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"   ✓ Success")
        return True
    else:
        print(f"   ✗ Error: {result.stderr}")
        if critical:
            return False
    return True

def clear_pip_cache():
    """Clear pip cache to avoid conflicts"""
    print("Clearing pip cache...")
    run_command("pip cache purge", "Clearing cache", False)

def fix_numpy():
    """Comprehensive NumPy compatibility fix"""
    print("🔧 Fixing NumPy compatibility issues...")
    print("=" * 50)
    
    try:
        # Step 1: Clear cache
        clear_pip_cache()
        
        # Step 2: Uninstall problematic packages
        print("\n1. Uninstalling problematic packages...")
        packages_to_remove = ["numpy", "opencv-python", "matplotlib", "Pillow"]
        for package in packages_to_remove:
            run_command(f"pip uninstall {package} -y", f"Uninstalling {package}", False)
        
        # Step 3: Install compatible versions
        print("\n2. Installing compatible versions...")
        
        # Install NumPy first
        if not run_command("pip install --force-reinstall --no-cache-dir numpy==1.24.4", "Installing NumPy 1.24.4"):
            return False
        
        # Install other dependencies
        dependencies = [
            "opencv-python==4.8.0.76",
            "matplotlib==3.7.1", 
            "Pillow==9.5.0",
            "pygame==2.5.2"
        ]
        
        for dep in dependencies:
            if not run_command(f"pip install --force-reinstall --no-cache-dir {dep}", f"Installing {dep}"):
                return False
        
        # Step 4: Verify installation
        print("\n3. Verifying installation...")
        try:
            import numpy as np
            print(f"   NumPy version: {np.__version__}")
            
            import cv2
            print("   ✓ OpenCV imports successfully")
            
            import matplotlib
            print("   ✓ Matplotlib imports successfully")
            
            import pygame
            print("   ✓ Pygame imports successfully")
            
            print("\n🎉 All dependencies fixed successfully!")
            print("=" * 50)
            print("✅ You can now run the application with: python main.py")
            
        except Exception as e:
            print(f"✗ Verification failed: {e}")
            print("\nTrying alternative NumPy version...")
            
            # Fallback to even older NumPy
            run_command("pip uninstall numpy -y", "Uninstalling NumPy", False)
            if run_command("pip install --force-reinstall --no-cache-dir numpy==1.23.5", "Installing NumPy 1.23.5"):
                print("✅ Fallback NumPy version installed successfully")
            else:
                return False
            
    except Exception as e:
        print(f"✗ Critical error during fix: {e}")
        return False
    
    return True

def complete_reinstall():
    """Complete virtual environment rebuild"""
    print("\n🔄 Complete rebuild option:")
    print("If the above fix doesn't work, try these commands:")
    print("\n# Deactivate and delete current environment")
    print("deactivate")
    print("rmdir /s venv")
    print("\n# Create new environment")
    print("python -m venv venv")
    print("venv\\Scripts\\activate")
    print("\n# Install requirements")
    print("pip install --upgrade pip")
    print("pip install -r requirements.txt")
    print("python main.py")

if __name__ == "__main__":
    print("Work Tracker - NumPy Compatibility Fix")
    print("This script will fix NumPy/opencv-python compatibility issues")
    print()
    
    success = fix_numpy()
    
    if not success:
        print("\n❌ Automatic fix failed!")
        print("\nManual commands to try:")
        print("pip uninstall numpy opencv-python matplotlib -y")
        print("pip install --no-cache-dir numpy==1.24.4 opencv-python==4.8.0.76 matplotlib==3.7.1")
        print("pip install -r requirements.txt")
        
        complete_reinstall()
        sys.exit(1)
    
    print("\n✅ Fix completed successfully!")
#!/usr/bin/env python3
"""
Work Time & Sleep Tracker - Main Application Entry Point

A desktop application that tracks work time through keyboard/mouse activity
and detects sleep patterns using camera monitoring.

Features:
- Real-time activity tracking
- Camera-based sleep detection
- Customizable alert sounds
- Comprehensive statistics
- Offline operation
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_dependencies():
    """Check if all required dependencies are available"""
    required_modules = [
        'cv2', 'pygame', 'PIL', 'matplotlib', 
        'sqlite3', 'threading', 'datetime', 'json'
    ]
    
    missing_modules = []
    errors = []
    
    for module in required_modules:
        try:
            if module == 'cv2':
                import cv2
            elif module == 'PIL':
                import PIL
            elif module == 'pygame':
                import pygame
            elif module == 'matplotlib':
                import matplotlib
            else:
                __import__(module)
        except ImportError as e:
            missing_modules.append(module)
            errors.append(f"{module}: {e}")
        except AttributeError as e:
            errors.append(f"{module}: {e}")
    
    # Check for numpy compatibility issue
    try:
        import numpy as np
        if hasattr(np, '__version__') and (np.__version__.startswith('2.') or np.__version__ > '1.26.4'):
            print(f"Warning: NumPy {np.__version__} detected. This will cause compatibility issues.")
            print("Please run: python fix_numpy.py")
            errors.append("NumPy version incompatible - run python fix_numpy.py")
    except:
        pass
    
    if missing_modules or errors:
        error_msg = "Dependency Issues Found:\n\n"
        if errors:
            error_msg += "Errors:\n" + "\n".join(f"• {err}" for err in errors) + "\n\n"
        if missing_modules:
            error_msg += f"Missing modules: {', '.join(missing_modules)}\n\n"
        
        error_msg += "Solution:\n"
        error_msg += "1. Upgrade requirements:\n"
        error_msg += "   pip install --upgrade -r requirements.txt\n"
        error_msg += "2. Or install specific compatible versions:\n"
        error_msg += "   pip install 'numpy<2.0' opencv-python==4.8.1.78 pygame==2.5.2 Pillow==10.0.1 matplotlib==3.7.2"
        
        messagebox.showerror("Dependency Error", error_msg)
        return False
    
    return True

def check_permissions():
    """Check if application has necessary permissions"""
    # Check camera access
    try:
        import cv2
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            camera.release()
        else:
            messagebox.showwarning("Camera Access", 
                                 "Warning: Cannot access camera. Sleep detection may not work properly.")
    except Exception as e:
        messagebox.showwarning("Camera Access", 
                             f"Warning: Camera access test failed: {e}")
    
    # Check input monitoring permissions
    try:
        from pynput import keyboard, mouse
        # Just test import - actual permission check happens at runtime
    except Exception as e:
        messagebox.showerror("Input Monitoring", 
                           f"Error: Cannot access input monitoring: {e}")
        return False
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        'data',
        'assets/sounds',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def main():
    """Main application entry point"""
    try:
        # Create necessary directories
        create_directories()
        
        # Check dependencies
        if not check_dependencies():
            return 1
        
        # Check permissions
        if not check_permissions():
            return 1
        
        # Import and create main window
        from src.ui.main_window import MainWindow
        
        app = MainWindow()
        
        # Start the application
        app.run()
        
        return 0
        
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start application: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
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
    """Check if all required dependencies are available and compatible"""
    print("Checking dependencies...")
    
    # First check NumPy version before importing anything else
    try:
        import numpy as np
        numpy_version = np.__version__
        print(f"NumPy version: {numpy_version}")
        
        # Check for incompatible NumPy versions
        if numpy_version.startswith('2.') or numpy_version > '1.24.4':
            error_msg = f"❌ NUMPY COMPATIBILITY ERROR!\n\n"
            error_msg += f"Found NumPy {numpy_version}, but this application requires NumPy <= 1.24.4\n\n"
            error_msg += "This error occurs because:\n"
            error_msg += "• OpenCV was compiled with NumPy 1.x\n"
            error_msg += "• NumPy 2.x has breaking changes\n"
            error_msg += "• The _ARRAY_API attribute was removed in NumPy 2.x\n\n"
            error_msg += "🔧 FIX OPTIONS:\n\n"
            error_msg += "1. AUTOMATIC FIX (Recommended):\n"
            error_msg += "   python fix_numpy.py\n\n"
            error_msg += "2. MANUAL FIX:\n"
            error_msg += "   pip uninstall numpy opencv-python matplotlib -y\n"
            error_msg += "   pip install --no-cache-dir numpy==1.24.4\n"
            error_msg += "   pip install -r requirements.txt\n\n"
            error_msg += "3. COMPLETE REBUILD:\n"
            error_msg += "   Delete venv folder and recreate\n"
            error_msg += "   python -m venv venv\n"
            error_msg += "   venv\\Scripts\\activate\n"
            error_msg += "   pip install -r requirements.txt"
            
            messagebox.showerror("NumPy Compatibility Error", error_msg)
            return False
            
    except ImportError:
        messagebox.showerror("Missing NumPy", "NumPy is not installed. Please run: pip install -r requirements.txt")
        return False
    
    # Now check other modules
    required_modules = [
        ('cv2', 'OpenCV'),
        ('pygame', 'Pygame'),
        ('PIL', 'Pillow'),
        ('matplotlib', 'Matplotlib'),
        ('sqlite3', 'SQLite3'),
        ('threading', 'Threading'),
        ('datetime', 'DateTime'),
        ('json', 'JSON')
    ]
    
    missing_modules = []
    errors = []
    
    for module, name in required_modules:
        try:
            if module == 'cv2':
                import cv2
                print(f"✓ {name} imported successfully")
            elif module == 'PIL':
                import PIL
                print(f"✓ {name} imported successfully")
            elif module == 'pygame':
                import pygame
                print(f"✓ {name} imported successfully")
            elif module == 'matplotlib':
                import matplotlib
                print(f"✓ {name} imported successfully")
            else:
                __import__(module)
                print(f"✓ {name} imported successfully")
        except ImportError as e:
            missing_modules.append(f"{name} ({module})")
            errors.append(f"{name}: {e}")
        except AttributeError as e:
            errors.append(f"{name}: {e}")
        except Exception as e:
            errors.append(f"{name}: {e}")
    
    if missing_modules:
        error_msg = "❌ MISSING DEPENDENCIES!\n\n"
        error_msg += "The following modules are missing:\n"
        error_msg += "\n".join(f"• {module}" for module in missing_modules) + "\n\n"
        error_msg += "SOLUTION:\n"
        error_msg += "pip install -r requirements.txt"
        
        messagebox.showerror("Missing Dependencies", error_msg)
        return False
    
    if errors:
        error_msg = "❌ DEPENDENCY ERRORS!\n\n"
        error_msg += "The following errors occurred:\n"
        error_msg += "\n".join(f"• {err}" for err in errors) + "\n\n"
        error_msg += "Try running: python fix_numpy.py"
        
        messagebox.showerror("Dependency Errors", error_msg)
        return False
    
    print("✅ All dependencies checked successfully!")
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
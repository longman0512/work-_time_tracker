#!/usr/bin/env python3
"""
Test runner for Work Time & Sleep Tracker
This script tests the core functionality without launching the GUI
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test if all modules can be imported"""
    print("Testing module imports...")
    
    try:
        from src.core.input_tracker import InputTracker
        print("✓ InputTracker imported successfully")
    except Exception as e:
        print(f"✗ Failed to import InputTracker: {e}")
        return False
    
    try:
        from src.core.sleep_detector import SleepDetector
        print("✓ SleepDetector imported successfully")
    except Exception as e:
        print(f"✗ Failed to import SleepDetector: {e}")
        return False
    
    try:
        from src.utils.settings_manager import SettingsManager
        print("✓ SettingsManager imported successfully")
    except Exception as e:
        print(f"✗ Failed to import SettingsManager: {e}")
        return False
    
    try:
        import tkinter as tk
        print("✓ Tkinter available")
    except Exception as e:
        print(f"✗ Failed to import tkinter: {e}")
        return False
    
    try:
        import cv2
        print("✓ OpenCV available")
    except Exception as e:
        print(f"✗ Failed to import OpenCV: {e}")
        return False
    
    try:
        import pygame
        print("✓ Pygame available")
    except Exception as e:
        print(f"✗ Failed to import Pygame: {e}")
        return False
    
    try:
        import matplotlib
        print("✓ Matplotlib available")
    except Exception as e:
        print(f"✗ Failed to import Matplotlib: {e}")
        return False
    
    return True

def test_settings():
    """Test settings manager functionality"""
    print("\nTesting settings manager...")
    
    try:
        from src.utils.settings_manager import SettingsManager
        
        # Create test directory and file
        os.makedirs("test_data", exist_ok=True)
        test_settings_file = "test_data/test_settings.json"
        
        # Clean up any existing file
        if os.path.exists(test_settings_file):
            os.remove(test_settings_file)
        
        settings = SettingsManager(test_settings_file)
        
        # Test getting values
        auto_start = settings.get('general.auto_start_tracking')
        print(f"✓ Read auto_start_tracking: {auto_start}")
        
        # Test setting values
        result = settings.set('test.value', 123)
        if result:
            print("✓ Settings saved successfully")
        else:
            print("✗ Failed to save settings")
            return False
        
        # Test reading back
        value = settings.get('test.value')
        if value == 123:
            print(f"✓ Read back test value: {value}")
        else:
            print(f"✗ Expected 123, got {value}")
            return False
        
        # Cleanup
        if os.path.exists(test_settings_file):
            os.remove(test_settings_file)
        if os.path.exists("test_data"):
            os.rmdir("test_data")
        
    except Exception as e:
        print(f"✗ Settings test failed: {e}")
        # Print more detailed error
        import traceback
        traceback.print_exc()
        return False
    
    return True

def test_sound_generation():
    """Test alert sound generation"""
    print("\nTesting sound generation...")
    
    try:
        from src.core.sleep_detector import SleepDetector
        
        detector = SleepDetector()
        detector.generate_default_sounds()
        
        # Check if sounds were created
        sound_files = os.listdir("assets/sounds")
        expected_sounds = ["gentle_bell.wav", "soft_chime.wav", "morning_alarm.wav", 
                          "desk_buzzer.wav", "wake_up_tone.wav"]
        
        for sound in expected_sounds:
            if sound in sound_files:
                print(f"✓ Generated {sound}")
            else:
                print(f"✗ Missing {sound}")
                return False
        
    except Exception as e:
        print(f"✗ Sound generation test failed: {e}")
        return False
    
    return True

def test_database():
    """Test database functionality"""
    print("\nTesting database...")
    
    try:
        from src.core.input_tracker import InputTracker
        
        # Create test directory
        os.makedirs("test_data", exist_ok=True)
        test_db_file = "test_data/test_tracker.db"
        
        # Clean up any existing file
        if os.path.exists(test_db_file):
            os.remove(test_db_file)
        
        tracker = InputTracker(test_db_file)
        
        # Test database creation
        if os.path.exists(test_db_file):
            print("✓ Database created successfully")
        else:
            print("✗ Database not created")
            return False
        
        # Test tracking session
        tracker.start_tracking()
        import time
        time.sleep(2)  # Small delay for simulation
        tracker.stop_tracking()
        
        # Check if session was recorded
        stats = tracker.get_today_stats()
        if stats['session_count'] > 0:
            print(f"✓ Session recorded: {stats['session_count']} sessions")
            print(f"✓ Activities recorded: {stats['total_activities']}")
        else:
            print("✗ No sessions recorded")
            return False
        
        # Cleanup
        if os.path.exists(test_db_file):
            os.remove(test_db_file)
        if os.path.exists("test_data"):
            os.rmdir("test_data")
        
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        # Print more detailed error
        import traceback
        traceback.print_exc()
        return False
    
    return True

def main():
    """Run all tests"""
    print("=== Work Time & Sleep Tracker - Component Test ===\n")
    
    # Create necessary directories
    os.makedirs("data", exist_ok=True)
    os.makedirs("assets/sounds", exist_ok=True)
    
    # Run tests
    tests = [
        test_imports,
        test_settings,
        test_sound_generation,
        test_database,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} failed with exception: {e}")
    
    # Summary
    print(f"\n=== Test Summary ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The application is ready to use.")
        print("\nTo run the full application:")
        print("python main.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
import json
import os
from datetime import datetime

class SettingsManager:
    def __init__(self, settings_file="data/settings.json"):
        self.settings_file = settings_file
        self.default_settings = {
            "general": {
                "auto_start_tracking": False,
                "minimize_to_tray": True,
                "start_with_windows": False
            },
            "time_tracking": {
                "idle_timeout": 300,  # 5 minutes in seconds
                "auto_pause_on_idle": True,
                "track_mouse_movement": True,
                "track_keyboard": True,
                "track_mouse_clicks": True,
                "track_mouse_scroll": True
            },
            "sleep_detection": {
                "enabled": True,
                "sleep_threshold": 5.0,  # seconds
                "camera_index": 0,
                "detection_sensitivity": "medium",  # low, medium, high
                "auto_start_monitoring": False
            },
            "alerts": {
                "sound_enabled": True,
                "alert_sound": "alert_1",
                "alert_volume": 0.7,
                "alert_repeat": True,
                "alert_repeat_interval": 30,  # seconds
                "visual_alerts": True,
                "flash_window": True
            },
            "ui": {
                "theme": "light",  # light, dark
                "window_position": {"x": 100, "y": 100},
                "window_size": {"width": 800, "height": 600},
                "show_statistics": True,
                "refresh_interval": 1  # seconds
            },
            "data": {
                "database_path": "data/work_tracker.db",
                "auto_backup": True,
                "backup_interval": 24,  # hours
                "max_backup_files": 7,
                "export_format": "csv"  # csv, json, excel
            }
        }
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(settings_file), exist_ok=True)
        
        # Load settings
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load settings from file or create default"""
        # Ensure settings directory exists
        settings_dir = os.path.dirname(self.settings_file)
        if settings_dir:
            os.makedirs(settings_dir, exist_ok=True)
            
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded_settings = json.load(f)
                
                # Merge with default settings to handle new additions
                settings = self.default_settings.copy()
                self.deep_update(settings, loaded_settings)
                return settings
                
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self.default_settings.copy()
        else:
            self.save_settings(self.default_settings)
            return self.default_settings.copy()
    
    def deep_update(self, target, source):
        """Deep update target dict with source dict"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self.deep_update(target[key], value)
            else:
                target[key] = value
    
    def save_settings(self, settings=None):
        """Save settings to file"""
        if settings is None:
            settings = self.settings
            
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get(self, key_path, default=None):
        """Get setting value using dot notation (e.g., 'alerts.volume')"""
        keys = key_path.split('.')
        value = self.settings
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path, value):
        """Set setting value using dot notation"""
        keys = key_path.split('.')
        settings = self.settings
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in settings:
                settings[key] = {}
            settings = settings[key]
        
        # Set the final value
        settings[keys[-1]] = value
        return self.save_settings()
    
    def get_section(self, section_name):
        """Get entire settings section"""
        return self.settings.get(section_name, {})
    
    def set_section(self, section_name, section_data):
        """Set entire settings section"""
        self.settings[section_name] = section_data
        return self.save_settings()
    
    def reset_to_defaults(self, section=None):
        """Reset settings to defaults"""
        if section:
            if section in self.default_settings:
                self.settings[section] = self.default_settings[section].copy()
        else:
            self.settings = self.default_settings.copy()
        
        return self.save_settings()
    
    def export_settings(self, export_path):
        """Export settings to specified file"""
        try:
            with open(export_path, 'w') as f:
                json.dump(self.settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error exporting settings: {e}")
            return False
    
    def import_settings(self, import_path):
        """Import settings from specified file"""
        try:
            with open(import_path, 'r') as f:
                imported_settings = json.load(f)
            
            self.deep_update(self.settings, imported_settings)
            return self.save_settings()
        except Exception as e:
            print(f"Error importing settings: {e}")
            return False
    
    def validate_settings(self):
        """Validate and correct settings values"""
        corrections = []
        
        # Validate sleep threshold
        sleep_threshold = self.get('sleep_detection.sleep_threshold')
        if not isinstance(sleep_threshold, (int, float)) or sleep_threshold < 1:
            self.set('sleep_detection.sleep_threshold', 5.0)
            corrections.append('sleep_threshold')
        
        # Validate alert volume
        alert_volume = self.get('alerts.alert_volume')
        if not isinstance(alert_volume, (int, float)) or not (0 <= alert_volume <= 1):
            self.set('alerts.alert_volume', 0.7)
            corrections.append('alert_volume')
        
        # Validate idle timeout
        idle_timeout = self.get('time_tracking.idle_timeout')
        if not isinstance(idle_timeout, (int, float)) or idle_timeout < 10:
            self.set('time_tracking.idle_timeout', 300)
            corrections.append('idle_timeout')
        
        return corrections
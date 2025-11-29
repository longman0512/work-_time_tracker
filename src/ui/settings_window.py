import tkinter as tk
from tkinter import ttk, messagebox, Scale, HORIZONTAL
import threading

class SettingsWindow:
    def __init__(self, parent, settings_manager, sleep_detector):
        self.settings = settings_manager
        self.sleep_detector = sleep_detector
        
        # Create settings window
        self.window = tk.Toplevel(parent)
        self.window.title("Settings")
        self.window.geometry("600x500")
        self.window.resizable(False, False)
        
        # Make window modal
        self.window.transient(parent)
        self.window.grab_set()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_general_tab()
        self.create_tracking_tab()
        self.create_sleep_tab()
        self.create_alerts_tab()
        
        # Create buttons
        self.create_buttons()
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the settings window on screen"""
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.window.winfo_screenheight() // 2) - (500 // 2)
        self.window.geometry(f"600x500+{x}+{y}")
    
    def create_general_tab(self):
        """Create general settings tab"""
        self.general_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.general_frame, text="General")
        
        # Auto start tracking
        self.auto_start_var = tk.BooleanVar(value=self.settings.get('general.auto_start_tracking', False))
        ttk.Checkbutton(self.general_frame, text="Start tracking automatically on launch", 
                       variable=self.auto_start_var).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        # Minimize to tray
        self.minimize_tray_var = tk.BooleanVar(value=self.settings.get('general.minimize_to_tray', True))
        ttk.Checkbutton(self.general_frame, text="Minimize to system tray", 
                       variable=self.minimize_tray_var).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        
        # Start with Windows
        self.start_windows_var = tk.BooleanVar(value=self.settings.get('general.start_with_windows', False))
        ttk.Checkbutton(self.general_frame, text="Start with Windows", 
                       variable=self.start_windows_var).grid(row=2, column=0, sticky="w", padx=10, pady=5)
        
        # UI Theme
        ttk.Label(self.general_frame, text="UI Theme:").grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.theme_var = tk.StringVar(value=self.settings.get('ui.theme', 'light'))
        theme_combo = ttk.Combobox(self.general_frame, textvariable=self.theme_var, 
                                   values=['light', 'dark'], state='readonly', width=15)
        theme_combo.grid(row=3, column=1, sticky="w", padx=5, pady=5)
    
    def create_tracking_tab(self):
        """Create time tracking settings tab"""
        self.tracking_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tracking_frame, text="Time Tracking")
        
        # Idle timeout
        ttk.Label(self.tracking_frame, text="Idle Timeout (minutes):").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.idle_timeout_var = tk.IntVar(value=self.settings.get('time_tracking.idle_timeout', 300) // 60)
        idle_spinbox = ttk.Spinbox(self.tracking_frame, from_=1, to=60, textvariable=self.idle_timeout_var, width=10)
        idle_spinbox.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Auto pause on idle
        self.auto_pause_var = tk.BooleanVar(value=self.settings.get('time_tracking.auto_pause_on_idle', True))
        ttk.Checkbutton(self.tracking_frame, text="Auto-pause tracking when idle", 
                       variable=self.auto_pause_var).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        
        # Tracking options
        ttk.Label(self.tracking_frame, text="Track:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        
        options_frame = ttk.Frame(self.tracking_frame)
        options_frame.grid(row=2, column=1, sticky="w", padx=5, pady=10)
        
        self.track_mouse_var = tk.BooleanVar(value=self.settings.get('time_tracking.track_mouse_movement', True))
        ttk.Checkbutton(options_frame, text="Mouse movement", variable=self.track_mouse_var).pack(anchor="w")
        
        self.track_clicks_var = tk.BooleanVar(value=self.settings.get('time_tracking.track_mouse_clicks', True))
        ttk.Checkbutton(options_frame, text="Mouse clicks", variable=self.track_clicks_var).pack(anchor="w")
        
        self.track_scroll_var = tk.BooleanVar(value=self.settings.get('time_tracking.track_mouse_scroll', True))
        ttk.Checkbutton(options_frame, text="Mouse scroll", variable=self.track_scroll_var).pack(anchor="w")
        
        self.track_keyboard_var = tk.BooleanVar(value=self.settings.get('time_tracking.track_keyboard', True))
        ttk.Checkbutton(options_frame, text="Keyboard input", variable=self.track_keyboard_var).pack(anchor="w")
    
    def create_sleep_tab(self):
        """Create sleep detection settings tab"""
        self.sleep_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sleep_frame, text="Sleep Detection")
        
        # Enable sleep detection
        self.sleep_enabled_var = tk.BooleanVar(value=self.settings.get('sleep_detection.enabled', True))
        ttk.Checkbutton(self.sleep_frame, text="Enable sleep detection", 
                       variable=self.sleep_enabled_var).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        # Sleep threshold
        ttk.Label(self.sleep_frame, text="Sleep Threshold (seconds):").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.sleep_threshold_var = tk.DoubleVar(value=self.settings.get('sleep_detection.sleep_threshold', 5.0))
        threshold_spinbox = ttk.Spinbox(self.sleep_frame, from_=1.0, to=60.0, increment=0.5, 
                                       textvariable=self.sleep_threshold_var, width=10)
        threshold_spinbox.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        # Detection sensitivity
        ttk.Label(self.sleep_frame, text="Detection Sensitivity:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.sensitivity_var = tk.StringVar(value=self.settings.get('sleep_detection.detection_sensitivity', 'medium'))
        sensitivity_combo = ttk.Combobox(self.sleep_frame, textvariable=self.sensitivity_var, 
                                        values=['low', 'medium', 'high'], state='readonly', width=15)
        sensitivity_combo.grid(row=2, column=1, sticky="w", padx=5, pady=5)
        
        # Auto start monitoring
        self.auto_monitor_var = tk.BooleanVar(value=self.settings.get('sleep_detection.auto_start_monitoring', False))
        ttk.Checkbutton(self.sleep_frame, text="Auto-start sleep monitoring", 
                       variable=self.auto_monitor_var).grid(row=3, column=0, sticky="w", padx=10, pady=5)
        
        # Camera selection
        ttk.Label(self.sleep_frame, text="Camera Index:").grid(row=4, column=0, sticky="w", padx=10, pady=5)
        self.camera_index_var = tk.IntVar(value=self.settings.get('sleep_detection.camera_index', 0))
        camera_spinbox = ttk.Spinbox(self.sleep_frame, from_=0, to=5, textvariable=self.camera_index_var, width=10)
        camera_spinbox.grid(row=4, column=1, sticky="w", padx=5, pady=5)
        
        # Test camera button
        ttk.Button(self.sleep_frame, text="Test Camera", 
                  command=self.test_camera).grid(row=5, column=0, columnspan=2, pady=10)
    
    def create_alerts_tab(self):
        """Create alerts settings tab"""
        self.alerts_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.alerts_frame, text="Alerts")
        
        # Enable sound alerts
        self.sound_enabled_var = tk.BooleanVar(value=self.settings.get('alerts.sound_enabled', True))
        ttk.Checkbutton(self.alerts_frame, text="Enable sound alerts", 
                       variable=self.sound_enabled_var).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        # Alert sound selection
        ttk.Label(self.alerts_frame, text="Alert Sound:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        
        sounds = self.sleep_detector.get_available_sounds()
        self.alert_sound_var = tk.StringVar(value=self.settings.get('alerts.alert_sound', 'alert_1'))
        sound_combo = ttk.Combobox(self.alerts_frame, textvariable=self.alert_sound_var, 
                                  values=sounds, state='readonly', width=20)
        sound_combo.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        # Test sound button
        ttk.Button(self.alerts_frame, text="Test Sound", 
                  command=self.test_sound).grid(row=1, column=2, padx=5, pady=5)
        
        # Volume control
        ttk.Label(self.alerts_frame, text="Alert Volume:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        
        volume_frame = ttk.Frame(self.alerts_frame)
        volume_frame.grid(row=2, column=1, columnspan=2, sticky="w", padx=5, pady=5)
        
        self.alert_volume_var = tk.DoubleVar(value=self.settings.get('alerts.alert_volume', 0.7))
        self.volume_scale = Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1, 
                                 orient=HORIZONTAL, variable=self.alert_volume_var, 
                                 length=200, showvalue=True)
        self.volume_scale.pack(side="left")
        
        self.volume_label = ttk.Label(volume_frame, text="70%")
        self.volume_label.pack(side="left", padx=5)
        
        # Update volume label when scale changes
        self.alert_volume_var.trace('w', self.update_volume_label)
        
        # Repeat alerts
        self.repeat_alerts_var = tk.BooleanVar(value=self.settings.get('alerts.alert_repeat', True))
        ttk.Checkbutton(self.alerts_frame, text="Repeat alerts if sleep continues", 
                       variable=self.repeat_alerts_var).grid(row=3, column=0, sticky="w", padx=10, pady=5)
        
        # Repeat interval
        ttk.Label(self.alerts_frame, text="Repeat Interval (seconds):").grid(row=4, column=0, sticky="w", padx=10, pady=5)
        self.repeat_interval_var = tk.IntVar(value=self.settings.get('alerts.alert_repeat_interval', 30))
        repeat_spinbox = ttk.Spinbox(self.alerts_frame, from_=10, to=300, textvariable=self.repeat_interval_var, width=10)
        repeat_spinbox.grid(row=4, column=1, sticky="w", padx=5, pady=5)
        
        # Visual alerts
        self.visual_alerts_var = tk.BooleanVar(value=self.settings.get('alerts.visual_alerts', True))
        ttk.Checkbutton(self.alerts_frame, text="Show visual alerts", 
                       variable=self.visual_alerts_var).grid(row=5, column=0, sticky="w", padx=10, pady=5)
        
        self.flash_window_var = tk.BooleanVar(value=self.settings.get('alerts.flash_window', True))
        ttk.Checkbutton(self.alerts_frame, text="Flash window on alert", 
                       variable=self.flash_window_var).grid(row=6, column=0, sticky="w", padx=10, pady=5)
    
    def update_volume_label(self, *args):
        """Update volume percentage label"""
        volume = self.alert_volume_var.get()
        self.volume_label.config(text=f"{int(volume * 100)}%")
    
    def create_buttons(self):
        """Create dialog buttons"""
        button_frame = ttk.Frame(self.window)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side="right", padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.window.destroy).pack(side="right", padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", command=self.reset_to_defaults).pack(side="left", padx=5)
    
    def save_settings(self):
        """Save all settings"""
        try:
            # General settings
            self.settings.set('general.auto_start_tracking', self.auto_start_var.get())
            self.settings.set('general.minimize_to_tray', self.minimize_tray_var.get())
            self.settings.set('general.start_with_windows', self.start_windows_var.get())
            self.settings.set('ui.theme', self.theme_var.get())
            
            # Time tracking settings
            self.settings.set('time_tracking.idle_timeout', self.idle_timeout_var.get() * 60)
            self.settings.set('time_tracking.auto_pause_on_idle', self.auto_pause_var.get())
            self.settings.set('time_tracking.track_mouse_movement', self.track_mouse_var.get())
            self.settings.set('time_tracking.track_mouse_clicks', self.track_clicks_var.get())
            self.settings.set('time_tracking.track_mouse_scroll', self.track_scroll_var.get())
            self.settings.set('time_tracking.track_keyboard', self.track_keyboard_var.get())
            
            # Sleep detection settings
            self.settings.set('sleep_detection.enabled', self.sleep_enabled_var.get())
            self.settings.set('sleep_detection.sleep_threshold', self.sleep_threshold_var.get())
            self.settings.set('sleep_detection.detection_sensitivity', self.sensitivity_var.get())
            self.settings.set('sleep_detection.auto_start_monitoring', self.auto_monitor_var.get())
            self.settings.set('sleep_detection.camera_index', self.camera_index_var.get())
            
            # Alerts settings
            self.settings.set('alerts.sound_enabled', self.sound_enabled_var.get())
            self.settings.set('alerts.alert_sound', self.alert_sound_var.get())
            self.settings.set('alerts.alert_volume', self.alert_volume_var.get())
            self.settings.set('alerts.alert_repeat', self.repeat_alerts_var.get())
            self.settings.set('alerts.alert_repeat_interval', self.repeat_interval_var.get())
            self.settings.set('alerts.visual_alerts', self.visual_alerts_var.get())
            self.settings.set('alerts.flash_window', self.flash_window_var.get())
            
            # Apply settings to running components
            if self.sleep_detector:
                self.sleep_detector.set_sleep_threshold(self.sleep_threshold_var.get())
                self.sleep_detector.set_alert_sound(self.alert_sound_var.get())
                self.sleep_detector.set_alert_volume(self.alert_volume_var.get())
            
            messagebox.showinfo("Success", "Settings saved successfully!")
            self.window.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")
    
    def reset_to_defaults(self):
        """Reset settings to defaults"""
        if messagebox.askyesno("Confirm", "Reset all settings to default values?"):
            if self.settings.reset_to_defaults():
                self.window.destroy()
                SettingsWindow(self.window.master, self.settings, self.sleep_detector)
    
    def test_sound(self):
        """Test the selected alert sound"""
        try:
            sound_name = self.alert_sound_var.get()
            volume = self.alert_volume_var.get()
            
            # Temporarily set volume and test
            original_volume = self.sleep_detector.alert_volume
            self.sleep_detector.set_alert_volume(volume)
            
            if self.sleep_detector.test_alert_sound(sound_name):
                messagebox.showinfo("Test", "Sound played successfully!")
            else:
                messagebox.showerror("Test", "Failed to play sound!")
            
            # Restore original volume
            self.sleep_detector.set_alert_volume(original_volume)
            
        except Exception as e:
            messagebox.showerror("Test", f"Error testing sound: {e}")
    
    def test_camera(self):
        """Test camera access"""
        try:
            import cv2
            
            camera_index = self.camera_index_var.get()
            camera = cv2.VideoCapture(camera_index)
            
            if camera.isOpened():
                ret, frame = camera.read()
                if ret:
                    messagebox.showinfo("Camera Test", f"Camera {camera_index} is working correctly!")
                else:
                    messagebox.showerror("Camera Test", f"Camera {camera_index} opened but failed to capture frame!")
                camera.release()
            else:
                messagebox.showerror("Camera Test", f"Cannot access camera {camera_index}!")
                
        except Exception as e:
            messagebox.showerror("Camera Test", f"Error testing camera: {e}")
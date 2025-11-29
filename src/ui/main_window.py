import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime, timedelta
from ..core.input_tracker import InputTracker
from ..core.sleep_detector import SleepDetector
from ..utils.settings_manager import SettingsManager

class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Work Time & Sleep Tracker")
        self.root.geometry("900x700")
        
        # Initialize components
        self.settings = SettingsManager()
        self.input_tracker = InputTracker()
        self.sleep_detector = SleepDetector()
        
        # State variables
        self.is_tracking = False
        self.is_monitoring = False
        self.last_update = time.time()
        
        # Setup callbacks
        self.setup_callbacks()
        
        # Generate default sounds if needed
        self.sleep_detector.generate_default_sounds()
        
        # Create UI
        self.create_widgets()
        self.setup_layout()
        
        # Start update loop
        self.update_display()
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_callbacks(self):
        """Setup callbacks for input tracker and sleep detector"""
        self.input_tracker.add_activity_callback(self.on_activity)
        self.sleep_detector.add_sleep_callback(self.on_sleep_event)
    
    def on_activity(self, activity_type, timestamp):
        """Handle activity events"""
        self.root.after(0, self.update_activity_display)
    
    def on_sleep_event(self, event_type, timestamp):
        """Handle sleep detection events"""
        if event_type == "sleep_detected":
            self.root.after(0, self.show_sleep_alert)
        elif event_type == "eyes_opened":
            self.root.after(0, self.hide_sleep_alert)
    
    def create_widgets(self):
        """Create all UI widgets"""
        # Main container
        self.main_frame = ttk.Frame(self.root, padding="10")
        
        # Status Section
        self.status_frame = ttk.LabelFrame(self.main_frame, text="Status", padding="10")
        
        self.tracking_status_var = tk.StringVar(value="Not Tracking")
        self.monitoring_status_var = tk.StringVar(value="Not Monitoring")
        self.last_activity_var = tk.StringVar(value="No activity yet")
        self.current_session_var = tk.StringVar(value="00:00:00")
        
        ttk.Label(self.status_frame, text="Tracking:").grid(row=0, column=0, sticky="w", padx=5)
        ttk.Label(self.status_frame, textvariable=self.tracking_status_var).grid(row=0, column=1, sticky="w", padx=5)
        
        ttk.Label(self.status_frame, text="Sleep Monitor:").grid(row=1, column=0, sticky="w", padx=5)
        ttk.Label(self.status_frame, textvariable=self.monitoring_status_var).grid(row=1, column=1, sticky="w", padx=5)
        
        ttk.Label(self.status_frame, text="Last Activity:").grid(row=2, column=0, sticky="w", padx=5)
        ttk.Label(self.status_frame, textvariable=self.last_activity_var).grid(row=2, column=1, sticky="w", padx=5)
        
        ttk.Label(self.status_frame, text="Current Session:").grid(row=3, column=0, sticky="w", padx=5)
        ttk.Label(self.status_frame, textvariable=self.current_session_var, font=("Arial", 12, "bold")).grid(row=3, column=1, sticky="w", padx=5)
        
        # Control Buttons
        self.control_frame = ttk.LabelFrame(self.main_frame, text="Controls", padding="10")
        
        self.track_button = ttk.Button(self.control_frame, text="Start Tracking", command=self.toggle_tracking)
        self.monitor_button = ttk.Button(self.control_frame, text="Start Sleep Monitor", command=self.toggle_monitoring)
        self.settings_button = ttk.Button(self.control_frame, text="Settings", command=self.open_settings)
        self.stats_button = ttk.Button(self.control_frame, text="Statistics", command=self.show_statistics)
        
        self.track_button.grid(row=0, column=0, padx=5, pady=5)
        self.monitor_button.grid(row=0, column=1, padx=5, pady=5)
        self.settings_button.grid(row=1, column=0, padx=5, pady=5)
        self.stats_button.grid(row=1, column=1, padx=5, pady=5)
        
        # Today's Statistics
        self.stats_frame = ttk.LabelFrame(self.main_frame, text="Today's Statistics", padding="10")
        
        self.total_time_var = tk.StringVar(value="00:00:00")
        self.activity_count_var = tk.StringVar(value="0")
        self.session_count_var = tk.StringVar(value="0")
        
        ttk.Label(self.stats_frame, text="Total Work Time:").grid(row=0, column=0, sticky="w", padx=5)
        ttk.Label(self.stats_frame, textvariable=self.total_time_var, font=("Arial", 11, "bold")).grid(row=0, column=1, sticky="w", padx=5)
        
        ttk.Label(self.stats_frame, text="Total Activities:").grid(row=1, column=0, sticky="w", padx=5)
        ttk.Label(self.stats_frame, textvariable=self.activity_count_var).grid(row=1, column=1, sticky="w", padx=5)
        
        ttk.Label(self.stats_frame, text="Sessions:").grid(row=2, column=0, sticky="w", padx=5)
        ttk.Label(self.stats_frame, textvariable=self.session_count_var).grid(row=2, column=1, sticky="w", padx=5)
        
        # Sleep Alert Frame (initially hidden)
        self.alert_frame = ttk.Frame(self.main_frame)
        self.alert_label = ttk.Label(self.alert_frame, text="⚠ SLEEP DETECTED! ⚠", 
                                     font=("Arial", 16, "bold"), foreground="red")
        self.alert_label.pack(pady=10)
    
    def setup_layout(self):
        """Setup the layout of widgets"""
        self.main_frame.pack(fill="both", expand=True)
        
        self.status_frame.pack(fill="x", pady=5)
        self.control_frame.pack(fill="x", pady=5)
        self.stats_frame.pack(fill="x", pady=5)
    
    def toggle_tracking(self):
        """Toggle time tracking on/off"""
        if self.is_tracking:
            self.stop_tracking()
        else:
            self.start_tracking()
    
    def start_tracking(self):
        """Start time tracking"""
        try:
            self.input_tracker.start_tracking()
            self.is_tracking = True
            self.track_button.config(text="Stop Tracking")
            self.tracking_status_var.set("Tracking")
            self.tracking_status_var.set("✓ Tracking")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start tracking: {e}")
    
    def stop_tracking(self):
        """Stop time tracking"""
        try:
            self.input_tracker.stop_tracking()
            self.is_tracking = False
            self.track_button.config(text="Start Tracking")
            self.tracking_status_var.set("Not Tracking")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop tracking: {e}")
    
    def toggle_monitoring(self):
        """Toggle sleep monitoring on/off"""
        if self.is_monitoring:
            self.stop_monitoring()
        else:
            self.start_monitoring()
    
    def start_monitoring(self):
        """Start sleep monitoring"""
        try:
            # Apply settings
            threshold = self.settings.get('sleep_detection.sleep_threshold', 5.0)
            self.sleep_detector.set_sleep_threshold(threshold)
            
            sound_name = self.settings.get('alerts.alert_sound', 'alert_1')
            self.sleep_detector.set_alert_sound(sound_name)
            
            volume = self.settings.get('alerts.alert_volume', 0.7)
            self.sleep_detector.set_alert_volume(volume)
            
            self.sleep_detector.start_monitoring()
            self.is_monitoring = True
            self.monitor_button.config(text="Stop Monitor")
            self.monitoring_status_var.set("✓ Monitoring")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start monitoring: {e}")
    
    def stop_monitoring(self):
        """Stop sleep monitoring"""
        try:
            self.sleep_detector.stop_monitoring()
            self.is_monitoring = False
            self.monitor_button.config(text="Start Sleep Monitor")
            self.monitoring_status_var.set("Not Monitoring")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop monitoring: {e}")
    
    def update_display(self):
        """Update display periodically"""
        if self.is_tracking:
            # Update session time
            inactive_time = self.input_tracker.get_inactive_time()
            session_time = datetime.now() - self.input_tracker.current_session_start
            self.current_session_var.set(str(session_time).split('.')[0])
            
            # Update last activity
            if inactive_time.total_seconds() < 60:
                self.last_activity_var.set(f"{int(inactive_time.total_seconds())} seconds ago")
            else:
                minutes = int(inactive_time.total_seconds() / 60)
                self.last_activity_var.set(f"{minutes} minutes ago")
        
        # Update today's stats
        stats = self.input_tracker.get_today_stats()
        self.total_time_var.set(str(stats['total_time']).split('.')[0])
        self.activity_count_var.set(str(stats['total_activities']))
        self.session_count_var.set(str(stats['session_count']))
        
        # Schedule next update
        self.root.after(1000, self.update_display)
    
    def update_activity_display(self):
        """Update activity display when activity occurs"""
        self.last_activity_var.set("Just now")
    
    def show_sleep_alert(self):
        """Show sleep alert notification"""
        self.alert_frame.pack(fill="x", pady=5)
        self.root.bell()  # System bell
        # Flash window
        self.root.attributes('-topmost', True)
        self.root.after(3000, self.hide_sleep_alert)
    
    def hide_sleep_alert(self):
        """Hide sleep alert notification"""
        self.alert_frame.pack_forget()
        self.root.attributes('-topmost', False)
    
    def open_settings(self):
        """Open settings window"""
        from .settings_window import SettingsWindow
        SettingsWindow(self.root, self.settings, self.sleep_detector)
    
    def show_statistics(self):
        """Show detailed statistics window"""
        from .statistics_window import StatisticsWindow
        StatisticsWindow(self.root, self.input_tracker, self.settings)
    
    def on_closing(self):
        """Handle window closing event"""
        if self.is_tracking or self.is_monitoring:
            if messagebox.askyesno("Confirm", "Tracking/Monitoring is still active. Stop and exit?"):
                self.stop_tracking()
                self.stop_monitoring()
                self.root.destroy()
        else:
            self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()
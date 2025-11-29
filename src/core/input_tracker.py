import time
import threading
from datetime import datetime, timedelta
import sqlite3
import json
import os

# Mock pynput for testing in environments without input access
try:
    from pynput import keyboard, mouse
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("Warning: pynput not available. Input tracking will be simulated.")

class InputTracker:
    def __init__(self, db_path="data/work_tracker.db"):
        self.db_path = db_path
        self.last_activity = datetime.now()
        self.total_work_time = timedelta(0)
        self.current_session_start = None
        self.is_tracking = False
        self.keyboard_listener = None
        self.mouse_listener = None
        self.activity_callbacks = []
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for storing work data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS work_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                duration_seconds INTEGER,
                activity_count INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                timestamp TEXT NOT NULL,
                activity_type TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES work_sessions (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def on_keyboard_activity(self, key):
        """Handle keyboard activity"""
        self.record_activity("keyboard")
        self.last_activity = datetime.now()
    
    def on_mouse_activity(self, x, y):
        """Handle mouse activity"""
        self.record_activity("mouse")
        self.last_activity = datetime.now()
    
    def record_activity(self, activity_type):
        """Record activity to database and notify callbacks"""
        if not self.is_tracking:
            return
            
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current session
            cursor.execute('SELECT id FROM work_sessions WHERE end_time IS NULL ORDER BY id DESC LIMIT 1')
            session = cursor.fetchone()
            
            if session:
                session_id = session[0]
                cursor.execute('''
                    INSERT INTO activity_log (session_id, timestamp, activity_type)
                    VALUES (?, ?, ?)
                ''', (session_id, datetime.now().isoformat(), activity_type))
                
                # Update activity count
                cursor.execute('''
                    UPDATE work_sessions 
                    SET activity_count = activity_count + 1 
                    WHERE id = ?
                ''', (session_id,))
                
                conn.commit()
            
            conn.close()
            
            # Notify callbacks
            for callback in self.activity_callbacks:
                callback(activity_type, self.last_activity)
                
        except Exception as e:
            print(f"Error recording activity: {e}")
    
    def start_tracking(self):
        """Start tracking keyboard and mouse activity"""
        if self.is_tracking:
            return
            
        self.is_tracking = True
        self.current_session_start = datetime.now()
        self.last_activity = datetime.now()
        
        # Start new session in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO work_sessions (start_time, activity_count)
            VALUES (?, 0)
        ''', (self.current_session_start.isoformat(),))
        conn.commit()
        conn.close()
        
        # Start listeners if pynput is available
        if PYNPUT_AVAILABLE:
            # Start keyboard listener
            self.keyboard_listener = keyboard.Listener(
                on_press=self.on_keyboard_activity
            )
            self.keyboard_listener.start()
            
            # Start mouse listener
            self.mouse_listener = mouse.Listener(
                on_move=self.on_mouse_activity,
                on_click=lambda x, y, button, pressed: self.record_activity("mouse_click") if pressed else None,
                on_scroll=lambda x, y, dx, dy: self.record_activity("mouse_scroll")
            )
            self.mouse_listener.start()
        else:
            # Start simulated activity thread
            self.simulation_thread = threading.Thread(target=self.simulate_activity, daemon=True)
            self.simulation_thread.start()
    
    def simulate_activity(self):
        """Simulate activity for testing when pynput is not available"""
        import random
        
        while self.is_tracking:
            # Simulate random activity every 5-15 seconds
            time.sleep(random.uniform(5, 15))
            
            if self.is_tracking:
                activity_types = ["keyboard", "mouse", "mouse_click", "mouse_scroll"]
                activity = random.choice(activity_types)
                self.record_activity(activity)
                self.last_activity = datetime.now()
    
    def stop_tracking(self):
        """Stop tracking and save session"""
        if not self.is_tracking:
            return
            
        self.is_tracking = False
        
        # Stop listeners
        if PYNPUT_AVAILABLE:
            if self.keyboard_listener:
                self.keyboard_listener.stop()
            if self.mouse_listener:
                self.mouse_listener.stop()
        
        # End current session in database
        if self.current_session_start:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            duration = (datetime.now() - self.current_session_start).total_seconds()
            
            cursor.execute('''
                UPDATE work_sessions 
                SET end_time = ?, duration_seconds = ?
                WHERE end_time IS NULL
            ''', (datetime.now().isoformat(), int(duration)))
            
            conn.commit()
            conn.close()
    
    def get_inactive_time(self):
        """Get time since last activity"""
        return datetime.now() - self.last_activity
    
    def get_today_stats(self):
        """Get today's work statistics"""
        today = datetime.now().date()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT SUM(duration_seconds), SUM(activity_count), COUNT(*)
            FROM work_sessions 
            WHERE date(start_time) = ?
        ''', (today.isoformat(),))
        
        result = cursor.fetchone()
        conn.close()
        
        total_seconds = result[0] or 0
        total_activities = result[1] or 0
        session_count = result[2] or 0
        
        return {
            'total_time': timedelta(seconds=total_seconds),
            'total_activities': total_activities,
            'session_count': session_count
        }
    
    def add_activity_callback(self, callback):
        """Add callback function for activity notifications"""
        self.activity_callbacks.append(callback)
    
    def remove_activity_callback(self, callback):
        """Remove activity callback"""
        if callback in self.activity_callbacks:
            self.activity_callbacks.remove(callback)
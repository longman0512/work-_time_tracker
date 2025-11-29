import cv2
import numpy as np
import threading
import time
from datetime import datetime
import pygame
import os

class SleepDetector:
    def __init__(self, alert_sound_dir="assets/sounds"):
        self.camera = None
        self.is_monitoring = False
        self.sleep_callbacks = []
        self.alert_sounds = {}
        self.current_alert_sound = "alert_1"
        self.alert_volume = 0.7
        self.sleep_threshold = 5.0  # seconds
        self.eye_closed_duration = 0
        self.last_eye_state = "open"
        
        # Load face and eye cascade classifiers
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Initialize pygame for sound
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"Warning: Could not initialize audio system: {e}")
        
        # Load alert sounds
        self.load_alert_sounds(alert_sound_dir)
    
    def load_alert_sounds(self, sound_dir):
        """Load default alert sounds"""
        os.makedirs(sound_dir, exist_ok=True)
        
        # Define default alert sounds (we'll create these files)
        default_sounds = {
            "alert_1": "gentle_bell.wav",
            "alert_2": "soft_chime.wav", 
            "alert_3": "morning_alarm.wav",
            "alert_4": "desk_buzzer.wav",
            "alert_5": "wake_up_tone.wav"
        }
        
        for alert_name, filename in default_sounds.items():
            sound_path = os.path.join(sound_dir, filename)
            if os.path.exists(sound_path):
                try:
                    self.alert_sounds[alert_name] = pygame.mixer.Sound(sound_path)
                except Exception as e:
                    print(f"Error loading sound {filename}: {e}")
                    # Create dummy sound object
                    self.alert_sounds[alert_name] = None
    
    def generate_default_sounds(self):
        """Generate default alert sounds programmatically"""
        try:
            import wave
            import numpy as np
            
            os.makedirs("assets/sounds", exist_ok=True)
            
            # Generate simple sine wave alerts
            sound_configs = {
                "gentle_bell.wav": {"frequency": 800, "duration": 0.5},
                "soft_chime.wav": {"frequency": 1200, "duration": 0.3},
                "morning_alarm.wav": {"frequency": 600, "duration": 1.0},
                "desk_buzzer.wav": {"frequency": 400, "duration": 0.7},
                "wake_up_tone.wav": {"frequency": 1000, "duration": 0.8}
            }
            
            sample_rate = 44100
            
            for filename, config in sound_configs.items():
                filepath = os.path.join("assets/sounds", filename)
                if not os.path.exists(filepath):
                    frequency = config["frequency"]
                    duration = config["duration"]
                    
                    # Generate sine wave
                    frames = int(duration * sample_rate)
                    arr = np.zeros((frames, 1), dtype=np.int16)
                    
                    for i in range(frames):
                        t = float(i) / sample_rate
                        arr[i] = int(32767 * np.sin(2 * np.pi * frequency * t))
                    
                    # Save as WAV file
                    with wave.open(filepath, 'w') as wav_file:
                        wav_file.setnchannels(1)
                        wav_file.setsampwidth(2)
                        wav_file.setframerate(sample_rate)
                        wav_file.writeframes(arr.tobytes())
            
            # Reload sounds after generating
            self.load_alert_sounds("assets/sounds")
            
        except Exception as e:
            print(f"Warning: Could not generate default sounds: {e}")
            # Create dummy sound files for testing
            os.makedirs("assets/sounds", exist_ok=True)
            for sound_name in ["gentle_bell.wav", "soft_chime.wav", "morning_alarm.wav", 
                              "desk_buzzer.wav", "wake_up_tone.wav"]:
                filepath = os.path.join("assets/sounds", sound_name)
                if not os.path.exists(filepath):
                    # Create empty placeholder file
                    with open(filepath, 'wb') as f:
                        f.write(b'')
    
    def detect_eyes(self, frame):
        """Detect if eyes are open or closed in a frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(face_roi)
            
            if len(eyes) >= 2:
                # Eyes detected (likely open)
                return True
            elif len(eyes) == 1:
                # One eye detected (might be partially closed)
                return "partial"
        
        # No eyes detected (likely closed or face not visible)
        return False
    
    def monitor_camera(self):
        """Main camera monitoring loop"""
        while self.is_monitoring:
            if self.camera is None or not self.camera.isOpened():
                try:
                    self.camera = cv2.VideoCapture(0)
                    if not self.camera.isOpened():
                        print("Cannot access camera")
                        time.sleep(2)
                        continue
                except Exception as e:
                    print(f"Camera error: {e}")
                    time.sleep(2)
                    continue
            
            ret, frame = self.camera.read()
            if not ret:
                time.sleep(0.1)
                continue
            
            # Detect eye state
            eye_state = self.detect_eyes(frame)
            
            current_time = time.time()
            
            if eye_state is True:
                # Eyes are open
                self.eye_closed_duration = 0
                if self.last_eye_state != "open":
                    self.last_eye_state = "open"
                    for callback in self.sleep_callbacks:
                        callback("eyes_opened", current_time)
                        
            elif eye_state == "partial":
                # Partially closed
                if self.last_eye_state == "open":
                    self.eye_closed_duration = current_time
                    self.last_eye_state = "partial"
                elif self.last_eye_state == "partial":
                    self.eye_closed_duration = current_time - self.eye_closed_duration
                    
            else:
                # Eyes are closed or face not detected
                if self.last_eye_state == "open":
                    self.eye_closed_duration = current_time
                    self.last_eye_state = "closed"
                elif self.last_eye_state == "closed":
                    self.eye_closed_duration = current_time - self.eye_closed_duration
                
                # Check if sleep threshold exceeded
                if self.eye_closed_duration >= self.sleep_threshold:
                    self.trigger_sleep_alert()
                    self.eye_closed_duration = 0  # Reset after alert
            
            time.sleep(0.1)  # Check 10 times per second
    
    def trigger_sleep_alert(self):
        """Trigger sleep alert sound and notifications"""
        try:
            # Play alert sound
            if self.current_alert_sound in self.alert_sounds:
                sound = self.alert_sounds[self.current_alert_sound]
                if sound is not None:
                    sound.set_volume(self.alert_volume)
                    sound.play()
                else:
                    print("Alert sound not available (no audio device)")
            
            # Notify callbacks
            for callback in self.sleep_callbacks:
                callback("sleep_detected", time.time())
                
        except Exception as e:
            print(f"Error triggering alert: {e}")
    
    def start_monitoring(self):
        """Start camera monitoring in separate thread"""
        if self.is_monitoring:
            return
            
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self.monitor_camera, daemon=True)
        self.monitoring_thread.start()
    
    def stop_monitoring(self):
        """Stop camera monitoring"""
        self.is_monitoring = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
    
    def set_alert_sound(self, sound_name):
        """Set the alert sound to use"""
        if sound_name in self.alert_sounds:
            self.current_alert_sound = sound_name
    
    def set_alert_volume(self, volume):
        """Set alert volume (0.0 to 1.0)"""
        self.alert_volume = max(0.0, min(1.0, volume))
    
    def set_sleep_threshold(self, seconds):
        """Set sleep detection threshold in seconds"""
        self.sleep_threshold = max(1.0, seconds)
    
    def get_available_sounds(self):
        """Get list of available alert sounds"""
        return list(self.alert_sounds.keys())
    
    def add_sleep_callback(self, callback):
        """Add callback for sleep detection events"""
        self.sleep_callbacks.append(callback)
    
    def remove_sleep_callback(self, callback):
        """Remove sleep callback"""
        if callback in self.sleep_callbacks:
            self.sleep_callbacks.remove(callback)
    
    def test_alert_sound(self, sound_name=None):
        """Test play an alert sound"""
        test_sound = sound_name or self.current_alert_sound
        
        if test_sound in self.alert_sounds:
            try:
                sound = self.alert_sounds[test_sound]
                if sound is not None:
                    sound.set_volume(self.alert_volume)
                    sound.play()
                    return True
                else:
                    print("Sound not available (no audio device)")
                    return False
            except Exception as e:
                print(f"Error playing test sound: {e}")
        
        return False
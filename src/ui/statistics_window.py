import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta
import sqlite3

class StatisticsWindow:
    def __init__(self, parent, input_tracker, settings_manager):
        self.input_tracker = input_tracker
        self.settings = settings_manager
        
        # Create statistics window
        self.window = tk.Toplevel(parent)
        self.window.title("Work Statistics")
        self.window.geometry("900x700")
        
        # Make window modal
        self.window.transient(parent)
        self.window.grab_set()
        
        # Create main frame
        self.main_frame = ttk.Frame(self.window, padding="10")
        self.main_frame.pack(fill="both", expand=True)
        
        # Create controls
        self.create_controls()
        
        # Create statistics display
        self.create_stats_display()
        
        # Create charts
        self.create_charts()
        
        # Load initial data
        self.load_statistics()
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the statistics window on screen"""
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.window.winfo_screenheight() // 2) - (700 // 2)
        self.window.geometry(f"900x700+{x}+{y}")
    
    def create_controls(self):
        """Create control buttons and date selection"""
        control_frame = ttk.Frame(self.main_frame)
        control_frame.pack(fill="x", pady=(0, 10))
        
        # Date range selection
        ttk.Label(control_frame, text="Period:").pack(side="left", padx=5)
        
        self.period_var = tk.StringVar(value="Today")
        period_combo = ttk.Combobox(control_frame, textvariable=self.period_var, 
                                   values=["Today", "This Week", "This Month", "Last 7 Days", "Last 30 Days", "Custom"],
                                   state='readonly', width=15)
        period_combo.pack(side="left", padx=5)
        period_combo.bind('<<ComboboxSelected>>', self.on_period_change)
        
        # Action buttons
        ttk.Button(control_frame, text="Refresh", command=self.load_statistics).pack(side="right", padx=5)
        ttk.Button(control_frame, text="Export Data", command=self.export_data).pack(side="right", padx=5)
        ttk.Button(control_frame, text="Clear History", command=self.clear_history).pack(side="right", padx=5)
    
    def create_stats_display(self):
        """Create statistics summary display"""
        # Summary frame
        summary_frame = ttk.LabelFrame(self.main_frame, text="Summary", padding="10")
        summary_frame.pack(fill="x", pady=5)
        
        # Create summary labels
        self.summary_vars = {
            'total_time': tk.StringVar(value="00:00:00"),
            'total_sessions': tk.StringVar(value="0"),
            'avg_session': tk.StringVar(value="00:00:00"),
            'total_activities': tk.StringVar(value="0"),
            'most_active_hour': tk.StringVar(value="N/A"),
            'productivity_score': tk.StringVar(value="0%")
        }
        
        # Create grid of summary items
        summary_items = [
            ("Total Work Time:", self.summary_vars['total_time']),
            ("Total Sessions:", self.summary_vars['total_sessions']),
            ("Average Session:", self.summary_vars['avg_session']),
            ("Total Activities:", self.summary_vars['total_activities']),
            ("Most Active Hour:", self.summary_vars['most_active_hour']),
            ("Productivity Score:", self.summary_vars['productivity_score'])
        ]
        
        for i, (label, var) in enumerate(summary_items):
            row = i // 3
            col = i % 3
            
            ttk.Label(summary_frame, text=label).grid(row=row*2, column=col, sticky="w", padx=10, pady=2)
            
            if "Score" in label or "Time" in label:
                ttk.Label(summary_frame, textvariable=var, font=("Arial", 11, "bold")).grid(row=row*2+1, column=col, sticky="w", padx=10, pady=2)
            else:
                ttk.Label(summary_frame, textvariable=var).grid(row=row*2+1, column=col, sticky="w", padx=10, pady=2)
    
    def create_charts(self):
        """Create charts frame"""
        # Charts frame
        charts_frame = ttk.LabelFrame(self.main_frame, text="Charts", padding="10")
        charts_frame.pack(fill="both", expand=True, pady=5)
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(10, 6), dpi=80)
        self.figure.patch.set_facecolor('#f0f0f0')
        
        # Create subplots
        self.ax1 = self.figure.add_subplot(221)
        self.ax2 = self.figure.add_subplot(222)
        self.ax3 = self.figure.add_subplot(223)
        self.ax4 = self.figure.add_subplot(224)
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.figure, charts_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Set initial titles
        self.ax1.set_title("Daily Work Hours")
        self.ax2.set_title("Activity Distribution")
        self.ax3.set_title("Hourly Activity Heatmap")
        self.ax4.set_title("Session Duration Distribution")
    
    def on_period_change(self, event=None):
        """Handle period selection change"""
        period = self.period_var.get()
        if period == "Custom":
            # TODO: Implement custom date range selection
            messagebox.showinfo("Info", "Custom date range selection coming soon!")
            self.period_var.set("Today")
        else:
            self.load_statistics()
    
    def get_date_range(self):
        """Get date range based on selected period"""
        period = self.period_var.get()
        today = datetime.now().date()
        
        if period == "Today":
            return today, today
        elif period == "This Week":
            week_start = today - timedelta(days=today.weekday())
            return week_start, today
        elif period == "This Month":
            month_start = today.replace(day=1)
            return month_start, today
        elif period == "Last 7 Days":
            return today - timedelta(days=6), today
        elif period == "Last 30 Days":
            return today - timedelta(days=29), today
        else:
            return today, today
    
    def load_statistics(self):
        """Load and display statistics"""
        try:
            start_date, end_date = self.get_date_range()
            
            # Get data from database
            conn = sqlite3.connect(self.input_tracker.db_path)
            cursor = conn.cursor()
            
            # Get work sessions
            cursor.execute('''
                SELECT start_time, end_time, duration_seconds, activity_count
                FROM work_sessions 
                WHERE date(start_time) >= ? AND date(start_time) <= ?
                ORDER BY start_time
            ''', (start_date.isoformat(), end_date.isoformat()))
            
            sessions = cursor.fetchall()
            
            # Get activity logs for hourly analysis
            cursor.execute('''
                SELECT timestamp, activity_type
                FROM activity_log
                WHERE date(timestamp) >= ? AND date(timestamp) <= ?
                ORDER BY timestamp
            ''', (start_date.isoformat(), end_date.isoformat()))
            
            activities = cursor.fetchall()
            
            conn.close()
            
            # Calculate statistics
            self.calculate_statistics(sessions, activities)
            
            # Update charts
            self.update_charts(sessions, activities, start_date, end_date)
            
            # Refresh canvas
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load statistics: {e}")
    
    def calculate_statistics(self, sessions, activities):
        """Calculate and display statistics"""
        if not sessions:
            # Set default values
            for var in self.summary_vars.values():
                var.set("N/A")
            return
        
        # Total work time
        total_seconds = sum(session[2] or 0 for session in sessions)
        total_time = timedelta(seconds=total_seconds)
        self.summary_vars['total_time'].set(str(total_time).split('.')[0])
        
        # Total sessions
        self.summary_vars['total_sessions'].set(str(len(sessions)))
        
        # Average session duration
        avg_seconds = total_seconds / len(sessions) if sessions else 0
        avg_time = timedelta(seconds=avg_seconds)
        self.summary_vars['avg_session'].set(str(avg_time).split('.')[0])
        
        # Total activities
        total_activities = sum(session[3] or 0 for session in sessions)
        self.summary_vars['total_activities'].set(str(total_activities))
        
        # Most active hour
        if activities:
            hour_counts = {}
            for timestamp, _ in activities:
                hour = datetime.fromisoformat(timestamp).hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
            
            if hour_counts:
                most_active_hour = max(hour_counts, key=hour_counts.get)
                self.summary_vars['most_active_hour'].set(f"{most_active_hour:02d}:00")
        
        # Productivity score (based on active time vs total time)
        if total_seconds > 0 and activities:
            active_hours = len(set(datetime.fromisoformat(activity[0]).hour for activity in activities))
            total_hours = (self.get_date_range()[1] - self.get_date_range()[0]).days + 1
            productivity = min(100, int((active_hours / (total_hours * 8)) * 100))
            self.summary_vars['productivity_score'].set(f"{productivity}%")
        else:
            self.summary_vars['productivity_score'].set("0%")
    
    def update_charts(self, sessions, activities, start_date, end_date):
        """Update charts with data"""
        # Clear all axes
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        # Chart 1: Daily Work Hours
        if sessions:
            daily_hours = {}
            for session in sessions:
                date = datetime.fromisoformat(session[0]).date()
                hours = (session[2] or 0) / 3600
                daily_hours[date] = daily_hours.get(date, 0) + hours
            
            dates = list(daily_hours.keys())
            hours = list(daily_hours.values())
            
            self.ax1.bar(range(len(dates)), hours, color='steelblue', alpha=0.7)
            self.ax1.set_title("Daily Work Hours")
            self.ax1.set_xlabel("Date")
            self.ax1.set_ylabel("Hours")
            self.ax1.set_xticks(range(len(dates)))
            self.ax1.set_xticklabels([d.strftime("%m/%d") for d in dates], rotation=45)
        
        # Chart 2: Activity Distribution
        if activities:
            activity_types = {}
            for _, activity_type in activities:
                activity_types[activity_type] = activity_types.get(activity_type, 0) + 1
            
            if activity_types:
                activities_list = list(activity_types.keys())
                counts = list(activity_types.values())
                
                colors = ['lightcoral', 'lightblue', 'lightgreen', 'gold']
                self.ax2.pie(counts, labels=activities_list, autopct='%1.1f%%', colors=colors[:len(activities_list)])
                self.ax2.set_title("Activity Distribution")
        
        # Chart 3: Hourly Activity Heatmap
        if activities:
            hourly_data = {}
            for timestamp, _ in activities:
                hour = datetime.fromisoformat(timestamp).hour
                day = datetime.fromisoformat(timestamp).strftime("%A")
                
                if day not in hourly_data:
                    hourly_data[day] = [0] * 24
                hourly_data[day][hour] += 1
            
            if hourly_data:
                # Create heatmap data
                days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                heatmap_data = []
                
                for day in days:
                    if day in hourly_data:
                        heatmap_data.append(hourly_data[day])
                    else:
                        heatmap_data.append([0] * 24)
                
                im = self.ax3.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
                self.ax3.set_title("Hourly Activity Heatmap")
                self.ax3.set_xlabel("Hour of Day")
                self.ax3.set_ylabel("Day of Week")
                self.ax3.set_xticks(range(0, 24, 2))
                self.ax3.set_yticks(range(len(days)))
                self.ax3.set_yticklabels(days)
        
        # Chart 4: Session Duration Distribution
        if sessions:
            durations = [(session[2] or 0) / 60 for session in sessions]  # Convert to minutes
            
            if durations:
                self.ax4.hist(durations, bins=20, color='lightgreen', alpha=0.7, edgecolor='black')
                self.ax4.set_title("Session Duration Distribution")
                self.ax4.set_xlabel("Duration (minutes)")
                self.ax4.set_ylabel("Frequency")
        
        # Adjust layout
        self.figure.tight_layout()
    
    def export_data(self):
        """Export statistics data"""
        # TODO: Implement data export functionality
        messagebox.showinfo("Info", "Data export functionality coming soon!")
    
    def clear_history(self):
        """Clear work history"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all work history? This cannot be undone!"):
            try:
                conn = sqlite3.connect(self.input_tracker.db_path)
                cursor = conn.cursor()
                
                cursor.execute("DELETE FROM activity_log")
                cursor.execute("DELETE FROM work_sessions")
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Success", "Work history cleared successfully!")
                self.load_statistics()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear history: {e}")
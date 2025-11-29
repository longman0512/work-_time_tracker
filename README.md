# Work Time & Sleep Tracker

A comprehensive desktop application for tracking work time and detecting sleep patterns using keyboard/mouse activity monitoring and camera-based sleep detection.

## Features

### 🎯 Core Features
- **Real-time Activity Tracking**: Monitors keyboard and mouse events to track work time
- **Camera-based Sleep Detection**: Uses your camera to detect when you fall asleep
- **Customizable Alerts**: 5 different alert sounds with adjustable volume
- **Comprehensive Statistics**: Detailed reports and visualizations
- **Offline Operation**: Works completely offline with local data storage

### ⚙️ Configuration Options
- Configurable sleep detection threshold
- Adjustable idle timeout settings
- Multiple alert sound options
- Volume control for alerts
- Customizable tracking preferences
- Camera selection and testing

### 📊 Statistics & Reporting
- Daily/weekly/monthly work time tracking
- Activity distribution charts
- Hourly activity heatmaps
- Session duration analysis
- Productivity scoring
- Data export capabilities

## Installation

### Prerequisites
- Python 3.7 or higher
- Camera (for sleep detection)
- Windows/macOS/Linux

### Setup Instructions

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd work_tracker
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Fix NumPy compatibility (if needed)**
   If you encounter NumPy 2.x compatibility errors:
   ```bash
   python fix_numpy.py
   ```
   
   Or manually fix with:
   ```bash
   pip uninstall numpy opencv-python matplotlib -y
   pip install --no-cache-dir numpy==1.24.4
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## Usage

### Getting Started

1. **Launch the application** by running `python main.py`
2. **Click "Start Tracking"** to begin monitoring your keyboard and mouse activity
3. **Click "Start Sleep Monitor"** to enable camera-based sleep detection
4. **Configure settings** by clicking the "Settings" button

### Main Interface

- **Status Panel**: Shows current tracking status, monitoring status, and session time
- **Control Buttons**: Start/stop tracking and monitoring
- **Today's Statistics**: Real-time display of work time and activity counts
- **Settings**: Configure all aspects of the application
- **Statistics**: View detailed reports and charts

### Settings Configuration

#### General Settings
- Auto-start tracking on launch
- Minimize to system tray
- Start with Windows
- UI theme selection

#### Time Tracking Settings
- Idle timeout configuration
- Auto-pause on idle
- Select which activities to track (mouse, keyboard, clicks, scroll)

#### Sleep Detection Settings
- Enable/disable sleep detection
- Sleep threshold (seconds before alert)
- Detection sensitivity
- Camera selection and testing

#### Alert Settings
- Enable/disable sound alerts
- Choose from 5 alert sounds
- Volume control
- Alert repeat options
- Visual alert preferences

### Statistics Window

The Statistics window provides comprehensive analysis of your work patterns:

- **Summary**: Total work time, sessions, average session, productivity score
- **Daily Work Hours**: Bar chart showing work time per day
- **Activity Distribution**: Pie chart of activity types
- **Hourly Heatmap**: Activity patterns throughout the day
- **Session Duration**: Distribution of work session lengths

## Technical Details

### Architecture

The application is built with a modular architecture:

```
work_tracker/
├── src/
│   ├── core/                 # Core functionality
│   │   ├── input_tracker.py  # Keyboard/mouse monitoring
│   │   └── sleep_detector.py # Camera-based detection
│   ├── ui/                   # User interface
│   │   ├── main_window.py    # Main application window
│   │   ├── settings_window.py # Settings configuration
│   │   └── statistics_window.py # Data visualization
│   └── utils/                # Utility modules
│       └── settings_manager.py # Configuration management
├── assets/sounds/            # Alert sound files
├── data/                     # Local database storage
└── main.py                   # Application entry point
```

### Data Storage

- **SQLite Database**: All work data stored locally in `data/work_tracker.db`
- **Settings**: Configuration saved in `data/settings.json`
- **No Internet Required**: Complete offline operation

### Privacy & Security

- **Local Storage Only**: No data sent to external servers
- **Camera Privacy**: Camera only used when sleep monitoring is active
- **Input Monitoring**: Keyboard/mouse events tracked locally for time calculation

## Troubleshooting

### Common Issues

1. **NumPy Compatibility Error** 
   ```
   A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x
   AttributeError: _ARRAY_API not found
   ```
   **This is the most common issue!** 
   
   **Automatic Solution:**
   ```bash
   python fix_numpy.py
   ```
   
   **Manual Solution:**
   ```bash
   pip uninstall numpy opencv-python matplotlib -y
   pip install --no-cache-dir numpy==1.24.4
   pip install -r requirements.txt
   ```
   
   **Complete Rebuild (if still failing):**
   ```bash
   # Delete and recreate virtual environment
   rmdir /s venv
   python -m venv venv
   venv\Scripts\activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. **Camera Not Working**
   - Check camera permissions in system settings
   - Test different camera indices in settings
   - Ensure camera is not being used by another application

3. **Input Monitoring Not Working**
   - Run as administrator (Windows)
   - Check accessibility/security settings
   - Restart the application
   - Note: pynput may require additional permissions on some systems

4. **Alert Sounds Not Playing**
   - Check system volume settings
   - Test different alert sounds in settings
   - Verify audio output device
   - Note: Audio may not work in headless environments

5. **High CPU Usage**
   - Reduce camera frame processing settings
   - Increase idle timeout
   - Disable unnecessary tracking features

6. **Module Import Errors**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt` again
   - Check Python version compatibility (3.7+)

### Performance Tips

- Use SSD for better database performance
- Keep camera drivers updated
- Regularly clean old data from statistics
- Adjust detection sensitivity for better accuracy

## Development

### Project Structure

- **Core Modules**: Handle the main functionality
- **UI Components**: Tkinter-based user interface
- **Utils**: Helper functions and settings management
- **Assets**: Sound files and resources

### Dependencies

- `pynput`: Input event monitoring
- `opencv-python`: Camera processing and face detection
- `pygame`: Sound playback
- `matplotlib`: Chart generation
- `tkinter`: GUI framework (built-in)
- `sqlite3`: Database storage (built-in)

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues, questions, or feature requests, please:
1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed information

---

**Note**: This application is designed for productivity and wellness tracking. Always take regular breaks and maintain a healthy work-life balance.
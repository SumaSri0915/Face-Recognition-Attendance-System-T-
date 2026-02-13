# Face Recognition Attendance System

A desktop-based attendance system using Python, OpenCV, and Face Recognition.

## Features
- **Real-time Detection**: Uses `face_recognition` (dlib) for high accuracy.
- **Automatic Attendance**: Marks attendance automatically when a known face is detected.
- **Manual Override**: "Mark Attendance" button for manual triggers.
- **User Registration**: Register new users directly through the UI.
- **Daily Reports**: Attendance is saved in CSV files named by date.
- **Modern UI**: Clean, tabbed interface built with Tkinter.

## Prerequisites
- Python 3.7+
- A working webcam
- Visual Studio C++ Build Tools (required for `dlib`/`face_recognition`)

## Setup
1. Install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Project Structure
- `main.py`: Entry point.
- `ui_app.py`: Tkinter UI and webcam logic.
- `face_handler.py`: Face encoding and recognition.
- `attendance_manager.py`: CSV logging and data management.
- `data/known_faces/`: Stores registered user images and encodings.
- `data/attendance/`: Stores daily attendance CSV records.

## Usage
1. **Attendance Tab**: View the live feed. Known users will have a box and name. Attendance is marked once per day automatically.
2. **Register Tab**: Enter a name and click "Capture & Register" while looking at the camera.
3. **Reports Tab**: View current day's attendance records.

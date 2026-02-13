import os
import pandas as pd
from datetime import datetime

class AttendanceManager:
    def __init__(self, base_path="data/attendance"):
        self.base_path = base_path
        if not os.path.exists(self.base_path):
            os.makedirs(self.base_path)

    def get_daily_filename(self):
        date_str = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.base_path, f"attendance_{date_str}.csv")

    def mark_attendance(self, name):
        filename = self.get_daily_filename()
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y-%m-%d")

        if not os.path.exists(filename):
            df = pd.DataFrame(columns=["Name", "Date", "Time"])
            df.to_csv(filename, index=False)
        
        df = pd.read_csv(filename)
        
        # Check if already marked today
        if name in df["Name"].values:
            return False, "Already Marked"
        
        new_entry = pd.DataFrame([[name, date_str, time_str]], columns=["Name", "Date", "Time"])
        df = pd.concat([df, new_entry], ignore_index=True)
        df.to_csv(filename, index=False)
        return True, "Attendance Marked"

    def get_attendance_report(self, date_str=None):
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        filename = os.path.join(self.base_path, f"attendance_{date_str}.csv")
        if os.path.exists(filename):
            return pd.read_csv(filename)
        return pd.DataFrame(columns=["Name", "Date", "Time"])

    def list_all_reports(self):
        files = [f for f in os.listdir(self.base_path) if f.startswith("attendance_") and f.endswith(".csv")]
        return sorted(files, reverse=True)

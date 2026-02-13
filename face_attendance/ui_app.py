import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import cv2
from PIL import Image, ImageTk
from face_handler import FaceHandler
from attendance_manager import AttendanceManager
import threading
import time

class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Recognition Attendance System")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f2f5")

        # Initialize Managers
        self.face_handler = FaceHandler()
        self.attendance_manager = AttendanceManager()

        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.current_frame = None
        self.running = True

        # UI Components
        self.setup_ui()
        
        # Start Video Thread
        self.update_video()

    def setup_ui(self):
        # Professional Styling
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background="#f0f2f5", borderwidth=0)
        style.configure("TNotebook.Tab", padding=[20, 10], font=('Helvetica', 10, 'bold'))
        
        # Main Tab Control
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        # Tab 1: Attendance
        self.attendance_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_tab, text="Attendance")
        self.setup_attendance_tab()

        # Tab 2: Register
        self.register_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.register_tab, text="Register")
        self.setup_register_tab()

        # Tab 3: Report
        self.report_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.report_tab, text="Reports")
        self.setup_report_tab()

    def setup_attendance_tab(self):
        # Left Side: Video Feed
        self.video_container = tk.Frame(self.attendance_tab, bg="black", width=640, height=480)
        self.video_container.pack(side="left", padx=20, pady=20, expand=True)
        
        self.video_label = tk.Label(self.video_container)
        self.video_label.pack()

        # Right Side: Controls
        self.side_panel = tk.Frame(self.attendance_tab, bg="#f0f2f5")
        self.side_panel.pack(side="right", fill="y", padx=20, pady=20)

        self.status_title = tk.Label(self.side_panel, text="System Status", font=("Helvetica", 14, "bold"), bg="#f0f2f5")
        self.status_title.pack(pady=(0, 10))

        self.status_label = tk.Label(self.side_panel, text="Initializing...", font=("Helvetica", 12), fg="blue", bg="#f0f2f5")
        self.status_label.pack(pady=10)

        self.mark_btn = tk.Button(self.side_panel, text="Mark Attendance", command=self.manual_mark, 
                                 font=("Helvetica", 12, "bold"), bg="#4CAF50", fg="white", 
                                 padx=20, pady=10, relief="flat", cursor="hand2")
        self.mark_btn.pack(pady=20)

        self.last_detected_label = tk.Label(self.side_panel, text="Last Detected: None", font=("Helvetica", 10), bg="#f0f2f5")
        self.last_detected_label.pack(pady=10)

    def setup_register_tab(self):
        container = tk.Frame(self.register_tab, bg="#f0f2f5")
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="Register New User", font=("Helvetica", 18, "bold"), bg="#f0f2f5").pack(pady=20)
        
        tk.Label(container, text="Enter Name:", font=("Helvetica", 12), bg="#f0f2f5").pack(pady=5)
        self.name_entry = tk.Entry(container, font=("Helvetica", 14), width=30)
        self.name_entry.pack(pady=10)

        self.reg_btn = tk.Button(container, text="Capture & Register", command=self.register_user,
                                font=("Helvetica", 12, "bold"), bg="#2196F3", fg="white",
                                padx=20, pady=10, relief="flat", cursor="hand2")
        self.reg_btn.pack(pady=20)
        
        self.reg_status = tk.Label(container, text="", font=("Helvetica", 10), bg="#f0f2f5")
        self.reg_status.pack()

    def setup_report_tab(self):
        # Refresh Button
        self.report_controls = tk.Frame(self.report_tab, bg="#f0f2f5")
        self.report_controls.pack(fill="x", padx=20, pady=10)

        tk.Button(self.report_controls, text="Refresh Report", command=self.load_report,
                  bg="#9C27B0", fg="white", padx=10).pack(side="left")

        # Treeview for Data
        self.tree_frame = tk.Frame(self.report_tab)
        self.tree_frame.pack(expand=True, fill="both", padx=20, pady=10)

        self.tree = ttk.Treeview(self.tree_frame, columns=("Name", "Date", "Time"), show="headings")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Time", text="Time")
        
        self.scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        self.tree.pack(side="left", expand=True, fill="both")
        self.scrollbar.pack(side="right", fill="y")

        self.load_report()

    def update_video(self):
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = frame.copy()
            # Process frame for recognition
            face_locations, face_names = self.face_handler.recognize_faces(frame)
            
            for (top, right, bottom, left), name in zip(face_locations, face_names):
                # Draw box
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                # Draw label
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
                
                # Auto Mark if known
                if name != "Unknown":
                    success, msg = self.attendance_manager.mark_attendance(name)
                    if success:
                        self.status_label.config(text=f"Marked: {name}", fg="green")
                        self.last_detected_label.config(text=f"Last Detected: {name}")
                        # Auto-refresh report if on report tab
                        if self.notebook.index(self.notebook.select()) == 2:
                            self.load_report()
                else:
                    self.status_label.config(text="Unknown Face Detected", fg="red")

            # Convert to displayable format
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)

        if self.running:
            self.root.after(10, self.update_video)

    def manual_mark(self):
        # Try to mark the first recognized face
        if self.current_frame is not None:
            _, names = self.face_handler.recognize_faces(self.current_frame)
            if names and names[0] != "Unknown":
                success, msg = self.attendance_manager.mark_attendance(names[0])
                messagebox.showinfo("Status", f"{names[0]}: {msg}")
            else:
                messagebox.showwarning("Warning", "No registered face detected to mark!")

    def register_user(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a name!")
            return

        if self.current_frame is not None:
            # Check if face is present
            face_locations, _ = self.face_handler.recognize_faces(self.current_frame)
            if not face_locations:
                messagebox.showerror("Error", "No face detected in the frame. Please look at the camera.")
                return
            
            success = self.face_handler.register_new_face(self.current_frame, name)
            if success:
                messagebox.showinfo("Success", f"User {name} registered successfully!")
                self.name_entry.delete(0, tk.END)
                self.reg_status.config(text=f"Registered: {name}", fg="green")
            else:
                messagebox.showerror("Error", "Failed to register. Try again.")

    def load_report(self):
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        df = self.attendance_manager.get_attendance_report()
        for _, row in df.iterrows():
            self.tree.insert("", "end", values=(row["Name"], row["Date"], row["Time"]))

    def on_closing(self):
        self.running = False
        self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

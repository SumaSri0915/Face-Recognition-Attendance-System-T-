import face_recognition
import cv2
import os
import numpy as np
import pickle

class FaceHandler:
    def __init__(self, known_faces_dir="data/known_faces"):
        self.known_faces_dir = known_faces_dir
        self.known_face_encodings = []
        self.known_face_names = []
        self.encodings_file = os.path.join(self.known_faces_dir, "encodings.pickle")
        
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            
        self.load_known_faces()

    def load_known_faces(self):
        """Load face encodings from pickle file if it exists, otherwise scan images."""
        if os.path.exists(self.encodings_file):
            try:
                with open(self.encodings_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data["encodings"]
                    self.known_face_names = data["names"]
                print(f"Loaded {len(self.known_face_names)} faces from cache.")
            except Exception as e:
                print(f"Error loading cache: {e}")
                self.refresh_known_faces()
        else:
            self.refresh_known_faces()

    def refresh_known_faces(self):
        """Scan known_faces directory for images and encode them."""
        self.known_face_encodings = []
        self.known_face_names = []
        
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            
        for filename in os.listdir(self.known_faces_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                path = os.path.join(self.known_faces_dir, filename)
                name = os.path.splitext(filename)[0]
                
                try:
                    image = face_recognition.load_image_file(path)
                    encodings = face_recognition.face_encodings(image)
                    if encodings:
                        self.known_face_encodings.append(encodings[0])
                        self.known_face_names.append(name)
                except Exception as e:
                    print(f"Error processing {filename}: {e}")
        
        # Cache the encodings
        with open(self.encodings_file, 'wb') as f:
            pickle.dump({"encodings": self.known_face_encodings, "names": self.known_face_names}, f)
        print(f"Encoded {len(self.known_face_names)} faces and saved to cache.")

    def register_new_face(self, frame, name):
        """Save a new face image and its encoding."""
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            
        # Save image
        image_path = os.path.join(self.known_faces_dir, f"{name}.jpg")
        cv2.imwrite(image_path, frame)
        
        # Update encodings
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Use a higher number of jitters for better accuracy if needed, but 1 is fine for registration
        encodings = face_recognition.face_encodings(rgb_frame)
        
        if encodings:
            self.known_face_encodings.append(encodings[0])
            self.known_face_names.append(name)
            
            # Update cache
            with open(self.encodings_file, 'wb') as f:
                pickle.dump({"encodings": self.known_face_encodings, "names": self.known_face_names}, f)
            return True
        return False

    def recognize_faces(self, frame):
        """Recognize faces in the given frame."""
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
            name = "Unknown"
            
            if self.known_face_encodings:
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
            
            face_names.append(name)
            
        # Scale back up face locations
        face_locations = [(top * 4, right * 4, bottom * 4, left * 4) for (top, right, bottom, left) in face_locations]
        
        return face_locations, face_names

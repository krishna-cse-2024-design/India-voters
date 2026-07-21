# Third-party: cv2 (opencv-python), face_recognition, numpy
# Built-in: os

import os
try:
    import face_recognition
    import cv2
    import numpy as np
    FACE_LIB_AVAILABLE = True
except ImportError:
    FACE_LIB_AVAILABLE = False
    print("Warning: face_recognition or opencv not installed. Run pip install -r requirements.txt")

def capture_face_encoding_from_camera(save_path="data/faces/temp.jpg"):
    """Capture from webcam - for registration"""
    if not FACE_LIB_AVAILABLE:
        return None
    cap = cv2.VideoCapture(0)
    print("Press SPACE to capture face, ESC to cancel")
    while True:
        ret, frame = cap.read()
        cv2.imshow("Register Face - Press SPACE", frame)
        k = cv2.waitKey(1)
        if k % 256 == 27: # ESC
            break
        elif k % 256 == 32: # SPACE
            cv2.imwrite(save_path, frame)
            break
    cap.release()
    cv2.destroyAllWindows()
    return extract_encoding(save_path)

def extract_encoding(image_path):
    if not FACE_LIB_AVAILABLE:
        return None
    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)
    if len(encodings) == 0:
        print("No face found in image!")
        return None
    return encodings[0]

def save_encoding(encoding, voter_id):
    # Save as .npy file
    path = f"data/faces/{voter_id}.npy"
    np.save(path, encoding)
    return path

def verify_face(voter_id, live_image_path="data/faces/live.jpg", threshold=0.6):
    """Compare live face with stored face"""
    if not FACE_LIB_AVAILABLE:
        return False
    stored_path = f"data/faces/{voter_id}.npy"
    if not os.path.exists(stored_path):
        print("No registered face found for this voter")
        return False
    
    stored_encoding = np.load(stored_path)
    
    # If live_image_path is from camera capture, use it. For demo we capture now:
    if not os.path.exists(live_image_path):
        print("Capturing live face...")
        cap = cv2.VideoCapture(0)
        print("Look at camera... Press SPACE")
        while True:
            ret, frame = cap.read()
            cv2.imshow("Verify Face", frame)
            if cv2.waitKey(1) % 256 == 32:
                cv2.imwrite(live_image_path, frame)
                break
        cap.release()
        cv2.destroyAllWindows()
    
    live_encoding = extract_encoding(live_image_path)
    if live_encoding is None:
        return False
    
    # Compare
    distance = face_recognition.face_distance([stored_encoding], live_encoding)[0]
    print(f"Face match distance: {distance} (lower is better, < {threshold} is pass)")
    return distance < threshold

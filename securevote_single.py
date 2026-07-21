
"""
SecureVote India - ALL IN ONE FILE
Fingerprint + Face Recognition to stop fake votes

Modules:
BUILT-IN: os, json, hashlib, datetime, shutil
THIRD-PARTY: opencv-python (cv2), numpy, face-recognition, Pillow (PIL) -> pip install -r requirements.txt

Run: python securevote_single.py
"""

import os
import json
import hashlib
from datetime import datetime
import shutil

# Try loading third-party libs
try:
    import cv2
    import numpy as np
    import face_recognition
    from PIL import Image
    LIBS_OK = True
except ImportError as e:
    LIBS_OK = False
    print(f"[Warning] Missing lib: {e}")
    print("Run: pip install opencv-python numpy face-recognition Pillow")

DB_FILE = "voters_db.json"
FACE_DIR = "data/faces"
FP_DIR = "data/fingerprints"

os.makedirs(FACE_DIR, exist_ok=True)
os.makedirs(FP_DIR, exist_ok=True)

# ========= DATABASE =========
def load_db():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, 'w') as f:
        json.dump(db, f, indent=4)

def add_voter(voter_id, name, face_file, fp_hash):
    db = load_db()
    if voter_id in db:
        print(f"Voter {voter_id} already exists!")
        return False
    db[voter_id] = {
        "name": name,
        "face_file": face_file,
        "fingerprint_hash": fp_hash,
        "has_voted": False,
        "registered_at": datetime.now().isoformat()
    }
    save_db(db)
    return True

def mark_voted(voter_id):
    db = load_db()
    db[voter_id]["has_voted"] = True
    db[voter_id]["voted_at"] = datetime.now().isoformat()
    save_db(db)

# ========= FACE AUTH =========
def extract_encoding(image_path):
    if not LIBS_OK: return None
    image = face_recognition.load_image_file(image_path)
    encs = face_recognition.face_encodings(image)
    if not encs:
        print("No face found!")
        return None
    return encs[0]

def save_encoding(encoding, voter_id):
    path = f"{FACE_DIR}/{voter_id}.npy"
    np.save(path, encoding)
    return path

def capture_from_camera(save_path):
    if not LIBS_OK: return None
    cap = cv2.VideoCapture(0)
    print("Camera ON - Press SPACE to capture, ESC to cancel")
    while True:
        ret, frame = cap.read()
        cv2.imshow("Press SPACE to capture", frame)
        k = cv2.waitKey(1)
        if k % 256 == 27: break
        elif k % 256 == 32:
            cv2.imwrite(save_path, frame)
            break
    cap.release()
    cv2.destroyAllWindows()
    return save_path

def verify_face(voter_id, live_path="data/faces/live.jpg", threshold=0.6):
    if not LIBS_OK: return False
    stored_path = f"{FACE_DIR}/{voter_id}.npy"
    if not os.path.exists(stored_path):
        print("No face registered")
        return False
    if not os.path.exists(live_path):
        print("Capturing live face...")
        capture_from_camera(live_path)
    stored = np.load(stored_path)
    live_enc = extract_encoding(live_path)
    if live_enc is None: return False
    dist = face_recognition.face_distance([stored], live_enc)[0]
    print(f"Face distance: {dist:.3f} ( < {threshold} = PASS )")
    return dist < threshold

# ========= FINGERPRINT AUTH =========
def register_fingerprint(img_path, voter_id):
    if not os.path.exists(img_path):
        print("Fingerprint image not found")
        return None
    dest = f"{FP_DIR}/{voter_id}.png"
    img = Image.open(img_path).convert('L').resize((200,200))
    img.save(dest)
    with open(dest, 'rb') as f:
        f_hash = hashlib.sha256(f.read()).hexdigest()
    return dest, f_hash

def verify_fingerprint(voter_id, live_path, threshold=10):
    stored_path = f"{FP_DIR}/{voter_id}.png"
    if not os.path.exists(stored_path) or not os.path.exists(live_path):
        print("Fingerprint file missing")
        return False
    img1 = np.array(Image.open(stored_path).convert('L').resize((200,200)), dtype=np.int16)
    img2 = np.array(Image.open(live_path).convert('L').resize((200,200)), dtype=np.int16)
    diff = np.mean(np.abs(img1 - img2))
    print(f"Fingerprint diff: {diff:.2f} ( < {threshold} = PASS )")
    return diff < threshold

# ========= REGISTRATION =========
def register_new_voter():
    print("\n=== VOTER REGISTRATION ===")
    voter_id = input("Enter Voter ID: ").strip()
    name = input("Enter Full Name: ").strip()
    face_input = input("Face photo path OR type 'camera': ").strip()
    fp_input = input("Fingerprint image path (any fingerprint image for demo): ").strip()

    # Face
    if face_input.lower() == 'camera':
        temp = f"{FACE_DIR}/{voter_id}_temp.jpg"
        capture_from_camera(temp)
        enc = extract_encoding(temp)
    else:
        if not os.path.exists(face_input):
            print("Face file not found!")
            return
        enc = extract_encoding(face_input)
        shutil.copy(face_input, f"{FACE_DIR}/{voter_id}_original.jpg")
    
    if enc is None:
        print("Face registration failed")
        return
    face_file = save_encoding(enc, voter_id)

    # Fingerprint
    fp_res = register_fingerprint(fp_input, voter_id)
    if not fp_res:
        print("Fingerprint failed")
        return
    fp_path, fp_hash = fp_res

    if add_voter(voter_id, name, face_file, fp_hash):
        print(f"\n[SUCCESS] {name} registered!")

# ========= VOTING =========
def vote():
    print("\n=== VOTING TERMINAL ===")
    voter_id = input("Enter Voter ID: ").strip()
    db = load_db()
    if voter_id not in db:
        print("Voter not found! Register first.")
        return
    voter = db[voter_id]
    print(f"Welcome {voter['name']}")
    if voter['has_voted']:
        print("ALREADY VOTED! Fake vote blocked.")
        return

    print("\nStep 1: Fingerprint")
    live_fp = input("Enter LIVE fingerprint image path: ").strip()
    if not verify_fingerprint(voter_id, live_fp):
        print("Fingerprint FAILED - Vote denied")
        return
    print("Fingerprint PASSED ✓")

    print("\nStep 2: Face")
    live_face = input("Enter LIVE face path or press Enter for webcam: ").strip()
    if live_face == "":
        live_face = "data/faces/live.jpg"
    if not verify_face(voter_id, live_face):
        print("Face FAILED - Vote denied")
        return
    print("Face PASSED ✓")

    print("\nBoth PASSED. You can vote.")
    print("1. Party A  2. Party B  3. Party C  4. NOTA")
    choice = input("Your choice (1-4): ").strip()
    mark_voted(voter_id)
    print(f"Vote for {choice} recorded! Thank you {voter['name']} - One Person One Vote secured.")

# ========= MAIN MENU =========
if __name__ == "__main__":
    while True:
        print("""
==========================================
  SecureVote India - Single File Edition
  Ink -> Biometric (Face + Fingerprint)
==========================================
1. Register Voter
2. Vote
3. Exit
""")
        ch = input("Choose: ").strip()
        if ch == '1': register_new_voter()
        elif ch == '2': vote()
        elif ch == '3': break

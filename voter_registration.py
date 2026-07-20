# Main registration script
# Built-in: os, shutil
# Third-party: uses face_auth, fingerprint_auth

import os
import shutil
from database import add_voter
from face_auth import extract_encoding, save_encoding
from fingerprint_auth import register_fingerprint

def register_new_voter():
    print("=== SecureVote - Voter Registration ===")
    voter_id = input("Enter Voter ID (e.g., Aadhaar last 4 + name): ").strip()
    name = input("Enter Full Name: ").strip()
    face_image_path = input("Enter path to face photo (or type 'camera' to use webcam): ").strip()
    fp_image_path = input("Enter path to fingerprint image (for demo, use any fingerprint photo): ").strip()

    # 1. Face handling
    if face_image_path.lower() == 'camera':
        from face_auth import capture_face_encoding_from_camera
        encoding = capture_face_encoding_from_camera(f"data/faces/{voter_id}_temp.jpg")
        if encoding is None:
            print("Face registration failed")
            return
        face_file = save_encoding(encoding, voter_id)
    else:
        if not os.path.exists(face_image_path):
            print("Face image file not found!")
            return
        encoding = extract_encoding(face_image_path)
        if encoding is None:
            print("No face found in image, try another photo")
            return
        face_file = save_encoding(encoding, voter_id)
        # Also copy original for record
        shutil.copy(face_image_path, f"data/faces/{voter_id}_original.jpg")
    
    # 2. Fingerprint handling
    fp_result = register_fingerprint(fp_image_path, voter_id)
    if fp_result is None:
        print("Fingerprint registration failed")
        return
    fp_path, fp_hash = fp_result

    # 3. Save to DB
    success = add_voter(voter_id, name, face_file, fp_hash)
    if success:
        print(f"
[SUCCESS] Voter {name} ({voter_id}) registered successfully!")
        print(f"Face data: {face_file}")
        print(f"Fingerprint data: {fp_path}")

if __name__ == "__main__":
    register_new_voter()

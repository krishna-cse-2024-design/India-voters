"""
SecureVote India - Simple Biometric Voting System
To reduce fake votes using Fingerprint + Face Recognition

How to run:
1. pip install -r requirements.txt
2. python voter_registration.py  -> Register voters
3. python voting.py              -> Vote on election day
"""
import os

print("""
==========================================
  SecureVote India - Anti Fake Vote System
==========================================
Modules used:
BUILT-IN (Python comes with them):
 - os, json, hashlib, datetime, pathlib, shutil

THIRD-PARTY (need pip install):
 - opencv-python (cv2) -> camera & image processing
 - numpy -> numbers & face encodings storage
 - face-recognition -> real face matching (uses dlib)
 - Pillow (PIL) -> fingerprint image handling

For REAL fingerprint hardware, also need:
 - pyfingerprint or mantrahub library for Mantra/R305 sensors
""")

while True:
    print("
1. Register New Voter")
    print("2. Start Voting")
    print("3. Exit")
    ch = input("Choose: ").strip()
    if ch == '1':
        import voter_registration
        voter_registration.register_new_voter()
    elif ch == '2':
        import voting
        voting.vote()
    elif ch == '3':
        break

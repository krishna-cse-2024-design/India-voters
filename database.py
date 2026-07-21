# Built-in modules: json, os, hashlib, datetime
import json
import os
import hashlib
from datetime import datetime

DB_FILE = "voters_db.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, 'w') as f:
        json.dump(db, f, indent=4)

def hash_fingerprint(image_path):
    # Simple hash for demo. Real system would use minutiae extractor.
    # Built-in: hashlib
    with open(image_path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

def add_voter(voter_id, name, face_encoding_file, fingerprint_hash):
    db = load_db()
    if voter_id in db:
        print(f"Voter {voter_id} already exists!")
        return False
    db[voter_id] = {
        "name": name,
        "face_file": face_encoding_file,
        "fingerprint_hash": fingerprint_hash,
        "has_voted": False,
        "registered_at": datetime.now().isoformat()
    }
    save_db(db)
    return True

def mark_voted(voter_id):
    db = load_db()
    if voter_id in db:
        db[voter_id]["has_voted"] = True
        db[voter_id]["voted_at"] = datetime.now().isoformat()
        save_db(db)

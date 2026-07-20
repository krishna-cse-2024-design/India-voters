# Voting day script
# Built-in: json
# Third-party: face_auth, fingerprint_auth

from database import load_db, mark_voted
from face_auth import verify_face
from fingerprint_auth import verify_fingerprint

def vote():
    print("=== SecureVote - Voting Terminal ===")
    voter_id = input("Enter your Voter ID: ").strip()
    
    db = load_db()
    if voter_id not in db:
        print("Voter ID not found! Please register first.")
        return
    
    voter = db[voter_id]
    print(f"Welcome, {voter['name']}")
    
    if voter['has_voted']:
        print("ALERT: You have already voted! Fake/repeat vote blocked.")
        return
    
    print("
Step 1: Fingerprint Verification")
    live_fp_path = input("Enter path to LIVE fingerprint scan image (demo) or press Enter to skip to camera logic: ").strip()
    if live_fp_path == "":
        live_fp_path = input("For demo, enter path of same fingerprint image again: ").strip()
    
    if not verify_fingerprint(voter_id, live_fp_path):
        print("Fingerprint verification FAILED. Vote denied.")
        return
    print("Fingerprint PASSED ✓")
    
    print("
Step 2: Face Verification")
    live_face_path = input("Enter path to LIVE face photo (or press Enter to use webcam): ").strip()
    if live_face_path == "":
        live_face_path = "data/faces/live.jpg"
    
    if not verify_face(voter_id, live_face_path):
        print("Face verification FAILED. Vote denied.")
        return
    print("Face PASSED ✓")
    
    print("
Both checks PASSED. You can now vote.")
    print("Candidates: 1. Party A  2. Party B  3. Party C  4. NOTA")
    choice = input("Enter your choice (1-4): ").strip()
    
    # In real system, save vote to secure blockchain / EVM
    mark_voted(voter_id)
    print(f"
Thank you {voter['name']}, your vote for {choice} has been recorded securely!")
    print("Ink is not needed. Biometric ensures one person = one vote.")

if __name__ == "__main__":
    vote()

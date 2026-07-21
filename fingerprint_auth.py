# Third-party: Pillow (PIL), numpy
# Built-in: hashlib, os
# NOTE: Real fingerprint needs hardware like R305 sensor or Mantra device.
# Here we simulate with fingerprint IMAGE matching + hash check.

import hashlib
import os
from PIL import Image
import numpy as np

def register_fingerprint(image_path, voter_id):
    """
    For real hardware: replace this with sensor capture code
    e.g., from pyfingerprint library
    """
    if not os.path.exists(image_path):
        print(f"Fingerprint image not found: {image_path}")
        return None
    
    dest = f"data/fingerprints/{voter_id}.png"
    # Copy and normalize
    img = Image.open(image_path).convert('L').resize((200, 200))
    img.save(dest)
    
    # Create hash for quick check
    with open(dest, 'rb') as f:
        f_hash = hashlib.sha256(f.read()).hexdigest()
    return dest, f_hash

def verify_fingerprint(voter_id, live_image_path, threshold=10):
    """
    Simple image difference check.
    Real project: Use minutiae matching library.
    """
    stored_path = f"data/fingerprints/{voter_id}.png"
    if not os.path.exists(stored_path):
        print("No fingerprint registered for this voter")
        return False
    if not os.path.exists(live_image_path):
        print(f"Live fingerprint image not found: {live_image_path}")
        return False
    
    try:
        img1 = np.array(Image.open(stored_path).convert('L').resize((200,200)), dtype=np.int16)
        img2 = np.array(Image.open(live_image_path).convert('L').resize((200,200)), dtype=np.int16)
        diff = np.mean(np.abs(img1 - img2))
        print(f"Fingerprint difference score: {diff} (lower is better, < {threshold} is pass)")
        return diff < threshold
    except Exception as e:
        print(f"Error in fingerprint verification: {e}")
        return False

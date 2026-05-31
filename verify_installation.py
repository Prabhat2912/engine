"""
Quick verification script to test all imports
"""

print("Testing imports for Behavioral Analysis Service...")
print("=" * 60)

try:
    print("✓ Flask...", end=" ")
    from flask import Flask
    from flask_cors import CORS
    print("OK")
    
    print("✓ OpenCV...", end=" ")
    import cv2
    print(f"OK (v{cv2.__version__})")
    
    print("✓ TensorFlow...", end=" ")
    import tensorflow as tf
    print(f"OK (v{tf.__version__})")
    
    print("✓ DeepFace...", end=" ")
    from deepface import DeepFace
    print("OK")
    
    print("✓ FER...", end=" ")
    from fer import FER
    print("OK")
    
    print("✓ Librosa...", end=" ")
    import librosa
    print(f"OK (v{librosa.__version__})")
    
    print("✓ Parselmouth...", end=" ")
    import parselmouth
    print("OK")
    
    print("✓ MoviePy...", end=" ")
    from moviepy.editor import VideoFileClip
    print("OK")
    
    print("✓ NumPy...", end=" ")
    import numpy as np
    print(f"OK (v{np.__version__})")
    
    print("✓ Requests...", end=" ")
    import requests
    print("OK")
    
    print("=" * 60)
    print("✓ All dependencies loaded successfully!")
    print("=" * 60)
    print("\nYou can now start the service with:")
    print('  python app.py')
    
except ImportError as e:
    print(f"\n✗ Import failed: {e}")
    print("\nPlease check if all packages are installed correctly.")

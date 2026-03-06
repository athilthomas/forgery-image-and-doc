#!/usr/bin/env python3
"""Test prediction pipeline"""
import sys
sys.path.insert(0, '.')

from forgery_detection_app.models import ModelManager
from forgery_detection_app.model.predict import predict_image
import os

manager = ModelManager()
manager.load()

print("="*80)
print("TESTING PREDICTION PIPELINE")
print("="*80)
print(f"✓ Manager loaded: {manager.is_loaded()}, model type: {type(manager.get_model()).__name__}")

# Find test image
test_images_dir = "data/test_images"
if os.path.exists(test_images_dir):
    files = [f for f in os.listdir(test_images_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
    if files:
        test_image = os.path.join(test_images_dir, files[0])
        print(f"✓ Testing image: {files[0]}")
        print("="*80)
        print()
        
        result = predict_image(test_image, manager.get_model())
        print()
        print("="*80)
        print(f"FINAL RESULT: {result}")
        print("="*80)
        
        if isinstance(result, dict) and 'error' not in result:
            label = result.get('label', 'UNKNOWN')
            conf = result.get('confidence', 0)
            print(f"✓ SUCCESS: {label} (confidence: {conf:.6f})")
        else:
            print(f"✗ ERROR: {result}")

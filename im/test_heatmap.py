#!/usr/bin/env python3
"""Test heatmap generation"""
import sys
sys.path.insert(0, '.')
from forgery_detection_app.models import ModelManager
from forgery_detection_app.model.predict import predict_image
import os

manager = ModelManager()
manager.load()

print("=" * 80)
print("TESTING HEATMAP GENERATION")
print("=" * 80)

# Find test image
test_images_dir = "data/test_images"
if os.path.exists(test_images_dir):
    files = [f for f in os.listdir(test_images_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
    if files:
        test_image = os.path.join(test_images_dir, files[0])
        print(f"✓ Testing image: {files[0]}")
        print("=" * 80)
        
        # Test with heatmap enabled
        result = predict_image(test_image, manager.get_model(), generate_heatmap=True)
        
        print()
        print("=" * 80)
        print(f"RESULT: {result}")
        print("=" * 80)
        
        if isinstance(result, dict):
            label = result.get('label', 'N/A')
            conf = result.get('confidence', 0)
            heatmap = result.get('heatmap_path', 'None')
            print(f"✓ Label: {label}")
            print(f"✓ Confidence: {conf:.4f}")
            print(f"✓ Heatmap: {heatmap}")
            if heatmap and heatmap != 'None':
                print(f"✓ SUCCESS: Heatmap generated!")
            else:
                print(f"✗ WARNING: No heatmap generated")

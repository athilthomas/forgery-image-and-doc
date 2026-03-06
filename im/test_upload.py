#!/usr/bin/env python3
"""Test Flask file upload endpoint"""
import requests
import os

# Test with an image from test_images
test_image_dir = "data/test_images"
if os.path.exists(test_image_dir):
    test_files = [f for f in os.listdir(test_image_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    if test_files:
        test_image = os.path.join(test_image_dir, test_files[0])
        
        print("="*80)
        print("TESTING FLASK /DETECT-IMAGE ENDPOINT")
        print("="*80)
        print(f"✓ Test image: {test_files[0]}")
        
        try:
            with open(test_image, 'rb') as f:
                files = {'image': f}
                response = requests.post('http://127.0.0.1:5000/detect-image', files=files, timeout=10)
            
            print(f"✓ Response status: {response.status_code}")
            print(f"✓ Response type: {response.headers.get('content-type', 'unknown')}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✓ SUCCESS: {result}")
                if 'prediction' in result:
                    print(f"   Label: {result['prediction'].get('label', 'N/A')}")
                    print(f"   Confidence: {result['prediction'].get('confidence', 'N/A')}")
            else:
                print(f"✗ Error: {response.text}")
                
        except Exception as e:
            print(f"✗ Error: {e}")
    else:
        print("No test images found in data/test_images/")
else:
    print("data/test_images/ directory not found")

print("="*80)

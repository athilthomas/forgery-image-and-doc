#!/usr/bin/env python3
"""Test heatmap in web response"""
import requests
import os

test_image_dir = "data/test_images"
if os.path.exists(test_image_dir):
    files = [f for f in os.listdir(test_image_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
    if files:
        test_image = os.path.join(test_image_dir, files[0])
        
        print("=" * 80)
        print("TESTING HEATMAP IN WEB RESPONSE")
        print("=" * 80)
        
        with open(test_image, 'rb') as f:
            # Send with heatmap checkbox enabled
            files_dict = {'file': (os.path.basename(test_image), f, 'image/jpeg')}
            data = {'heatmap': 'on'}  # This enables the heatmap checkbox
            response = requests.post('http://127.0.0.1:5000/detect-image', files=files_dict, data=data, timeout=15)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            # Check if heatmap image is referenced in HTML
            if 'heatmap' in response.text.lower():
                print("✓ 'heatmap' found in response")
            if '/static/results/heatmap_' in response.text:
                print("✓ Heatmap path found in response")
            if 'Tampering Region Heatmap Analysis' in response.text:
                print("✓ 'Tampering Region Heatmap Analysis' header found")
            if 'How to Read the Heatmap' in response.text:
                print("✓ 'How to Read the Heatmap' section found")
            
            # Extract heatmap URL from response
            import re
            heatmap_matches = re.findall(r'/static/results/heatmap_[\w_\.]+\.png', response.text)
            if heatmap_matches:
                print(f"✓ Heatmap URL found: {heatmap_matches[0]}")
                print(f"✓ SUCCESS: Heatmap is now displaying in web response!")
            else:
                print("✗ Heatmap URL not found in response")
    else:
        print("No test images found")

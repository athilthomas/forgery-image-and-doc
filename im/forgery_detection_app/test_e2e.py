#!/usr/bin/env python
"""Quick test of model prediction end-to-end."""
import os
import sys

# Ensure we're using the right Python/path
print(f"Python: {sys.executable}")
print(f"CWD: {os.getcwd()}")

from models import ModelManager
from model.predict import predict_image

m = ModelManager()
model = m.load()
print('✓ Manager loaded:', m.is_loaded(), 'model type:', type(model).__name__)

img = r'C:\Users\Anju s\Desktop\im\data\test_images\Tp_D_CNN_M_B_nat00056_nat00099_11105.jpg'
if not os.path.exists(img):
    img = r'C:\Users\Anju s\Desktop\im\data\test_images\Au_ani_00002.jpg'
print('✓ Using image:', os.path.basename(img))

res = predict_image(img, model, generate_heatmap=False)
print('✓ Prediction result:')
print(f'  - Label: {res.get("label")}')
print(f'  - Confidence: {res.get("confidence"):.6f}')
print(f'  - Heatmap: {res.get("heatmap_path")}')
print('\n✓ SUCCESS: Backend is fully operational!')

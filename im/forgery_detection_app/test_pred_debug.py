#!/usr/bin/env python
"""Test prediction with detailed logging output."""
import os
import sys

print("="*80)
print("TESTING PREDICTION PIPELINE")
print("="*80)

from models import ModelManager
from model.predict import predict_image

m = ModelManager()
model = m.load()
print(f'✓ Manager loaded: {m.is_loaded()}, model type: {type(model).__name__}')

img = r'C:\Users\Anju s\Desktop\im\data\test_images\Tp_D_CNN_M_B_nat00056_nat00099_11105.jpg'
if not os.path.exists(img):
    img = r'C:\Users\Anju s\Desktop\im\data\test_images\Au_ani_00002.jpg'

print(f'✓ Testing image: {os.path.basename(img)}')
print("="*80)

res = predict_image(img, model, generate_heatmap=False)

print("="*80)
print(f'FINAL RESULT: {res}')
print("="*80)

if 'error' in res:
    print(f"✗ ERROR: {res['error']}")
    sys.exit(1)
else:
    print(f"✓ SUCCESS: {res['label']} (confidence: {res['confidence']:.6f})")
    sys.exit(0)

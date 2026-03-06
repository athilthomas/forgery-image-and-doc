import sys
sys.path.insert(0, '.')
import torch
from forgery_detection_app.models import ModelManager
from forgery_detection_app.model.predict import load_and_preprocess_image
import os

manager = ModelManager()
manager.load()
model = manager.get_model()

test_image = "data/test_images/Au_ani_00002.jpg"

# Preprocess
tensor = load_and_preprocess_image(test_image)
print(f"Tensor shape: {tensor.shape}")

# Forward pass
with torch.no_grad():
    output = model(tensor)

print(f"Output shape: {output.shape}")
print(f"Output values: {output}")

# Apply softmax
probs = torch.softmax(output, dim=1)
print(f"\nSoftmax probabilities: {probs}")
print(f"  Class 0 (REAL): {probs[0, 0].item():.6f}")
print(f"  Class 1 (FAKE): {probs[0, 1].item():.6f}")

pred_class = torch.argmax(probs[0]).item()
print(f"\nPredicted class: {pred_class} ({'REAL' if pred_class == 0 else 'FAKE'})")
print(f"Confidence: {probs[0, pred_class].item():.6f}")

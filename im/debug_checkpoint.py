import sys
sys.path.insert(0, '.')
import torch

print("=" * 80)
print("DEBUG: What's in the .pt file?")
print("=" * 80)

model_file = "data/output/pre_trained_cnn/CASIA2_NoRot_LR0001_b200_nodrop.pt"

try:
    checkpoint = torch.load(model_file, map_location=torch.device('cpu'))
    print(f"✓ Loaded checkpoint")
    print(f"  Type: {type(checkpoint)}")
    print(f"  Is dict: {isinstance(checkpoint, dict)}")
    
    if isinstance(checkpoint, dict):
        print(f"  Keys: {list(checkpoint.keys())[:10]}")  # Show first 10 keys
    else:
        print(f"  Object type: {type(checkpoint).__name__}")
        if hasattr(checkpoint, '__dict__'):
            print(f"  Has __dict__: {list(checkpoint.__dict__.keys())[:5]}")
        if hasattr(checkpoint, '_modules'):
            print(f"  Has _modules: {list(checkpoint._modules.keys())}")
            
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

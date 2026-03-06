import sys
sys.path.insert(0, '.')
print("=" * 80)
print("DEBUG: ModelManager loading")
print("=" * 80)

from forgery_detection_app.models import ModelManager
m = ModelManager()
print(f"1. Manager created")
print(f"2. Model directory: {m.model_dir}")
print(f"3. Directory exists: {m.model_dir.exists()}")

# Check for model files
import os
if m.model_dir.exists():
    files = os.listdir(m.model_dir)
    print(f"4. Files in directory: {files}")

print(f"5. Attempting to load...")
try:
    result = m.load()
    print(f"6. Load returned: {result} (type: {type(result)})")
except Exception as e:
    print(f"6. Exception during load: {e}")
    import traceback
    traceback.print_exc()

print(f"7. Is loaded: {m.is_loaded()}")
print(f"8. Error: {m.get_load_error()}")

# Try importing build_cnn_model
print("\n" + "=" * 80)
print("DEBUG: ImportError check")
print("=" * 80)
try:
    from forgery_detection_app.model.predict import build_cnn_model
    print("✓ build_cnn_model imported successfully")
except Exception as e:
    print(f"✗ Failed to import build_cnn_model: {e}")
    import traceback
    traceback.print_exc()

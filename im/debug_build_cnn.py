import sys
sys.path.insert(0, '.')

print("=" * 80)
print("DEBUG: build_cnn_model")
print("=" * 80)

try:
    from forgery_detection_app.model.predict import build_cnn_model
    print("✓ Imported build_cnn_model")
    
    model = build_cnn_model()
    print(f"✓ Model built: {model} (type: {type(model)})")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Also check importing CNN directly
print("\n" + "=" * 80)
print("DEBUG: Import CNN directly")
print("=" * 80)

try:
    from src.cnn.cnn import CNN
    print("✓ CNN imported successfully")
    
    cnn = CNN()
    print(f"✓ CNN() created successfully: {cnn}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

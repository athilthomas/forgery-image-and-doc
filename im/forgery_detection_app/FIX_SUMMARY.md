# Flask Forgery Detection App - Fix Summary

## Issue Fixed
The "Model not loaded" error was occurring because the Flask app was trying to load models using incorrect model names from the form (VGG16, ResNet50, InceptionV3) but the actual model files had different names (CASIA2_WithRot_LR001_b128_nodrop, etc.).

## Solution Implemented

### 1. Model Name Mapping (app.py)
Added a mapping between friendly model names (shown in the UI) and actual model file names:
```python
MODEL_ALIAS_MAPPING = {
    'VGG16': 'CASIA2_WithRot_LR001_b128_nodrop',
    'ResNet50': 'CASIA2_WithRot_LR001_b128_nodrop',
    'InceptionV3': 'NC16_WithRot_LR001_b128_withdrop'
}
```

### 2. Updated Routes
Modified `/detect-image` and `/detect-document` routes to:
- Get the selected model from the form (e.g., 'VGG16')
- Map it to the actual model name using MODEL_ALIAS_MAPPING
- Load the detector using the actual model name
- Handle fallback to on-demand loading if factory cache doesn't have it

### 3. Startup Check
Added a startup verification that:
- Checks if the model directory exists
- Lists available model files
- Logs the model alias mapping for reference

## How to Test

### Option 1: Run the included startup script
```bash
cd c:\Users\Anju s\Desktop\im\forgery_detection_app
python run_server.py
```

Then open http://localhost:5000 in your browser.

### Option 2: Run Flask directly
```bash
cd c:\Users\Anju s\Desktop\im\forgery_detection_app
python -m flask run --host=0.0.0.0 --port=5000
```

### Option 3: Use Python interpreter
```python
from app import app
app.run(debug=False, host='0.0.0.0', port=5000)
```

## Expected Behavior

1. **App startup**: The app should initialize without errors. Check for:
   - Model directory verification logs
   - Model alias mapping logs
   - "Ready to load models on-demand" message

2. **Image upload**: 
   - Select an image
   - Choose a model from the dropdown
   - The model name should be mapped correctly
   - A prediction should be returned (not "Model not loaded" error)

3. **Document upload**: Same as image upload, but for documents

## Files Changed

1. **app.py** (lines 73-109):
   - Added MODEL_ALIAS_MAPPING dictionary
   - Added preload_models() startup check function
   - Updated /detect-image route to use model mapping
   - Updated /detect-document route to use model mapping

2. **run_server.py** (NEW):
   - Helper script to start the Flask app

## Understanding the Fix

The DetectorFactory loads models based on the model_name passed to it. The actual model files are named like:
- CASIA2_WithRot_LR001_b128_nodrop.pt
- NC16_WithRot_LR001_b128_withdrop.pt

But the UI shows:
- VGG16
- ResNet50
- InceptionV3

The fix maps these friendly names to the actual file names, so when a user selects "VGG16", the system loads the "CASIA2_WithRot_LR001_b128_nodrop" model.

## Next Steps

If you still encounter errors:

1. **Check the app logs** (app.log in the app directory) for detailed error messages
2. **Verify model files exist**:
   ```
   ls c:\Users\Anju s\Desktop\im\data\output\pre_trained_cnn\
   ```
3. **Check for import errors** by trying to import the module directly:
   ```python
   from app import app
   ```
4. **Test model loading directly**:
   ```python
   from model.predict import DetectorFactory
   detector = DetectorFactory.get_image_detector('CASIA2_WithRot_LR001_b128_nodrop')
   print(f"Model loaded: {detector.model is not None}")
   ```

## Troubleshooting

### "Model not loaded" error still appears
- Check app.log for detailed error messages
- Verify MODEL_ALIAS_MAPPING includes the selected model
- Ensure model files exist in c:\Users\Anju s\Desktop\im\data\output\pre_trained_cnn\

### App won't start
- Run: `python -m py_compile app.py` to check for syntax errors
- Check for import errors in the startup logs
- Review app.log for stack traces

### Models load slowly
- First load of a model is slow (20-30 seconds) due to torch loading
- Subsequent loads use the DetectorFactory cache (should be instant)
- Consider preloading models at startup if needed

### Prediction results incorrect
- Check that the image preprocessing uses the correct size (128x128)
- Verify the model was trained on the correct dataset (CASIA2 or NC16)
- Check app.log for prediction-related errors

---

**Status**: Ready for testing. Run the app and upload an image to test.

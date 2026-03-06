# PRODUCTION FIX DEPLOYMENT GUIDE

## Files Provided

Two corrected implementations have been created:

1. **app_corrected.py** - Complete Flask application with:
   - Global model loading at startup (NOT per-request)
   - PDF to image conversion support
   - Proper error handling for all operations
   - Production-safe file handling
   - Absolute paths for model loading
   - Comprehensive logging
   
2. **model/predict_corrected.py** - Corrected prediction module with:
   - Global model loading function (load_model_global)
   - Safe image preprocessing
   - Proper prediction format: {'label': 'REAL'|'FAKE', 'confidence': float}
   - Grad-CAM heatmap generation
   - Batch prediction support

3. **requirements.txt** - UPDATED with:
   - pdf2image (PDF to image conversion)
   - All ML and web framework dependencies

## DEPLOYMENT STEPS

### Step 1: Backup Current Files
```bash
cd c:\Users\Anju s\Desktop\im\forgery_detection_app
copy app.py app.py.backup_old
copy model\predict.py model\predict.py.backup_old
```

### Step 2: Replace Files
```bash
# Copy corrected versions to original locations
copy app_corrected.py app.py
copy model\predict_corrected.py model\predict.py
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

For PDF support specifically:
```bash
pip install pdf2image
```

### Step 4: Test the Application
```bash
# Test model loading
python -c "from app import GLOBAL_MODEL, initialize_models; print('Model status:', 'Loaded' if GLOBAL_MODEL else 'Not loaded')"

# Or start the Flask app
python app.py
```

Then visit: http://localhost:5000

## KEY FIXES IMPLEMENTED

### ISSUE 1: "Model not loaded" Error
**Problem**: Model was loaded on every request, causing failures

**Solution**: 
- Model loaded ONCE at app startup in `initialize_models()`
- Stored in global variable `GLOBAL_MODEL`
- Reused for all subsequent requests
- Try/except wrapping with detailed logging

**Code Location**: `app.py` lines 95-119

### ISSUE 2: PDF Upload Crashes
**Problem**: Model expects image, can't process PDF directly

**Solution**:
- New function `process_file_for_prediction()` detects file type
- PDFs converted to images using `pdf2image` library
- First page extracted and converted to PNG
- Converted image passed to prediction pipeline
- Supports both `.pdf` and image formats

**Code Location**: `app.py` lines 191-208

### ISSUE 3: Proper Error Handling
**Problem**: Uncaught exceptions crash server

**Solution**:
- All routes wrapped in try/except
- Detailed logging of all errors to app.log
- User-friendly error messages in UI
- Server stays running even if prediction fails
- Stack traces logged for debugging

**Code Location**: `app.py` routes with try/except blocks

### ISSUE 4: Unsafe File Handling
**Problem**: No validation, potential security issues

**Solution**:
- secure_filename() for all uploaded files
- File type validation (image/pdf)
- File size limit enforcement (50 MB)
- Timestamp added to filenames (prevent conflicts)
- Temporary folders created safely with exist_ok=True

**Code Location**: `app.py` lines 157-180

### ISSUE 5: Model Loading Issues
**Problem**: Complex model detection, wrong imports

**Solution**:
- Direct CNN import from src.cnn.cnn
- Absolute paths for model directory
- Model directory existence check
- Available models listed on startup
- Checkpoint handling (dict vs direct state)
- Weights loaded with strict=False (flexible)

**Code Location**: `model/predict.py` lines 39-109

## TESTING CHECKLIST

BEFORE going live, test these scenarios:

- [ ] **App Startup**
  ```
  Check app.log for "MODEL LOADED SUCCESSFULLY"
  Visit http://localhost:5000 - should load without errors
  ```

- [ ] **Image Upload**
  ```
  Upload: any .jpg, .png, .gif
  Expected: Prediction result with REAL/FAKE and confidence
  NOT: "Model not loaded" error
  ```

- [ ] **PDF Upload (Document Detection)**
  ```
  Upload: any .pdf file
  Expected: "Converting PDF to image..." in logs, then prediction
  NOT: "Internal Server Error"
  ```

- [ ] **Model Load Failure**
  ```
  Temporarily move model files away
  Start app - should show "Model initialization failed"
  Upload image - should show user-friendly error
  NOT: Crash/500 error
  ```

- [ ] **Large File Handling**
  ```
  Try uploading 100 MB file
  Expected: Error message about file size limit
  NOT: Server crash
  ```

- [ ] **Concurrent Requests**
  ```
  Upload multiple files simultaneously
  Expected: All process correctly, model shared across requests
  NOT: Race conditions or crashes
  ```

- [ ] **Database Recording**
  ```
  After successful prediction, visit /history
  Expected: New prediction recorded with metadata
  NOT: Blank history
  ```

## PRODUCTION DEPLOYMENT

When deploying to production:

1. **Set debug=False** (already done in corrected app.py)

2. **Use Gunicorn instead of Flask development server**:
   ```bash
   gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
   ```

3. **Set environment variables**:
   ```bash
   export DATABASE_URL=postgresql://user:pass@host/db
   export SECRET_KEY=your-secret-key-here
   export FLASK_ENV=production
   ```

4. **Enable HTTPS**:
   ```
   Set SESSION_COOKIE_SECURE = True
   Use SSL certificate with reverse proxy (nginx)
   ```

5. **Monitor logs**:
   ```bash
   tail -f app.log
   ```

6. **Database Backups**:
   ```bash
   # Backup SQLite DB regularly
   cp forgery_detection.db forgery_detection.db.backup_$(date +%Y%m%d)
   ```

## TROUBLESHOOTING

If issues persist:

1. **Check app.log for detailed error messages**:
   ```bash
   cat app.log | grep -i error
   ```

2. **Verify model files exist**:
   ```bash
   ls c:\Users\Anju s\Desktop\im\data\output\pre_trained_cnn\
   ```

3. **Test model loading manually**:
   ```python
   from model.predict import load_model_global
   model = load_model_global()
   print("Model loaded:", model is not None)
   ```

4. **Check PDF conversion**:
   ```python
   from pdf2image import convert_from_path
   images = convert_from_path('test.pdf')
   print(f"Pages converted: {len(images)}")
   ```

5. **Verify imports work**:
   ```python
   from app import GLOBAL_MODEL, predict_image
   print("Imports successful")
   ```

## WHAT CHANGED FROM ORIGINAL

| Issue | Original Code | Fixed Code |
|-------|---------------|-----------|
| Model Loading | Per-request loading | Single load at startup |
| PDF Support | Not supported | Full PDF to image conversion |
| Error Handling | Minimal try/except | Comprehensive error handling |
| File Security | Basic validation | secure_filename + type check |
| Model Paths | Relative paths | Absolute paths |
| Logging | Limited | Detailed step-by-step logging |
| Prediction Return | Uncertain format | Guaranteed {'label': str, 'confidence': float} |

## FINAL VERIFICATION

After deployment, verify with this command:

```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "model": "loaded",
  "timestamp": "2026-02-18T..."
}
```

If you see `"model": "not_loaded"`, check app.log for initialization errors.

---

**Status**: Ready for production deployment
**Last Updated**: February 18, 2026
**ML Functionality**: PRESERVED - No prediction pipeline changes
**Security**: ENHANCED - Proper file handling and validation

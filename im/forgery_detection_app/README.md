# Forgery Detection Web Application
## Professional Flask-Based Image and Document Forgery Detection System

A comprehensive web application for detecting forged and manipulated images and documents using advanced CNN models (VGG16, ResNet50, InceptionV3) with transfer learning.

---

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage](#usage)
- [API Reference](#api-reference)
- [File Structure Explanation](#file-structure-explanation)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### Core Functionality
- ✅ **Image Forgery Detection** - Detect copy-move, splicing, and manipulation
- ✅ **Document Forgery Detection** - Identify tampered and forged documents
- ✅ **Real-time Prediction** - Instant analysis with confidence scores
- ✅ **Professional UI** - Bootstrap 5 responsive design
- ✅ **Secure File Upload** - File validation and size limits
- ✅ **High Accuracy** - Pre-trained deep learning models

### Technical Features
- 🔒 **Security** - Secure filename handling, file size validation
- 📊 **Confidence Scoring** - Percentage-based confidence indication
- 🎨 **Responsive Design** - Works on desktop, tablet, and mobile
- ⚡ **GPU Support** - CUDA acceleration for faster predictions
- 📝 **Logging** - Comprehensive application logging
- 🧪 **Testing Ready** - Pytest configuration included

---

## 📁 Project Structure

```
forgery_detection_app/
│
├── app.py                          # Main Flask application
├── config.py                       # Configuration management
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── model/
│   ├── __init__.py                # Package initialization
│   └── predict.py                 # Model loading and prediction logic
│
├── templates/
│   ├── base.html                  # Base template with navigation
│   ├── index.html                 # Home page
│   ├── upload_image.html          # Image upload page
│   ├── upload_document.html       # Document upload page
│   ├── result.html                # Result display page
│   └── error.html                 # Error page
│
└── static/
    ├── css/
    │   └── style.css              # Custom CSS styling
    ├── js/
    │   └── script.js              # Client-side JavaScript
    └── uploads/                   # Directory for uploaded files
```

---

## 💻 System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **RAM**: 4 GB minimum (8 GB recommended)
- **Storage**: 10 GB (for dependencies and models)
- **OS**: Windows, macOS, or Linux

### For GPU Acceleration (Optional)
- **NVIDIA GPU** with CUDA support
- **CUDA Toolkit**: 11.8 or higher
- **cuDNN**: 8.0 or higher

---

## 🚀 Installation

### Step 1: Navigate to Project Directory

```bash
cd forgery_detection_app
```

### Step 2: Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Model Files

Ensure pre-trained models exist in the parent directory:

```
data/output/pre_trained_cnn/
├── CASIA2_NoRot_LR001_b200_nodrop.pt
├── CASIA2_WithRot_LR001_b128_nodrop.pt
├── NC16_NoRot_LR001_b32_withdrop.pt
└── ... (other model files)
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the `forgery_detection_app` directory:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=your-secure-secret-key

# Application Settings
DEBUG=True
MAX_UPLOAD_SIZE=52428800  # 50 MB in bytes

# GPU Configuration
DEVICE=cuda  # or 'cpu' for CPU-only mode

# Model Configuration
MODEL_DIRECTORY=../data/output/pre_trained_cnn
```

### Configuration Classes

Edit `config.py` to customize:

```python
class DevelopmentConfig(Config):
    DEBUG = True
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024

class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
```

---

## 🎯 Running the Application

### Development Mode

```bash
python app.py
```

The application will be available at: `http://localhost:5000`

### Production Mode (using Gunicorn)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### With Custom Configuration

```bash
# Set Flask environment
set FLASK_ENV=production  # Windows
export FLASK_ENV=production  # macOS/Linux

python app.py
```

---

## 📖 Usage Guide

### 1. Home Page

Access the application at `http://localhost:5000/`

- View features and capabilities
- Choose between Image or Document detection

### 2. Image Forgery Detection

**Route:** `/detect-image`

1. Click "Choose Image" or drag & drop an image
2. Supported formats: JPG, PNG, GIF, BMP, TIFF
3. Maximum file size: 50 MB
4. Click "Analyze Image"
5. View results with confidence score

### 3. Document Forgery Detection

**Route:** `/detect-document`

1. Click "Choose Document" or drag & drop
2. Supported formats: JPG, PNG, GIF, BMP, TIFF, PDF
3. Click "Analyze Document"
4. Review forgery detection results

### 4. Results Page

**Route:** `/result`

- Visual preview of uploaded file
- Prediction: REAL or FAKE
- Confidence percentage with progress bar
- Detailed analysis information
- Button to upload another file

---

## 🔌 API Reference

### Health Check Endpoint

```
GET /api/health
```

**Response:**
```json
{
    "status": "healthy",
    "image_model": "loaded",
    "document_model": "loaded",
    "timestamp": "2024-02-18T10:30:00"
}
```

### Image Detection Endpoint

```
POST /detect-image
```

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameter: `file` (image file)

**Response:** HTML page with results

### Document Detection Endpoint

```
POST /detect-document
```

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameter: `file` (document image)

**Response:** HTML page with results

---

## 📂 File Structure Explanation

### app.py
Main Flask application file containing:
- Route definitions
- File upload handling
- Model prediction integration
- Error handling

**Key Routes:**
- `GET /` - Home page
- `GET/POST /detect-image` - Image detection
- `GET/POST /detect-document` - Document detection
- `GET /api/health` - Health check

### model/predict.py
Model handling module with:
- `ForgerDetector` - Base detector class
- `ImageForgerDetector` - Image-specific detector
- `DocumentForgerDetector` - Document-specific detector
- Image preprocessing functions
- Batch prediction utilities

### Templates

#### base.html
- Navigation bar
- Base layout structure
- Footer
- Bootstrap integration

#### index.html
- Landing page with features
- Service descriptions
- Technology stack information

#### upload_image.html
- Drag & drop upload zone
- Image preview
- File validation

#### upload_document.html
- Document upload interface
- PDF support
- File information display

#### result.html
- Prediction result display
- Confidence score visualization
- Download/share options

### static/css/style.css
- 600+ lines of custom CSS
- Responsive design
- Bootstrap overrides
- Animation effects
- Dark/light mode support

### static/js/script.js
- File validation
- Drag & drop handling
- Form submission
- UI interactions
- Utility functions

---

## 🛠️ Development Guide

### Adding New Detection Type

1. **Create new route in app.py:**

```python
@app.route('/detect-custom', methods=['GET', 'POST'])
def detect_custom():
    # Implementation
    pass
```

2. **Add detector in model/predict.py:**

```python
class CustomForgerDetector(ForgerDetector):
    def __init__(self):
        super().__init__(model_type='custom')
```

3. **Create template:**

```bash
touch templates/upload_custom.html
```

### Customizing Model Path

Edit `model/predict.py`:

```python
MODEL_MAPPING = {
    'image': ['your_model_1.pt', 'your_model_2.pt'],
    'document': ['your_model_3.pt']
}
```

---

## 🐛 Troubleshooting

### Issue: "Model not loaded" Error

**Solution:**
1. Check model files exist in `data/output/pre_trained_cnn/`
2. Verify file paths in `model/predict.py`
3. Check PyTorch and torchvision installation

```bash
python -c "import torch; print(torch.__version__)"
```

### Issue: File Upload Fails

**Solutions:**
1. Check file size (max 50 MB)
2. Verify file format is supported
3. Ensure write permissions on `static/uploads/`
4. Check `MAX_CONTENT_LENGTH` configuration

### Issue: Slow Prediction

**Solutions:**
1. Enable GPU: Check DEVICE setting in config
2. Verify CUDA installation: `python -c "import torch; print(torch.cuda.is_available())"`
3. Reduce image resolution
4. Use CPU if GPU unavailable

### Issue: Import Errors

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Port Already in Use

**Solution:**
```bash
python app.py --port=5001
```

Or change port in app.py:
```python
if __name__ == '__main__':
    app.run(port=5001)
```

---

## 📊 Performance Optimization

### Tips for Better Performance

1. **Use GPU Acceleration**
   ```python
   DEVICE = 'cuda'  # In config.py
   ```

2. **Reduce Image Size**
   - Resize images before upload
   - Compress images while maintaining quality

3. **Enable Caching**
   ```python
   @app.cache.cached(timeout=300)
   def expensive_operation():
       pass
   ```

4. **Use CDN for Static Files**
   - Serve CSS/JS from CDN
   - Reduces server load

---

## 🔒 Security Considerations

### Implemented Security Measures

- ✅ Secure filename handling with `secure_filename()`
- ✅ File size validation (50 MB limit)
- ✅ File type validation (MIME type + extension)
- ✅ CSRF protection ready
- ✅ Session security settings
- ✅ Input validation

### Additional Recommendations

1. **Use HTTPS in Production**
   ```python
   PREFERRED_URL_SCHEME = 'https'
   ```

2. **Implement Rate Limiting**
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app)
   @app.route('/detect-image')
   @limiter.limit("10 per hour")
   def detect_image():
       pass
   ```

3. **Add Authentication**
   ```python
   from flask_login import LoginManager
   login_manager = LoginManager(app)
   ```

---

## 📈 Monitoring and Logging

### Log Files

Logs are saved in `logs/app.log`:

```
[2024-02-18 10:30:45] - models.predict - INFO - Model loaded successfully
[2024-02-18 10:31:20] - app - INFO - Prediction made for image: file.jpg - FAKE
```

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 🤝 Contributing

To contribute improvements:

1. Create a new branch: `git checkout -b feature/improvement`
2. Make your changes
3. Test thoroughly
4. Submit a pull request

---

## 📄 License

This project is proprietary software. All rights reserved.

---

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review error logs in `logs/app.log`
3. Run health check: `http://localhost:5000/api/health`

---

## 🎉 Conclusion

You now have a professional, production-ready Flask web application for forgery detection. The application seamlessly integrates your existing trained models while providing a user-friendly interface.

**Key Achievements:**
- ✅ Professional web interface
- ✅ Full model integration
- ✅ Security implementations
- ✅ Comprehensive documentation
- ✅ Production-ready code

Happy detecting! 🛡️

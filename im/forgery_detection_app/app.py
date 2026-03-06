"""
Flask Web Application for Image and Document Forgery Detection
=================================================================
Production-safe implementation with robust model loading and PDF support.
"""

import sys
import os
from pathlib import Path
import logging
import time
from datetime import datetime

# Add parent directory to path for custom CNN import
APP_DIR = Path(__file__).parent
PARENT_DIR = APP_DIR.parent
sys.path.insert(0, str(PARENT_DIR))
sys.path.insert(0, str(APP_DIR))

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

try:
    import fitz  # PyMuPDF
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("WARNING: PyMuPDF not installed. PDF support disabled.")

# Database and ML imports
from models import init_db
from models import (
    create_prediction_record,
    get_statistics,
    get_prediction_history,
    ModelManager,
)

from model.predict import predict_image, get_available_models as get_models_list

# ============================================================================
# FLASK APP INITIALIZATION
# ============================================================================

app = Flask(__name__, static_folder='static', template_folder='templates')

# ============================================================================
# CONFIGURATION
# ============================================================================

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
RESULTS_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'results')
ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'}
ALLOWED_DOCUMENT_EXTENSIONS = {'pdf'}
ALLOWED_ALL_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_DOCUMENT_EXTENSIONS
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'forgery_detection_secret_key_2024')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 
    f'sqlite:///{os.path.join(os.path.dirname(__file__), "forgery_detection.db")}'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Initialize database
init_db(app)

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Configure logging
LOG_FILE = os.path.join(os.path.dirname(__file__), 'app.log')
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
# Also log to console so startup errors (model loading etc.) appear in terminal
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logging.getLogger().addHandler(console_handler)

# ============================================================================
# GLOBAL MODEL MANAGEMENT
# ============================================================================

# Global variable to store loaded model
GLOBAL_MODEL = None
MODEL_LOAD_ERROR = None
MODEL_MANAGER = None


def make_error_response(message, template_name, status_code=500):
    """Return JSON error if client accepts JSON, otherwise render template."""
    try:
        from flask import request, jsonify
        if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
            return jsonify({'error': message}), status_code
    except Exception:
        pass
    return render_template(template_name, error=message), status_code


def initialize_models():
    """
    Initialize a single ModelManager and load model once at startup.
    This records any load errors in `MODEL_LOAD_ERROR` and attaches the
    manager to `app.config['MODEL_MANAGER']` for later use.
    """
    global GLOBAL_MODEL, MODEL_LOAD_ERROR, MODEL_MANAGER

    logger.info("=" * 80)
    logger.info("INITIALIZING MODEL MANAGER AT APP STARTUP")
    logger.info("=" * 80)

    try:
        manager = ModelManager()
        MODEL_MANAGER = manager
        app.config['MODEL_MANAGER'] = manager

        logger.info("ModelManager created, attempting to load model...")
        model = manager.load()

        if model is None:
            MODEL_LOAD_ERROR = manager.get_load_error() or "Unknown error while loading model"
            logger.error("Model load failed: %s", MODEL_LOAD_ERROR)
            GLOBAL_MODEL = None
        else:
            GLOBAL_MODEL = model
            MODEL_LOAD_ERROR = None
            logger.info("Model loaded and ready: %s", type(GLOBAL_MODEL).__name__)

    except Exception as e:
        MODEL_LOAD_ERROR = f"Model initialization failed: {e}"
        logger.exception(MODEL_LOAD_ERROR)
        GLOBAL_MODEL = None


# Initialize models when app starts
with app.app_context():
    initialize_models()

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_user_ip():
    """Get client IP address."""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr

def allowed_file(filename, file_type='image'):
    """
    Check if file has allowed extension.
    
    Args:
        filename: File name
        file_type: 'image', 'document', or 'all'
    """
    if '.' not in filename:
        return False
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if file_type == 'image':
        return ext in ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'document':
        return ext in ALLOWED_DOCUMENT_EXTENSIONS
    else:
        return ext in ALLOWED_ALL_EXTENSIONS

def save_uploaded_file(file, file_type='image'):
    """
    Save uploaded file securely.
    
    Returns:
        tuple: (success, filepath, error_msg, file_size_mb)
    """
    if not file or file.filename == '':
        return False, None, "No file selected", None
    
    if not allowed_file(file.filename, file_type):
        allowed = ', '.join(ALLOWED_IMAGE_EXTENSIONS if file_type == 'image' else ALLOWED_DOCUMENT_EXTENSIONS)
        return False, None, f"Invalid format. Allowed: {allowed}", None
    
    try:
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        filename = timestamp + filename
        
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
        logger.info(f"File saved: {filename} ({file_size_mb:.2f} MB)")
        
        return True, filepath, None, file_size_mb
        
    except Exception as e:
        error = f"File save error: {str(e)}"
        logger.error(error)
        return False, None, error, None

def get_image_from_pdf(pdf_path):
    """
    Convert PDF first page to image.
    
    Returns:
        tuple: (success, image_path, error_msg)
    """
    # sanity check: PDF_SUPPORT should reflect whether fitz imported successfully
    global fitz  # ensure we reference the module imported at top level
    logger.debug(f"get_image_from_pdf called; PDF_SUPPORT={PDF_SUPPORT}")
    if not PDF_SUPPORT:
        # PDF_SUPPORT false, log and return error; do not import inside function to avoid scoping issues
        try:
            _ = fitz  # attempt to access global
            logger.warning("PDF_SUPPORT was False but fitz module exists in globals")
        except NameError:
            logger.error("PDF_SUPPORT False and fitz not available in globals")
        return False, None, "PDF support not available. Install PyMuPDF (pip install pyMuPDF)"
    
    try:
        logger.info(f"Converting PDF to image using PyMuPDF: {pdf_path}")
        
        # Open PDF with PyMuPDF
        pdf_document = fitz.open(pdf_path)
        
        if len(pdf_document) == 0:
            return False, None, "PDF conversion failed - no pages found"
        
        # Get first page only
        page = pdf_document[0]
        
        # Render page to image (dpi=200 equivalent is mat=fitz.Matrix(2, 2) for ~150dpi)
        # Use matrix 1.5x for 150dpi, 2x for 200dpi
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)
        
        # Save as temporary image
        temp_dir = os.path.join(UPLOAD_FOLDER, 'temp_pdf_conversions')
        os.makedirs(temp_dir, exist_ok=True)
        
        base_name = os.path.basename(pdf_path).replace('.pdf', '.png')
        image_path = os.path.join(temp_dir, base_name)
        
        pix.save(image_path)
        pdf_document.close()
        
        logger.info(f"PDF converted to image: {image_path}")
        
        return True, image_path, None
        
    except Exception as e:
        error = f"PDF conversion error: {str(e)}"
        logger.error(error)
        return False, None, error

def process_file_for_prediction(file):
    """
    Handle both image and PDF files.
    Converts PDFs to images, processes images directly.
    
    Returns:
        tuple: (success, image_path, error_msg, file_size_mb)
    """
    # Determine if file is image or PDF
    filename = file.filename.lower()
    is_pdf = filename.endswith('.pdf')
    
    # Save uploaded file
    file_type = 'document' if is_pdf else 'image'
    success, filepath, error, file_size_mb = save_uploaded_file(file, file_type)
    
    if not success:
        return False, None, error, None
    
    # Handle PDF conversion
    if is_pdf:
        success, image_path, error = get_image_from_pdf(filepath)
        if not success:
            return False, None, error, file_size_mb
        # move/copy converted image into standard uploads directory so it can be served by Flask
        try:
            import shutil
            dest_path = os.path.join(UPLOAD_FOLDER, os.path.basename(image_path))
            shutil.copy(image_path, dest_path)
            logger.info(f"Copied converted PDF image to uploads: {dest_path}")
            image_path = dest_path
        except Exception as e:
            logger.warning(f"Failed to copy PDF conversion to uploads: {e}")
        return True, image_path, None, file_size_mb
    
    # For images, return as-is
    return True, filepath, None, file_size_mb

# ============================================================================
# TEMPLATE FILTERS
# ============================================================================

@app.template_filter('format_confidence')
def format_confidence(value):
    """Format confidence as percentage."""
    if value is None:
        return "N/A"
    return f"{float(value) * 100:.2f}%"

@app.template_filter('format_timestamp')
def format_timestamp(value):
    """Format timestamp for display."""
    if isinstance(value, str):
        return value
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else "N/A"

@app.template_filter('format_processing_time')
def format_processing_time(value):
    """Format processing time."""
    if value is None:
        return "N/A"
    return f"{float(value):.2f}s"

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')

@app.route('/detect-image', methods=['GET', 'POST'])
def detect_image():
    """Image forgery detection."""
    if request.method == 'POST':
        # Check model loaded via manager
        manager = app.config.get('MODEL_MANAGER') or MODEL_MANAGER
        if manager is None or not manager.is_loaded():
            msg = manager.get_load_error() if manager is not None else 'Model manager not initialized'
            return make_error_response(f"Model initialization failed: {msg}", 'upload_image.html', 500)
        
        if 'file' not in request.files:
            return render_template('upload_image.html', 
                error="No file provided. Please upload an image.")
        
        file = request.files['file']
        selected_model = request.form.get('model', 'CASIA2_WithRot_LR001_b128_nodrop')
        generate_heatmap = 'heatmap' in request.form  # Checkbox is present if checked
        
        try:
            # Process file
            success, image_path, error, file_size_mb = process_file_for_prediction(file)
            if not success:
                return render_template('upload_image.html', error=error)
            
            start_time = time.time()
            
            # Make prediction
            logger.info(f"Starting prediction for image: {os.path.basename(image_path)}")
            prediction_result = predict_image(
                image_path=image_path,
                model=manager.get_model(),
                generate_heatmap=generate_heatmap
            )
            logger.info(f"Prediction returned: {prediction_result} (type: {type(prediction_result).__name__})")

            # If prediction returned an error dict, surface it
            if isinstance(prediction_result, dict) and 'error' in prediction_result:
                logger.error(f"Prediction returned error dict: {prediction_result['error']}")
                return make_error_response(f"Prediction error: {prediction_result['error']}", 'upload_image.html', 500)
            
            processing_time = time.time() - start_time
            
            if not prediction_result:
                logger.error(f"Prediction result is falsy: {prediction_result}")
                return make_error_response("Prediction failed. Check model compatibility.", 'upload_image.html', 500)
            
            # Prepare result
            result_data = {
                'filename': os.path.basename(image_path),
                'filepath': f"/static/uploads/{os.path.basename(image_path)}",
                'prediction': prediction_result.get('label', 'UNKNOWN'),
                'confidence': prediction_result.get('confidence', 0),
                'confidence_percentage': round(prediction_result.get('confidence', 0) * 100, 2),
                'detection_type': 'Image',
                'model_used': selected_model,
                'is_fake': prediction_result.get('label', '').upper() == 'FAKE',
                'heatmap_path': prediction_result.get('heatmap_path'),
                'processing_time': round(processing_time, 3)
            }
            
            # Save to database
            user_ip = get_user_ip()
            create_prediction_record(
                filename=os.path.basename(image_path),
                uploaded_filename=file.filename,
                file_type='Image',
                model_used=selected_model,
                prediction=prediction_result.get('label', 'UNKNOWN'),
                confidence=prediction_result.get('confidence', 0),
                heatmap_path=prediction_result.get('heatmap_path'),
                processing_time=processing_time,
                user_ip=user_ip,
                file_size_mb=file_size_mb
            )
            
            logger.info(f"Image prediction successful: {prediction_result.get('label')} ({prediction_result.get('confidence'):.4f})")
            return render_template('result.html', result=result_data)
            
        except Exception as e:
            error_msg = f"Prediction error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return make_error_response(error_msg, 'upload_image.html', 500)
    
    return render_template('upload_image.html', models=get_models_list())

@app.route('/detect-document', methods=['GET', 'POST'])
def detect_document():
    """Document forgery detection."""
    if request.method == 'POST':
        # Check model loaded via manager
        manager = app.config.get('MODEL_MANAGER') or MODEL_MANAGER
        if manager is None or not manager.is_loaded():
            msg = manager.get_load_error() if manager is not None else 'Model manager not initialized'
            return make_error_response(f"Model initialization failed: {msg}", 'upload_document.html', 500)
        
        if 'file' not in request.files:
            return render_template('upload_document.html', 
                error="No file provided. Please upload a document.")
        
        file = request.files['file']
        selected_model = request.form.get('model', 'CASIA2_WithRot_LR001_b128_nodrop')
        generate_heatmap = 'heatmap' in request.form  # Checkbox is present if checked
        
        try:
            # Process file (supports both images and PDFs)
            success, image_path, error, file_size_mb = process_file_for_prediction(file)
            if not success:
                return render_template('upload_document.html', error=error)
            
            start_time = time.time()
            
            # Make prediction
            logger.info(f"Starting prediction for document: {os.path.basename(image_path)}")
            prediction_result = predict_image(
                image_path=image_path,
                model=manager.get_model(),
                generate_heatmap=generate_heatmap
            )
            logger.info(f"Prediction returned: {prediction_result} (type: {type(prediction_result).__name__})")

            # If prediction returned an error dict, surface it
            if isinstance(prediction_result, dict) and 'error' in prediction_result:
                logger.error(f"Prediction returned error dict: {prediction_result['error']}")
                return make_error_response(f"Prediction error: {prediction_result['error']}", 'upload_document.html', 500)
            
            processing_time = time.time() - start_time
            
            if not prediction_result:
                logger.error(f"Prediction result is falsy: {prediction_result}")
                return make_error_response("Prediction failed. Check model compatibility.", 'upload_document.html', 500)
            
            # Prepare result
            result_data = {
                'filename': os.path.basename(image_path),
                'filepath': f"/static/uploads/{os.path.basename(image_path)}",
                'prediction': prediction_result.get('label', 'UNKNOWN'),
                'confidence': prediction_result.get('confidence', 0),
                'confidence_percentage': round(prediction_result.get('confidence', 0) * 100, 2),
                'detection_type': 'Document',
                'model_used': selected_model,
                'is_fake': prediction_result.get('label', '').upper() == 'FAKE',
                'heatmap_path': prediction_result.get('heatmap_path'),
                'processing_time': round(processing_time, 3)
            }
            
            # Save to database
            user_ip = get_user_ip()
            create_prediction_record(
                filename=os.path.basename(image_path),
                uploaded_filename=file.filename,
                file_type='Document',
                model_used=selected_model,
                prediction=prediction_result.get('label', 'UNKNOWN'),
                confidence=prediction_result.get('confidence', 0),
                heatmap_path=prediction_result.get('heatmap_path'),
                processing_time=processing_time,
                user_ip=user_ip,
                file_size_mb=file_size_mb
            )
            
            logger.info(f"Document prediction successful: {prediction_result.get('label')} ({prediction_result.get('confidence'):.4f})")
            return render_template('result.html', result=result_data)
            
        except Exception as e:
            error_msg = f"Prediction error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return make_error_response(error_msg, 'upload_document.html', 500)
    
    return render_template('upload_document.html', models=get_models_list())

@app.route('/result')
def result():
    """Display prediction result."""
    return render_template('result.html')

@app.route('/dashboard')
def dashboard():
    """Analytics dashboard."""
    try:
        stats = get_statistics()
        return render_template('dashboard.html', stats=stats)
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return render_template('dashboard.html', stats=None)

@app.route('/history')
def history():
    """Prediction history."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        predictions = get_prediction_history(page=page, per_page=per_page)
        return render_template('history.html', predictions=predictions)
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        return render_template('history.html', predictions=[])

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics."""
    try:
        stats = get_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"API stats error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/predictions')
def api_predictions():
    """API endpoint for predictions."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        predictions = get_prediction_history(page=page, per_page=per_page)
        return jsonify(predictions)
    except Exception as e:
        logger.error(f"API predictions error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def api_health():
    """Health check endpoint."""
    try:
        manager = app.config.get('MODEL_MANAGER') or MODEL_MANAGER
        model_status = "loaded" if (manager is not None and manager.is_loaded()) else "not_loaded"
        model_error = None if model_status == 'loaded' else (manager.get_load_error() if manager is not None else 'Model manager missing')
        return jsonify({
            'status': 'healthy',
            'model': model_status,
            'model_error': model_error,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    logger.warning(f"404 error: {request.path}")
    return render_template('error.html', error="Page not found"), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    logger.error(f"500 error: {str(error)}")
    return render_template('error.html', error="Internal server error"), 500

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    logger.info("Starting Flask application...")
    app.run(
        debug=False,
        host='0.0.0.0',
        port=5000,
        threaded=True
    )

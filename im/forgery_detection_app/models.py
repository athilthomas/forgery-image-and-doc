"""
Database Models for Forgery Detection Application
=================================================
SQLAlchemy ORM models for storing prediction history and analytics.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

# ============================================================================
# PREDICTION HISTORY MODEL
# ============================================================================

class PredictionHistory(db.Model):
    """
    Store prediction history for analysis and dashboard.
    
    Columns:
    - id: Primary key
    - filename: Original filename
    - uploaded_filename: Filename in storage
    - file_type: 'image' or 'document'
    - model_used: Model architecture (VGG16, ResNet50, InceptionV3)
    - prediction: 'REAL' or 'FAKE'
    - confidence: Confidence score (0-1)
    - heatmap_available: Boolean flag
    - heatmap_path: Path to heatmap result
    - timestamp: When prediction was made
    - processing_time: Time taken for prediction in seconds
    - user_ip: Optional user IP address
    """
    
    __tablename__ = 'prediction_history'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # File Information
    filename = db.Column(db.String(255), nullable=False)
    uploaded_filename = db.Column(db.String(255), nullable=False, unique=True)
    file_type = db.Column(db.String(50), nullable=False)  # 'image' or 'document'
    file_size_mb = db.Column(db.Float, nullable=True)
    
    # Model Information
    model_used = db.Column(db.String(50), nullable=False)  # VGG16, ResNet50, InceptionV3
    
    # Prediction Results
    prediction = db.Column(db.String(20), nullable=False)  # 'REAL' or 'FAKE'
    confidence = db.Column(db.Float, nullable=False)  # 0.0 to 1.0
    confidence_percentage = db.Column(db.Float, nullable=False)  # 0.0 to 100.0
    
    # Heatmap Information
    heatmap_available = db.Column(db.Boolean, default=False)
    heatmap_path = db.Column(db.String(255), nullable=True)
    original_image_path = db.Column(db.String(255), nullable=True)
    comparison_image_path = db.Column(db.String(255), nullable=True)
    
    # Metadata
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    processing_time = db.Column(db.Float, nullable=True)  # seconds
    user_ip = db.Column(db.String(45), nullable=True)  # IPv4 or IPv6
    
    # Indexing for performance
    __table_args__ = (
        db.Index('idx_timestamp', 'timestamp'),
        db.Index('idx_prediction', 'prediction'),
        db.Index('idx_model', 'model_used'),
        db.Index('idx_file_type', 'file_type'),
    )
    
    def __repr__(self):
        return f"<PredictionHistory(id={self.id}, filename='{self.filename}', prediction='{self.prediction}', model='{self.model_used}')>"
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_type': self.file_type,
            'model_used': self.model_used,
            'prediction': self.prediction,
            'confidence': self.confidence,
            'confidence_percentage': self.confidence_percentage,
            'heatmap_available': self.heatmap_available,
            'timestamp': self.timestamp.isoformat(),
            'processing_time': self.processing_time,
            'file_size_mb': self.file_size_mb
        }


# ============================================================================
# STATISTICS MODEL
# ============================================================================

class Statistics(db.Model):
    """
    Store aggregated statistics for dashboard.
    Updated periodically or on demand.
    """
    
    __tablename__ = 'statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Counts
    total_predictions = db.Column(db.Integer, default=0)
    total_real = db.Column(db.Integer, default=0)
    total_fake = db.Column(db.Integer, default=0)
    total_image_predictions = db.Column(db.Integer, default=0)
    total_document_predictions = db.Column(db.Integer, default=0)
    
    # Model counts
    vgg16_count = db.Column(db.Integer, default=0)
    resnet50_count = db.Column(db.Integer, default=0)
    inceptionv3_count = db.Column(db.Integer, default=0)
    
    # Average metrics
    avg_confidence = db.Column(db.Float, default=0.0)
    avg_processing_time = db.Column(db.Float, default=0.0)
    
    # Updated timestamp
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Statistics(total={self.total_predictions}, real={self.total_real}, fake={self.total_fake})>"
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'total_predictions': self.total_predictions,
            'total_real': self.total_real,
            'total_fake': self.total_fake,
            'image_predictions': self.total_image_predictions,
            'document_predictions': self.total_document_predictions,
            'vgg16_count': self.vgg16_count,
            'resnet50_count': self.resnet50_count,
            'inceptionv3_count': self.inceptionv3_count,
            'avg_confidence': round(self.avg_confidence, 4),
            'avg_processing_time': round(self.avg_processing_time, 4),
            'last_updated': self.last_updated.isoformat()
        }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def init_db(app):
    """Initialize database with Flask app."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        
        # Initialize statistics record if not exists
        if Statistics.query.first() is None:
            stats = Statistics()
            db.session.add(stats)
            db.session.commit()


def create_prediction_record(filename, uploaded_filename, file_type, model_used, 
                            prediction, confidence, processing_time=None, user_ip=None, 
                            heatmap_path=None, file_size_mb=None):
    """
    Create and save prediction history record.
    
    Args:
        filename: Original filename
        uploaded_filename: Uploaded file name
        file_type: 'image' or 'document'
        model_used: Model name
        prediction: 'REAL' or 'FAKE'
        confidence: Confidence score (0-1)
        processing_time: Time taken in seconds
        user_ip: User's IP address
        heatmap_path: Path to heatmap if available
        file_size_mb: File size in MB
        
    Returns:
        PredictionHistory: Created record or None if error
    """
    try:
        record = PredictionHistory(
            filename=filename,
            uploaded_filename=uploaded_filename,
            file_type=file_type,
            model_used=model_used,
            prediction=prediction,
            confidence=confidence,
            confidence_percentage=round(confidence * 100, 2),
            processing_time=processing_time,
            user_ip=user_ip,
            heatmap_path=heatmap_path,
            heatmap_available=heatmap_path is not None,
            file_size_mb=file_size_mb
        )
        
        db.session.add(record)
        db.session.commit()
        
        # Update statistics
        update_statistics()
        
        return record
    except Exception as e:
        db.session.rollback()
        return None


def update_statistics():
    """Update dashboard statistics."""
    try:
        stats = Statistics.query.first()
        if not stats:
            stats = Statistics()
            db.session.add(stats)
        
        # Get counts
        all_predictions = PredictionHistory.query
        stats.total_predictions = all_predictions.count()
        stats.total_real = all_predictions.filter_by(prediction='REAL').count()
        stats.total_fake = all_predictions.filter_by(prediction='FAKE').count()
        stats.total_image_predictions = all_predictions.filter_by(file_type='image').count()
        stats.total_document_predictions = all_predictions.filter_by(file_type='document').count()
        
        # Model counts
        stats.vgg16_count = all_predictions.filter_by(model_used='VGG16').count()
        stats.resnet50_count = all_predictions.filter_by(model_used='ResNet50').count()
        stats.inceptionv3_count = all_predictions.filter_by(model_used='InceptionV3').count()
        
        # Average metrics
        if stats.total_predictions > 0:
            avg_conf = db.session.query(db.func.avg(PredictionHistory.confidence)).scalar() or 0
            avg_time = db.session.query(db.func.avg(PredictionHistory.processing_time)).scalar() or 0
            stats.avg_confidence = avg_conf
            stats.avg_processing_time = avg_time
        
        stats.last_updated = datetime.utcnow()
        db.session.commit()
    except Exception as e:
        db.session.rollback()


def get_statistics():
    """Get current statistics."""
    stats = Statistics.query.first()
    if stats:
        return stats.to_dict()
    return None


def get_prediction_history(limit=50, offset=0):
    """Get prediction history."""
    records = PredictionHistory.query.order_by(
        PredictionHistory.timestamp.desc()
    ).limit(limit).offset(offset).all()
    
    return [r.to_dict() for r in records]


def get_predictions_by_model(model_name):
    """Get predictions for specific model."""
    records = PredictionHistory.query.filter_by(
        model_used=model_name
    ).order_by(PredictionHistory.timestamp.desc()).all()
    
    return [r.to_dict() for r in records]


def get_predictions_by_type(prediction_type):
    """Get predictions by type (REAL or FAKE)."""
    records = PredictionHistory.query.filter_by(
        prediction=prediction_type
    ).order_by(PredictionHistory.timestamp.desc()).all()
    
    return [r.to_dict() for r in records]


def get_recent_predictions(days=7):
    """Get predictions from last N days."""
    from datetime import timedelta
    cutoff_time = datetime.utcnow() - timedelta(days=days)
    
    records = PredictionHistory.query.filter(
        PredictionHistory.timestamp >= cutoff_time
    ).order_by(PredictionHistory.timestamp.desc()).all()
    
    return [r.to_dict() for r in records]


def delete_old_records(days=30):
    """Delete records older than N days."""
    from datetime import timedelta
    cutoff_time = datetime.utcnow() - timedelta(days=days)
    
    try:
        count = PredictionHistory.query.filter(
            PredictionHistory.timestamp < cutoff_time
        ).delete()
        db.session.commit()
        update_statistics()
        return count
    except Exception as e:
        db.session.rollback()
        return 0


# ============================================================================
# MODEL MANAGER
# ============================================================================
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ModelManager:
    """
    Manages ML model loading for the Flask app.

    - Loads PyTorch (.pt) or TensorFlow (.h5) models from the configured
      `data/output/pre_trained_cnn` directory by default.
    - Ensures model is loaded once and reused.
    - Provides clear errors and logging for failures.
    """

    def __init__(self, model_dir: str = None):
        root = Path(__file__).parent.parent
        default_dir = root / 'data' / 'output' / 'pre_trained_cnn'
        self.model_dir = Path(model_dir) if model_dir else default_dir
        self.model = None
        self.framework = None
        self.load_error = None
        self._loaded = False

    def is_loaded(self) -> bool:
        return self._loaded and self.model is not None

    def get_model(self):
        return self.model

    def get_load_error(self):
        return self.load_error

    def _find_model_file(self):
        if not self.model_dir.exists():
            return None, "Model directory does not exist: %s" % str(self.model_dir)

        # Prefer PyTorch .pt files, fall back to TensorFlow .h5
        pt_files = list(self.model_dir.glob('*.pt'))
        if pt_files:
            return pt_files[0], None

        h5_files = list(self.model_dir.glob('*.h5'))
        if h5_files:
            return h5_files[0], None

        return None, "No model files found in %s (expected .pt or .h5)" % str(self.model_dir)

    def load(self):
        """Load the model once. Returns model or None and records any error."""
        if self._loaded:
            return self.model

        model_path, err = self._find_model_file()
        if err:
            self.load_error = err
            logger.error("ModelManager: %s", err)
            self._loaded = False
            return None

        try:
            suffix = model_path.suffix.lower()
            # PyTorch
            if suffix == '.pt':
                try:
                    import torch
                except Exception as e:
                    self.load_error = f"PyTorch not available: {e}"
                    logger.error(self.load_error)
                    return None

                logger.info("ModelManager: Loading PyTorch model from %s", model_path)

                # Build architecture from existing helper if available
                try:
                    from forgery_detection_app.model.predict import build_cnn_model
                    model = build_cnn_model()
                except Exception:
                    model = None

                # Load checkpoint with CPU map_location for safety
                try:
                    checkpoint = torch.load(str(model_path), map_location=torch.device('cpu'))
                except Exception as e:
                    self.load_error = f"Failed to load checkpoint: {e}"
                    logger.exception(self.load_error)
                    return None

                # If we don't have a built architecture, try to load the whole object
                if model is None:
                    # checkpoint may be a full model object or state_dict
                    if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
                        # still need architecture
                        try:
                            from forgery_detection_app.model.predict import build_cnn_model
                            model = build_cnn_model()
                        except Exception as e:
                            self.load_error = f"Cannot construct model architecture: {e}"
                            logger.exception(self.load_error)
                            return None

                    elif hasattr(checkpoint, 'eval'):
                        model = checkpoint

                # Load state_dict if we have architecture and state dict
                if model is not None and isinstance(checkpoint, dict):
                    state_dict = checkpoint.get('model_state_dict', checkpoint)
                    try:
                        model.load_state_dict(state_dict, strict=False)
                    except Exception as e:
                        logger.warning("State dict load warning: %s", e)

                # Finalize
                try:
                    model.eval()
                    model.to('cpu')
                except Exception:
                    # If model is not a torch.nn.Module, ignore
                    pass

                self.model = model
                self.framework = 'pytorch'
                self._loaded = self.model is not None
                if not self._loaded:
                    self.load_error = 'Failed to obtain model object after loading .pt'
                    logger.error(self.load_error)
                else:
                    logger.info('ModelManager: PyTorch model loaded successfully')

            # TensorFlow Keras .h5
            elif suffix == '.h5':
                try:
                    from tensorflow.keras.models import load_model as tf_load_model
                except Exception as e:
                    self.load_error = f"TensorFlow not available: {e}"
                    logger.error(self.load_error)
                    return None

                logger.info("ModelManager: Loading TensorFlow model from %s", model_path)
                try:
                    model = tf_load_model(str(model_path))
                    self.model = model
                    self.framework = 'tensorflow'
                    self._loaded = True
                    logger.info('ModelManager: TensorFlow model loaded successfully')
                except Exception as e:
                    self.load_error = f"Failed to load TensorFlow model: {e}"
                    logger.exception(self.load_error)
                    return None

            else:
                self.load_error = f"Unsupported model file type: {suffix}"
                logger.error(self.load_error)
                return None

            return self.model

        except Exception as e:
            self.load_error = f"Unexpected error during model loading: {e}"
            logger.exception(self.load_error)
            return None

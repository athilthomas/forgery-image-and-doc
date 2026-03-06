"""
Configuration Management for Forgery Detection Flask Application
================================================================
Handles environment-specific configurations and settings
"""

import os
from pathlib import Path

# ============================================================================
# BASE CONFIGURATION
# ============================================================================

class Config:
    """Base configuration with common settings"""
    
    # Application Settings
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'forgery_detection_secret_key_2024')
    
    # Upload Settings
    UPLOAD_FOLDER = 'static/uploads'
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'pdf'}
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB max file size
    
    # Model Settings
    MODEL_DIRECTORY = 'data/output/pre_trained_cnn'
    DEVICE = 'cuda'  # or 'cpu'
    
    # Flask Settings
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # Session Configuration
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
    
    # Request Configuration
    JSON_SORT_KEYS = False
    PRESERVE_CONTEXT_ON_EXCEPTION = False
    PROPAGATE_EXCEPTIONS = True


# ============================================================================
# DEVELOPMENT CONFIGURATION
# ============================================================================

class DevelopmentConfig(Config):
    """Development-specific configuration"""
    
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    
    # Development logging
    LOG_LEVEL = 'DEBUG'
    
    # Disable strict mode for development
    ENV = 'development'


# ============================================================================
# PRODUCTION CONFIGURATION
# ============================================================================

class ProductionConfig(Config):
    """Production-specific configuration"""
    
    DEBUG = False
    TESTING = False
    
    # Strict security settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    
    # Production logging
    LOG_LEVEL = 'INFO'
    
    # Environment marker
    ENV = 'production'
    
    # Force HTTPS
    PREFERRED_URL_SCHEME = 'https'


# ============================================================================
# TESTING CONFIGURATION
# ============================================================================

class TestingConfig(Config):
    """Testing-specific configuration"""
    
    DEBUG = True
    TESTING = True
    SECRET_KEY = 'test_secret_key_testing_only'
    
    # Use in-memory database for testing
    UPLOAD_FOLDER = 'test_uploads'
    
    # Testing settings
    PRESERVE_CONTEXT_ON_EXCEPTION = True
    PROPAGATE_EXCEPTIONS = True


# ============================================================================
# CONFIGURATION SELECTION
# ============================================================================

def get_config(env=None):
    """
    Get configuration based on environment.
    
    Args:
        env (str): Environment name ('development', 'production', 'testing')
        
    Returns:
        Config: Configuration class instance
    """
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    
    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    return config_map.get(env, DevelopmentConfig)


# ============================================================================
# APPLICATION SETTINGS
# ============================================================================

# Determine current environment
ENVIRONMENT = os.environ.get('FLASK_ENV', 'development')

# Get configuration
config = get_config(ENVIRONMENT)

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
            'formatter': 'standard',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'level': 'INFO',
            'formatter': 'detailed',
            'filename': 'logs/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5
        },
    },
    'loggers': {
        '': {  # root logger
            'level': 'DEBUG' if ENVIRONMENT == 'development' else 'INFO',
            'handlers': ['console', 'file']
        },
        'werkzeug': {
            'level': 'WARNING',
            'handlers': ['console']
        }
    }
}

# ============================================================================
# PATH CONFIGURATION
# ============================================================================

# Base directory
BASE_DIR = Path(__file__).parent.resolve()

# Ensure upload folder exists
UPLOAD_DIR = BASE_DIR / config.UPLOAD_FOLDER
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Ensure logs folder exists
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(parents=True, exist_ok=True)

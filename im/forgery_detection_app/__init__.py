"""
Forgery Detection Flask Application Package
=============================================
A professional web application for detecting forged images and documents.
"""

__version__ = '1.0.0'
__author__ = 'Forgery Detection Team'
__description__ = 'Advanced Image and Document Forgery Detection System'

# Package metadata
__all__ = ['create_app']


def create_app(config_name='development'):
    """
    Application factory function for creating Flask app instances.
    
    Args:
        config_name (str): Configuration name (development, production, testing)
        
    Returns:
        Flask: Configured Flask application instance
    """
    from flask import Flask
    from config import get_config
    
    app = Flask(__name__, static_folder='static', template_folder='templates')
    
    # Load configuration
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Create necessary directories
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app

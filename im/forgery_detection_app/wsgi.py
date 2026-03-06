"""
WSGI Entry Point for Forgery Detection Application
==================================================
Used for production deployment with Gunicorn, uWSGI, or similar WSGI servers.

Usage:
    gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
    
    Or with uWSGI:
    uwsgi --http 127.0.0.1:5000 --wsgi-file wsgi.py --callable app
"""

import os
import sys
import logging
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import Flask app
from app import app
from config import get_config

# ============================================================================
# WSGI CONFIGURATION
# ============================================================================

# Set Flask environment from environment variable
ENVIRONMENT = os.environ.get('FLASK_ENV', 'production')

# Load appropriate configuration
config = get_config(ENVIRONMENT)
app.config.from_object(config)

# ============================================================================
# LOGGING SETUP
# ============================================================================

# Configure logging for production
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info(f"Starting Forgery Detection Application in {ENVIRONMENT} mode")
logger.info(f"Debug mode: {app.debug}")

# ============================================================================
# ERROR HANDLERS FOR PRODUCTION
# ============================================================================

@app.before_request
def log_request():
    """Log incoming requests"""
    logger.debug(f"Request: {app.request.method} {app.request.path}")

@app.after_request
def log_response(response):
    """Log response status"""
    logger.debug(f"Response: {response.status_code}")
    return response

# ============================================================================
# PRODUCTION MIDDLEWARE
# ============================================================================

# Trust proxy headers for production deployment behind reverse proxy
if ENVIRONMENT == 'production':
    from werkzeug.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    logger.info("ProxyFix middleware enabled for production")

# ============================================================================
# WSGI APPLICATION
# ============================================================================

if __name__ == "__main__":
    # This block is for development testing only
    # Do not use in production - use Gunicorn or uWSGI instead
    logger.warning("Running in development mode. Use Gunicorn/uWSGI for production!")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=(ENVIRONMENT == 'development'),
        threaded=True
    )

# Export app for production WSGI servers
__all__ = ['app']

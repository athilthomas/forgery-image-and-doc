#!/usr/bin/env python
"""
Verification script to check if Flask app initializes correctly and models load.
"""
import sys
import os
import logging
from pathlib import Path

# Add parent directory to path
APP_DIR = Path(__file__).parent
PARENT_DIR = APP_DIR.parent
sys.path.insert(0, str(PARENT_DIR))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def verify_startup():
    """Verify Flask app starts and models load correctly."""
    logger.info("=" * 70)
    logger.info("VERIFYING FLASK APP STARTUP")
    logger.info("=" * 70)
    
    try:
        # Import and create the Flask app
        logger.info("\n[1] Importing Flask app...")
        from app import app
        logger.info("✓ Flask app imported successfully")
        
        # Check if models were preloaded
        logger.info("\n[2] Checking preloaded models...")
        with app.app_context():
            loaded_detectors = app.detectors
            logger.info(f"✓ Found {len(loaded_detectors)} preloaded detector(s):")
            for key, detector in loaded_detectors.items():
                if detector and hasattr(detector, 'model') and detector.model is not None:
                    logger.info(f"  ✓ {key}: {type(detector.model).__name__}")
                else:
                    logger.error(f"  ✗ {key}: Model is None!")
        
        if not loaded_detectors:
            logger.error("✗ NO MODELS WERE PRELOADED!")
            return False
        
        logger.info("\n" + "=" * 70)
        logger.info("STARTUP VERIFICATION: PASSED")
        logger.info("=" * 70)
        return True
        
    except Exception as e:
        logger.error(f"\n✗ STARTUP VERIFICATION FAILED: {str(e)}", exc_info=True)
        logger.info("=" * 70)
        return False

if __name__ == '__main__':
    success = verify_startup()
    sys.exit(0 if success else 1)

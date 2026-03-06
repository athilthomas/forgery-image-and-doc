"""
Unit Tests for Forgery Detection Application
============================================
Run with: pytest
Or:      python -m pytest tests/

Install testing dependencies:
pip install pytest pytest-cov
"""

import unittest
import os
import tempfile
from pathlib import Path

# Test cases for Flask application
class FlaskAppTestCase(unittest.TestCase):
    """Test cases for Flask application routes"""
    
    def setUp(self):
        """Set up test client"""
        # Import app here to avoid import issues
        from app import app
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_home_route(self):
        """Test home page route"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Forgery Detection', response.data)
    
    def test_detect_image_get(self):
        """Test image detection GET request"""
        response = self.client.get('/detect-image')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Image Forgery Detection', response.data)
    
    def test_detect_document_get(self):
        """Test document detection GET request"""
        response = self.client.get('/detect-document')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Document Forgery Detection', response.data)
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'status', response.data)
    
    def test_404_error(self):
        """Test 404 error handling"""
        response = self.client.get('/nonexistent')
        self.assertEqual(response.status_code, 404)


class FileUploadTestCase(unittest.TestCase):
    """Test cases for file upload functionality"""
    
    def setUp(self):
        """Set up test environment"""
        from app import app, allowed_file
        self.app = app
        self.allowed_file = allowed_file
    
    def test_allowed_extensions(self):
        """Test allowed file extension validation"""
        self.assertTrue(self.allowed_file('image.jpg'))
        self.assertTrue(self.allowed_file('image.png'))
        self.assertTrue(self.allowed_file('image.gif'))
        self.assertFalse(self.allowed_file('image.exe'))
        self.assertFalse(self.allowed_file('image.txt'))
    
    def test_max_file_size(self):
        """Test file size validation"""
        self.assertLessEqual(50 * 1024 * 1024, self.app.config['MAX_CONTENT_LENGTH'])


class ModelTestCase(unittest.TestCase):
    """Test cases for model loading and prediction"""
    
    def test_imports(self):
        """Test model module imports"""
        try:
            from model.predict import (
                ImageForgerDetector,
                DocumentForgerDetector,
                ForgerDetector
            )
            self.assertIsNotNone(ImageForgerDetector)
            self.assertIsNotNone(DocumentForgerDetector)
            self.assertIsNotNone(ForgerDetector)
        except ImportError as e:
            self.fail(f"Failed to import model classes: {str(e)}")


class ConfigurationTestCase(unittest.TestCase):
    """Test cases for application configuration"""
    
    def test_development_config(self):
        """Test development configuration"""
        from config import DevelopmentConfig
        config = DevelopmentConfig
        self.assertTrue(config.DEBUG)
        self.assertTrue(config.TESTING is False)
    
    def test_production_config(self):
        """Test production configuration"""
        from config import ProductionConfig
        config = ProductionConfig
        self.assertFalse(config.DEBUG)
        self.assertTrue(config.SESSION_COOKIE_SECURE)
    
    def test_testing_config(self):
        """Test testing configuration"""
        from config import TestingConfig
        config = TestingConfig
        self.assertTrue(config.TESTING)


class HelpersTestCase(unittest.TestCase):
    """Test cases for helper utilities"""
    
    def test_file_size_readable(self):
        """Test file size formatting"""
        from helpers import get_file_size_readable
        
        self.assertEqual(get_file_size_readable(512), "512.00 B")
        self.assertEqual(get_file_size_readable(1024), "1.00 KB")
        self.assertEqual(get_file_size_readable(1024 * 1024), "1.00 MB")
    
    def test_slugify(self):
        """Test text slugification"""
        from helpers import slugify
        
        self.assertEqual(slugify("Hello World"), "hello-world")
        self.assertEqual(slugify("Test@123"), "test123")
    
    def test_email_validation(self):
        """Test email validation"""
        from helpers import validate_email
        
        self.assertTrue(validate_email("user@example.com"))
        self.assertFalse(validate_email("invalid-email"))
        self.assertFalse(validate_email("user@"))
    
    def test_cache_operations(self):
        """Test caching utilities"""
        from helpers import cache_set, cache_get, cache_clear
        
        cache_set("key1", "value1")
        self.assertEqual(cache_get("key1"), "value1")
        
        cache_clear()
        self.assertIsNone(cache_get("key1"))


class PerformanceTestCase(unittest.TestCase):
    """Test cases for performance utilities"""
    
    def test_timer_context_manager(self):
        """Test Timer context manager"""
        from helpers import Timer
        import time
        
        with Timer("test") as timer:
            time.sleep(0.1)
        
        elapsed = timer.get_elapsed_time()
        self.assertGreater(elapsed, 0.09)
        self.assertLess(elapsed, 0.2)


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class IntegrationTestCase(unittest.TestCase):
    """Integration tests for the entire application"""
    
    def setUp(self):
        """Set up integration test environment"""
        from app import app
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_full_workflow_image_detection(self):
        """Test complete image detection workflow"""
        # 1. Access home page
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        # 2. Access image detection page
        response = self.client.get('/detect-image')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Image Forgery Detection', response.data)
    
    def test_api_health_endpoint(self):
        """Test API health check"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('status', data)
        self.assertIn('image_model' in data or 'document_model' in data)


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)

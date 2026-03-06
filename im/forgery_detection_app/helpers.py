"""
Helper Utilities for Forgery Detection Application
==================================================
Contains utility functions for common tasks.
"""

import os
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# FILE UTILITIES
# ============================================================================

def ensure_directory_exists(directory_path):
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        directory_path (str): Path to directory
        
    Returns:
        bool: True if directory exists or was created, False on error
    """
    try:
        Path(directory_path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory {directory_path}: {str(e)}")
        return False


def get_file_size_mb(file_path):
    """
    Get file size in megabytes.
    
    Args:
        file_path (str): Path to file
        
    Returns:
        float: File size in MB
    """
    try:
        return os.path.getsize(file_path) / (1024 * 1024)
    except Exception as e:
        logger.error(f"Error getting file size: {str(e)}")
        return 0.0


def get_file_size_readable(size_bytes):
    """
    Convert bytes to human-readable format.
    
    Args:
        size_bytes (int): Size in bytes
        
    Returns:
        str: Human-readable size string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def delete_file(file_path):
    """
    Safely delete a file.
    
    Args:
        file_path (str): Path to file
        
    Returns:
        bool: True if deleted successfully, False otherwise
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"File deleted: {file_path}")
            return True
        return False
    except Exception as e:
        logger.error(f"Error deleting file {file_path}: {str(e)}")
        return False


def clean_old_uploads(upload_folder, days=1):
    """
    Delete upload files older than specified days.
    
    Args:
        upload_folder (str): Path to uploads folder
        days (int): Number of days threshold
        
    Returns:
        int: Number of files deleted
    """
    import time
    current_time = time.time()
    threshold = current_time - (days * 24 * 60 * 60)
    deleted_count = 0
    
    try:
        for filename in os.listdir(upload_folder):
            file_path = os.path.join(upload_folder, filename)
            if os.path.isfile(file_path):
                if os.path.getmtime(file_path) < threshold:
                    delete_file(file_path)
                    deleted_count += 1
        
        logger.info(f"Cleaned {deleted_count} old files from {upload_folder}")
        return deleted_count
    except Exception as e:
        logger.error(f"Error cleaning uploads: {str(e)}")
        return 0

# ============================================================================
# TIME UTILITIES
# ============================================================================

def get_current_timestamp():
    """Get current timestamp."""
    return datetime.now().isoformat()


def format_datetime(dt, format_string='%Y-%m-%d %H:%M:%S'):
    """
    Format datetime object.
    
    Args:
        dt (datetime): Datetime object
        format_string (str): Format string
        
    Returns:
        str: Formatted datetime string
    """
    return dt.strftime(format_string)


def get_time_elapsed(start_time, end_time):
    """
    Get elapsed time between two datetime objects.
    
    Args:
        start_time (datetime): Start time
        end_time (datetime): End time
        
    Returns:
        float: Elapsed time in seconds
    """
    delta = end_time - start_time
    return delta.total_seconds()

# ============================================================================
# VALIDATION UTILITIES
# ============================================================================

def validate_image_file(filename, allowed_extensions=None):
    """
    Validate if filename is an image file.
    
    Args:
        filename (str): Filename to validate
        allowed_extensions (list): Allowed extensions
        
    Returns:
        bool: True if valid image file
    """
    if allowed_extensions is None:
        allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'}
    
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def validate_email(email):
    """
    Simple email validation.
    
    Args:
        email (str): Email address
        
    Returns:
        bool: True if valid email format
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# ============================================================================
# STRING UTILITIES
# ============================================================================

def truncate_string(text, length=100, suffix='...'):
    """
    Truncate string to specified length.
    
    Args:
        text (str): Text to truncate
        length (int): Maximum length
        suffix (str): Suffix to add
        
    Returns:
        str: Truncated string
    """
    if len(text) <= length:
        return text
    return text[:length - len(suffix)] + suffix


def slugify(text):
    """
    Convert text to URL-friendly slug.
    
    Args:
        text (str): Text to slugify
        
    Returns:
        str: Slugified text
    """
    import re
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

# ============================================================================
# JSON UTILITIES
# ============================================================================

def json_response(data, status_code=200, message="Success"):
    """
    Create a JSON response object.
    
    Args:
        data (dict): Data to return
        status_code (int): HTTP status code
        message (str): Response message
        
    Returns:
        tuple: (response_dict, status_code)
    """
    return {
        'success': 200 <= status_code < 300,
        'status_code': status_code,
        'message': message,
        'data': data,
        'timestamp': get_current_timestamp()
    }, status_code


def json_error(error_message, status_code=400, error_code=None):
    """
    Create a JSON error response.
    
    Args:
        error_message (str): Error message
        status_code (int): HTTP status code
        error_code (str): Error code
        
    Returns:
        tuple: (response_dict, status_code)
    """
    return {
        'success': False,
        'status_code': status_code,
        'error': error_message,
        'error_code': error_code,
        'timestamp': get_current_timestamp()
    }, status_code

# ============================================================================
# PERMISSION UTILITIES
# ============================================================================

def check_file_permissions(file_path):
    """
    Check if file has read permissions.
    
    Args:
        file_path (str): Path to file
        
    Returns:
        bool: True if readable
    """
    return os.access(file_path, os.R_OK)


def is_file_writable(file_path):
    """
    Check if file/directory is writable.
    
    Args:
        file_path (str): Path to file or directory
        
    Returns:
        bool: True if writable
    """
    return os.access(file_path, os.W_OK)

# ============================================================================
# CACHING UTILITIES
# ============================================================================

_cache = {}

def cache_get(key):
    """
    Get value from simple cache.
    
    Args:
        key (str): Cache key
        
    Returns:
        object: Cached value or None
    """
    return _cache.get(key)


def cache_set(key, value, ttl=None):
    """
    Set value in simple cache.
    
    Args:
        key (str): Cache key
        value (object): Value to cache
        ttl (int): Time to live in seconds (not implemented)
    """
    _cache[key] = value


def cache_clear():
    """Clear entire cache."""
    global _cache
    _cache.clear()

# ============================================================================
# PERFORMANCE UTILITIES
# ============================================================================

class Timer:
    """Simple timer context manager for performance measurement."""
    
    def __init__(self, name="Operation"):
        self.name = name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        return self
    
    def __exit__(self, *args):
        self.end_time = datetime.now()
        elapsed = self.get_elapsed_time()
        logger.info(f"{self.name} completed in {elapsed:.4f} seconds")
    
    def get_elapsed_time(self):
        """Get elapsed time in seconds."""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0

# ============================================================================
# IMPORT UTILITIES
# ============================================================================

def safe_import(module_name, default=None):
    """
    Safely import a module.
    
    Args:
        module_name (str): Module name to import
        default: Default value if import fails
        
    Returns:
        module: Imported module or default
    """
    try:
        return __import__(module_name)
    except ImportError:
        logger.warning(f"Failed to import {module_name}")
        return default

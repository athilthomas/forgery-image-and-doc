/**
 * Custom JavaScript for Forgery Detection Web Application
 * =========================================================
 * Handles client-side interactions, validation, and enhancements
 */

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Forgery Detection System loaded');
    
    // Initialize tooltips and popovers
    initializeBootstrapComponents();
    
    // Setup event listeners
    setupEventListeners();
});

// ============================================================================
// BOOTSTRAP COMPONENTS INITIALIZATION
// ============================================================================

/**
 * Initialize Bootstrap tooltips and popovers
 */
function initializeBootstrapComponents() {
    // Initialize all tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize all popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// ============================================================================
// EVENT LISTENERS
// ============================================================================

/**
 * Setup general event listeners
 */
function setupEventListeners() {
    // Dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Smooth scroll for navigation links
    setupSmoothScroll();
    
    // Add active class to current navigation link
    setActiveNavLink();
}

// ============================================================================
// SMOOTH SCROLL
// ============================================================================

/**
 * Enable smooth scrolling for anchor links
 */
function setupSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// ============================================================================
// NAVIGATION
// ============================================================================

/**
 * Set active class on current navigation link
 */
function setActiveNavLink() {
    const currentLocation = location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentLocation) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// ============================================================================
// FILE UPLOAD UTILITIES
// ============================================================================

/**
 * Validate file before upload
 * @param {File} file - File object to validate
 * @param {Array} allowedTypes - Array of allowed MIME types
 * @param {number} maxSize - Maximum file size in bytes
 * @returns {Object} - Validation result with isValid and message properties
 */
function validateFile(file, allowedTypes = [], maxSize = 50 * 1024 * 1024) {
    // Check if file exists
    if (!file) {
        return {
            isValid: false,
            message: 'No file selected'
        };
    }
    
    // Check file type
    if (allowedTypes.length > 0 && !allowedTypes.includes(file.type)) {
        return {
            isValid: false,
            message: `Invalid file type. Allowed types: ${allowedTypes.join(', ')}`
        };
    }
    
    // Check file size
    if (file.size > maxSize) {
        const maxSizeMB = (maxSize / 1024 / 1024).toFixed(0);
        return {
            isValid: false,
            message: `File size exceeds ${maxSizeMB} MB limit`
        };
    }
    
    return {
        isValid: true,
        message: 'File is valid'
    };
}

/**
 * Format file size to human readable format
 * @param {number} bytes - Size in bytes
 * @returns {string} - Formatted size string
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

/**
 * Show loading spinner
 * @param {HTMLElement} element - Element to show spinner in
 * @param {string} message - Optional loading message
 */
function showLoadingSpinner(element, message = 'Loading...') {
    element.innerHTML = `
        <div class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="text-muted">${message}</p>
        </div>
    `;
}

/**
 * Hide loading spinner
 * @param {HTMLElement} element - Element to clear
 */
function hideLoadingSpinner(element) {
    element.innerHTML = '';
}

// ============================================================================
// PROGRESS INDICATION
// ============================================================================

/**
 * Create and display a progress bar
 * @param {number} percentage - Progress percentage (0-100)
 * @param {string} label - Optional label for progress bar
 * @returns {HTMLElement} - Progress bar element
 */
function createProgressBar(percentage, label = '', colorClass = 'primary') {
    const barElement = document.createElement('div');
    barElement.className = 'mb-3';
    barElement.innerHTML = `
        <div class="d-flex justify-content-between mb-2">
            <span class="fw-bold">${label}</span>
            <span class="badge bg-${colorClass}">${percentage}%</span>
        </div>
        <div class="progress" style="height: 30px;">
            <div class="progress-bar bg-${colorClass}" role="progressbar" 
                 style="width: ${percentage}%; font-weight: bold;"
                 aria-valuenow="${percentage}" aria-valuemin="0" aria-valuemax="100">
                ${percentage}%
            </div>
        </div>
    `;
    return barElement;
}

// ============================================================================
// ALERT UTILITIES
// ============================================================================

/**
 * Show custom alert message
 * @param {string} message - Alert message
 * @param {string} type - Alert type (success, danger, info, warning)
 * @param {number} duration - Duration in milliseconds (0 for persistent)
 */
function showAlert(message, type = 'info', duration = 5000) {
    const alertContainer = document.createElement('div');
    alertContainer.className = `alert alert-${type} alert-dismissible fade show`;
    alertContainer.setAttribute('role', 'alert');
    alertContainer.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the beginning of main content
    const mainContent = document.querySelector('main');
    mainContent.insertBefore(alertContainer, mainContent.firstChild);
    
    // Auto-dismiss if duration > 0
    if (duration > 0) {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alertContainer);
            bsAlert.close();
        }, duration);
    }
}

// ============================================================================
// FORM VALIDATION
// ============================================================================

/**
 * Validate required form fields
 * @param {HTMLFormElement} form - Form element to validate
 * @returns {boolean} - True if all required fields are filled
 */
function validateFormFields(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

/**
 * Clear form validation styles
 * @param {HTMLFormElement} form - Form element
 */
function clearFormValidation(form) {
    const fields = form.querySelectorAll('[required]');
    fields.forEach(field => {
        field.classList.remove('is-invalid');
    });
}

// ============================================================================
// RESULT DISPLAY
// ============================================================================

/**
 * Display prediction result with animation
 * @param {Object} result - Prediction result object
 * @param {HTMLElement} container - Container element
 */
function displayPredictionResult(result, container) {
    const isFake = result.prediction.toUpperCase() === 'FAKE';
    const badgeClass = isFake ? 'badge-danger' : 'badge-success';
    const badgeText = isFake ? 'FORGED' : 'AUTHENTIC';
    const iconClass = isFake ? 'fa-times-circle' : 'fa-check-circle';
    
    const html = `
        <div class="prediction-result fade-in">
            <div class="alert alert-${isFake ? 'danger' : 'success'}">
                <strong>
                    <i class="fas ${iconClass} me-2"></i>
                    ${badgeText}
                </strong>
            </div>
            <div class="confidence-bar">
                <h5>Confidence Score</h5>
                <div class="progress mb-3">
                    <div class="progress-bar bg-${isFake ? 'danger' : 'success'}" 
                         style="width: ${result.confidence * 100}%">
                        ${(result.confidence * 100).toFixed(2)}%
                    </div>
                </div>
            </div>
        </div>
    `;
    
    container.innerHTML = html;
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Debounce function for performance optimization
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 * @returns {Function} - Debounced function
 */
function debounce(func, wait = 300) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Throttle function for performance optimization
 * @param {Function} func - Function to throttle
 * @param {number} limit - Limit time in milliseconds
 * @returns {Function} - Throttled function
 */
function throttle(func, limit = 300) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Check if device is mobile
 * @returns {boolean} - True if device is mobile
 */
function isMobileDevice() {
    return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
}

/**
 * Get current time in readable format
 * @returns {string} - Formatted time string
 */
function getCurrentTime() {
    const now = new Date();
    return now.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}

// ============================================================================
// LOG UTILITIES
// ============================================================================

/**
 * Log message to console with timestamp
 * @param {string} message - Message to log
 * @param {string} level - Log level (info, warn, error)
 */
function logMessage(message, level = 'info') {
    const timestamp = getCurrentTime();
    const logMessage = `[${timestamp}] ${message}`;
    
    switch(level) {
        case 'warn':
            console.warn(logMessage);
            break;
        case 'error':
            console.error(logMessage);
            break;
        default:
            console.log(logMessage);
    }
}

// ============================================================================
// EXPORT FUNCTIONS
// ============================================================================

// Make functions globally available
window.forgeryDetection = {
    validateFile,
    formatFileSize,
    showLoadingSpinner,
    hideLoadingSpinner,
    createProgressBar,
    showAlert,
    validateFormFields,
    clearFormValidation,
    displayPredictionResult,
    debounce,
    throttle,
    isMobileDevice,
    getCurrentTime,
    logMessage
};

console.log('Utility functions exported to window.forgeryDetection');

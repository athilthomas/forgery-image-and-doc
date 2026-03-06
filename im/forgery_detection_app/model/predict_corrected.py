"""
Model Prediction Module - Production-Safe Implementation
========================================================
Handles model loading and predictions with comprehensive error handling.
"""

import os
import torch
import torch.nn as nn
from PIL import Image
import numpy as np
import logging
from pathlib import Path
import sys
import cv2
from datetime import datetime

# Add src directory to path for custom CNN import
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

APP_DIR = Path(__file__).parent
BASE_DIR = APP_DIR.parent
DATA_DIR = BASE_DIR / 'data'
MODEL_DIR = DATA_DIR / 'output' / 'pre_trained_cnn'
RESULTS_DIR = APP_DIR / 'static' / 'results'

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

IMAGE_SIZE = 128
NORMALIZE_MEAN = [0.485, 0.456, 0.406]
NORMALIZE_STD = [0.229, 0.224, 0.225]

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

logger.info(f"Device: {DEVICE}")
logger.info(f"Model directory: {MODEL_DIR}")
logger.info(f"Results directory: {RESULTS_DIR}")

# ============================================================================
# MODEL BUILDING AND LOADING
# ============================================================================

def get_available_models():
    """Get list of available models."""
    return ['CASIA2_WithRot_LR001_b128_nodrop', 'NC16_WithRot_LR001_b128_withdrop']

def build_cnn_model():
    """Build custom CNN model architecture."""
    try:
        from src.cnn.cnn import CNN
        model = CNN()
        logger.info(f"CNN model created: {type(model).__name__}")
        return model
    except Exception as e:
        logger.error(f"Failed to build CNN model: {str(e)}", exc_info=True)
        return None

def load_model_global():
    """
    Load model globally at app startup.
    This is called ONCE when the Flask app starts.
    
    Returns:
        torch.nn.Module: Loaded model or None if failed
    """
    logger.info("=" * 80)
    logger.info("LOADING MODEL AT APP STARTUP")
    logger.info("=" * 80)
    
    try:
        if not MODEL_DIR.exists():
            logger.error(f"Model directory not found: {MODEL_DIR}")
            return None
        
        model_files = list(MODEL_DIR.glob('*.pt'))
        if not model_files:
            logger.error(f"No .pt files found in {MODEL_DIR}")
            return None
        
        logger.info(f"Available models: {[f.name for f in model_files]}")
        
        model_file = model_files[0]
        logger.info(f"Loading model: {model_file.name}")
        
        model = build_cnn_model()
        if model is None:
            logger.error("Failed to build CNN architecture")
            return None
        
        try:
            checkpoint = torch.load(str(model_file), map_location=DEVICE)
            
            if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
                state_dict = checkpoint['model_state_dict']
            else:
                state_dict = checkpoint
            
            model.load_state_dict(state_dict, strict=False)
            logger.info("Model weights loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load weights from {model_file.name}: {str(e)}")
            return None
        
        model.eval()
        model.to(DEVICE)
        logger.info(f"Model moved to device: {DEVICE}")
        
        logger.info("=" * 80)
        logger.info("MODEL LOADED SUCCESSFULLY")
        logger.info("=" * 80)
        
        return model
        
    except Exception as e:
        logger.error(f"Model loading failed: {str(e)}", exc_info=True)
        logger.info("=" * 80)
        return None

# ============================================================================
# IMAGE PREPROCESSING
# ============================================================================

def load_and_preprocess_image(image_path):
    """
    Load and preprocess image for model prediction.
    
    Args:
        image_path: Path to image file
        
    Returns:
        torch.Tensor: Preprocessed image tensor or None if failed
    """
    try:
        img = Image.open(image_path).convert('RGB')
        img = img.resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)
        
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = (img_array - np.array(NORMALIZE_MEAN)) / np.array(NORMALIZE_STD)
        
        img_tensor = torch.from_numpy(img_array).permute(2, 0, 1)
        img_tensor = img_tensor.unsqueeze(0).to(DEVICE)
        
        logger.debug(f"Image preprocessed: {img_tensor.shape}")
        
        return img_tensor
        
    except Exception as e:
        logger.error(f"Image preprocessing failed: {str(e)}", exc_info=True)
        return None

# ============================================================================
# PREDICTION
# ============================================================================

def predict_image(image_path, model, generate_heatmap=False):
    """
    Make forgery prediction on image.
    
    Args:
        image_path: Path to image file
        model: Loaded PyTorch model
        generate_heatmap: Whether to generate Grad-CAM heatmap
        
    Returns:
        dict: Prediction result with keys:
            - label: 'REAL' or 'FAKE'
            - confidence: float (0-1)
            - heatmap_path: str or None
    """
    if model is None:
        logger.error("Model is None, cannot make prediction")
        return None
    
    try:
        img_tensor = load_and_preprocess_image(image_path)
        if img_tensor is None:
            logger.error(f"Failed to preprocess image: {image_path}")
            return None
        
        with torch.no_grad():
            output = model(img_tensor)
            
            if isinstance(output, tuple):
                output = output[0]
            
            if output.dim() > 1:
                probs = torch.softmax(output, dim=1)
                confidence = probs[0, 1].item()
            else:
                confidence = torch.sigmoid(output).item()
        
        label = 'FAKE' if confidence > 0.5 else 'REAL'
        confidence = max(0.0, min(1.0, confidence))
        
        logger.info(f"Prediction: {label} (confidence: {confidence:.4f})")
        
        heatmap_path = None
        if generate_heatmap:
            try:
                heatmap_path = generate_grad_cam_heatmap(image_path, model)
            except Exception as e:
                logger.warning(f"Heatmap generation failed: {str(e)}")
        
        return {
            'label': label,
            'confidence': confidence,
            'heatmap_path': heatmap_path
        }
        
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}", exc_info=True)
        return None

def generate_grad_cam_heatmap(image_path, model):
    """
    Generate Grad-CAM heatmap visualization.
    
    Args:
        image_path: Path to image file
        model: Loaded PyTorch model
        
    Returns:
        str: Path to saved heatmap or None if failed
    """
    try:
        img = Image.open(image_path).convert('RGB')
        img_resized = img.resize((IMAGE_SIZE, IMAGE_SIZE))
        img_array = np.array(img_resized)
        
        img_tensor = load_and_preprocess_image(image_path)
        if img_tensor is None:
            return None
        
        target_layer = None
        for name, module in model.named_modules():
            if isinstance(module, nn.Conv2d):
                target_layer = module
        
        if target_layer is None:
            logger.warning("No Conv2d layer found for Grad-CAM")
            return None
        
        activations = []
        gradients = []
        
        def forward_hook(module, input, output):
            activations.append(output.detach())
        
        def backward_hook(module, grad_input, grad_output):
            gradients.append(grad_output[0].detach())
        
        forward_handle = target_layer.register_forward_hook(forward_hook)
        backward_handle = target_layer.register_backward_hook(backward_hook)
        
        try:
            output = model(img_tensor)
            if isinstance(output, tuple):
                output = output[0]
            
            if output.dim() > 1:
                target_class = torch.argmax(output, dim=1)
                score = output[0, target_class]
            else:
                score = output.squeeze()
            
            model.zero_grad()
            score.backward()
            
            if activations and gradients:
                activation = activations[0]
                gradient = gradients[0]
                
                weights = torch.mean(gradient, dim=(2, 3), keepdim=True)
                cam = torch.sum(weights * activation, dim=1, keepdim=True)
                cam = torch.nn.functional.relu(cam)
                
                cam = cam.squeeze().cpu().numpy()
                cam = cv2.resize(cam, (IMAGE_SIZE, IMAGE_SIZE))
                cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8) * 255
                cam = cam.astype(np.uint8)
                
                heatmap = cv2.applyColorMap(cam, cv2.COLORMAP_JET)
                
                img_resized_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                img_resized_bgr = cv2.resize(img_resized_bgr, (IMAGE_SIZE, IMAGE_SIZE))
                overlay = cv2.addWeighted(img_resized_bgr, 0.6, heatmap, 0.4, 0)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                heatmap_filename = f"heatmap_{timestamp}.png"
                heatmap_path = RESULTS_DIR / heatmap_filename
                
                cv2.imwrite(str(heatmap_path), overlay)
                logger.info(f"Heatmap saved: {heatmap_filename}")
                
                return f"/static/results/{heatmap_filename}"
        
        finally:
            forward_handle.remove()
            backward_handle.remove()
        
        return None
        
    except Exception as e:
        logger.error(f"Grad-CAM generation failed: {str(e)}", exc_info=True)
        return None

# ============================================================================
# BATCH PREDICTION
# ============================================================================

def batch_predict(image_paths, model):
    """
    Make predictions on multiple images.
    
    Args:
        image_paths: List of paths to image files
        model: Loaded PyTorch model
        
    Returns:
        list: List of prediction results
    """
    results = []
    
    for image_path in image_paths:
        try:
            result = predict_image(image_path, model, generate_heatmap=False)
            if result:
                results.append({
                    'image': image_path,
                    **result
                })
        except Exception as e:
            logger.error(f"Batch prediction failed for {image_path}: {str(e)}")
    
    return results

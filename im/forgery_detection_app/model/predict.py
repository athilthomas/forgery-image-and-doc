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

# Paths
APP_DIR = Path(__file__).parent.parent  # Go up one level from 'model' to 'forgery_detection_app'
BASE_DIR = APP_DIR.parent
DATA_DIR = BASE_DIR / 'data'
MODEL_DIR = DATA_DIR / 'output' / 'pre_trained_cnn'
RESULTS_DIR = APP_DIR / 'static' / 'results'

# Device
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Image processing
IMAGE_SIZE = 128  # Model was trained with 128x128 input
NORMALIZE_MEAN = [0.485, 0.456, 0.406]
NORMALIZE_STD = [0.229, 0.224, 0.225]

# Create results directory
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

logger.info(f"Device: {DEVICE}")
logger.info(f"Model directory: {MODEL_DIR}")
logger.info(f"Results directory: {RESULTS_DIR}")

# ============================================================================
# MODEL LOADING
# ============================================================================

def get_available_models():
    """Get list of available models."""
    return ['CASIA2_WithRot_LR001_b128_nodrop', 'NC16_WithRot_LR001_b128_withdrop']

def build_cnn_model():
    """
    Build custom CNN model architecture.
    Uses src.cnn.cnn.CNN class.
    """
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
        # Check model directory exists
        if not MODEL_DIR.exists():
            logger.error(f"Model directory not found: {MODEL_DIR}")
            return None
        
        # List available model files
        model_files = list(MODEL_DIR.glob('*.pt'))
        if not model_files:
            logger.error(f"No .pt files found in {MODEL_DIR}")
            return None
        
        logger.info(f"Available models: {[f.name for f in model_files]}")
        
        # Try to load the first available model
        model_file = model_files[0]
        logger.info(f"Loading model: {model_file.name}")
        
        # Build model architecture
        model = build_cnn_model()
        if model is None:
            logger.error("Failed to build CNN architecture")
            return None
        
        # Load weights
        try:
            checkpoint = torch.load(str(model_file), map_location=DEVICE)
            
            # Extract state dict
            if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
                state_dict = checkpoint['model_state_dict']
            else:
                state_dict = checkpoint
            
            # Load weights
            model.load_state_dict(state_dict, strict=False)
            logger.info("Model weights loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load weights from {model_file.name}: {str(e)}")
            return None
        
        # Set to evaluation mode and move to device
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
    Pipeline:
    1. Load image and convert to RGB
    2. Resize to (224, 224)
    3. Normalize by dividing by 255.0
    4. Convert to numpy array (float32)
    5. Permute to (C, H, W)
    6. Add batch dimension (1, C, H, W)
    7. Convert to tensor and move to device
    
    Args:
        image_path: Path to image file
        
    Returns:
        torch.Tensor: Preprocessed image tensor shape (1, 3, 224, 224) or None if failed
    """
    try:
        logger.info(f"Loading image: {image_path}")
        
        # Step 1: Load image and convert to RGB
        img = Image.open(image_path).convert('RGB')
        logger.debug(f"Image opened, original size: {img.size}")
        
        # Step 2: Resize to (224, 224)
        img = img.resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)
        logger.debug(f"Image resized to: {img.size}")
        
        # Step 3: Normalize by dividing by 255.0
        img_array = np.array(img, dtype=np.float32) / 255.0
        logger.debug(f"Image array converted, dtype: {img_array.dtype}, shape: {img_array.shape}, range: [{img_array.min():.3f}, {img_array.max():.3f}]")
        
        # Step 4: Ensure float32 numpy array
        img_array = img_array.astype(np.float32)
        
        # Step 5: Convert to tensor and permute to (C, H, W)
        img_tensor = torch.from_numpy(img_array).permute(2, 0, 1).float()
        logger.debug(f"Tensor after permute: shape {img_tensor.shape}, dtype {img_tensor.dtype}")
        
        # Step 6: Add batch dimension (1, C, H, W)
        img_tensor = img_tensor.unsqueeze(0)
        logger.debug(f"Tensor after unsqueeze: shape {img_tensor.shape}")
        
        # Step 7: Move to device
        img_tensor = img_tensor.to(DEVICE)
        logger.info(f"Image preprocessed successfully: {img_tensor.shape}")
        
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
        return {'error': 'Model not loaded'}
    
    try:
        logger.info("="*80)
        logger.info("STARTING PREDICTION PIPELINE")
        logger.info("="*80)
        
        # Debug: Print model info
        try:
            logger.info(f"Model type: {type(model).__name__}")
            if hasattr(model, 'input_shape'):
                logger.info(f"Model input_shape attribute: {model.input_shape}")
            # Log model parameters for debugging
            param_count = 0
            for name, param in model.named_parameters():
                logger.debug(f"  Parameter '{name}': shape {tuple(param.shape)}, dtype {param.dtype}, device {param.device}")
                param_count += 1
                if param_count >= 3:
                    logger.debug(f"  ... and {len(list(model.parameters())) - 3} more parameters")
                    break
        except Exception as e:
            logger.debug(f"Could not retrieve model info: {e}")
        
        # Preprocess image
        logger.info(f"Preprocessing image: {image_path}")
        img_tensor = load_and_preprocess_image(image_path)
        if img_tensor is None:
            logger.error(f"Failed to preprocess image: {image_path}")
            return {'error': 'Image preprocessing failed - check image format and accessibility'}
        
        logger.info(f"✓ Image preprocessed. Tensor shape: {img_tensor.shape}, dtype: {img_tensor.dtype}, device: {img_tensor.device}")
        
        # Make prediction
        logger.info("Running model forward pass...")
        with torch.no_grad():
            try:
                output = model(img_tensor)
                logger.info(f"✓ Model forward pass successful. Output type: {type(output).__name__}")
            except Exception as e:
                logger.error(f"✗ Model forward pass FAILED: {str(e)}", exc_info=True)
                return {'error': f'Model forward pass failed: {str(e)}'}

            logger.info(f"Output: shape {output.shape if hasattr(output, 'shape') else 'N/A'}, dtype {output.dtype if hasattr(output, 'dtype') else 'N/A'}")
            
            # Handle different output formats
            if isinstance(output, tuple):
                logger.info(f"Output is tuple with {len(output)} elements, using first")
                output = output[0]

            logger.info(f"Processing output for prediction...")
            
            # If output is 400-D features (model.eval() mode), apply FC layer
            if hasattr(output, 'dim') and output.dim() == 2 and output.shape[1] == 400:
                logger.info(f"Output is 400-D feature vector, applying FC layer...")
                try:
                    # Apply FC layer to get class logits
                    if hasattr(model, 'fc'):
                        logits = model.fc(output)
                        logger.info(f"FC layer applied. Logits shape: {logits.shape}")
                        output = logits
                    else:
                        logger.warning(f"Model has no 'fc' attribute, using softmax on features directly")
                except Exception as e:
                    logger.error(f"Failed to apply FC layer: {str(e)}", exc_info=True)
                    return {'error': f'Failed to apply FC layer: {str(e)}'}
            
            # Get probability
            try:
                if hasattr(output, 'dim') and output.dim() > 1:
                    logger.info(f"Output shape: {output.shape}, applying softmax...")
                    probs = torch.softmax(output, dim=1)
                    logger.info(f"Softmax probabilities: {probs}")
                    
                    # Get predicted class (argmax)
                    predicted_class = torch.argmax(probs[0]).item()
                    logger.info(f"Predicted class index: {predicted_class}")
                    
                    # Get confidence of predicted class
                    confidence = float(probs[0, predicted_class].item())
                    logger.info(f"Confidence of predicted class: {confidence:.6f}")
                    
                    # Map class index to label
                    label = 'FAKE' if predicted_class == 1 else 'REAL'
                    logger.info(f"Label from class index: {label}")
                else:
                    logger.info(f"Output is 1D, applying sigmoid")
                    confidence = float(torch.sigmoid(output).item())
                    logger.info(f"Sigmoid confidence: {confidence:.6f}")
                    label = 'FAKE' if confidence > 0.5 else 'REAL'
            except Exception as conf_err:
                logger.error(f"Failed to extract confidence from output: {str(conf_err)}", exc_info=True)
                return {'error': f'Failed to extract confidence: {str(conf_err)}'}
        
        # Ensure label is set
        if 'label' not in locals():
            label = 'FAKE' if confidence > 0.5 else 'REAL'
        
        # Ensure confidence is in [0, 1]
        confidence = max(0.0, min(1.0, confidence))
        
        logger.info(f"="*80)
        logger.info(f"PREDICTION RESULT: {label} (confidence: {confidence:.6f})")
        logger.info(f"="*80)
        
        # Generate heatmap if requested
        heatmap_path = None
        if generate_heatmap:
            try:
                heatmap_path = generate_grad_cam_heatmap(image_path, model)
            except Exception as e:
                logger.warning(f"Heatmap generation failed: {str(e)}")
        
        result = {
            'label': label,
            'confidence': confidence,
            'heatmap_path': heatmap_path
        }
        logger.info(f"✓ Returning successful prediction: {result}")
        return result
    except Exception as e:
        err = f"Prediction pipeline failed: {str(e)}"
        logger.error(err, exc_info=True)
        logger.error("="*80)
        result = {'error': err}
        logger.error(f"✗ Returning error result: {result}")
        return result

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
        # Load original image
        img = Image.open(image_path).convert('RGB')
        img_resized = img.resize((IMAGE_SIZE, IMAGE_SIZE))
        img_array = np.array(img_resized)
        
        # Preprocess for model
        img_tensor = load_and_preprocess_image(image_path)
        if img_tensor is None:
            return None
        
        # Get last convolutional layer
        target_layer = None
        for name, module in model.named_modules():
            if isinstance(module, nn.Conv2d):
                target_layer = module
        
        if target_layer is None:
            logger.warning("No Conv2d layer found for Grad-CAM")
            return None
        
        # Forward pass with hook
        activations = []
        gradients = []
        
        def forward_hook(module, input, output):
            activations.append(output.detach())
        
        def backward_hook(module, grad_input, grad_output):
            gradients.append(grad_output[0].detach())
        
        forward_handle = target_layer.register_forward_hook(forward_hook)
        backward_handle = target_layer.register_backward_hook(backward_hook)
        
        try:
            # Forward pass
            output = model(img_tensor)
            if isinstance(output, tuple):
                output = output[0]
            
            # Backward pass
            if output.dim() > 1:
                target_class = torch.argmax(output, dim=1)
                score = output[0, target_class]
            else:
                score = output.squeeze()
            
            model.zero_grad()
            score.backward()
            
            # Compute Grad-CAM
            if activations and gradients:
                logger.info(f"✓ Activations shape: {activations[0].shape}, Gradients shape: {gradients[0].shape}")
                activation = activations[0]
                gradient = gradients[0]
                
                weights = torch.mean(gradient, dim=(2, 3), keepdim=True)
                cam = torch.sum(weights * activation, dim=1, keepdim=True)
                cam = torch.nn.functional.relu(cam)
                
                # Normalize
                cam = cam.squeeze().cpu().numpy()
                cam = cv2.resize(cam, (IMAGE_SIZE, IMAGE_SIZE))
                cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8) * 255
                cam = cam.astype(np.uint8)
                
                # Apply colormap
                heatmap = cv2.applyColorMap(cam, cv2.COLORMAP_JET)
                
                # Overlay on original image
                img_resized_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                img_resized_bgr = cv2.resize(img_resized_bgr, (IMAGE_SIZE, IMAGE_SIZE))
                overlay = cv2.addWeighted(img_resized_bgr, 0.6, heatmap, 0.4, 0)
                
                # Save heatmap
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                heatmap_filename = f"heatmap_{timestamp}.png"
                heatmap_path = RESULTS_DIR / heatmap_filename
                
                # Ensure directory exists
                heatmap_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Write file
                success = cv2.imwrite(str(heatmap_path), overlay)
                if success:
                    logger.info(f"✓ Heatmap saved successfully: {heatmap_filename} at {heatmap_path}")
                    result_path = f"/static/results/{heatmap_filename}"
                else:
                    logger.error(f"✗ Failed to write heatmap file: {heatmap_path}")
                    result_path = None
            else:
                logger.warning(f"✗ Grad-CAM failed: activations={bool(activations)}, gradients={bool(gradients)}")
                result_path = None
        
        except Exception as hook_err:
            logger.error(f"Grad-CAM computation failed: {str(hook_err)}", exc_info=True)
            result_path = None
        
        finally:
            forward_handle.remove()
            backward_handle.remove()
        
        return result_path
        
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

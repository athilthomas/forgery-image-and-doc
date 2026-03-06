"""
Model Package for Forgery Detection
====================================
Provides model loading and prediction functionality.
This package surface exports the functions implemented in `predict.py`.
"""

# Export the functional API implemented in predict.py so submodule imports
# like `from model.predict import ...` don't trigger errors when the package
# is imported first (Python imports the package __init__ before submodules).
from .predict import (
    load_model_global,
    predict_image,
    get_available_models,
    batch_predict,
    generate_grad_cam_heatmap
)

__all__ = [
    'load_model_global',
    'predict_image',
    'get_available_models',
    'batch_predict',
    'generate_grad_cam_heatmap'
]

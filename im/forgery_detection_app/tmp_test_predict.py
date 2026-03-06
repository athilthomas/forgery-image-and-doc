import os, sys, traceback
from models import ModelManager
from model.predict import predict_image

m = ModelManager()
model = m.load()
print('Manager loaded:', m.is_loaded(), 'model type:', type(model))
img = r'C:\Users\Anju s\Desktop\im\data\test_images\Tp_D_CNN_M_B_nat00056_nat00099_11105.jpg'
if not os.path.exists(img):
    img = r'C:\Users\Anju s\Desktop\im\data\test_images\Au_ani_00002.jpg'
print('Using image', img)
try:
    res = predict_image(img, model, generate_heatmap=False)
    print('Prediction result:', res)
except Exception:
    traceback.print_exc()
    print('Exception during predict')

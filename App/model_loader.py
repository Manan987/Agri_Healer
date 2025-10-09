import torch
import torch.nn as nn
from torchvision import models
from CNN import CNN
import os

def load_model(model_path='trained_model.pth', num_classes=39):
    """
    Load the trained model with proper error handling
    """
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = None
    
    if os.path.exists(model_path):
        try:
            # Load the state dict first to check what type of model it is
            state_dict = torch.load(model_path, map_location=device)
            
            # Check if it's a ResNet model by looking for ResNet-specific layers
            if isinstance(state_dict, dict) and any('layer' in key for key in state_dict.keys()):
                print("[INFO] Detected ResNet50 model in trained_model.pth")
                model = models.resnet50(pretrained=False)
                num_ftrs = model.fc.in_features
                model.fc = nn.Linear(num_ftrs, num_classes)
                model.load_state_dict(state_dict)
                print("[SUCCESS] ResNet50 model loaded successfully")
            else:
                # Try loading as custom CNN
                print("[INFO] Attempting to load custom CNN model")
                model = CNN(K=num_classes)
                if isinstance(state_dict, dict):
                    if 'model_state_dict' in state_dict:
                        model.load_state_dict(state_dict['model_state_dict'])
                    elif 'state_dict' in state_dict:
                        model.load_state_dict(state_dict['state_dict'])
                    else:
                        model.load_state_dict(state_dict)
                else:
                    model = state_dict
                print("[SUCCESS] Custom CNN model loaded successfully")
                
        except Exception as e:
            print(f"[WARNING] Could not load model from file: {str(e)[:100]}")
            print("[INFO] Initializing new ResNet50 model with pretrained weights")
            model = models.resnet50(pretrained=True)
            num_ftrs = model.fc.in_features
            model.fc = nn.Linear(num_ftrs, num_classes)
            print("[SUCCESS] ResNet50 initialized (using ImageNet pretrained weights)")
    else:
        print(f"[WARNING] Model file '{model_path}' not found")
        print("[INFO] Initializing new ResNet50 model with pretrained weights")
        model = models.resnet50(pretrained=True)
        num_ftrs = model.fc.in_features
        model.fc = nn.Linear(num_ftrs, num_classes)
        print("[SUCCESS] ResNet50 initialized (using ImageNet pretrained weights)")
    
    model.to(device)
    model.eval()
    
    return model, device

# Class names mapping
idx_to_classes = {
    0: 'Apple___Apple_scab',
    1: 'Apple___Black_rot',
    2: 'Apple___Cedar_apple_rust',
    3: 'Apple___healthy',
    4: 'Background_without_leaves',
    5: 'Blueberry___healthy',
    6: 'Cherry___Powdery_mildew',
    7: 'Cherry___healthy',
    8: 'Corn___Cercospora_leaf_spot Gray_leaf_spot',
    9: 'Corn___Common_rust',
    10: 'Corn___Northern_Leaf_Blight',
    11: 'Corn___healthy',
    12: 'Grape___Black_rot',
    13: 'Grape___Esca_(Black_Measles)',
    14: 'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
    15: 'Grape___healthy',
    16: 'Orange___Haunglongbing_(Citrus_greening)',
    17: 'Peach___Bacterial_spot',
    18: 'Peach___healthy',
    19: 'Pepper,_bell___Bacterial_spot',
    20: 'Pepper,_bell___healthy',
    21: 'Potato___Early_blight',
    22: 'Potato___Late_blight',
    23: 'Potato___healthy',
    24: 'Raspberry___healthy',
    25: 'Soybean___healthy',
    26: 'Squash___Powdery_mildew',
    27: 'Strawberry___Leaf_scorch',
    28: 'Strawberry___healthy',
    29: 'Tomato___Bacterial_spot',
    30: 'Tomato___Early_blight',
    31: 'Tomato___Late_blight',
    32: 'Tomato___Leaf_Mold',
    33: 'Tomato___Septoria_leaf_spot',
    34: 'Tomato___Spider_mites Two-spotted_spider_mite',
    35: 'Tomato___Target_Spot',
    36: 'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
    37: 'Tomato___Tomato_mosaic_virus',
    38: 'Tomato___healthy'
}

import os
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, jsonify
from PIL import Image, ImageEnhance
import torchvision.transforms.functional as TF
import numpy as np
import torch
import pandas as pd
import torch.nn as nn
from torchvision import transforms
from groq import Groq
import base64
from io import BytesIO
from model_loader import load_model

load_dotenv()

# Configure Groq AI
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

disease_info = pd.read_csv('disease_info.csv', encoding='cp1252')
supplement_info = pd.read_csv('supplement_info.csv', encoding='cp1252')

# Load the trained model with improved loader
model, device = load_model('trained_model.pth', num_classes=39)

# Enhanced image preprocessing pipeline
transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def preprocess_image(image_path):
    """
    Enhanced image preprocessing for better prediction accuracy
    """
    try:
        # Open and convert to RGB
        img = Image.open(image_path).convert('RGB')
        
        # Enhance image quality
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.5)
        
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        return img
    except Exception as e:
        print(f"Image preprocessing error: {e}")
        return Image.open(image_path).convert('RGB')

def predict(image_path):
    """
    Predict plant disease from image with enhanced accuracy
    """
    try:
        print(f"\n{'='*50}")
        print(f"Starting prediction for: {image_path}")
        
        # Preprocess image
        img = preprocess_image(image_path)
        print(f"[OK] Image loaded and preprocessed")
        
        # Transform image
        img_tensor = transform(img).unsqueeze(0).to(device)
        print(f"[OK] Image transformed to tensor: {img_tensor.shape}")
        
        # Predict
        with torch.no_grad():
            output = model(img_tensor)
            probabilities = torch.nn.functional.softmax(output, dim=1)
            confidence, predicted_class = torch.max(probabilities, 1)
            
            predicted_idx = predicted_class.item()
            confidence_score = confidence.item() * 100
            
            print(f"[OK] Prediction complete")
            print(f"  -> Predicted Class: {predicted_idx}")
            print(f"  -> Confidence: {confidence_score:.2f}%")
            print(f"  -> Disease: {disease_info['disease_name'][predicted_idx]}")
            print(f"{'='*50}\n")
            
        return predicted_idx
        
    except Exception as e:
        print(f"[ERROR] Prediction error: {e}")
        import traceback
        traceback.print_exc()
        print(f"{'='*50}\n")
        return 0

app = Flask(__name__)

@app.route('/')
def home_page():
    return render_template('home.html')

@app.route('/contact')
def contact():
    return render_template('contact-us.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/chat')
def chat_page():
    return render_template('chat.html')

@app.route('/index')
def ai_engine_page():
    return render_template('index.html')
    #comment

@app.route('/mobile-device')
def mobile_device_detected_page():
    return render_template('mobile-device.html')

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        try:
            image = request.files['image']
            if not image or image.filename == '':
                return "No image uploaded", 400
            
            # Generate unique filename with timestamp
            import time
            timestamp = str(int(time.time() * 1000))
            file_ext = os.path.splitext(image.filename)[1]
            filename = f"upload_{timestamp}{file_ext}"
            
            # Ensure uploads directory exists
            upload_dir = 'static/uploads'
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save with unique filename
            file_path = os.path.join(upload_dir, filename)
            image.save(file_path)
            print(f"Image saved to: {file_path}")
            
            # Predict the disease
            pred = predict(file_path)
            
            # Get disease information
            title = disease_info['disease_name'][pred]
            description = disease_info['description'][pred]
            prevent = disease_info['Possible Steps'][pred]
            image_url = disease_info['image_url'][pred]
            supplement_name = supplement_info['supplement name'][pred]
            supplement_image_url = supplement_info['supplement image'][pred]
            supplement_buy_link = supplement_info['buy link'][pred]
            
            # Pass the uploaded image path to display
            uploaded_image_path = f"/static/uploads/{filename}"
            
            return render_template('submit.html', title=title, desc=description, prevent=prevent,
                                   image_url=image_url, pred=pred, sname=supplement_name, 
                                   simage=supplement_image_url, buy_link=supplement_buy_link,
                                   uploaded_image=uploaded_image_path)
        except Exception as e:
            print(f"Error in submit: {e}")
            import traceback
            traceback.print_exc()
            return f"Error processing image: {str(e)}", 500

@app.route('/market', methods=['GET', 'POST'])
def market():
    return render_template('market.html', supplement_image=list(supplement_info['supplement image']),
                           supplement_name=list(supplement_info['supplement name']), disease=list(disease_info['disease_name']), buy=list(supplement_info['buy link']))

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        image_data = data.get('image', None)
        
        # Create context for AGRI_HEALER
        context = "You are AGRI_HEALER AI assistant, an expert in plant disease detection and agricultural solutions. Provide helpful, accurate information about plant diseases, treatments, and farming practices. Keep responses concise and actionable."
        
        if image_data:
            # For image analysis, provide general plant health advice
            prompt = f"{context}\n\nUser uploaded a plant image and asks: {message}. Provide general plant disease analysis guidance and common treatment recommendations."
        else:
            # Text-only response
            prompt = f"{context}\n\nUser: {message}"
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama-3.1-8b-instant",
        )
        
        return jsonify({'response': chat_completion.choices[0].message.content})
        
    except Exception as e:
        return jsonify({'error': f'Chat service unavailable: {str(e)}'})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        image_data = data.get('image', None)
        user_language = data.get('language', 'en-US')
        
        # Create context for AGRI_HEALER with language support
        language_instructions = {
            'hi-IN': 'Respond in Hindi (हिंदी) language.',
            'bn-IN': 'Respond in Bengali (বাংলা) language.',
            'te-IN': 'Respond in Telugu (తెలుగు) language.',
            'mr-IN': 'Respond in Marathi (मराठी) language.',
            'ta-IN': 'Respond in Tamil (தமிழ்) language.',
            'gu-IN': 'Respond in Gujarati (ગુજરાતી) language.',
            'kn-IN': 'Respond in Kannada (ಕನ್ನಡ) language.',
            'ml-IN': 'Respond in Malayalam (മലയാളം) language.',
            'pa-IN': 'Respond in Punjabi (ਪੰਜਾਬੀ) language.'
        }
        
        lang_instruction = language_instructions.get(user_language, 'Respond in English.')
        context = f"You are AGRI_HEALER AI assistant, an expert in plant disease detection and agricultural solutions. Provide helpful, accurate information about plant diseases, treatments, and farming practices. Keep responses concise and actionable. {lang_instruction}"
        
        if image_data:
            # For image analysis, provide general plant health advice
            prompt = f"{context}\n\nUser uploaded a plant image and asks: {message}. Provide general plant disease analysis guidance and common treatment recommendations."
        else:
            # Text-only response
            prompt = f"{context}\n\nUser: {message}"
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama-3.1-8b-instant",
        )
        
        return jsonify({'response': chat_completion.choices[0].message.content})
        
    except Exception as e:
        return jsonify({'error': f'Chat service unavailable: {str(e)}'})

# Vercel serverless function handler
app = app

if __name__ == '__main__':
    print("\n" + "="*60)
    print("AGRI_HEALER - Plant Disease Detection System")
    print("="*60)
    print(f"[OK] Model loaded on: {device}")
    print(f"[OK] Total disease classes: 39")
    print(f"[OK] Server starting on: http://localhost:5001")
    print("="*60 + "\n")
    app.run(debug=True, port=5001)

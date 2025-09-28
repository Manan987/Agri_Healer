import os
from flask import Flask, redirect, render_template, request, jsonify
from PIL import Image
import torchvision.transforms.functional as TF
import numpy as np
import torch
import pandas as pd
import torch.nn as nn
from torchvision import transforms
from groq import Groq
import base64
from io import BytesIO

# Configure Groq AI
client = Groq(api_key=os.getenv('GROQ_API_KEY', 'GROQ_API_KEY_REMOVED'))

disease_info = pd.read_csv('disease_info.csv', encoding='cp1252')
supplement_info = pd.read_csv('supplement_info.csv', encoding='cp1252')

# Load the trained model
try:
    model = torch.load('trained_model.pth', map_location=torch.device('cpu'))
    model.eval()
except:
    # Fallback model if trained model not found
    class TempModel(nn.Module):
        def __init__(self):
            super(TempModel, self).__init__()
            self.conv1 = nn.Conv2d(3, 38, (3, 3))  # 38 classes for plant diseases
            self.pool = nn.AdaptiveAvgPool2d((1, 1))
            self.flatten = nn.Flatten()
            
        def forward(self, x):
            x = self.conv1(x)
            x = self.pool(x)
            x = self.flatten(x)
            return x
    
    model = TempModel()
    model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

def predict(image_path):
    try:
        img = Image.open(image_path)
        img = transform(img)
        
        with torch.no_grad():
            output = model(img.unsqueeze(0))
            predicted_class = torch.argmax(output, dim=1)
            
        return predicted_class.item()
    except Exception as e:
        print(f"Prediction error: {e}")
        return 0  # Return default class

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
        image = request.files['image']
        filename = image.filename
        file_path = os.path.join('static/uploads', filename)
        image.save(file_path)
        print(file_path)
        pred = predict(file_path)  # Call the predict function here
        title = disease_info['disease_name'][pred]
        description = disease_info['description'][pred]
        prevent = disease_info['Possible Steps'][pred]
        image_url = disease_info['image_url'][pred]
        supplement_name = supplement_info['supplement name'][pred]
        supplement_image_url = supplement_info['supplement image'][pred]
        supplement_buy_link = supplement_info['buy link'][pred]
        return render_template('submit.html', title=title, desc=description, prevent=prevent,
                               image_url=image_url, pred=pred, sname=supplement_name, simage=supplement_image_url, buy_link=supplement_buy_link)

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
    app.run(debug=True, port=5001)

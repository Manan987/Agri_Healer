import os
from flask import Flask, redirect, render_template, request, jsonify
from PIL import Image
import numpy as np
import pandas as pd
from groq import Groq
import base64
from io import BytesIO
import random

# Configure Groq AI
client = Groq(api_key=os.getenv('GROQ_API_KEY', 'GROQ_API_KEY_REMOVED'))

# Load data files
disease_info = pd.read_csv('disease_info.csv', encoding='cp1252')
supplement_info = pd.read_csv('supplement_info.csv', encoding='cp1252')

def predict(image_path):
    """
    Simplified prediction function for Vercel deployment
    Returns a random disease class for demo purposes
    """
    try:
        # For demo purposes, return a random prediction
        # In production, this would use the actual ML model
        return random.randint(0, min(37, len(disease_info) - 1))
    except Exception as e:
        print(f"Prediction error: {e}")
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

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        try:
            image = request.files['image']
            filename = image.filename
            
            # For Vercel, we'll use a simplified prediction
            pred = predict(None)  # Simplified for demo
            
            title = disease_info['disease_name'][pred]
            description = disease_info['description'][pred]
            prevent = disease_info['Possible Steps'][pred]
            image_url = disease_info['image_url'][pred]
            supplement_name = supplement_info['supplement name'][pred]
            supplement_image_url = supplement_info['supplement image'][pred]
            supplement_buy_link = supplement_info['buy link'][pred]
            
            return render_template('submit.html', title=title, desc=description, prevent=prevent,
                                   image_url=image_url, pred=pred, sname=supplement_name, 
                                   simage=supplement_image_url, buy_link=supplement_buy_link)
        except Exception as e:
            return jsonify({'error': f'Processing failed: {str(e)}'})

@app.route('/market')
def market():
    return render_template('market.html', 
                           supplement_image=list(supplement_info['supplement image']),
                           supplement_name=list(supplement_info['supplement name']), 
                           disease=list(disease_info['disease_name']), 
                           buy=list(supplement_info['buy link']))

@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        context = "You are AGRI_HEALER AI assistant, an expert in plant disease detection and agricultural solutions. Provide helpful, accurate information about plant diseases, treatments, and farming practices. Keep responses concise and actionable."
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": f"{context}\n\nUser: {message}"}],
            model="llama-3.1-8b-instant",
        )
        
        return jsonify({'response': chat_completion.choices[0].message.content})
        
    except Exception as e:
        return jsonify({'error': f'Chat service unavailable: {str(e)}'})

# Health check endpoint
@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'AGRI_HEALER'})

# Vercel handler
app = app
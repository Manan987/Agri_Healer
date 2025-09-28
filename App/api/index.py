import os
from flask import Flask, render_template, request, jsonify
import json
import random

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Hardcoded data to avoid pandas issues
DISEASE_DATA = [
    {
        'disease_name': 'Apple Scab',
        'description': 'A fungal disease that affects apple trees, causing dark, scaly lesions on leaves and fruit.',
        'Possible Steps': 'Apply fungicide sprays, remove infected leaves, ensure good air circulation',
        'image_url': 'apple_scab.jpg'
    },
    {
        'disease_name': 'Tomato Blight',
        'description': 'A disease that causes brown spots on tomato leaves and can destroy the entire plant.',
        'Possible Steps': 'Remove affected leaves, apply copper-based fungicide, avoid overhead watering',
        'image_url': 'tomato_blight.jpg'
    },
    {
        'disease_name': 'Grape Black Rot',
        'description': 'A fungal disease that causes black spots on grape leaves and fruit.',
        'Possible Steps': 'Prune affected areas, apply fungicide, ensure good ventilation',
        'image_url': 'grape_black_rot.jpg'
    },
    {
        'disease_name': 'Corn Leaf Spot',
        'description': 'Circular to oval spots with gray centers and brown margins on corn leaves.',
        'Possible Steps': 'Crop rotation, fungicide application, resistant varieties',
        'image_url': 'corn_leaf_spot.jpg'
    }
]

SUPPLEMENT_DATA = [
    {
        'supplement_name': 'Organic Fungicide',
        'supplement_image': 'fungicide.jpg',
        'buy_link': '#'
    },
    {
        'supplement_name': 'Copper Spray',
        'supplement_image': 'copper_spray.jpg',
        'buy_link': '#'
    },
    {
        'supplement_name': 'Plant Booster',
        'supplement_image': 'plant_booster.jpg',
        'buy_link': '#'
    }
]

def predict_disease():
    """Simple prediction for demo"""
    return random.randint(0, len(DISEASE_DATA) - 1)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact-us.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/index')
def ai_engine():
    return render_template('index.html')

@app.route('/chat')
def chat_page():
    return render_template('chat.html')

@app.route('/market')
def market():
    supplement_images = [item['supplement_image'] for item in SUPPLEMENT_DATA]
    supplement_names = [item['supplement_name'] for item in SUPPLEMENT_DATA]
    disease_names = [item['disease_name'] for item in DISEASE_DATA]
    buy_links = [item['buy_link'] for item in SUPPLEMENT_DATA]
    
    return render_template('market.html',
                         supplement_image=supplement_images,
                         supplement_name=supplement_names,
                         disease=disease_names,
                         buy=buy_links)

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        pred = predict_disease()
        disease = DISEASE_DATA[pred]
        supplement = SUPPLEMENT_DATA[pred % len(SUPPLEMENT_DATA)]
        
        return render_template('submit.html',
                             title=disease['disease_name'],
                             desc=disease['description'],
                             prevent=disease['Possible Steps'],
                             image_url=disease['image_url'],
                             pred=pred,
                             sname=supplement['supplement_name'],
                             simage=supplement['supplement_image'],
                             buy_link=supplement['buy_link'])
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        # Simple responses for demo
        responses = [
            "Thank you for using AGRI_HEALER! For plant disease detection, please upload a clear image of the affected leaf.",
            "AGRI_HEALER can help identify common plant diseases. Make sure your image is well-lit and focused.",
            "For best results, take photos during daylight and ensure the diseased area is clearly visible.",
            "Our AI can detect diseases in tomatoes, apples, grapes, corn, and many other crops.",
            "Upload a high-quality image of the affected plant part for accurate disease identification."
        ]
        
        response = random.choice(responses)
        return jsonify({'response': response})
        
    except Exception as e:
        return jsonify({'error': 'Chat service temporarily unavailable'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'AGRI_HEALER'})

# This is important for Vercel
if __name__ == '__main__':
    app.run(debug=True)

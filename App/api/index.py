import os
from flask import Flask, render_template, request, jsonify
import pandas as pd
import random

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Load data files
try:
    disease_info = pd.read_csv('../disease_info.csv', encoding='cp1252')
    supplement_info = pd.read_csv('../supplement_info.csv', encoding='cp1252')
except:
    # Fallback data
    disease_info = pd.DataFrame({
        'disease_name': ['Apple Scab', 'Tomato Blight'],
        'description': ['Common apple disease', 'Tomato leaf disease'],
        'Possible Steps': ['Apply fungicide', 'Remove affected leaves'],
        'image_url': ['apple_scab.jpg', 'tomato_blight.jpg']
    })
    supplement_info = pd.DataFrame({
        'supplement name': ['Fungicide A', 'Organic Spray'],
        'supplement image': ['fungicide.jpg', 'spray.jpg'],
        'buy link': ['#', '#']
    })

def predict_disease():
    """Simple prediction for demo"""
    return random.randint(0, len(disease_info) - 1)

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
    return render_template('market.html',
                         supplement_image=list(supplement_info['supplement image']),
                         supplement_name=list(supplement_info['supplement name']),
                         disease=list(disease_info['disease_name']),
                         buy=list(supplement_info['buy link']))

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        pred = predict_disease()
        title = disease_info['disease_name'].iloc[pred]
        description = disease_info['description'].iloc[pred]
        prevent = disease_info['Possible Steps'].iloc[pred]
        image_url = disease_info['image_url'].iloc[pred]
        supplement_name = supplement_info['supplement name'].iloc[pred]
        supplement_image_url = supplement_info['supplement image'].iloc[pred]
        supplement_buy_link = supplement_info['buy link'].iloc[pred]
        
        return render_template('submit.html',
                             title=title, desc=description, prevent=prevent,
                             image_url=image_url, pred=pred,
                             sname=supplement_name, simage=supplement_image_url,
                             buy_link=supplement_buy_link)
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        # Simple response for demo
        responses = [
            "Thank you for using AGRI_HEALER! For plant disease detection, please upload a clear image of the affected leaf.",
            "AGRI_HEALER can help identify 38+ plant diseases. Make sure your image is well-lit and focused.",
            "For best results, take photos during daylight and ensure the diseased area is clearly visible.",
            "Our AI can detect diseases in tomatoes, apples, grapes, corn, and many other crops."
        ]
        
        response = random.choice(responses)
        return jsonify({'response': response})
        
    except Exception as e:
        return jsonify({'error': 'Chat service temporarily unavailable'})

if __name__ == '__main__':
    app.run(debug=True)
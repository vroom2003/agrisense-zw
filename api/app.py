# api/app.py
from flask import Flask, jsonify, request
import pandas as pd
import json
from datetime import datetime

# Create Flask app
app = Flask(__name__)

# Helper function to load data
def load_ndvi_data():
    """Load NDVI data from CSV"""
    try:
        df = pd.read_csv('data/ndvi_data.csv')
        df['date'] = pd.to_datetime(df['date'])
        return df
    except FileNotFoundError:
        return pd.DataFrame()

def load_yield_data():
    """Load yield data from CSV"""
    try:
        return pd.read_csv('data/yield_data.csv')
    except FileNotFoundError:
        return pd.DataFrame()

# Home route
@app.route('/')
def home():
    return jsonify({
        'message': 'Welcome to AgriSense ZW API',
        'version': '1.0',
        'endpoints': {
            '/api/health': 'Check if API is running',
            '/api/districts': 'List all districts',
            '/api/ndvi/<district>': 'Get NDVI data for district',
            '/api/yield': 'Get yield data'
        }
    })

# Health check
@app.route('/api/health')
def health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

# List districts
@app.route('/api/districts')
def get_districts():
    df = load_ndvi_data()
    if not df.empty:
        districts = df['district'].unique().tolist()
    else:
        districts = ['Mashonaland East', 'Mashonaland West', 'Masvingo',
                    'Manicaland', 'Midlands']
    
    return jsonify({
        'districts': districts,
        'count': len(districts)
    })

# Get NDVI data for a district
@app.route('/api/ndvi/<district>')
def get_ndvi(district):
    df = load_ndvi_data()
    
    if df.empty:
        return jsonify({'error': 'No data available'}), 404
    
    # Filter for district
    district_data = df[df['district'] == district]
    
    if district_data.empty:
        return jsonify({'error': f'District {district} not found'}), 404
    
    # Convert to list of dictionaries
    data = district_data.to_dict(orient='records')
    
    # Convert dates to strings
    for item in data:
        item['date'] = item['date'].isoformat() if hasattr(item['date'], 'isoformat') else str(item['date'])
    
    return jsonify({
        'district': district,
        'count': len(data),
        'data': data[:100]  # Return first 100 records only
    })

# Get yield data
@app.route('/api/yield')
def get_yield():
    df = load_yield_data()
    
    if df.empty:
        return jsonify({'error': 'No yield data available'}), 404
    
    # Get query parameters
    district = request.args.get('district')
    crop = request.args.get('crop')
    year = request.args.get('year')
    
    # Filter data
    filtered_df = df.copy()
    
    if district:
        filtered_df = filtered_df[filtered_df['district'] == district]
    if crop:
        filtered_df = filtered_df[filtered_df['crop'] == crop]
    if year:
        filtered_df = filtered_df[filtered_df['year'] == int(year)]
    
    return jsonify({
        'data': filtered_df.to_dict(orient='records'),
        'count': len(filtered_df)
    })

# Simple prediction endpoint
@app.route('/api/predict', methods=['POST'])
def predict():
    """Simple yield prediction"""
    try:
        # Get data from request
        data = request.json
        
        district = data.get('district', 'Unknown')
        crop = data.get('crop', 'maize')
        ndvi = data.get('ndvi', 0.5)
        
        # Very simple prediction formula
        if crop == 'maize':
            base = 1.5
        elif crop == 'sorghum':
            base = 0.8
        else:
            base = 0.6
        
        # Adjust by NDVI
        predicted = base * (ndvi / 0.6)  # Normalize to 0.6
        
        # Add some random variation
        import random
        predicted *= random.uniform(0.9, 1.1)
        
        return jsonify({
            'district': district,
            'crop': crop,
            'predicted_yield': round(predicted, 2),
            'units': 'tons/hectare',
            'confidence': round(random.uniform(0.7, 0.9), 2)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Run the app
if __name__ == '__main__':
    print("Starting AgriSense ZW API...")
    print("API will be available at: http://localhost:5000")
    print("Try visiting: http://localhost:5000/api/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
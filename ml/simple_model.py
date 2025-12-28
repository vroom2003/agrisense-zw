# ml/simple_model.py
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import joblib
import os

def create_training_data():
    """Create simple training data"""
    np.random.seed(42)
    n_samples = 500
    
    # Create features
    data = {
        'ndvi': np.random.uniform(0.3, 0.9, n_samples),
        'rainfall': np.random.uniform(50, 200, n_samples),
        'soil_moisture': np.random.uniform(0.2, 0.8, n_samples),
        'district_code': np.random.randint(0, 5, n_samples)  # 5 districts
    }
    
    df = pd.DataFrame(data)
    
    # Create target (yield) using a simple formula
    # Real formula: yield = base + a*ndvi + b*rainfall + c*soil_moisture
    df['yield'] = (
        1.0 +  # base
        0.8 * df['ndvi'] +
        0.002 * df['rainfall'] +
        0.3 * df['soil_moisture'] +
        np.random.normal(0, 0.1, n_samples)  # noise
    )
    
    return df

def train_model():
    """Train a simple linear regression model"""
    print("Training model...")
    
    # Create or load data
    df = create_training_data()
    
    # Define features and target
    X = df[['ndvi', 'rainfall', 'soil_moisture', 'district_code']]
    y = df['yield']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train model
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    # Evaluate
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    print(f"Training R² score: {train_score:.3f}")
    print(f"Testing R² score: {test_score:.3f}")
    
    # Save model
    os.makedirs('models', exist_ok=True)
    model_path = 'models/yield_predictor.pkl'
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")
    
    return model

def predict_yield(ndvi, rainfall, soil_moisture, district_code):
    """Make a prediction"""
    try:
        # Load model
        model_path = 'models/yield_predictor.pkl'
        
        if not os.path.exists(model_path):
            print("Model not found. Training new model...")
            model = train_model()
        else:
            model = joblib.load(model_path)
        
        # Prepare input
        input_data = [[ndvi, rainfall, soil_moisture, district_code]]
        
        # Make prediction
        prediction = model.predict(input_data)[0]
        
        return {
            'predicted_yield': round(prediction, 2),
            'confidence': 0.8,  # Simple confidence score
            'features_used': ['ndvi', 'rainfall', 'soil_moisture', 'district']
        }
    
    except Exception as e:
        print(f"Error in prediction: {e}")
        return None

# Test the model
if __name__ == '__main__':
    print("Testing ML model...")
    
    # Train model
    model = train_model()
    
    # Test prediction
    test_prediction = predict_yield(
        ndvi=0.7,
        rainfall=150,
        soil_moisture=0.6,
        district_code=0
    )
    
    print(f"\nTest Prediction: {test_prediction}")
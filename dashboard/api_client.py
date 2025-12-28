# dashboard/api_client.py - FIXED VERSION
import requests
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

class AgriSenseClient:
    """Client to connect to our Flask API"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
    
    def check_health(self):
        """Check if API is running"""
        try:
            response = requests.get(f"{self.base_url}/api/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_districts(self):
        """Get list of available districts"""
        try:
            response = requests.get(f"{self.base_url}/api/districts")
            if response.status_code == 200:
                return response.json().get('districts', [])
        except:
            pass
        return []
    
    def get_ndvi_data(self, district, limit=100):
        """Get NDVI data for a district"""
        try:
            response = requests.get(f"{self.base_url}/api/ndvi/{district}")
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data.get('data', []))
                if not df.empty and 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date'])
                return df
        except Exception as e:
            st.error(f"Error fetching data: {e}")
        return pd.DataFrame()
    
    def get_yield_data(self, district=None, crop=None):
        """Get yield data with optional filters"""
        try:
            params = {}
            if district:
                params['district'] = district
            if crop:
                params['crop'] = crop
            
            response = requests.get(f"{self.base_url}/api/yield", params=params)
            if response.status_code == 200:
                data = response.json()
                return pd.DataFrame(data.get('data', []))
        except Exception as e:
            st.error(f"Error fetching yield data: {e}")
        return pd.DataFrame()
    
    def predict_yield(self, district, crop, ndvi=None, rainfall=None):
        """Predict yield for given parameters"""
        try:
            payload = {
                'district': district,
                'crop': crop
            }
            if ndvi is not None:
                payload['ndvi'] = ndvi
            if rainfall is not None:
                payload['rainfall'] = rainfall
            
            response = requests.post(f"{self.base_url}/api/predict", json=payload)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            st.error(f"Error predicting yield: {e}")
        return None
# data_pipeline/mock_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_mock_ndvi_data():
    """
    Creates fake NDVI data for testing
    NDVI = Normalized Difference Vegetation Index
    (Measures how green/healthy plants are)
    """
    
    # Create dates for 2 years
    dates = pd.date_range(start='2022-01-01', end='2023-12-31', freq='D')
    
    # Districts in Zimbabwe
    districts = ['Mashonaland East', 'Mashonaland West', 'Masvingo', 
                 'Manicaland', 'Midlands']
    
    all_data = []
    
    for district in districts:
        # Each district has different patterns
        if 'Mashonaland' in district:
            base_ndvi = 0.6  # Good soil
        elif district == 'Masvingo':
            base_ndvi = 0.4  # Drier area
        else:
            base_ndvi = 0.5  # Average
        
        for date in dates:
            # Add seasonal pattern (higher in rainy season)
            month = date.month
            if month in [11, 12, 1, 2, 3]:  # Rainy season
                seasonal = 0.2
            else:
                seasonal = -0.1
            
            # Add some random variation
            random_noise = np.random.normal(0, 0.05)
            
            # Calculate final NDVI
            ndvi = base_ndvi + seasonal + random_noise
            ndvi = max(0.1, min(0.9, ndvi))  # Keep between 0.1-0.9
            
            # Create rainfall (mm)
            if month in [11, 12, 1, 2, 3]:
                rainfall = np.random.uniform(50, 200)
            else:
                rainfall = np.random.uniform(0, 50)
            
            all_data.append({
                'date': date,
                'district': district,
                'ndvi': round(ndvi, 3),
                'rainfall_mm': round(rainfall, 1),
                'soil_moisture': round(np.random.uniform(0.2, 0.8), 2)
            })
    
    # Convert to DataFrame
    df = pd.DataFrame(all_data)
    
    # Save to CSV
    df.to_csv('data/ndvi_data.csv', index=False)
    print(f"Created mock data with {len(df)} records")
    print(f"Saved to data/ndvi_data.csv")
    
    return df

def create_mock_yield_data():
    """Create fake historical yield data"""
    
    districts = ['Mashonaland East', 'Mashonaland West', 'Masvingo', 
                 'Manicaland', 'Midlands']
    crops = ['maize', 'sorghum', 'millet']
    years = [2020, 2021, 2022, 2023]
    
    data = []
    
    for district in districts:
        for crop in crops:
            for year in years:
                # Base yield by crop
                if crop == 'maize':
                    base_yield = 1.5
                elif crop == 'sorghum':
                    base_yield = 0.8
                else:  # millet
                    base_yield = 0.6
                
                # Adjust by district
                if 'Mashonaland' in district:
                    district_factor = 1.2  # Good area
                elif district == 'Masvingo':
                    district_factor = 0.8  # Drier area
                else:
                    district_factor = 1.0
                
                # Add some randomness
                random_factor = np.random.uniform(0.9, 1.1)
                
                # Calculate final yield
                yield_value = base_yield * district_factor * random_factor
                
                data.append({
                    'year': year,
                    'district': district,
                    'crop': crop,
                    'yield_tons_per_ha': round(yield_value, 2)
                })
    
    df = pd.DataFrame(data)
    df.to_csv('data/yield_data.csv', index=False)
    print(f"Created yield data with {len(df)} records")
    print(f"Saved to data/yield_data.csv")
    
    return df

# Run this to create data
if __name__ == '__main__':
    print("🌽 Creating mock data for AgriSense ZW...")
    ndvi_df = create_mock_ndvi_data()
    yield_df = create_mock_yield_data()
    
    print("\n📊 Sample NDVI Data:")
    print(ndvi_df.head())
    
    print("\n📊 Sample Yield Data:")
    print(yield_df.head())
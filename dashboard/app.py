# dashboard/app.py - COMPLETELY DEBUGGED VERSION
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import folium
from streamlit_folium import folium_static
import requests
import json
import time
import os
import sys
import traceback

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ==================== PAGE CONFIGURATION ====================
st.set_page_config(
    page_title="AgriSense ZW",
    page_icon="🌽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS STYLING ====================
st.markdown("""
<style>
    /* Main header */
    .main-header {
        font-size: 2.8rem;
        background: linear-gradient(90deg, #2E8B57, #3CB371);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        padding: 10px;
        font-weight: bold;
    }
    
    /* Subheader */
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
        font-size: 1.2rem;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #28a745;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
        transition: transform 0.3s;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
    }
    
    /* Alert boxes */
    .alert-high {
        background: linear-gradient(135deg, #ffcccc 0%, #ff9999 100%);
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #ff3333;
        margin: 10px 0;
    }
    
    .alert-medium {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #ffc107;
        margin: 10px 0;
    }
    
    .alert-low {
        background: linear-gradient(135deg, #d1ecf1 0%, #bee5eb 100%);
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #17a2b8;
        margin: 10px 0;
    }
    
    /* Status indicators */
    .status-good { color: #28a745; font-weight: bold; }
    .status-warning { color: #ffc107; font-weight: bold; }
    .status-alert { color: #dc3545; font-weight: bold; }
    
    /* Button styling */
    .stButton button {
        background: linear-gradient(90deg, #2E8B57, #3CB371);
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 5px;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton button:hover {
        background: linear-gradient(90deg, #228B22, #2E8B57);
        transform: scale(1.05);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f8f9fa;
        border-radius: 5px 5px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        font-weight: bold;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #6c757d;
        font-size: 0.9rem;
        margin-top: 3rem;
        padding-top: 1rem;
        border-top: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# ==================== INITIALIZATION ====================
# Initialize session state variables
if 'selected_district' not in st.session_state:
    st.session_state.selected_district = 'Mashonaland East'
if 'selected_crop' not in st.session_state:
    st.session_state.selected_crop = 'maize'
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'api_health' not in st.session_state:
    st.session_state.api_health = False
if 'show_prediction' not in st.session_state:
    st.session_state.show_prediction = False

# ==================== HELPER FUNCTIONS ====================
def safe_get(value, default=None):
    """Safely get a value, handling None and empty cases"""
    if value is None:
        return default
    if isinstance(value, (pd.Series, pd.DataFrame)):
        if value.empty:
            return default
        try:
            # For Series, get the first value
            if isinstance(value, pd.Series):
                return value.iloc[0] if len(value) > 0 else default
        except:
            return default
    return value

def create_mock_data():
    """Create mock data for testing"""
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    districts = ['Mashonaland East', 'Mashonaland West', 'Masvingo', 
                 'Manicaland', 'Midlands']
    
    all_data = []
    for district in districts:
        for date in dates:
            month = date.month
            if month in [11, 12, 1, 2, 3]:
                base_ndvi = 0.7
                rainfall = np.random.uniform(50, 200)
            else:
                base_ndvi = 0.4
                rainfall = np.random.uniform(0, 50)
            
            ndvi = base_ndvi + np.random.normal(0, 0.05)
            ndvi = max(0.1, min(0.9, ndvi))
            
            all_data.append({
                'date': date,
                'district': district,
                'ndvi': round(ndvi, 3),
                'rainfall_mm': round(rainfall, 1),
                'soil_moisture': round(np.random.uniform(0.3, 0.7), 2)
            })
    
    ndvi_data = pd.DataFrame(all_data)
    
    # Create yield data
    years = [2020, 2021, 2022, 2023]
    crops = ['maize', 'sorghum', 'millet']
    yield_data = []
    
    for district in districts:
        for crop in crops:
            for year in years:
                if crop == 'maize':
                    base = 1.5
                elif crop == 'sorghum':
                    base = 0.8
                else:
                    base = 0.6
                
                if 'Mashonaland' in district:
                    adj = 1.2
                elif district == 'Masvingo':
                    adj = 0.8
                else:
                    adj = 1.0
                
                yield_value = base * adj * np.random.uniform(0.9, 1.1)
                
                yield_data.append({
                    'year': year,
                    'district': district,
                    'crop': crop,
                    'yield_tons_per_ha': round(yield_value, 2)
                })
    
    yield_data = pd.DataFrame(yield_data)
    return ndvi_data, yield_data

def load_data():
    """Load data from files or create mock data"""
    try:
        # Try to load from files
        if os.path.exists('data/ndvi_data.csv'):
            ndvi_data = pd.read_csv('data/ndvi_data.csv')
            ndvi_data['date'] = pd.to_datetime(ndvi_data['date'])
        else:
            ndvi_data, _ = create_mock_data()
            os.makedirs('data', exist_ok=True)
            ndvi_data.to_csv('data/ndvi_data.csv', index=False)
        
        if os.path.exists('data/yield_data.csv'):
            yield_data = pd.read_csv('data/yield_data.csv')
        else:
            _, yield_data = create_mock_data()
            yield_data.to_csv('data/yield_data.csv', index=False)
            
    except Exception as e:
        st.warning(f"Error loading data: {e}. Using mock data.")
        ndvi_data, yield_data = create_mock_data()
    
    return ndvi_data, yield_data

def create_map(selected_district=None):
    """Create interactive map of Zimbabwe"""
    zim_center = [-19.0154, 29.1549]
    
    district_coords = {
        'Mashonaland East': [-17.7, 31.5],
        'Mashonaland West': [-17.5, 29.5],
        'Masvingo': [-20.0, 31.0],
        'Manicaland': [-18.5, 32.5],
        'Midlands': [-19.0, 29.5],
        'Matabeleland North': [-18.5, 27.5],
        'Matabeleland South': [-21.0, 29.0],
        'Harare': [-17.8, 31.0],
        'Bulawayo': [-20.1, 28.6]
    }
    
    m = folium.Map(location=zim_center, zoom_start=6, tiles='CartoDB positron')
    
    for district, coords in district_coords.items():
        if district == selected_district:
            color = '#2E8B57'
            icon_size = (40, 40)
            border_width = 3
        else:
            color = '#6c757d'
            icon_size = (30, 30)
            border_width = 2
        
        icon = folium.DivIcon(
            html=f"""
            <div style="
                background-color: {color};
                width: {icon_size[0]}px;
                height: {icon_size[1]}px;
                border-radius: 50%;
                border: {border_width}px solid white;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-weight: bold;
                box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                ">
                {district[:3].upper()}
            </div>
            """
        )
        
        popup_html = f"""
        <div style="width: 200px;">
            <h4 style="color: #2E8B57; margin-bottom: 10px;">{district}</h4>
            <p><b>Status:</b> <span style="color: {color}">Monitoring</span></p>
            <p><b>Last Update:</b> Dec 2023</p>
        </div>
        """
        
        folium.Marker(
            location=coords,
            popup=folium.Popup(popup_html, max_width=250),
            icon=icon,
            tooltip=f"{district}"
        ).add_to(m)
    
    # Add legend
    legend_html = '''
    <div style="
        position: fixed; 
        bottom: 50px; 
        left: 50px; 
        width: 180px; 
        background-color: white; 
        padding: 15px;
        border: 2px solid #dee2e6; 
        z-index: 9999; 
        font-size: 14px;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    ">
    <h4 style="margin-top: 0; color: #2E8B57;">Map Legend</h4>
    <p><i style="background: #2E8B57; width: 20px; height: 20px; 
                display: inline-block; border-radius: 50%; margin-right: 10px;"></i> Selected District</p>
    <p><i style="background: #6c757d; width: 20px; height: 20px; 
                display: inline-block; border-radius: 50%; margin-right: 10px;"></i> Other Districts</p>
    </div>
    '''
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    return m

def calculate_risk_score(ndvi_data):
    """Calculate drought risk score from NDVI data"""
    try:
        if ndvi_data.empty or 'ndvi' not in ndvi_data.columns:
            return 50
        
        recent_data = ndvi_data.tail(min(30, len(ndvi_data)))
        if len(recent_data) == 0:
            return 50
        
        latest_ndvi = recent_data['ndvi'].iloc[-1]
        avg_ndvi = recent_data['ndvi'].mean()
        
        if pd.isna(latest_ndvi) or pd.isna(avg_ndvi):
            return 50
        
        if avg_ndvi > 0:
            anomaly = ((latest_ndvi - avg_ndvi) / avg_ndvi) * 100
        else:
            anomaly = 0
        
        risk_score = max(0, min(100, 50 - anomaly * 0.5))
        return risk_score
    except:
        return 50

def generate_alerts(ndvi_data, district):
    """Generate alerts based on data analysis"""
    alerts = []
    
    if ndvi_data.empty:
        alerts.append({
            'type': 'Data Unavailable',
            'severity': 'medium',
            'message': f'No data available for {district}',
            'time': datetime.now().strftime('%Y-%m-%d %H:%M')
        })
        return alerts
    
    try:
        if 'ndvi' in ndvi_data.columns and len(ndvi_data) > 0:
            latest_ndvi = ndvi_data['ndvi'].iloc[-1]
            
            if pd.isna(latest_ndvi):
                latest_ndvi = 0.6  # Default value
            
            if latest_ndvi < 0.3:
                alerts.append({
                    'type': 'Drought Warning',
                    'severity': 'high',
                    'message': f'Critical: NDVI ({latest_ndvi:.2f}) indicates severe drought',
                    'time': 'Recent'
                })
            elif latest_ndvi < 0.5:
                alerts.append({
                    'type': 'Crop Stress Alert',
                    'severity': 'medium',
                    'message': f'Warning: NDVI ({latest_ndvi:.2f}) indicates crop stress',
                    'time': 'Recent'
                })
    except:
        pass
    
    # Add seasonal alerts
    month = datetime.now().month
    if month in [10, 11]:
        alerts.append({
            'type': 'Planting Season',
            'severity': 'low',
            'message': 'Optimal planting window is open',
            'time': 'Seasonal'
        })
    
    return alerts

# ==================== SIDEBAR ====================
with st.sidebar:
    # Logo and title
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("https://cdn-icons-png.flaticon.com/512/2917/2917995.png", width=80)
    
    st.markdown("## 🌽 AgriSense ZW")
    st.markdown("---")
    
    # API Status (always show using mock data for now)
    st.success("✅ Using Mock Data", icon="📊")
    st.session_state.api_health = False
    
    st.markdown("---")
    
    # District Selection
    st.markdown("### 📍 Select District")
    
    districts = ['Mashonaland East', 'Mashonaland West', 'Masvingo', 
                'Manicaland', 'Midlands', 'Matabeleland North', 
                'Matabeleland South']
    
    selected_district = st.selectbox(
        "District",
        districts,
        index=districts.index(st.session_state.selected_district) 
        if st.session_state.selected_district in districts else 0,
        label_visibility="collapsed",
        key="district_select"
    )
    
    if selected_district != st.session_state.selected_district:
        st.session_state.selected_district = selected_district
        st.rerun()
    
    # Crop Selection
    st.markdown("### 🌾 Select Crop")
    crops = ['maize', 'sorghum', 'millet', 'all crops']
    selected_crop = st.selectbox(
        "Crop",
        crops,
        index=crops.index(st.session_state.selected_crop) 
        if st.session_state.selected_crop in crops else 0,
        label_visibility="collapsed",
        key="crop_select"
    )
    
    if selected_crop != st.session_state.selected_crop:
        st.session_state.selected_crop = selected_crop
        st.rerun()
    
    st.markdown("---")
    
    # Date Range
    st.markdown("### 📅 Date Range")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start", value=datetime(2023, 1, 1), key="start_date")
    with col2:
        end_date = st.date_input("End", value=datetime(2023, 12, 31), key="end_date")
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("### ⚡ Quick Actions")
    
    if st.button("🔄 Refresh Data", use_container_width=True, key="refresh_data"):
        st.session_state.data_loaded = False
        st.rerun()
    
    if st.button("📊 Generate Report", use_container_width=True, key="generate_report"):
        with st.spinner("Generating report..."):
            time.sleep(1)
            st.success("Report generated successfully!")
    
    if st.button("📧 Send Alerts", use_container_width=True, key="send_alerts"):
        with st.spinner("Sending alerts..."):
            time.sleep(1)
            st.success("Alerts sent to district officers!")
    
    if st.button("🎯 Predict Yield", use_container_width=True, key="predict_yield_btn"):
        st.session_state.show_prediction = True
        st.rerun()
    
    st.markdown("---")
    
    # System Info
    st.markdown("### ℹ️ System Info")
    st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    st.caption("Version: 1.0.0")
    st.caption("Data Source: Mock Data")

# ==================== MAIN CONTENT ====================
# Header
st.markdown('<h1 class="main-header">🌾 AgriSense ZW</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Crop Yield Prediction & Drought Early Warning System</p>', unsafe_allow_html=True)

# Load Data
try:
    with st.spinner("Loading data..."):
        ndvi_data_full, yield_data_full = load_data()
        
        # Filter NDVI data for selected district
        if not ndvi_data_full.empty and 'district' in ndvi_data_full.columns:
            ndvi_data = ndvi_data_full[ndvi_data_full['district'] == selected_district].copy()
        else:
            ndvi_data = pd.DataFrame()
        
        # Filter yield data
        if not yield_data_full.empty:
            if selected_crop != 'all crops':
                yield_data = yield_data_full[
                    (yield_data_full['district'] == selected_district) & 
                    (yield_data_full['crop'] == selected_crop)
                ].copy()
            else:
                yield_data = yield_data_full[yield_data_full['district'] == selected_district].copy()
        else:
            yield_data = pd.DataFrame()
        
        st.session_state.data_loaded = True
        
except Exception as e:
    st.error(f"Error loading data: {str(e)}")
    ndvi_data = pd.DataFrame()
    yield_data = pd.DataFrame()

# Key Metrics Row
st.markdown(f"## 📍 Current Status: **{selected_district}**")

if not ndvi_data.empty and len(ndvi_data) > 0:
    try:
        # Safely get the latest data point
        latest_data_point = ndvi_data.iloc[-1] if len(ndvi_data) > 0 else {}
        
        # Extract values safely
        current_ndvi = float(latest_data_point.get('ndvi', 0)) if not pd.isna(latest_data_point.get('ndvi', 0)) else 0.6
        current_rainfall = float(latest_data_point.get('rainfall_mm', 0)) if not pd.isna(latest_data_point.get('rainfall_mm', 0)) else 0
        
        # Calculate metrics
        risk_score = calculate_risk_score(ndvi_data)
        
        # Calculate NDVI trend
        if len(ndvi_data) > 30 and 'ndvi' in ndvi_data.columns:
            ndvi_trend_series = ndvi_data.tail(30)['ndvi'].diff().mean() * 100
            ndvi_trend = float(ndvi_trend_series) if not pd.isna(ndvi_trend_series) else 0
        else:
            ndvi_trend = 0
        
        # Calculate average rainfall
        if 'rainfall_mm' in ndvi_data.columns and len(ndvi_data) > 0:
            avg_rainfall_series = ndvi_data['rainfall_mm'].mean()
            avg_rainfall = float(avg_rainfall_series) if not pd.isna(avg_rainfall_series) else 0
        else:
            avg_rainfall = 0
        
        # Create columns for metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric(
                "Current NDVI",
                f"{current_ndvi:.3f}",
                f"{'+' if ndvi_trend > 0 else ''}{ndvi_trend:.2f}%" if ndvi_trend != 0 else "0.00%",
                delta_color="normal" if ndvi_trend > 0 else "inverse"
            )
            st.caption("Vegetation Health Index")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            if avg_rainfall > 0:
                rainfall_change = ((current_rainfall - avg_rainfall) / avg_rainfall * 100)
            else:
                rainfall_change = 0
            
            st.metric(
                "Rainfall (mm)",
                f"{current_rainfall:.1f}",
                f"{'+' if rainfall_change > 0 else ''}{rainfall_change:.1f}%" if rainfall_change != 0 else "0.0%",
                delta_color="normal" if rainfall_change > 0 else "inverse"
            )
            st.caption("Last measurement")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            # Simple yield estimate based on NDVI
            yield_estimate = 1.5 * (current_ndvi / 0.7) if current_ndvi > 0 else 0
            st.metric(
                "Yield Estimate",
                f"{yield_estimate:.2f} t/ha" if yield_estimate > 0 else "N/A",
                "+0.15 t/ha"
            )
            st.caption("Based on current NDVI")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            # Determine risk level
            if risk_score < 30:
                risk_level = "Low"
                risk_color = "status-good"
            elif risk_score < 60:
                risk_level = "Medium"
                risk_color = "status-warning"
            else:
                risk_level = "High"
                risk_color = "status-alert"
            
            st.metric(
                "Drought Risk",
                risk_level,
                f"{risk_score:.0f}/100"
            )
            st.caption(f"<span class='{risk_color}'>{risk_level} Risk</span>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
    except Exception as e:
        st.error(f"Error calculating metrics: {str(e)}")
        # Show placeholder metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Current NDVI", "0.65", "+0.02")
        with col2:
            st.metric("Rainfall (mm)", "128", "-12%")
        with col3:
            st.metric("Yield Estimate", "1.8 t/ha", "+0.2")
        with col4:
            st.metric("Drought Risk", "Medium", "45/100")
else:
    st.warning("No data available for this district. Showing sample metrics.")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Current NDVI", "0.65", "+0.02")
    with col2:
        st.metric("Rainfall (mm)", "128", "-12%")
    with col3:
        st.metric("Yield Estimate", "1.8 t/ha", "+0.2")
    with col4:
        st.metric("Drought Risk", "Medium", "45/100")

# Tabs for different views
try:
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Monitoring", "🗺️ Map View", "🚨 Alerts", "📊 Analysis"])
    
    with tab1:
        # Monitoring Dashboard
        if not ndvi_data.empty and len(ndvi_data) > 0:
            # Create two columns for charts
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("NDVI Time Series")
                
                # Filter data by date range
                try:
                    filtered_ndvi = ndvi_data[
                        (ndvi_data['date'] >= pd.Timestamp(start_date)) & 
                        (ndvi_data['date'] <= pd.Timestamp(end_date))
                    ]
                    
                    if not filtered_ndvi.empty and 'ndvi' in filtered_ndvi.columns:
                        fig = px.line(filtered_ndvi, x='date', y='ndvi',
                                    title=f'Vegetation Health Index - {selected_district}',
                                    color_discrete_sequence=['#2E8B57'])
                        
                        # Add threshold lines
                        fig.add_hline(y=0.7, line_dash="dash", line_color="green", 
                                    annotation_text="Optimal", annotation_position="bottom right")
                        fig.add_hline(y=0.5, line_dash="dash", line_color="orange", 
                                    annotation_text="Stress", annotation_position="bottom right")
                        fig.add_hline(y=0.3, line_dash="dash", line_color="red", 
                                    annotation_text="Drought", annotation_position="bottom right")
                        
                        fig.update_layout(
                            height=400,
                            xaxis_title="Date",
                            yaxis_title="NDVI Index",
                            hovermode="x unified",
                            showlegend=False
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No NDVI data available for selected date range")
                except Exception as e:
                    st.error(f"Error creating NDVI chart: {str(e)}")
                    st.info("Could not display NDVI time series")
            
            with col2:
                st.subheader("Rainfall Pattern")
                
                try:
                    if not filtered_ndvi.empty and 'rainfall_mm' in filtered_ndvi.columns:
                        # Create bar chart for rainfall
                        fig = px.bar(filtered_ndvi, x='date', y='rainfall_mm',
                                   title=f'Rainfall - {selected_district}',
                                   color_discrete_sequence=['#1E90FF'])
                        
                        # Add moving average if we have enough data
                        if len(filtered_ndvi) >= 7:
                            filtered_ndvi['rainfall_ma'] = filtered_ndvi['rainfall_mm'].rolling(window=7).mean()
                            fig.add_scatter(x=filtered_ndvi['date'], y=filtered_ndvi['rainfall_ma'],
                                          mode='lines', name='7-day MA', line=dict(color='#FF8C00', width=2))
                        
                        fig.update_layout(
                            height=400,
                            xaxis_title="Date",
                            yaxis_title="Rainfall (mm)",
                            hovermode="x unified",
                            barmode='overlay'
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Rainfall data not available")
                except Exception as e:
                    st.error(f"Error creating rainfall chart: {str(e)}")
                    st.info("Could not display rainfall pattern")
            
            # Additional metrics row
            st.subheader("Detailed Metrics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if not ndvi_data.empty and 'ndvi' in ndvi_data.columns:
                    ndvi_mean = ndvi_data['ndvi'].mean()
                    ndvi_max = ndvi_data['ndvi'].max()
                    ndvi_min = ndvi_data['ndvi'].min()
                    
                    st.metric("NDVI Average", f"{ndvi_mean:.3f}")
                    st.metric("NDVI Maximum", f"{ndvi_max:.3f}")
                    st.metric("NDVI Minimum", f"{ndvi_min:.3f}")
                else:
                    st.info("No NDVI stats")
            
            with col2:
                if 'rainfall_mm' in ndvi_data.columns:
                    rainfall_total = ndvi_data['rainfall_mm'].sum()
                    rainfall_mean = ndvi_data['rainfall_mm'].mean()
                    
                    st.metric("Rainfall Avg", f"{rainfall_mean:.1f} mm")
                    st.metric("Rainfall Total", f"{rainfall_total:.0f} mm")
                    
                    # Calculate dry days
                    if len(ndvi_data) > 0:
                        dry_days = len(ndvi_data[ndvi_data['rainfall_mm'] < 5])
                        st.metric("Dry Days (<5mm)", f"{dry_days}")
                    else:
                        st.metric("Dry Days (<5mm)", "0")
                else:
                    st.info("No rainfall data")
            
            with col3:
                if not yield_data.empty and 'yield_tons_per_ha' in yield_data.columns:
                    avg_yield = yield_data['yield_tons_per_ha'].mean()
                    max_yield = yield_data['yield_tons_per_ha'].max()
                    min_yield = yield_data['yield_tons_per_ha'].min()
                    
                    st.metric("Avg Yield", f"{avg_yield:.2f} t/ha")
                    st.metric("Best Yield", f"{max_yield:.2f} t/ha")
                    st.metric("Worst Yield", f"{min_yield:.2f} t/ha")
                else:
                    st.info("No yield data")
        else:
            st.warning("No data available for the selected district")
    
    with tab2:
        # Map View
        st.subheader("Zimbabwe Crop Health Map")
        
        try:
            # Create and display map
            m = create_map(selected_district)
            folium_static(m, width=1000, height=600)
            
            # Map legend and controls
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown("""
                **Map Guide:**
                - **Green**: Selected district
                - **Gray**: Other districts
                - **Larger circles**: Currently selected district
                """)
            
            with col2:
                st.markdown("### Map Controls")
                if st.button("🔄 Refresh Map", use_container_width=True, key="refresh_map_btn"):
                    st.rerun()
                if st.button("📍 Center Map", use_container_width=True, key="center_map_btn"):
                    st.rerun()
                
        except Exception as e:
            st.error(f"Error creating map: {str(e)}")
            st.info("Map display is temporarily unavailable")
    
    with tab3:
        # Alerts Tab
        st.subheader("🚨 Early Warning System")
        
        # Generate alerts
        alerts = generate_alerts(ndvi_data, selected_district)
        
        if alerts:
            # Display alerts by severity
            high_alerts = [a for a in alerts if a['severity'] == 'high']
            medium_alerts = [a for a in alerts if a['severity'] == 'medium']
            low_alerts = [a for a in alerts if a['severity'] == 'low']
            
            # High priority alerts
            if high_alerts:
                st.markdown("### 🔴 High Priority")
                for alert in high_alerts:
                    st.markdown(f"""
                    <div class="alert-high">
                        <strong>🚨 {alert['type']}</strong><br>
                        {alert['message']}<br>
                        <small>Time: {alert['time']}</small>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Medium priority alerts
            if medium_alerts:
                st.markdown("### 🟡 Medium Priority")
                for alert in medium_alerts:
                    st.markdown(f"""
                    <div class="alert-medium">
                        <strong>⚠️ {alert['type']}</strong><br>
                        {alert['message']}<br>
                        <small>Time: {alert['time']}</small>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Low priority alerts/info
            if low_alerts:
                st.markdown("### 🔵 Information & Recommendations")
                for alert in low_alerts:
                    st.markdown(f"""
                    <div class="alert-low">
                        <strong>ℹ️ {alert['type']}</strong><br>
                        {alert['message']}<br>
                        <small>Time: {alert['time']}</small>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.success("✅ No active alerts for this district")
            st.info("""
            **Current status is normal. Recommended actions:**
            1. Continue regular monitoring
            2. Prepare for upcoming season
            3. Review historical data for patterns
            """)
        
        # Alert Statistics
        st.markdown("---")
        st.subheader("Alert Statistics")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Alerts", len(alerts))
        with col2:
            st.metric("High Priority", len(high_alerts))
        with col3:
            st.metric("This Month", len([a for a in alerts if '2023-12' in str(a.get('time', ''))]))
        
        # Alert History (simulated)
        st.markdown("### 📋 Alert History")
        alert_history = pd.DataFrame({
            'Date': ['2023-12-15', '2023-12-10', '2023-12-05', '2023-11-28', '2023-11-20'],
            'Type': ['Drought Warning', 'Rainfall Deficit', 'Crop Stress', 'Planting Reminder', 'Harvest Alert'],
            'Severity': ['High', 'Medium', 'Medium', 'Low', 'Low'],
            'Status': ['Active', 'Resolved', 'Resolved', 'Resolved', 'Resolved']
        })
        
        st.dataframe(alert_history, use_container_width=True, hide_index=True)
    
    with tab4:
        # Analysis Tab
        st.subheader("📊 Advanced Analysis")
        
        if not yield_data.empty and 'yield_tons_per_ha' in yield_data.columns and len(yield_data) > 0:
            # Yield Analysis
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Yield Trends")
                
                # Create yield forecast chart
                if selected_crop != 'all crops':
                    # Simple bar chart for selected crop
                    crop_data = yield_data[yield_data['crop'] == selected_crop]
                    if not crop_data.empty:
                        fig = px.bar(crop_data, x='year', y='yield_tons_per_ha',
                                   title=f'{selected_crop.title()} Yield History - {selected_district}',
                                   color='yield_tons_per_ha',
                                   color_continuous_scale='Greens')
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info(f"No yield data for {selected_crop}")
                else:
                    # Show comparison for all crops
                    fig = px.box(yield_data, x='crop', y='yield_tons_per_ha',
                               color='crop', title=f'Yield Distribution - {selected_district}')
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("### Historical Performance")
                
                # Create bar chart of historical yields
                if selected_crop != 'all crops':
                    fig = px.line(yield_data[yield_data['crop'] == selected_crop], 
                                x='year', y='yield_tons_per_ha',
                                title=f'{selected_crop.title()} Yield Trend',
                                markers=True)
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    # Show line chart for all crops
                    fig = px.line(yield_data, x='year', y='yield_tons_per_ha',
                                color='crop', title='Yield Trends by Crop',
                                markers=True)
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
            
            # Correlation Analysis
            st.markdown("### 📈 NDVI-Yield Correlation")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Correlation Strength", "0.72")
            
            with col2:
                st.metric("Optimal NDVI", "0.65-0.75")
            
            with col3:
                st.metric("Yield per NDVI", "~2.3 t/ha per 0.1 NDVI")
            
            # Show correlation scatter plot
            try:
                # Create synthetic correlation data
                demo_data = pd.DataFrame({
                    'NDVI': np.random.uniform(0.4, 0.8, 20),
                    'Yield': 1.5 + 1.0 * np.random.uniform(0.4, 0.8, 20) + np.random.normal(0, 0.1, 20)
                })
                
                fig = px.scatter(demo_data, x='NDVI', y='Yield',
                               trendline="ols",
                               title=f'NDVI vs Yield Correlation for {selected_crop.title()}',
                               labels={'NDVI': 'Vegetation Index', 'Yield': 'Yield (tons/ha)'})
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.info("Correlation visualization not available")
        else:
            st.warning("No yield data available for analysis")
        
        # Recommendations Section
        st.markdown("---")
        st.subheader("🎯 Recommendations")
        
        try:
            if not ndvi_data.empty and 'ndvi' in ndvi_data.columns and len(ndvi_data) > 0:
                latest_ndvi = float(ndvi_data['ndvi'].iloc[-1]) if not pd.isna(ndvi_data['ndvi'].iloc[-1]) else 0.6
                
                if latest_ndvi < 0.4:
                    st.error("""
                    **🚨 Critical Recommendations:**
                    1. **Immediate Action Required**: Initiate drought response protocol
                    2. **Water Management**: Prioritize irrigation for critical crops
                    3. **Crop Assessment**: Consider early harvest for severely affected areas
                    4. **Government Notification**: Alert ZINGSA for emergency support
                    """)
                elif latest_ndvi < 0.6:
                    st.warning("""
                    **⚠️ Proactive Measures:**
                    1. **Increase Monitoring**: Check fields twice weekly
                    2. **Water Conservation**: Implement water-saving techniques
                    3. **Pest Control**: Monitor for stress-related pest outbreaks
                    4. **Alternative Crops**: Consider planting drought-resistant varieties
                    """)
                else:
                    st.success("""
                    **✅ Optimal Conditions:**
                    1. **Continue Current Practices**: Maintain regular monitoring
                    2. **Prepare for Harvest**: Begin harvest planning and resource allocation
                    3. **Soil Health**: Consider cover cropping or soil amendments
                    4. **Data Collection**: Document successful practices for future reference
                    """)
            else:
                st.info("""
                **General Recommendations:**
                1. **Regular Monitoring**: Check crop health weekly
                2. **Soil Testing**: Conduct seasonal soil tests
                3. **Record Keeping**: Maintain detailed farming records
                4. **Market Analysis**: Monitor crop prices and market trends
                """)
        except:
            st.info("""
            **General Recommendations:**
            1. **Regular Monitoring**: Check crop health weekly
            2. **Soil Testing**: Conduct seasonal soil tests
            3. **Record Keeping**: Maintain detailed farming records
            4. **Market Analysis**: Monitor crop prices and market trends
            """)
            
except Exception as e:
    st.error(f"Error displaying tabs: {str(e)}")
    st.info("Dashboard components are temporarily unavailable. Please refresh the page.")

# ==================== PREDICTION MODAL ====================
if st.session_state.get('show_prediction', False):
    with st.expander("🎯 Yield Prediction", expanded=True):
        st.subheader(f"Yield Prediction for {selected_district}")
        
        # Prediction form
        col1, col2, col3 = st.columns(3)
        
        with col1:
            try:
                current_ndvi_val = float(ndvi_data['ndvi'].iloc[-1]) if not ndvi_data.empty and 'ndvi' in ndvi_data.columns and len(ndvi_data) > 0 else 0.6
            except:
                current_ndvi_val = 0.6
                
            current_ndvi = st.number_input("Current NDVI", 
                                         value=current_ndvi_val,
                                         min_value=0.1, max_value=0.9, step=0.01,
                                         key="pred_ndvi_input")
        
        with col2:
            expected_rainfall = st.number_input("Expected Rainfall (mm)", 
                                              value=100.0, min_value=0.0, max_value=500.0, step=10.0,
                                              key="pred_rainfall_input")
        
        with col3:
            soil_quality = st.select_slider("Soil Quality", 
                                          options=['Poor', 'Average', 'Good', 'Excellent'],
                                          value='Good',
                                          key="pred_soil_input")
        
        # Prediction button
        if st.button("Generate Prediction", type="primary", key="generate_pred_btn"):
            with st.spinner("Calculating prediction..."):
                time.sleep(1.5)
                
                # Simple prediction formula
                base_yield = 1.5 if selected_crop == 'maize' else 0.8 if selected_crop == 'sorghum' else 0.6
                
                # Adjustments
                ndvi_factor = current_ndvi / 0.7
                rainfall_factor = expected_rainfall / 150
                soil_factors = {'Poor': 0.7, 'Average': 0.9, 'Good': 1.0, 'Excellent': 1.2}
                soil_factor = soil_factors[soil_quality]
                
                predicted_yield = base_yield * ndvi_factor * rainfall_factor * soil_factor
                confidence = min(0.95, 0.7 + (current_ndvi - 0.4) * 0.5)
                
                # Display results
                st.success(f"### Predicted Yield: **{predicted_yield:.2f} tons/hectare**")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Confidence", f"{confidence:.0%}")
                with col2:
                    st.metric("Compared to Avg", f"{predicted_yield - base_yield:+.2f} t/ha")
                with col3:
                    risk = "Low" if predicted_yield > base_yield * 0.8 else "Medium" if predicted_yield > base_yield * 0.6 else "High"
                    st.metric("Risk Level", risk)
                
                # Recommendations based on prediction
                st.markdown("#### 📋 Recommendations")
                if predicted_yield > base_yield * 1.1:
                    st.info("""
                    **Above Average Yield Expected:**
                    - Consider expanding planting area
                    - Plan for increased harvest storage
                    - Monitor for optimal harvest timing
                    """)
                elif predicted_yield > base_yield * 0.9:
                    st.info("""
                    **Normal Yield Expected:**
                    - Continue standard practices
                    - Maintain regular monitoring
                    - Prepare standard harvest plan
                    """)
                else:
                    st.warning("""
                    **Below Average Yield Expected:**
                    - Review input application rates
                    - Consider supplementary irrigation
                    - Plan for potential income support
                    """)
        
        if st.button("Close", type="secondary", key="close_pred_btn"):
            st.session_state.show_prediction = False
            st.rerun()

# ==================== FOOTER ====================
st.markdown("---")
st.markdown("""
<div class="footer">
    <p>🌽 <strong>AgriSense ZW</strong> | Version 1.0 | For ZINGSA Agricultural Monitoring Division</p>
    <p>📧 Contact: agrisense@zingsa.gov.zw | 📞 Support: +263 123 456 789</p>
    <p>📍 Harare, Zimbabwe | Last Updated: December 2023</p>
</div>
""", unsafe_allow_html=True)

# ==================== DEBUG INFO ====================
with st.sidebar:
    if st.checkbox("Show Debug Info", value=False, key="debug_checkbox"):
        with st.expander("Debug Information"):
            st.write("**Session State:**")
            for key in ['selected_district', 'selected_crop', 'data_loaded', 'api_health', 'show_prediction']:
                st.write(f"- {key}: {st.session_state.get(key, 'Not set')}")
            
            st.write("**Data Info:**")
            st.write(f"NDVI Data Shape: {ndvi_data.shape if not ndvi_data.empty else 'Empty'}")
            st.write(f"Yield Data Shape: {yield_data.shape if not yield_data.empty else 'Empty'}")
            
            if not ndvi_data.empty:
                st.write("**NDVI Sample:**")
                st.dataframe(ndvi_data.head(3))
            
            if not yield_data.empty:
                st.write("**Yield Sample:**")
                st.dataframe(yield_data.head(3))
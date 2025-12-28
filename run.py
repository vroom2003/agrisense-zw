# run.py - Easy startup script
import subprocess
import sys
import time
import webbrowser
import os

def print_header():
    print("=" * 60)
    print("🌽 AgriSense ZW - Crop Monitoring System")
    print("=" * 60)

def check_dependencies():
    print("\n1. Checking dependencies...")
    
    required = ['streamlit', 'flask', 'pandas', 'plotly']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"   ⚠️ Missing: {', '.join(missing)}")
        print("   Installing from requirements.txt...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", 
                             "-r", "requirements.txt"])
    else:
        print("   ✅ All dependencies installed")

def check_data():
    print("\n2. Checking data files...")
    
    if not os.path.exists('data/ndvi_data.csv'):
        print("   ⚠️ No data found. Creating mock data...")
        from data_pipeline.mock_data import create_mock_ndvi_data, create_mock_yield_data
        create_mock_ndvi_data()
        create_mock_yield_data()
        print("   ✅ Mock data created")
    else:
        print("   ✅ Data files found")

def start_services():
    print("\n3. Starting services...")
    
    # Start Flask API
    print("   Starting Flask API...")
    flask_process = subprocess.Popen([sys.executable, "api/app.py"],
                                     stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)
    
    # Wait for API to start
    time.sleep(3)
    
    # Start Streamlit
    print("   Starting Streamlit Dashboard...")
    streamlit_process = subprocess.Popen([sys.executable, "-m", "streamlit", 
                                         "run", "dashboard/app.py", 
                                         "--server.port", "8501",
                                         "--server.headless", "true"],
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE)
    
    # Wait a bit
    time.sleep(2)
    
    return flask_process, streamlit_process

def main():
    print_header()
    check_dependencies()
    check_data()
    
    print("\n4. Starting AgriSense ZW...")
    
    try:
        flask_proc, streamlit_proc = start_services()
        
        print("\n" + "=" * 60)
        print("✅ AgriSense ZW is now running!")
        print("\n📊 Dashboard: http://localhost:8501")
        print("🔌 API: http://localhost:5000")
        print("\nTo stop the application, press Ctrl+C")
        print("=" * 60)
        
        # Open browser
        webbrowser.open("http://localhost:8501")
        
        # Keep running
        try:
            flask_proc.wait()
            streamlit_proc.wait()
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping services...")
            flask_proc.terminate()
            streamlit_proc.terminate()
            print("✅ Services stopped")
    
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        print("\nTry running services manually:")
        print("1. Terminal 1: python api/app.py")
        print("2. Terminal 2: streamlit run dashboard/app.py")

if __name__ == "__main__":
    main()
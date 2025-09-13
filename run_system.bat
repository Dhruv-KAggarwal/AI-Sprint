@echo off
echo 🚀 AI Contract Compliance System - Windows Launcher
echo ==================================================

echo.
echo 📦 Installing dependencies...
pip install -r requirements.txt

echo.
echo 🔧 Running quick fix...
python quick_fix.py

echo.
echo 🧪 Testing API keys...
python test_api_keys.py

echo.
echo 🌐 Starting Streamlit app...
echo Opening browser to http://localhost:8501
streamlit run app.py

pause

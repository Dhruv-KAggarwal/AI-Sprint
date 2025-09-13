@echo off
echo 🤖 FAISS + Gemini Contract Chatbot - Frontend
echo ==============================================

echo.
echo 📄 Checking for PDF file...
if not exist "My-Health-Care-Plan1-PW.pdf" (
    echo ❌ PDF file not found: My-Health-Care-Plan1-PW.pdf
    echo Please make sure the PDF file is in this directory.
    pause
    exit /b 1
)
echo ✅ PDF file found!

echo.
echo 🚀 Starting Streamlit frontend...
echo Features:
echo - Interactive chat interface
echo - Advanced search with filters
echo - Contract analytics dashboard
echo - Real-time responses
echo - FAISS vector search
echo - Gemini AI integration
echo.
echo 🌐 The app will open in your default browser
echo 📱 Access it at: http://localhost:8501
echo.
python -m streamlit run streamlit_app.py

pause

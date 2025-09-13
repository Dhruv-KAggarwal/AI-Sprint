@echo off
echo 🤖 Smart Contract Chatbot with Enhanced Search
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
echo 🚀 Starting smart chatbot...
echo Features:
echo - Enhanced PDF search
echo - Comprehensive clause extraction
echo - Risk identification
echo - AI-powered responses
echo - Better error handling
echo - Valid answers or clear "no context" messages
echo.
python smart_chatbot.py

pause

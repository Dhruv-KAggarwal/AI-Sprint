@echo off
echo 🤖 Enhanced Contract Chatbot with Comprehensive Search
echo =====================================================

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
echo 🚀 Starting enhanced chatbot...
echo Features:
echo - Comprehensive PDF search
echo - Detailed clause extraction
echo - Risk identification
echo - AI-powered responses
echo - Better context understanding
echo.
python enhanced_chatbot.py

pause

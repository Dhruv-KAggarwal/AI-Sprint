@echo off
echo 🤖 Final Working Contract Chatbot
echo ==================================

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
echo 🚀 Starting final working chatbot...
echo Features:
echo - Comprehensive PDF search
echo - Enhanced clause extraction
echo - Risk identification
echo - AI-powered responses
echo - Better error handling
echo - Valid answers or clear "no context" messages
echo.
python final_working_chatbot.py

pause

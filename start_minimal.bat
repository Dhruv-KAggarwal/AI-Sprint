@echo off
echo 🤖 Minimal Contract Chatbot
echo ===========================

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
echo 🚀 Starting minimal chatbot...
echo The PDF will be processed once, then you can ask questions!
echo.
python minimal_chatbot.py

pause

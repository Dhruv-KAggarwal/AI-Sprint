@echo off
echo 🤖 Final Contract Chatbot with AI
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
echo 🚀 Starting final chatbot with AI...
echo The PDF will be processed once, then you can ask questions with AI responses!
echo.
python final_chatbot.py

pause

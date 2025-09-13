@echo off
echo 🤖 Contract Compliance Chatbot Launcher
echo ========================================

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
echo 🔄 Processing PDF automatically...
python auto_processor.py

echo.
echo 🤖 Starting simple chatbot...
echo You can ask questions directly in the terminal!
echo Type 'help' for commands, 'quit' to exit
echo.
python simple_chatbot.py

pause

@echo off
echo 🤖 FAISS + Gemini Contract Chatbot
echo ===================================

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
echo 🚀 Starting FAISS + Gemini chatbot...
echo Features:
echo - Vector similarity search using FAISS
echo - Sentence embeddings with all-MiniLM-L6-v2
echo - Hybrid search (vector + keyword)
echo - AI-powered responses with Gemini 1.5 Flash
echo - Context-aware answers with page references
echo - Optimized for Gemini free tier limits
echo.
python faiss_gemini_chatbot.py

pause

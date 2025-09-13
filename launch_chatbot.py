#!/usr/bin/env python3
"""
Launch script for the Contract Chatbot
Automatically processes My-Health-Care-Plan1-PW.pdf and starts the chatbot
"""

import os
import sys
import subprocess
from pathlib import Path

def check_pdf_exists():
    """Check if the PDF file exists"""
    pdf_path = "My-Health-Care-Plan1-PW.pdf"
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        print("Please make sure the PDF file is in the current directory.")
        return False
    print(f"✅ Found PDF file: {pdf_path}")
    return True

def process_pdf():
    """Process the PDF automatically"""
    print("🔄 Processing PDF automatically...")
    try:
        from auto_processor import AutoProcessor
        processor = AutoProcessor()
        result = processor.process_pdf_automatically()
        
        if result:
            print("✅ PDF processed successfully!")
            return True
        else:
            print("❌ Failed to process PDF")
            return False
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        return False

def start_chatbot():
    """Start the chatbot interface"""
    print("🤖 Starting chatbot interface...")
    try:
        # Use python -m streamlit to avoid path issues
        subprocess.run([sys.executable, "-m", "streamlit", "run", "chatbot_app.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting chatbot: {e}")
        return False
    except KeyboardInterrupt:
        print("\n👋 Chatbot stopped by user")
        return True

def main():
    """Main launcher function"""
    print("🚀 Contract Compliance Chatbot Launcher")
    print("=" * 50)
    
    # Check if PDF exists
    if not check_pdf_exists():
        return
    
    # Process PDF
    if not process_pdf():
        return
    
    # Start chatbot
    print("\n🌐 Opening chatbot interface...")
    print("The chatbot will open in your browser at http://localhost:8501")
    print("Press Ctrl+C to stop the chatbot")
    
    start_chatbot()

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test script for Streamlit frontend
"""

import os
import sys

def test_frontend():
    """Test the Streamlit frontend"""
    try:
        print("🧪 Testing Streamlit Frontend...")
        
        # Check if PDF exists
        pdf_path = "My-Health-Care-Plan1-PW.pdf"
        if not os.path.exists(pdf_path):
            print(f"❌ PDF file not found: {pdf_path}")
            return False
        
        print(f"✅ PDF file found: {pdf_path}")
        
        # Test imports
        try:
            import streamlit as st
            print("✅ Streamlit imported successfully")
        except Exception as e:
            print(f"❌ Error importing Streamlit: {e}")
            return False
        
        try:
            import plotly.express as px
            print("✅ Plotly imported successfully")
        except Exception as e:
            print(f"❌ Error importing Plotly: {e}")
            return False
        
        try:
            import faiss_gemini_chatbot
            print("✅ FAISS + Gemini chatbot imported successfully")
        except Exception as e:
            print(f"❌ Error importing chatbot: {e}")
            return False
        
        try:
            import streamlit_app
            print("✅ Streamlit app imported successfully")
        except Exception as e:
            print(f"❌ Error importing Streamlit app: {e}")
            return False
        
        print("🎉 All tests passed! Frontend is ready.")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_frontend()
    if success:
        print("\n🚀 Ready to run the frontend!")
        print("   Use: .\\start_frontend.bat")
        print("   Or: python -m streamlit run streamlit_app.py")
        print("   Then open: http://localhost:8501")
    else:
        print("\n❌ Fix the issues above before running the frontend")

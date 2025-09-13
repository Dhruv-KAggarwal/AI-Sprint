#!/usr/bin/env python3
"""
Quick fix script to install dependencies and test the system
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    print("🔧 Quick Fix Script - Installing Dependencies")
    print("=" * 50)
    
    # Essential packages that might be missing
    packages = [
        "streamlit",
        "google-generativeai", 
        "pandas",
        "numpy",
        "plotly",
        "sentence-transformers",
        "transformers",
        "torch",
        "scikit-learn",
        "python-dotenv",
        "PyPDF2",
        "python-docx",
        "spacy",
        "nltk",
        "requests",
        "beautifulsoup4",
        "pydantic",
        "fastapi",
        "uvicorn",
        "faiss-cpu"
    ]
    
    print("📦 Installing essential packages...")
    
    failed_packages = []
    for package in packages:
        if not install_package(package):
            failed_packages.append(package)
    
    print(f"\n📊 Installation Summary:")
    print(f"✅ Successfully installed: {len(packages) - len(failed_packages)} packages")
    if failed_packages:
        print(f"❌ Failed to install: {len(failed_packages)} packages")
        print("Failed packages:", failed_packages)
    
    # Test the API key manager
    print("\n🧪 Testing API Key Manager...")
    try:
        from api_key_manager import APIKeyManager
        manager = APIKeyManager()
        health_status = manager.get_health_status()
        print(f"✅ API Key Manager: {health_status['status']}")
        print(f"📊 Available keys: {health_status['available_keys']}")
    except Exception as e:
        print(f"❌ API Key Manager test failed: {e}")
    
    # Test streamlit
    print("\n🌐 Testing Streamlit...")
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        print("Try running: pip install streamlit")
    
    print("\n🎉 Quick fix completed!")
    print("\nNext steps:")
    print("1. Run: python test_api_keys.py")
    print("2. Run: streamlit run app.py")

if __name__ == "__main__":
    main()

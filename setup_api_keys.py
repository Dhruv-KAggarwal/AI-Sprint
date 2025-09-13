#!/usr/bin/env python3
"""
Setup script for configuring API keys
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file with API key placeholders"""
    env_content = """# API Keys - Multiple Gemini keys for load distribution
GEMINI_API_KEY_1=your_first_gemini_api_key_here
GEMINI_API_KEY_2=your_second_gemini_api_key_here
GEMINI_API_KEY_3=your_third_gemini_api_key_here

# Fallback API Key (optional)
GEMINI_API_KEY=your_fallback_gemini_api_key_here

# Database
DATABASE_URL=sqlite:///compliance_review.db

# Model Configuration
DEFAULT_MODEL=gemini-pro
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# API Key Usage Distribution:
# GEMINI_API_KEY_1 -> Clause Extraction & Categorization
# GEMINI_API_KEY_2 -> Risk Analysis & Prioritization  
# GEMINI_API_KEY_3 -> Compliance Mapping & Analysis
# GEMINI_API_KEY -> Fallback for any task
"""
    
    env_file = Path(".env")
    if env_file.exists():
        print("⚠️ .env file already exists. Backing up to .env.backup")
        env_file.rename(".env.backup")
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print("✅ Created .env file with API key placeholders")
    return True

def setup_api_keys_interactive():
    """Interactive setup for API keys"""
    print("🔑 API Key Setup")
    print("=" * 40)
    
    api_keys = {}
    
    print("\nPlease enter your Gemini API keys:")
    print("(You can get them from: https://makersuite.google.com/app/apikey)")
    
    # Get API keys from user
    api_keys["GEMINI_API_KEY_1"] = input("\n1. Enter Gemini API Key 1 (Clause Extraction): ").strip()
    api_keys["GEMINI_API_KEY_2"] = input("2. Enter Gemini API Key 2 (Risk Analysis): ").strip()
    api_keys["GEMINI_API_KEY_3"] = input("3. Enter Gemini API Key 3 (Compliance Mapping): ").strip()
    
    fallback = input("4. Enter Fallback API Key (optional): ").strip()
    if fallback:
        api_keys["GEMINI_API_KEY"] = fallback
    
    # Validate API keys
    valid_keys = {k: v for k, v in api_keys.items() if v and len(v) > 20}
    
    if not valid_keys:
        print("❌ No valid API keys provided!")
        return False
    
    print(f"\n✅ Validated {len(valid_keys)} API key(s)")
    
    # Update .env file
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, "r") as f:
            content = f.read()
        
        # Replace placeholders with actual keys
        for key_name, key_value in valid_keys.items():
            placeholder = f"{key_name}=your_{key_name.lower()}_here"
            replacement = f"{key_name}={key_value}"
            content = content.replace(placeholder, replacement)
        
        with open(env_file, "w") as f:
            f.write(content)
        
        print("✅ Updated .env file with your API keys")
    else:
        print("⚠️ .env file not found. Creating new one...")
        create_env_file()
        setup_api_keys_interactive()
    
    return True

def test_setup():
    """Test the setup"""
    print("\n🧪 Testing Setup")
    print("=" * 40)
    
    try:
        from api_key_manager import APIKeyManager
        
        api_manager = APIKeyManager()
        health_status = api_manager.get_health_status()
        
        print(f"Status: {health_status['status']}")
        print(f"Available Keys: {health_status['available_keys']}/{health_status['total_keys']}")
        
        if health_status['status'] == 'healthy':
            print("✅ Setup successful! You can now run the application.")
            return True
        else:
            print("❌ Setup failed. Please check your API keys.")
            return False
            
    except Exception as e:
        print(f"❌ Error testing setup: {str(e)}")
        return False

def main():
    """Main setup function"""
    print("🚀 AI-Powered Contract Compliance System Setup")
    print("=" * 50)
    
    # Check if .env exists
    env_file = Path(".env")
    if not env_file.exists():
        print("📝 Creating .env file...")
        create_env_file()
    
    # Ask user if they want to configure API keys
    configure = input("\nWould you like to configure your API keys now? (y/n): ").strip().lower()
    
    if configure in ['y', 'yes']:
        if setup_api_keys_interactive():
            test_setup()
    else:
        print("\n📋 Manual Setup Instructions:")
        print("1. Edit the .env file with your API keys")
        print("2. Run: python test_api_keys.py")
        print("3. Start the app: streamlit run app.py")
    
    print("\n🎉 Setup completed!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Test API keys: python test_api_keys.py")
    print("3. Start the app: streamlit run app.py")

if __name__ == "__main__":
    main()

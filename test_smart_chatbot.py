#!/usr/bin/env python3
"""
Test script for smart chatbot
"""

import os
import sys

def test_chatbot():
    """Test the smart chatbot initialization"""
    try:
        print("🧪 Testing Smart Chatbot...")
        
        # Check if PDF exists
        pdf_path = "My-Health-Care-Plan1-PW.pdf"
        if not os.path.exists(pdf_path):
            print(f"❌ PDF file not found: {pdf_path}")
            return False
        
        print(f"✅ PDF file found: {pdf_path}")
        
        # Test imports
        try:
            import smart_chatbot
            print("✅ smart_chatbot module imported successfully")
        except Exception as e:
            print(f"❌ Error importing smart_chatbot: {e}")
            return False
        
        # Test initialization
        try:
            chatbot = smart_chatbot.SmartChatbot()
            print("✅ SmartChatbot initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing SmartChatbot: {e}")
            return False
        
        # Test data loading
        if chatbot.processed_data:
            print("✅ Processed data loaded successfully")
            print(f"   - Document: {chatbot.processed_data.get('document_info', {}).get('file_name', 'Unknown')}")
            print(f"   - Clauses: {len(chatbot.processed_data.get('clauses', []))}")
            print(f"   - Risks: {len(chatbot.processed_data.get('risks', []))}")
        else:
            print("⚠️ No processed data found - will process PDF")
        
        # Test search functionality
        try:
            results = chatbot.search_pdf_content("coverage limit")
            print(f"✅ Search test successful - found {len(results)} results")
            if results:
                print(f"   - First result: {results[0]['type']} - {results[0]['content'][:50]}...")
        except Exception as e:
            print(f"❌ Error testing search: {e}")
            return False
        
        print("🎉 All tests passed! Smart chatbot is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_chatbot()
    if success:
        print("\n🚀 Ready to run: python smart_chatbot.py")
    else:
        print("\n❌ Fix the issues above before running the chatbot")

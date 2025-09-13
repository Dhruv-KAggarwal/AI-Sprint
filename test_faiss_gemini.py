#!/usr/bin/env python3
"""
Test script for FAISS + Gemini chatbot
"""

import os
import sys

def test_faiss_gemini():
    """Test the FAISS + Gemini chatbot"""
    try:
        print("🧪 Testing FAISS + Gemini Chatbot...")
        
        # Check if PDF exists
        pdf_path = "My-Health-Care-Plan1-PW.pdf"
        if not os.path.exists(pdf_path):
            print(f"❌ PDF file not found: {pdf_path}")
            return False
        
        print(f"✅ PDF file found: {pdf_path}")
        
        # Test imports
        try:
            import faiss
            print("✅ FAISS imported successfully")
        except Exception as e:
            print(f"❌ Error importing FAISS: {e}")
            return False
        
        try:
            from sentence_transformers import SentenceTransformer
            print("✅ SentenceTransformers imported successfully")
        except Exception as e:
            print(f"❌ Error importing SentenceTransformers: {e}")
            return False
        
        try:
            import faiss_gemini_chatbot
            print("✅ faiss_gemini_chatbot module imported successfully")
        except Exception as e:
            print(f"❌ Error importing faiss_gemini_chatbot: {e}")
            return False
        
        # Test initialization
        try:
            chatbot = faiss_gemini_chatbot.FAISSGeminiChatbot()
            print("✅ FAISSGeminiChatbot initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing FAISSGeminiChatbot: {e}")
            return False
        
        # Test search functionality
        try:
            results = chatbot.hybrid_search("coverage limit", top_k=3)
            print(f"✅ Hybrid search test successful - found {len(results)} results")
            if results:
                print(f"   - First result score: {results[0]['similarity_score']:.3f}")
                print(f"   - First result category: {results[0].get('category', 'unknown')}")
        except Exception as e:
            print(f"❌ Error testing search: {e}")
            return False
        
        print("🎉 All tests passed! FAISS + Gemini chatbot is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_faiss_gemini()
    if success:
        print("\n🚀 Ready to run: python faiss_gemini_chatbot.py")
        print("   Or use: .\\start_faiss_gemini.bat")
    else:
        print("\n❌ Fix the issues above before running the chatbot")

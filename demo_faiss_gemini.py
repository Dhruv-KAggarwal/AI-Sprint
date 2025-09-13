#!/usr/bin/env python3
"""
Demo script for FAISS + Gemini chatbot
"""

def demo_faiss_gemini():
    """Demo the FAISS + Gemini chatbot capabilities"""
    print("🤖 FAISS + Gemini Contract Chatbot Demo")
    print("=" * 50)
    
    try:
        # Import and initialize
        print("🔄 Initializing chatbot...")
        import faiss_gemini_chatbot
        chatbot = faiss_gemini_chatbot.FAISSGeminiChatbot()
        
        print("✅ Chatbot initialized successfully!")
        
        # Show summary
        print("\n📊 Contract Analysis Summary:")
        print(chatbot.get_contract_summary())
        
        # Demo questions
        demo_questions = [
            "What are the coverage limits?",
            "What is excluded from coverage?",
            "What are the premium payment terms?",
            "What are the claims procedures?"
        ]
        
        print("\n🎯 Demo Questions:")
        for i, question in enumerate(demo_questions, 1):
            print(f"{i}. {question}")
        
        print("\n💡 The chatbot uses:")
        print("• FAISS vector database for semantic search")
        print("• Sentence transformers for embeddings")
        print("• Hybrid search (vector + keyword)")
        print("• Gemini 1.5 Flash for AI responses")
        print("• Context-aware answers with page references")
        
        print("\n🚀 Ready to use! Run: python faiss_gemini_chatbot.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure all dependencies are installed:")
        print("pip install faiss-cpu sentence-transformers google-generativeai")

if __name__ == "__main__":
    demo_faiss_gemini()

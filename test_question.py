#!/usr/bin/env python3
"""
Test a specific question with the improved chatbot
"""

import smart_chatbot

def test_question():
    """Test a specific question"""
    print("🧪 Testing Specific Question...")
    
    chatbot = smart_chatbot.SmartChatbot()
    
    # Test the question
    question = "What are the coverage limits?"
    print(f"🤔 Question: {question}")
    
    # Get the answer
    answer = chatbot.ask_question(question)
    print(f"\n🤖 Answer:\n{answer}")

if __name__ == "__main__":
    test_question()

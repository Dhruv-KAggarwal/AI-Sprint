#!/usr/bin/env python3
"""
Quick test to see what the chatbot finds for coverage limits
"""

import smart_chatbot

def test_coverage_limits():
    """Test what the chatbot finds for coverage limits"""
    print("🧪 Testing Coverage Limits Search...")
    
    chatbot = smart_chatbot.SmartChatbot()
    
    # Test different variations
    test_queries = [
        "coverage limit",
        "policy limit", 
        "maximum coverage",
        "benefit limit",
        "annual limit",
        "limit",
        "maximum",
        "coverage"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Testing: '{query}'")
        results = chatbot.search_pdf_content(query)
        print(f"   Found {len(results)} results")
        
        if results:
            for i, result in enumerate(results[:3], 1):
                print(f"   {i}. [{result['type']}] {result['content'][:80]}...")
        else:
            print("   No results found")
    
    # Test a specific question
    print(f"\n🤖 Testing AI response for 'What are the coverage limits?'")
    try:
        response = chatbot.get_ai_response("What are the coverage limits?")
        print(f"Response: {response[:200]}...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_coverage_limits()

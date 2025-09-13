#!/usr/bin/env python3
"""
Quick Chatbot - Process PDF once, ask questions forever
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List
import google.generativeai as genai

from simple_processor import SimpleProcessor
from api_key_manager import APIKeyManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuickChatbot:
    """Simple chatbot that processes PDF once and answers questions"""
    
    def __init__(self):
        self.processor = SimpleProcessor()
        self.api_manager = APIKeyManager()
        self.gemini_model = None
        self._initialize_ai()
        
        # Process PDF once
        self._ensure_pdf_processed()
    
    def _initialize_ai(self):
        """Initialize AI model"""
        try:
            api_key = self.api_manager.get_api_key_for_task("clause_extraction")
            if api_key:
                genai.configure(api_key=api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ AI model ready")
            else:
                print("❌ No API key available")
        except Exception as e:
            print(f"❌ Error initializing AI: {e}")
    
    def _ensure_pdf_processed(self):
        """Make sure PDF is processed (only once)"""
        if not self.processor.processed_data:
            print("📄 Processing PDF (this will only happen once)...")
            result = self.processor.process_pdf()
            if result:
                print("✅ PDF processed and saved!")
            else:
                print("❌ Failed to process PDF")
        else:
            print("✅ PDF already processed, using cached data")
    
    def get_ai_response(self, question: str) -> str:
        """Get AI response using processed data"""
        if not self.gemini_model:
            return "AI model not available"
        
        # Get relevant data for the question
        context = self._get_context_for_question(question)
        
        try:
            prompt = f"""
            You are an expert insurance contract analyst. Based on the contract data below, answer the user's question clearly and concisely.

            Contract Data:
            {context}

            Question: {question}

            Provide a helpful, accurate answer. If you cannot answer from the available data, say so.
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _get_context_for_question(self, question: str) -> str:
        """Get relevant context for the question"""
        context = ""
        
        # Get contract summary
        summary = self.processor.get_contract_summary()
        context += f"Contract Summary:\n{summary}\n\n"
        
        # Search for relevant clauses
        clause_results = self.processor.search_clauses(question)
        if clause_results:
            context += "Relevant Clauses:\n"
            for i, clause in enumerate(clause_results[:3], 1):
                context += f"{i}. [{clause['category']}] {clause['text'][:200]}...\n"
            context += "\n"
        
        # Get risks if question is about risks
        if any(word in question.lower() for word in ['risk', 'danger', 'problem', 'issue']):
            risks = self.processor.get_risks()
            if risks:
                context += "Risk Analysis:\n"
                for i, risk in enumerate(risks[:3], 1):
                    context += f"{i}. [{risk['severity']}] {risk['description'][:200]}...\n"
                context += "\n"
        
        # Get compliance if question is about compliance
        if any(word in question.lower() for word in ['compliance', 'regulation', 'legal', 'law']):
            compliance = self.processor.get_compliance()
            if compliance:
                context += "Compliance Status:\n"
                for comp in compliance[:3]:
                    context += f"- {comp['name']}: {comp['status']}\n"
                context += "\n"
        
        return context
    
    def ask_question(self, question: str) -> str:
        """Ask a question and get an answer"""
        print(f"\n🤔 Question: {question}")
        print("🔍 Searching contract data...")
        
        # Get AI response
        response = self.get_ai_response(question)
        
        return response
    
    def show_summary(self):
        """Show contract summary"""
        summary = self.processor.get_contract_summary()
        print("\n📋 Contract Summary:")
        print("=" * 50)
        print(summary)
    
    def run(self):
        """Run the chatbot"""
        print("🤖 Quick Contract Chatbot")
        print("=" * 40)
        
        # Show summary
        self.show_summary()
        
        print("\n💬 You can now ask questions about your contract!")
        print("Type 'help' for commands, 'quit' to exit")
        
        while True:
            try:
                question = input("\n❓ Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if question.lower() == 'help':
                    print("\n📚 Available commands:")
                    print("- Ask any question about the contract")
                    print("- 'summary' - Show contract summary")
                    print("- 'risks' - Show risk analysis")
                    print("- 'compliance' - Show compliance status")
                    print("- 'clauses' - Show clause information")
                    print("- 'quit' - Exit chatbot")
                    continue
                
                if question.lower() == 'summary':
                    self.show_summary()
                    continue
                
                if question.lower() == 'risks':
                    risks = self.processor.get_risks()
                    print("\n⚠️ Risk Analysis:")
                    for i, risk in enumerate(risks[:5], 1):
                        print(f"{i}. [{risk['severity']}] {risk['description']}")
                    continue
                
                if question.lower() == 'compliance':
                    compliance = self.processor.get_compliance()
                    print("\n📊 Compliance Status:")
                    for comp in compliance:
                        print(f"- {comp['name']}: {comp['status']} (Score: {comp['score']:.1f})")
                    continue
                
                if question.lower() == 'clauses':
                    clauses = self.processor.search_clauses("")
                    print("\n📝 Clause Categories:")
                    categories = {}
                    for clause in clauses:
                        cat = clause['category']
                        categories[cat] = categories.get(cat, 0) + 1
                    for cat, count in categories.items():
                        print(f"- {cat.replace('_', ' ').title()}: {count} clauses")
                    continue
                
                if not question:
                    continue
                
                # Get answer
                answer = self.ask_question(question)
                print(f"\n🤖 Answer: {answer}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function"""
    chatbot = QuickChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

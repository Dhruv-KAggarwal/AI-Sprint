#!/usr/bin/env python3
"""
Simple Command-Line Chatbot for Contract Questions
No web interface needed - just ask questions directly
"""

import os
import sys
from auto_processor import AutoProcessor
from api_key_manager import APIKeyManager
import google.generativeai as genai

class SimpleChatbot:
    """Simple command-line chatbot for contract questions"""
    
    def __init__(self):
        self.processor = AutoProcessor()
        self.api_manager = APIKeyManager()
        self.gemini_model = None
        self._initialize_ai()
    
    def _initialize_ai(self):
        """Initialize AI model"""
        try:
            api_key = self.api_manager.get_api_key_for_task("clause_extraction")
            if api_key:
                genai.configure(api_key=api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ AI model initialized")
            else:
                print("❌ No API key available")
        except Exception as e:
            print(f"❌ Error initializing AI: {e}")
    
    def get_ai_response(self, question: str, context: str) -> str:
        """Get AI response"""
        if not self.gemini_model:
            return "AI model not available"
        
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
    
    def search_data(self, question: str) -> str:
        """Search contract data for relevant information"""
        # Search clauses
        clause_results = self.processor.search_clauses(question)
        
        # Get risks
        risk_results = self.processor.get_risk_analysis()
        
        # Get compliance
        compliance_results = self.processor.get_compliance_status()
        
        context = "Contract Analysis:\n\n"
        
        if clause_results:
            context += "Relevant Clauses:\n"
            for i, clause in enumerate(clause_results[:3], 1):
                context += f"{i}. [{clause['category']}] {clause['text'][:150]}...\n"
            context += "\n"
        
        if risk_results:
            context += "Risk Analysis:\n"
            for i, risk in enumerate(risk_results[:3], 1):
                context += f"{i}. [{risk['severity']}] {risk['description'][:150]}...\n"
            context += "\n"
        
        if compliance_results:
            context += "Compliance Status:\n"
            for comp in compliance_results[:3]:
                context += f"- {comp['name']}: {comp['status']}\n"
        
        return context
    
    def ask_question(self, question: str) -> str:
        """Ask a question and get an answer"""
        print(f"\n🤔 Question: {question}")
        print("🔍 Searching contract data...")
        
        # Search for relevant data
        context = self.search_data(question)
        
        if not context.strip():
            return "No relevant data found for this question."
        
        print("🤖 Generating AI response...")
        
        # Get AI response
        response = self.get_ai_response(question, context)
        
        return response
    
    def show_summary(self):
        """Show contract summary"""
        summary = self.processor.get_contract_summary()
        print("\n📋 Contract Summary:")
        print("=" * 50)
        print(summary)
    
    def run(self):
        """Run the chatbot"""
        print("🤖 Contract Compliance Chatbot")
        print("=" * 40)
        
        # Check if data is processed
        if not self.processor.processed_data:
            print("📄 Processing PDF...")
            result = self.processor.process_pdf_automatically()
            if not result:
                print("❌ Failed to process PDF")
                return
        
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
                    risks = self.processor.get_risk_analysis()
                    print("\n⚠️ Risk Analysis:")
                    for i, risk in enumerate(risks[:5], 1):
                        print(f"{i}. [{risk['severity']}] {risk['description']}")
                    continue
                
                if question.lower() == 'compliance':
                    compliance = self.processor.get_compliance_status()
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
    chatbot = SimpleChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

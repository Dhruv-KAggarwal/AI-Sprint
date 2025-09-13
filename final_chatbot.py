#!/usr/bin/env python3
"""
Final Chatbot - Process PDF once, ask questions with AI responses
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List
import google.generativeai as genai

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinalChatbot:
    """Final chatbot with AI responses"""
    
    def __init__(self):
        self.pdf_path = "My-Health-Care-Plan1-PW.pdf"
        self.data_dir = Path("processed_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize AI
        self.gemini_model = None
        self._initialize_ai()
        
        # Load existing data
        self.processed_data = self._load_processed_data()
        
        # Process PDF if not already done
        if not self.processed_data:
            self._process_pdf_once()
    
    def _initialize_ai(self):
        """Initialize AI model"""
        try:
            from api_key_manager import APIKeyManager
            api_manager = APIKeyManager()
            api_key = api_manager.get_api_key_for_task("clause_extraction")
            
            if api_key:
                genai.configure(api_key=api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ AI model ready")
            else:
                print("⚠️ No API key available - using basic responses")
        except Exception as e:
            print(f"⚠️ AI initialization failed: {e} - using basic responses")
    
    def _load_processed_data(self) -> Dict[str, Any]:
        """Load previously processed data"""
        data_file = self.data_dir / "contract_data.json"
        if data_file.exists():
            try:
                with open(data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info("✅ Loaded existing processed data")
                return data
            except Exception as e:
                logger.error(f"Error loading data: {e}")
        return {}
    
    def _save_processed_data(self, data: Dict[str, Any]):
        """Save processed data"""
        data_file = self.data_dir / "contract_data.json"
        try:
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info("✅ Saved processed data")
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def _process_pdf_once(self):
        """Process PDF once and save the data"""
        print("📄 Processing PDF (this will only happen once)...")
        
        # Check if PDF exists
        if not os.path.exists(self.pdf_path):
            print(f"❌ PDF file not found: {self.pdf_path}")
            return
        
        try:
            # Extract text from PDF
            print("📄 Extracting text from PDF...")
            import PyPDF2
            
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            
            # Clean text
            text = text.replace('\n', ' ').replace('\r', ' ')
            while '  ' in text:
                text = text.replace('  ', ' ')
            
            # Create analysis
            word_count = len(text.split())
            char_count = len(text)
            
            # Extract clauses and risks
            clauses = self._extract_clauses(text)
            risks = self._identify_risks(text)
            
            # Create processed data
            self.processed_data = {
                "document_info": {
                    "file_name": self.pdf_path,
                    "file_type": "PDF",
                    "word_count": word_count,
                    "character_count": char_count
                },
                "raw_text": text,
                "clauses": clauses,
                "risks": risks,
                "processed_at": "2025-09-14T00:00:00"
            }
            
            # Save data
            self._save_processed_data(self.processed_data)
            print("✅ PDF processed and saved!")
            
        except Exception as e:
            print(f"❌ Error processing PDF: {e}")
    
    def _extract_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Extract clauses from text"""
        clauses = []
        
        # Insurance-specific terms
        insurance_terms = {
            "coverage_terms": ["coverage", "covered", "perils", "risks"],
            "exclusions": ["exclusion", "excluded", "not covered", "limitation"],
            "premium_terms": ["premium", "payment", "cost", "fee"],
            "claims_procedures": ["claim", "claims", "notification", "report"],
            "policy_limits": ["limit", "maximum", "cap", "ceiling"],
            "deductibles": ["deductible", "excess", "self-insured"],
            "renewal_terms": ["renewal", "renew", "expire", "expiration"],
            "cancellation": ["cancellation", "cancel", "termination"],
            "indemnification": ["indemnify", "indemnification", "hold harmless"],
            "subrogation": ["subrogation", "recovery", "assignment"]
        }
        
        sentences = text.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 30:  # Only substantial sentences
                for category, terms in insurance_terms.items():
                    for term in terms:
                        if term.lower() in sentence.lower():
                            clauses.append({
                                "category": category,
                                "text": sentence[:300] + "..." if len(sentence) > 300 else sentence,
                                "confidence": 0.8,
                                "keyword": term
                            })
                            break
                    else:
                        continue
                    break
        
        return clauses[:30]  # Limit to 30 clauses
    
    def _identify_risks(self, text: str) -> List[Dict[str, Any]]:
        """Identify risks in the text"""
        risks = []
        
        # Risk indicators
        risk_patterns = {
            "financial_exposure": ["unlimited", "blanket", "all risks", "no limit"],
            "regulatory_risk": ["non-compliant", "violation", "penalty", "fine"],
            "operational_risk": ["unclear", "ambiguous", "insufficient notice"],
            "legal_risk": ["void", "unenforceable", "invalid", "conflicting"],
            "reputational_risk": ["public disclosure", "media", "reputation"]
        }
        
        sentences = text.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 30:
                for risk_type, patterns in risk_patterns.items():
                    for pattern in patterns:
                        if pattern.lower() in sentence.lower():
                            risks.append({
                                "type": risk_type,
                                "severity": "HIGH" if "unlimited" in pattern else "MEDIUM",
                                "description": sentence[:300] + "..." if len(sentence) > 300 else sentence,
                                "pattern": pattern
                            })
                            break
                    else:
                        continue
                    break
        
        return risks[:15]  # Limit to 15 risks
    
    def get_contract_summary(self) -> str:
        """Get contract summary"""
        if not self.processed_data:
            return "No contract data available."
        
        doc_info = self.processed_data.get("document_info", {})
        clauses = self.processed_data.get("clauses", [])
        risks = self.processed_data.get("risks", [])
        
        summary = f"""
📋 **Contract Analysis Summary**

**Document**: {doc_info.get('file_name', 'Unknown')}
**Type**: {doc_info.get('file_type', 'Unknown')}
**Word Count**: {doc_info.get('word_count', 0):,}
**Character Count**: {doc_info.get('character_count', 0):,}

**Key Findings:**
• **Total Clauses Found**: {len(clauses)}
• **Risks Identified**: {len(risks)}
• **Document Size**: {doc_info.get('word_count', 0):,} words

**Clause Categories:**
"""
        
        # Group clauses by category
        clause_categories = {}
        for clause in clauses:
            category = clause.get("category", "unknown")
            clause_categories[category] = clause_categories.get(category, 0) + 1
        
        for category, count in clause_categories.items():
            summary += f"• {category.replace('_', ' ').title()}: {count} clauses\n"
        
        # Risk summary
        if risks:
            summary += f"\n**Risk Summary:**\n"
            risk_types = {}
            for risk in risks:
                risk_type = risk.get("type", "unknown")
                risk_types[risk_type] = risk_types.get(risk_type, 0) + 1
            
            for risk_type, count in risk_types.items():
                summary += f"• {risk_type.replace('_', ' ').title()}: {count} risks\n"
        
        return summary
    
    def get_ai_response(self, question: str) -> str:
        """Get AI response using Gemini"""
        if not self.gemini_model:
            return self._get_basic_response(question)
        
        try:
            # Prepare context
            context = self._prepare_context(question)
            
            prompt = f"""
            You are an expert insurance contract analyst. Based on the contract data below, answer the user's question clearly and concisely.

            Contract Data:
            {context}

            Question: {question}

            Provide a helpful, accurate answer based on the contract data. If you cannot answer from the available data, say so clearly.
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"AI response error: {e}")
            return self._get_basic_response(question)
    
    def _prepare_context(self, question: str) -> str:
        """Prepare context for AI"""
        context = ""
        
        # Add document info
        doc_info = self.processed_data.get("document_info", {})
        context += f"Document: {doc_info.get('file_name', 'Unknown')} ({doc_info.get('word_count', 0):,} words)\n\n"
        
        # Add relevant clauses
        clauses = self.processed_data.get("clauses", [])
        question_lower = question.lower()
        
        relevant_clauses = []
        for clause in clauses:
            if any(word in question_lower for word in clause.get("category", "").split("_")):
                relevant_clauses.append(clause)
        
        if not relevant_clauses:
            relevant_clauses = clauses[:5]  # Take first 5 if no specific match
        
        if relevant_clauses:
            context += "Relevant Clauses:\n"
            for i, clause in enumerate(relevant_clauses[:5], 1):
                context += f"{i}. [{clause['category']}] {clause['text']}\n"
            context += "\n"
        
        # Add risks if question is about risks
        if any(word in question_lower for word in ['risk', 'danger', 'problem', 'issue']):
            risks = self.processed_data.get("risks", [])
            if risks:
                context += "Identified Risks:\n"
                for i, risk in enumerate(risks[:3], 1):
                    context += f"{i}. [{risk['severity']}] {risk['description']}\n"
                context += "\n"
        
        return context
    
    def _get_basic_response(self, question: str) -> str:
        """Get basic response without AI"""
        question_lower = question.lower()
        
        if "summary" in question_lower:
            return self.get_contract_summary()
        
        if "clause" in question_lower or "coverage" in question_lower:
            clauses = self.processed_data.get("clauses", [])
            if clauses:
                response = "Here are some relevant clauses:\n\n"
                for i, clause in enumerate(clauses[:5], 1):
                    response += f"{i}. [{clause['category']}] {clause['text']}\n\n"
                return response
            else:
                return "No clauses found in the document."
        
        if "risk" in question_lower:
            risks = self.processed_data.get("risks", [])
            if risks:
                response = "Here are some identified risks:\n\n"
                for i, risk in enumerate(risks[:5], 1):
                    response += f"{i}. [{risk['severity']}] {risk['description']}\n\n"
                return response
            else:
                return "No specific risks identified in the document."
        
        return "I found the contract data but need more specific questions. Try asking about clauses, coverage, risks, or specific terms."
    
    def ask_question(self, question: str) -> str:
        """Ask a question and get an answer"""
        print(f"\n🤔 Question: {question}")
        print("🔍 Analyzing contract data...")
        
        # Get AI response
        response = self.get_ai_response(question)
        
        return response
    
    def run(self):
        """Run the chatbot"""
        print("🤖 Final Contract Chatbot with AI")
        print("=" * 45)
        
        # Show summary
        print(self.get_contract_summary())
        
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
                    print("- 'clauses' - Show clauses")
                    print("- 'risks' - Show risks")
                    print("- 'quit' - Exit chatbot")
                    continue
                
                if not question:
                    continue
                
                # Get answer
                answer = self.ask_question(question)
                print(f"\n🤖 Answer:\n{answer}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function"""
    chatbot = FinalChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

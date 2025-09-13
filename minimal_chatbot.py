#!/usr/bin/env python3
"""
Minimal Chatbot - Process PDF once, ask questions
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MinimalChatbot:
    """Minimal chatbot that processes PDF once"""
    
    def __init__(self):
        self.pdf_path = "My-Health-Care-Plan1-PW.pdf"
        self.data_dir = Path("processed_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # Load existing data
        self.processed_data = self._load_processed_data()
        
        # Process PDF if not already done
        if not self.processed_data:
            self._process_pdf_once()
    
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
            # Simple document processing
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
            
            # Create simple analysis
            word_count = len(text.split())
            char_count = len(text)
            
            # Extract some basic information
            clauses = self._extract_basic_clauses(text)
            risks = self._identify_basic_risks(text)
            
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
    
    def _extract_basic_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Extract basic clauses from text"""
        clauses = []
        
        # Look for common insurance terms
        insurance_terms = [
            "coverage", "exclusion", "premium", "deductible", "claim", 
            "policy", "insured", "liability", "indemnity", "subrogation"
        ]
        
        sentences = text.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:  # Only substantial sentences
                for term in insurance_terms:
                    if term.lower() in sentence.lower():
                        clauses.append({
                            "type": term,
                            "text": sentence[:200] + "..." if len(sentence) > 200 else sentence,
                            "confidence": 0.8
                        })
                        break
        
        return clauses[:20]  # Limit to 20 clauses
    
    def _identify_basic_risks(self, text: str) -> List[Dict[str, Any]]:
        """Identify basic risks"""
        risks = []
        
        # Look for risk indicators
        risk_indicators = [
            "unlimited", "exclusion", "not covered", "limitation", 
            "restriction", "void", "unenforceable", "penalty"
        ]
        
        sentences = text.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:
                for indicator in risk_indicators:
                    if indicator.lower() in sentence.lower():
                        risks.append({
                            "type": "general_risk",
                            "severity": "MEDIUM",
                            "description": sentence[:200] + "..." if len(sentence) > 200 else sentence
                        })
                        break
        
        return risks[:10]  # Limit to 10 risks
    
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

**Clause Types Found:**
"""
        
        # Group clauses by type
        clause_types = {}
        for clause in clauses:
            clause_type = clause.get("type", "unknown")
            clause_types[clause_type] = clause_types.get(clause_type, 0) + 1
        
        for clause_type, count in clause_types.items():
            summary += f"• {clause_type.title()}: {count} clauses\n"
        
        return summary
    
    def search_text(self, query: str) -> List[str]:
        """Search for text containing the query"""
        if not self.processed_data:
            return []
        
        text = self.processed_data.get("raw_text", "").lower()
        query_lower = query.lower()
        
        # Find sentences containing the query
        sentences = text.split('.')
        results = []
        
        for sentence in sentences:
            if query_lower in sentence:
                results.append(sentence.strip())
        
        return results[:5]  # Return top 5 results
    
    def ask_question(self, question: str) -> str:
        """Answer a question based on the processed data"""
        if not self.processed_data:
            return "No contract data available."
        
        # Simple keyword-based answering
        question_lower = question.lower()
        
        if "summary" in question_lower:
            return self.get_contract_summary()
        
        if "clause" in question_lower or "coverage" in question_lower:
            clauses = self.processed_data.get("clauses", [])
            if clauses:
                response = "Here are some relevant clauses:\n\n"
                for i, clause in enumerate(clauses[:5], 1):
                    response += f"{i}. [{clause['type']}] {clause['text']}\n\n"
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
        
        # Search for relevant text
        search_results = self.search_text(question)
        if search_results:
            response = "Here's what I found:\n\n"
            for i, result in enumerate(search_results, 1):
                response += f"{i}. {result}\n\n"
            return response
        
        return "I couldn't find specific information about that in the contract. Try asking about clauses, coverage, risks, or specific terms."
    
    def run(self):
        """Run the chatbot"""
        print("🤖 Minimal Contract Chatbot")
        print("=" * 40)
        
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
    chatbot = MinimalChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Smart Chatbot - Enhanced PDF search with better error handling
"""

import os
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List
import google.generativeai as genai

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartChatbot:
    """Smart chatbot with enhanced PDF search and comprehensive answers"""
    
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
                print("⚠️ No API key available - using enhanced basic responses")
        except Exception as e:
            print(f"⚠️ AI initialization failed: {e} - using enhanced basic responses")
    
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
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += f"[PAGE {page_num + 1}] {page_text}\n"
            
            # Clean text
            text = text.replace('\n', ' ').replace('\r', ' ')
            while '  ' in text:
                text = text.replace('  ', ' ')
            
            # Create comprehensive analysis
            word_count = len(text.split())
            char_count = len(text)
            
            # Extract detailed information
            clauses = self._extract_clauses(text)
            risks = self._identify_risks(text)
            key_terms = self._extract_key_terms(text)
            
            # Create processed data
            self.processed_data = {
                "document_info": {
                    "file_name": self.pdf_path,
                    "file_type": "PDF",
                    "word_count": word_count,
                    "character_count": char_count,
                    "total_pages": len(pdf_reader.pages)
                },
                "raw_text": text,
                "clauses": clauses,
                "risks": risks,
                "key_terms": key_terms,
                "processed_at": "2025-09-14T00:00:00"
            }
            
            # Save data
            self._save_processed_data(self.processed_data)
            print("✅ PDF processed and saved!")
            
        except Exception as e:
            print(f"❌ Error processing PDF: {e}")
    
    def _extract_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Extract clauses from text with improved categorization"""
        clauses = []
        
        # Insurance-specific terms with better patterns
        insurance_terms = {
            "coverage_terms": {
                "keywords": ["coverage", "covered", "perils", "risks", "insured", "protection", "benefits", "medical", "health"],
                "patterns": [r"coverage\s+(?:is\s+)?provided", r"covered\s+(?:perils?|risks?)", r"insured\s+(?:property|person)", r"medical\s+coverage", r"health\s+benefits"]
            },
            "exclusions": {
                "keywords": ["exclusion", "excluded", "not covered", "limitation", "restriction", "except", "not included"],
                "patterns": [r"exclusions?\s+(?:include|are)", r"not\s+covered", r"excluded\s+(?:from|under)", r"limitations?\s+of\s+coverage"]
            },
            "premium_terms": {
                "keywords": ["premium", "payment", "cost", "fee", "rate", "charge", "monthly", "annual", "deductible"],
                "patterns": [r"premium\s+(?:is|shall|will)", r"payment\s+(?:of\s+)?premium", r"annual\s+premium", r"monthly\s+premium", r"deductible"]
            },
            "claims_procedures": {
                "keywords": ["claim", "claims", "notification", "report", "filing", "settlement", "reimbursement"],
                "patterns": [r"claim\s+(?:must|shall|will)", r"notification\s+(?:of\s+)?claim", r"filing\s+(?:a\s+)?claim", r"claims\s+process"]
            },
            "policy_limits": {
                "keywords": ["limit", "maximum", "cap", "ceiling", "amount", "coverage limit", "benefit limit", "annual limit"],
                "patterns": [r"policy\s+limit", r"maximum\s+(?:amount|benefit)", r"coverage\s+limit", r"annual\s+limit", r"benefit\s+limit", r"lifetime\s+limit"]
            },
            "deductibles": {
                "keywords": ["deductible", "excess", "self-insured", "retention", "out-of-pocket"],
                "patterns": [r"deductible\s+(?:is|shall|will)", r"excess\s+(?:of|amount)", r"out\s*of\s*pocket", r"self\s*insured\s+retention"]
            },
            "renewal_terms": {
                "keywords": ["renewal", "renew", "expire", "expiration", "term", "period"],
                "patterns": [r"renewal\s+(?:of\s+)?(?:this\s+)?policy", r"expires?\s+(?:on|at)", r"policy\s+term", r"coverage\s+period"]
            },
            "cancellation": {
                "keywords": ["cancellation", "cancel", "termination", "terminate", "discontinue"],
                "patterns": [r"cancellation\s+(?:of\s+)?(?:this\s+)?policy", r"terminate\s+(?:this\s+)?policy", r"discontinue\s+coverage"]
            },
            "indemnification": {
                "keywords": ["indemnify", "indemnification", "hold harmless", "defend", "liability"],
                "patterns": [r"indemnify\s+(?:and\s+)?hold\s+harmless", r"defense\s+and\s+indemnification", r"liability\s+coverage"]
            },
            "subrogation": {
                "keywords": ["subrogation", "recovery", "assignment", "rights", "reimbursement"],
                "patterns": [r"right\s+of\s+subrogation", r"subrogation\s+rights?", r"assignment\s+of\s+rights?", r"recovery\s+rights?"]
            }
        }
        
        # Split text into sentences and paragraphs for better analysis
        sentences = re.split(r'[.!?]+', text)
        paragraphs = re.split(r'\n\s*\n', text)
        
        for category, config in insurance_terms.items():
            keywords = config["keywords"]
            patterns = config["patterns"]
            
            # Search in sentences
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 30:  # Only substantial sentences
                    sentence_lower = sentence.lower()
                    
                    # Check keywords
                    keyword_match = any(keyword in sentence_lower for keyword in keywords)
                    
                    # Check patterns
                    pattern_match = any(re.search(pattern, sentence_lower) for pattern in patterns)
                    
                    if keyword_match or pattern_match:
                        clauses.append({
                            "category": category,
                            "text": sentence[:400] + "..." if len(sentence) > 400 else sentence,
                            "confidence": 0.9 if pattern_match else 0.7,
                            "match_type": "pattern" if pattern_match else "keyword",
                            "context": self._get_context_around(sentence, text)
                        })
            
            # Search in paragraphs for more context
            for paragraph in paragraphs:
                paragraph = paragraph.strip()
                if len(paragraph) > 100:
                    paragraph_lower = paragraph.lower()
                    
                    if any(keyword in paragraph_lower for keyword in keywords):
                        clauses.append({
                            "category": category,
                            "text": paragraph[:500] + "..." if len(paragraph) > 500 else paragraph,
                            "confidence": 0.8,
                            "match_type": "paragraph",
                            "context": "Full paragraph context"
                        })
        
        # Remove duplicates and sort by confidence
        unique_clauses = []
        seen_texts = set()
        
        for clause in clauses:
            text_hash = hash(clause["text"][:100])  # Use first 100 chars as hash
            if text_hash not in seen_texts:
                seen_texts.add(text_hash)
                unique_clauses.append(clause)
        
        unique_clauses.sort(key=lambda x: x["confidence"], reverse=True)
        return unique_clauses[:50]  # Limit to 50 best clauses
    
    def _get_context_around(self, term: str, text: str, context_length: int = 100) -> str:
        """Get context around a term"""
        try:
            index = text.lower().find(term.lower())
            if index == -1:
                return ""
            
            start = max(0, index - context_length)
            end = min(len(text), index + len(term) + context_length)
            
            context = text[start:end]
            return context.strip()
        except:
            return ""
    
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
                                "description": sentence[:300] + "..." if len(sentence) > 300 else sentence
                            })
                            break
                    else:
                        continue
                    break
        
        return risks[:25]  # Limit to 25 risks
    
    def _extract_key_terms(self, text: str) -> Dict[str, List[str]]:
        """Extract key terms"""
        key_terms = {
            "amounts": [],
            "percentages": [],
            "dates": [],
            "time_periods": []
        }
        
        # Extract amounts
        amounts = re.findall(r'\$[\d,]+(?:\.\d{2})?', text)
        key_terms["amounts"] = amounts[:10]
        
        # Extract percentages
        percentages = re.findall(r'\d+(?:\.\d+)?%', text)
        key_terms["percentages"] = percentages[:10]
        
        # Extract dates
        dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text)
        key_terms["dates"] = dates[:10]
        
        # Extract time periods
        time_periods = re.findall(r'\d+\s+(?:days?|months?|years?|weeks?)', text, re.IGNORECASE)
        key_terms["time_periods"] = time_periods[:10]
        
        return key_terms
    
    def get_contract_summary(self) -> str:
        """Get contract summary"""
        if not self.processed_data:
            return "No contract data available."
        
        doc_info = self.processed_data.get("document_info", {})
        clauses = self.processed_data.get("clauses", [])
        risks = self.processed_data.get("risks", [])
        key_terms = self.processed_data.get("key_terms", {})
        
        summary = f"""
📋 **Contract Analysis Summary**

**Document**: {doc_info.get('file_name', 'Unknown')}
**Type**: {doc_info.get('file_type', 'Unknown')}
**Pages**: {doc_info.get('total_pages', 'Unknown')}
**Word Count**: {doc_info.get('word_count', 0):,}

**Analysis Results:**
• **Total Clauses Found**: {len(clauses)}
• **Risks Identified**: {len(risks)}
• **Key Terms Extracted**: {sum(len(terms) for terms in key_terms.values())}

**Clause Categories:**
"""
        
        # Group clauses by category
        clause_categories = {}
        for clause in clauses:
            category = clause.get("category", "unknown")
            clause_categories[category] = clause_categories.get(category, 0) + 1
        
        for category, count in sorted(clause_categories.items()):
            summary += f"• {category.replace('_', ' ').title()}: {count} clauses\n"
        
        # Risk summary
        if risks:
            summary += f"\n**Risk Analysis:**\n"
            risk_types = {}
            for risk in risks:
                risk_type = risk.get("type", "unknown")
                risk_types[risk_type] = risk_types.get(risk_type, 0) + 1
            
            for risk_type, count in sorted(risk_types.items()):
                summary += f"• {risk_type.replace('_', ' ').title()}: {count} risks\n"
        
        return summary
    
    def search_pdf_content(self, query: str) -> List[Dict[str, Any]]:
        """Search PDF content comprehensively with improved matching"""
        if not self.processed_data:
            return []
        
        text = self.processed_data.get("raw_text", "").lower()
        query_lower = query.lower()
        
        results = []
        
        # Enhanced query processing - break down complex queries
        query_terms = query_lower.split()
        query_variations = [query_lower]
        
        # Add variations for common insurance terms
        if "coverage" in query_lower and "limit" in query_lower:
            query_variations.extend(["coverage limit", "policy limit", "maximum coverage", "benefit limit", "annual limit"])
        if "premium" in query_lower:
            query_variations.extend(["premium payment", "monthly premium", "annual premium", "premium cost"])
        if "claim" in query_lower:
            query_variations.extend(["claims process", "filing claim", "claim notification", "claim settlement"])
        if "exclusion" in query_lower or "excluded" in query_lower:
            query_variations.extend(["not covered", "limitations", "restrictions", "exclusions"])
        
        # Search in clauses
        clauses = self.processed_data.get("clauses", [])
        for clause in clauses:
            clause_text = clause.get("text", "").lower()
            for variation in query_variations:
                if variation in clause_text:
                    results.append({
                        "type": "clause",
                        "category": clause.get("category", "unknown"),
                        "content": clause.get("text", ""),
                        "confidence": clause.get("confidence", 0) + 0.1,  # Boost for direct match
                        "match_variation": variation
                    })
                    break
            
            # Also check if any individual query terms are in the clause
            for term in query_terms:
                if term in clause_text and len(term) > 3:  # Only meaningful terms
                    results.append({
                        "type": "clause",
                        "category": clause.get("category", "unknown"),
                        "content": clause.get("text", ""),
                        "confidence": clause.get("confidence", 0) + 0.05,  # Lower boost for partial match
                        "match_variation": term
                    })
        
        # Search in risks
        risks = self.processed_data.get("risks", [])
        for risk in risks:
            risk_text = risk.get("description", "").lower()
            for variation in query_variations:
                if variation in risk_text:
                    results.append({
                        "type": "risk",
                        "category": risk.get("type", "unknown"),
                        "content": risk.get("description", ""),
                        "severity": risk.get("severity", "unknown"),
                        "match_variation": variation
                    })
                    break
        
        # Enhanced raw text search with context
        sentences = re.split(r'[.!?]+', self.processed_data.get("raw_text", ""))
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:
                sentence_lower = sentence.lower()
                for variation in query_variations:
                    if variation in sentence_lower:
                        # Get more context around the match
                        context_start = max(0, sentence_lower.find(variation) - 50)
                        context_end = min(len(sentence), sentence_lower.find(variation) + len(variation) + 50)
                        context_sentence = sentence[context_start:context_end]
                        
                        results.append({
                            "type": "text_match",
                            "content": context_sentence,
                            "match_variation": variation,
                            "confidence": 0.6
                        })
                        break
        
        # Search for specific patterns in raw text
        if "coverage limit" in query_lower or "policy limit" in query_lower:
            # Look for dollar amounts and numbers near "limit" or "maximum"
            limit_patterns = [
                r'\$[\d,]+(?:\.\d{2})?\s*(?:per\s+)?(?:year|annually|monthly)?\s*(?:limit|maximum|cap)',
                r'(?:limit|maximum|cap)\s*(?:of\s+)?\$[\d,]+(?:\.\d{2})?',
                r'(?:annual|monthly|lifetime)\s*(?:limit|maximum|cap)\s*(?:of\s+)?\$[\d,]+(?:\.\d{2})?',
                r'\$[\d,]+(?:\.\d{2})?\s*(?:annual|monthly|lifetime)\s*(?:limit|maximum|cap)'
            ]
            
            for pattern in limit_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    context_start = max(0, match.start() - 100)
                    context_end = min(len(text), match.end() + 100)
                    context = text[context_start:context_end]
                    
                    results.append({
                        "type": "limit_match",
                        "content": context,
                        "confidence": 0.9,
                        "match_type": "pattern"
                    })
        
        # Remove duplicates and sort by relevance
        unique_results = []
        seen_content = set()
        
        for result in results:
            content_hash = hash(result["content"][:100])
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_results.append(result)
        
        # Sort by type priority and confidence
        type_priority = {"limit_match": 5, "clause": 4, "risk": 3, "text_match": 2}
        unique_results.sort(key=lambda x: (type_priority.get(x["type"], 0), x.get("confidence", 0)), reverse=True)
        
        return unique_results[:15]  # Return top 15 results
    
    def get_ai_response(self, question: str) -> str:
        """Get AI response"""
        if not self.gemini_model:
            return self._get_basic_response(question)
        
        try:
            # Search for relevant content
            search_results = self.search_pdf_content(question)
            
            if not search_results:
                return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
            
            # Prepare context
            context = self._prepare_context(question, search_results)
            
            prompt = f"""
            You are an expert insurance contract analyst. Based on the contract data below, provide a comprehensive and accurate answer to the user's question.

            Contract Data:
            {context}

            Question: {question}

            Instructions:
            1. Provide a detailed, helpful answer based on the contract data provided above
            2. If the information is incomplete, mention what additional details might be needed
            3. If you cannot find specific information, clearly state "No specific information found in the contract"
            4. Use the exact language from the contract when quoting
            5. Organize your response clearly with bullet points or numbered lists when appropriate
            6. Be specific about what the contract says vs. what it doesn't say
            7. Focus on the most relevant information from the search results
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"AI response error: {e}")
            return self._get_basic_response(question)
    
    def _prepare_context(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """Prepare context for AI"""
        context = ""
        
        # Add document info
        doc_info = self.processed_data.get("document_info", {})
        context += f"Document: {doc_info.get('file_name', 'Unknown')} ({doc_info.get('word_count', 0):,} words)\n\n"
        
        # Add search results
        if search_results:
            context += "Relevant Information Found:\n\n"
            
            for i, result in enumerate(search_results[:10], 1):
                result_type = result.get("type", "unknown")
                content = result.get("content", "")
                
                context += f"{i}. [{result_type.upper()}] "
                
                if result_type == "clause":
                    category = result.get("category", "unknown")
                    context += f"[{category}]\n"
                elif result_type == "risk":
                    risk_type = result.get("category", "unknown")
                    severity = result.get("severity", "unknown")
                    context += f"[{risk_type}] Severity: {severity}\n"
                else:
                    context += "[TEXT MATCH]\n"
                
                context += f"   {content}\n\n"
        
        return context
    
    def _get_basic_response(self, question: str) -> str:
        """Get basic response without AI"""
        question_lower = question.lower()
        
        # Search for relevant content
        search_results = self.search_pdf_content(question)
        
        if not search_results:
            return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
        
        # Build response from search results
        response = "📋 **Information Found in Contract:**\n\n"
        
        # Group results by type for better organization
        clause_results = [r for r in search_results if r.get("type") == "clause"]
        risk_results = [r for r in search_results if r.get("type") == "risk"]
        other_results = [r for r in search_results if r.get("type") not in ["clause", "risk"]]
        
        if clause_results:
            response += "**📝 Relevant Clauses:**\n"
            for i, result in enumerate(clause_results[:3], 1):
                category = result.get("category", "unknown").replace("_", " ").title()
                content = result.get("content", "")
                response += f"{i}. **{category}**: {content}\n\n"
        
        if risk_results:
            response += "**⚠️ Related Risks:**\n"
            for i, result in enumerate(risk_results[:2], 1):
                severity = result.get("severity", "unknown")
                content = result.get("content", "")
                response += f"{i}. **[{severity}]**: {content}\n\n"
        
        if other_results:
            response += "**📄 Additional Information:**\n"
            for i, result in enumerate(other_results[:2], 1):
                content = result.get("content", "")
                response += f"{i}. {content}\n\n"
        
        if len(search_results) > 7:
            response += f"... and {len(search_results) - 7} more relevant sections found.\n"
        
        response += "\n💡 **Tip**: Try asking more specific questions like 'What is the maximum coverage amount?' or 'What are the policy limits?'"
        
        return response
    
    def ask_question(self, question: str) -> str:
        """Ask a question and get a comprehensive answer"""
        print(f"\n🤔 Question: {question}")
        print("🔍 Searching contract content...")
        
        # Search for relevant content first
        search_results = self.search_pdf_content(question)
        
        if not search_results:
            return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
        
        print(f"✅ Found {len(search_results)} relevant sections")
        print("🤖 Generating answer...")
        
        # Get AI response
        response = self.get_ai_response(question)
        
        return response
    
    def run(self):
        """Run the smart chatbot"""
        print("🤖 Smart Contract Chatbot with Enhanced Search")
        print("=" * 55)
        
        # Show summary
        print(self.get_contract_summary())
        
        print("\n💬 You can now ask detailed questions about your contract!")
        print("Type 'help' for commands, 'quit' to exit")
        print("💡 Tip: Ask specific questions for better answers!")
        
        while True:
            try:
                question = input("\n❓ Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if question.lower() == 'help':
                    print("\n📚 Available commands:")
                    print("- Ask any specific question about the contract")
                    print("- 'summary' - Show contract summary")
                    print("- 'search [term]' - Search for specific terms")
                    print("- 'clauses' - Show clause categories")
                    print("- 'risks' - Show identified risks")
                    print("- 'quit' - Exit chatbot")
                    print("\n💡 Example questions:")
                    print("- 'What are the coverage limits?'")
                    print("- 'What is excluded from coverage?'")
                    print("- 'What are the premium payment terms?'")
                    print("- 'What are the claims procedures?'")
                    continue
                
                if question.lower() == 'summary':
                    print(self.get_contract_summary())
                    continue
                
                if question.lower().startswith('search '):
                    search_term = question[7:].strip()
                    results = self.search_pdf_content(search_term)
                    if results:
                        print(f"\n🔍 Search results for '{search_term}':")
                        for i, result in enumerate(results[:5], 1):
                            print(f"{i}. [{result['type']}] {result['content'][:100]}...")
                    else:
                        print(f"❌ No results found for '{search_term}'")
                    continue
                
                if question.lower() == 'clauses':
                    clauses = self.processed_data.get("clauses", [])
                    if clauses:
                        print("\n📝 Clause Categories:")
                        categories = {}
                        for clause in clauses:
                            cat = clause.get("category", "unknown")
                            categories[cat] = categories.get(cat, 0) + 1
                        for cat, count in sorted(categories.items()):
                            print(f"• {cat.replace('_', ' ').title()}: {count} clauses")
                    else:
                        print("No clauses found")
                    continue
                
                if question.lower() == 'risks':
                    risks = self.processed_data.get("risks", [])
                    if risks:
                        print("\n⚠️ Identified Risks:")
                        for i, risk in enumerate(risks[:10], 1):
                            print(f"{i}. [{risk['severity']}] {risk['description'][:100]}...")
                    else:
                        print("No risks identified")
                    continue
                
                if not question:
                    continue
                
                # Get comprehensive answer
                answer = self.ask_question(question)
                print(f"\n🤖 Answer:\n{answer}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function"""
    chatbot = SmartChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

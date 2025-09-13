#!/usr/bin/env python3
"""
Enhanced Chatbot - Better PDF search and comprehensive answers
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

class EnhancedChatbot:
    """Enhanced chatbot with better PDF search and comprehensive answers"""
    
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
            clauses = self._extract_detailed_clauses(text)
            risks = self._identify_detailed_risks(text)
            sections = self._extract_sections(text)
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
                "sections": sections,
                "key_terms": key_terms,
                "processed_at": "2025-09-14T00:00:00"
            }
            
            # Save data
            self._save_processed_data(self.processed_data)
            print("✅ PDF processed and saved!")
            
        except Exception as e:
            print(f"❌ Error processing PDF: {e}")
    
    def _extract_detailed_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Extract detailed clauses from text"""
        clauses = []
        
        # Comprehensive insurance terms with patterns
        insurance_patterns = {
            "coverage_terms": {
                "keywords": ["coverage", "covered", "perils", "risks", "insured", "protection"],
                "patterns": [r"coverage\s+(?:is\s+)?provided", r"covered\s+(?:perils?|risks?)", r"insured\s+(?:property|person)"]
            },
            "exclusions": {
                "keywords": ["exclusion", "excluded", "not covered", "limitation", "restriction", "except"],
                "patterns": [r"exclusions?\s+(?:include|are)", r"not\s+covered", r"excluded\s+(?:from|under)"]
            },
            "premium_terms": {
                "keywords": ["premium", "payment", "cost", "fee", "rate", "charge"],
                "patterns": [r"premium\s+(?:is|shall|will)", r"payment\s+(?:of\s+)?premium", r"annual\s+premium"]
            },
            "claims_procedures": {
                "keywords": ["claim", "claims", "notification", "report", "filing", "settlement"],
                "patterns": [r"claim\s+(?:must|shall|will)", r"notification\s+(?:of\s+)?claim", r"filing\s+(?:a\s+)?claim"]
            },
            "policy_limits": {
                "keywords": ["limit", "maximum", "cap", "ceiling", "amount", "coverage limit"],
                "patterns": [r"policy\s+limit", r"maximum\s+(?:amount|benefit)", r"coverage\s+limit"]
            },
            "deductibles": {
                "keywords": ["deductible", "excess", "self-insured", "retention"],
                "patterns": [r"deductible\s+(?:is|shall|will)", r"excess\s+(?:of|amount)", r"self\s*insured\s+retention"]
            },
            "renewal_terms": {
                "keywords": ["renewal", "renew", "expire", "expiration", "term"],
                "patterns": [r"renewal\s+(?:of\s+)?(?:this\s+)?policy", r"expires?\s+(?:on|at)", r"policy\s+term"]
            },
            "cancellation": {
                "keywords": ["cancellation", "cancel", "termination", "terminate"],
                "patterns": [r"cancellation\s+(?:of\s+)?(?:this\s+)?policy", r"terminate\s+(?:this\s+)?policy"]
            },
            "indemnification": {
                "keywords": ["indemnify", "indemnification", "hold harmless", "defend"],
                "patterns": [r"indemnify\s+(?:and\s+)?hold\s+harmless", r"defense\s+and\s+indemnification"]
            },
            "subrogation": {
                "keywords": ["subrogation", "recovery", "assignment", "rights"],
                "patterns": [r"right\s+of\s+subrogation", r"subrogation\s+rights?", r"assignment\s+of\s+rights?"]
            }
        }
        
        # Split text into sentences and paragraphs
        sentences = re.split(r'[.!?]+', text)
        paragraphs = re.split(r'\n\s*\n', text)
        
        for category, config in insurance_patterns.items():
            keywords = config["keywords"]
            patterns = config["patterns"]
            
            # Search in sentences
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 50:  # Only substantial sentences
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
    
    def _identify_detailed_risks(self, text: str) -> List[Dict[str, Any]]:
        """Identify detailed risks in the text"""
        risks = []
        
        # Comprehensive risk patterns
        risk_patterns = {
            "financial_exposure": {
                "keywords": ["unlimited", "blanket", "all risks", "no limit", "maximum", "cap"],
                "patterns": [r"unlimited\s+(?:liability|exposure)", r"no\s+(?:policy\s+)?limit", r"blanket\s+coverage"],
                "severity": "HIGH"
            },
            "regulatory_risk": {
                "keywords": ["non-compliant", "violation", "penalty", "fine", "sanction", "breach"],
                "patterns": [r"non\s*compliant", r"regulatory\s+(?:violation|penalty)", r"breach\s+of\s+(?:regulation|law)"],
                "severity": "HIGH"
            },
            "operational_risk": {
                "keywords": ["unclear", "ambiguous", "insufficient notice", "short notice", "vague"],
                "patterns": [r"unclear\s+(?:terms?|procedures?)", r"insufficient\s+notice", r"ambiguous\s+(?:language|terms?)"],
                "severity": "MEDIUM"
            },
            "legal_risk": {
                "keywords": ["void", "unenforceable", "invalid", "conflicting", "contradictory"],
                "patterns": [r"void\s+(?:and\s+)?unenforceable", r"conflicting\s+(?:terms?|provisions?)", r"unenforceable\s+(?:clause|provision)"],
                "severity": "HIGH"
            },
            "reputational_risk": {
                "keywords": ["public disclosure", "media", "reputation", "publicity", "disclosure"],
                "patterns": [r"public\s+disclosure", r"media\s+(?:attention|coverage)", r"reputational\s+(?:damage|risk)"],
                "severity": "MEDIUM"
            },
            "coverage_gaps": {
                "keywords": ["not covered", "excluded", "limitation", "restriction", "exception"],
                "patterns": [r"not\s+covered\s+(?:under|by)", r"excluded\s+(?:from|under)", r"limitation\s+(?:of\s+)?coverage"],
                "severity": "MEDIUM"
            }
        }
        
        sentences = re.split(r'[.!?]+', text)
        
        for risk_type, config in risk_patterns.items():
            keywords = config["keywords"]
            patterns = config["patterns"]
            severity = config["severity"]
            
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 30:
                    sentence_lower = sentence.lower()
                    
                    # Check for risk indicators
                    keyword_match = any(keyword in sentence_lower for keyword in keywords)
                    pattern_match = any(re.search(pattern, sentence_lower) for pattern in patterns)
                    
                    if keyword_match or pattern_match:
                        risks.append({
                            "type": risk_type,
                            "severity": severity,
                            "description": sentence[:300] + "..." if len(sentence) > 300 else sentence,
                            "confidence": 0.9 if pattern_match else 0.7,
                            "context": self._get_context_around(sentence, text)
                        })
        
        # Remove duplicates and sort by severity
        unique_risks = []
        seen_texts = set()
        
        for risk in risks:
            text_hash = hash(risk["description"][:100])
            if text_hash not in seen_texts:
                seen_texts.add(text_hash)
                unique_risks.append(risk)
        
        # Sort by severity (HIGH > MEDIUM > LOW)
        severity_order = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        unique_risks.sort(key=lambda x: (severity_order.get(x["severity"], 0), x["confidence"]), reverse=True)
        
        return unique_risks[:25]  # Limit to 25 best risks
    
    def _extract_sections(self, text: str) -> List[Dict[str, Any]]:
        """Extract document sections"""
        sections = []
        
        # Common section headers
        section_patterns = [
            r"(?:section|part|chapter)\s+\d+[:\-]?\s*([^.\n]+)",
            r"^\s*([A-Z][A-Z\s]{10,50})\s*$",
            r"^\s*(\d+\.\s*[A-Z][^.\n]+)\s*$"
        ]
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            line = line.strip()
            if len(line) > 10 and len(line) < 100:
                for pattern in section_patterns:
                    match = re.search(pattern, line, re.MULTILINE)
                    if match:
                        section_title = match.group(1).strip()
                        if len(section_title) > 5:
                            # Get content after this section
                            content_start = i + 1
                            content_end = min(i + 10, len(lines))  # Next 10 lines
                            content = ' '.join(lines[content_start:content_end])
                            
                            sections.append({
                                "title": section_title,
                                "content": content[:500] + "..." if len(content) > 500 else content,
                                "line_number": i
                            })
                            break
        
        return sections[:20]  # Limit to 20 sections
    
    def _extract_key_terms(self, text: str) -> Dict[str, List[str]]:
        """Extract key terms and their contexts"""
        key_terms = {
            "amounts": [],
            "percentages": [],
            "dates": [],
            "time_periods": [],
            "legal_terms": []
        }
        
        # Extract amounts
        amount_pattern = r'\$[\d,]+(?:\.\d{2})?|\d+(?:,\d{3})*(?:\.\d{2})?'
        amounts = re.findall(amount_pattern, text)
        for amount in amounts[:10]:  # Limit to 10
            context = self._get_context_around(amount, text)
            key_terms["amounts"].append({"value": amount, "context": context})
        
        # Extract percentages
        percentage_pattern = r'\d+(?:\.\d+)?%'
        percentages = re.findall(percentage_pattern, text)
        for percentage in percentages[:10]:
            context = self._get_context_around(percentage, text)
            key_terms["percentages"].append({"value": percentage, "context": context})
        
        # Extract dates
        date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2},?\s+\d{4}\b'
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        for date in dates[:10]:
            context = self._get_context_around(date, text)
            key_terms["dates"].append({"value": date, "context": context})
        
        # Extract time periods
        time_pattern = r'\d+\s+(?:days?|months?|years?|weeks?|hours?)'
        time_periods = re.findall(time_pattern, text, re.IGNORECASE)
        for period in time_periods[:10]:
            context = self._get_context_around(period, text)
            key_terms["time_periods"].append({"value": period, "context": context})
        
        return key_terms
    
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
    
    def get_contract_summary(self) -> str:
        """Get comprehensive contract summary"""
        if not self.processed_data:
            return "No contract data available."
        
        doc_info = self.processed_data.get("document_info", {})
        clauses = self.processed_data.get("clauses", [])
        risks = self.processed_data.get("risks", [])
        sections = self.processed_data.get("sections", [])
        key_terms = self.processed_data.get("key_terms", {})
        
        summary = f"""
📋 **Comprehensive Contract Analysis Summary**

**Document Information:**
• **File**: {doc_info.get('file_name', 'Unknown')}
• **Type**: {doc_info.get('file_type', 'Unknown')}
• **Pages**: {doc_info.get('total_pages', 'Unknown')}
• **Word Count**: {doc_info.get('word_count', 0):,}
• **Character Count**: {doc_info.get('character_count', 0):,}

**Analysis Results:**
• **Total Clauses Found**: {len(clauses)}
• **Risks Identified**: {len(risks)}
• **Document Sections**: {len(sections)}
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
        
        # Key terms summary
        if key_terms:
            summary += f"\n**Key Terms Found:**\n"
            for term_type, terms in key_terms.items():
                if terms:
                    summary += f"• {term_type.title()}: {len(terms)} items\n"
        
        return summary
    
    def search_pdf_content(self, query: str) -> List[Dict[str, Any]]:
        """Comprehensive search of PDF content"""
        if not self.processed_data:
            return []
        
        text = self.processed_data.get("raw_text", "").lower()
        query_lower = query.lower()
        
        results = []
        
        # Search in clauses
        clauses = self.processed_data.get("clauses", [])
        for clause in clauses:
            if query_lower in clause.get("text", "").lower():
                results.append({
                    "type": "clause",
                    "category": clause.get("category", "unknown"),
                    "content": clause.get("text", ""),
                    "confidence": clause.get("confidence", 0),
                    "context": clause.get("context", "")
                })
        
        # Search in risks
        risks = self.processed_data.get("risks", [])
        for risk in risks:
            if query_lower in risk.get("description", "").lower():
                results.append({
                    "type": "risk",
                    "category": risk.get("type", "unknown"),
                    "content": risk.get("description", ""),
                    "confidence": risk.get("confidence", 0),
                    "severity": risk.get("severity", "unknown")
                })
        
        # Search in sections
        sections = self.processed_data.get("sections", [])
        for section in sections:
            if query_lower in section.get("title", "").lower() or query_lower in section.get("content", "").lower():
                results.append({
                    "type": "section",
                    "title": section.get("title", ""),
                    "content": section.get("content", ""),
                    "line_number": section.get("line_number", 0)
                })
        
        # Search in raw text for additional context
        sentences = re.split(r'[.!?]+', self.processed_data.get("raw_text", ""))
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and query_lower in sentence.lower():
                results.append({
                    "type": "text_match",
                    "content": sentence,
                    "context": self._get_context_around(sentence, self.processed_data.get("raw_text", ""))
                })
        
        # Remove duplicates and sort by relevance
        unique_results = []
        seen_content = set()
        
        for result in results:
            content_hash = hash(result["content"][:100])
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_results.append(result)
        
        # Sort by confidence and type priority
        type_priority = {"clause": 4, "risk": 3, "section": 2, "text_match": 1}
        unique_results.sort(key=lambda x: (type_priority.get(x["type"], 0), x.get("confidence", 0)), reverse=True)
        
        return unique_results[:15]  # Return top 15 results
    
    def get_ai_response(self, question: str) -> str:
        """Get comprehensive AI response"""
        if not self.gemini_model:
            return self._get_enhanced_basic_response(question)
        
        try:
            # Search for relevant content
            search_results = self.search_pdf_content(question)
            
            if not search_results:
                return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
            
            # Prepare comprehensive context
            context = self._prepare_comprehensive_context(question, search_results)
            
            prompt = f"""
            You are an expert insurance contract analyst. Based on the contract data below, provide a comprehensive and accurate answer to the user's question.

            Contract Data:
            {context}

            Question: {question}

            Instructions:
            1. Provide a detailed, helpful answer based on the contract data
            2. If the information is incomplete, mention what additional details might be needed
            3. If you cannot find specific information, clearly state "No specific information found in the contract"
            4. Use the exact language from the contract when quoting
            5. Organize your response clearly with bullet points or numbered lists when appropriate
            6. Be specific about what the contract says vs. what it doesn't say
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"AI response error: {e}")
            return self._get_enhanced_basic_response(question)
    
    def _prepare_comprehensive_context(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """Prepare comprehensive context for AI"""
        context = ""
        
        # Add document info
        doc_info = self.processed_data.get("document_info", {})
        context += f"Document: {doc_info.get('file_name', 'Unknown')} ({doc_info.get('word_count', 0):,} words, {doc_info.get('total_pages', 'Unknown')} pages)\n\n"
        
        # Add search results
        if search_results:
            context += "Relevant Information Found:\n\n"
            
            for i, result in enumerate(search_results[:10], 1):  # Top 10 results
                result_type = result.get("type", "unknown")
                content = result.get("content", "")
                
                context += f"{i}. [{result_type.upper()}] "
                
                if result_type == "clause":
                    category = result.get("category", "unknown")
                    confidence = result.get("confidence", 0)
                    context += f"[{category}] (Confidence: {confidence:.1f})\n"
                elif result_type == "risk":
                    risk_type = result.get("category", "unknown")
                    severity = result.get("severity", "unknown")
                    context += f"[{risk_type}] Severity: {severity}\n"
                elif result_type == "section":
                    title = result.get("title", "Unknown Section")
                    context += f"[{title}]\n"
                else:
                    context += "[TEXT MATCH]\n"
                
                context += f"   {content}\n\n"
        
        return context
    
    def _get_enhanced_basic_response(self, question: str) -> str:
        """Get enhanced basic response without AI"""
        question_lower = question.lower()
        
        # Search for relevant content
        search_results = self.search_pdf_content(question)
        
        if not search_results:
            return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
        
        # Build response from search results
        response = "📋 **Information Found in Contract:**\n\n"
        
        for i, result in enumerate(search_results[:5], 1):  # Top 5 results
            result_type = result.get("type", "unknown")
            content = result.get("content", "")
            
            response += f"**{i}. {result_type.title()}:**\n"
            response += f"{content}\n\n"
        
        if len(search_results) > 5:
            response += f"... and {len(search_results) - 5} more relevant sections found.\n"
        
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
        print("🤖 Generating comprehensive answer...")
        
        # Get AI response
        response = self.get_ai_response(question)
        
        return response
    
    def run(self):
        """Run the enhanced chatbot"""
        print("🤖 Enhanced Contract Chatbot with Comprehensive Search")
        print("=" * 60)
        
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
                    print("- 'summary' - Show comprehensive contract summary")
                    print("- 'search [term]' - Search for specific terms")
                    print("- 'clauses' - Show all clause categories")
                    print("- 'risks' - Show all identified risks")
                    print("- 'sections' - Show document sections")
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
                
                if question.lower() == 'sections':
                    sections = self.processed_data.get("sections", [])
                    if sections:
                        print("\n📑 Document Sections:")
                        for i, section in enumerate(sections[:10], 1):
                            print(f"{i}. {section['title']}")
                    else:
                        print("No sections identified")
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
    chatbot = EnhancedChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

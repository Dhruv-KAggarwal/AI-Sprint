import re
import json
from typing import List, Dict, Any, Tuple
import google.generativeai as genai
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClauseExtractor:
    """Extracts and categorizes insurance contract clauses using AI"""
    
    def __init__(self, api_key: str = None):
        self.config = Config()
        
        # Initialize API key manager
        from api_key_manager import APIKeyManager
        self.api_key_manager = APIKeyManager()
        
        # Get API key for clause extraction
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = self.api_key_manager.get_api_key_for_task("clause_extraction")
        
        # Initialize Gemini AI
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.config.DEFAULT_MODEL)
            logger.info(f"ClauseExtractor: Gemini AI initialized with {self.config.DEFAULT_MODEL} and dedicated API key")
        else:
            logger.warning("No Gemini API key available for clause extraction. Some features may not work.")
            self.model = None
        
        # Initialize sentence transformer for similarity matching
        self.sentence_model = SentenceTransformer(self.config.EMBEDDING_MODEL)
        
        # Insurance-specific clause patterns
        self.clause_patterns = {
            "coverage_terms": [
                r"(?i)(covered\s+perils?|perils?\s+covered)",
                r"(?i)(scope\s+of\s+coverage|coverage\s+scope)",
                r"(?i)(what\s+is\s+covered|covered\s+items?)",
                r"(?i)(insured\s+property|property\s+insured)"
            ],
            "exclusions": [
                r"(?i)(exclusions?|not\s+covered)",
                r"(?i)(excluded\s+perils?|perils?\s+excluded)",
                r"(?i)(limitations?|restrictions?)",
                r"(?i)(what\s+is\s+not\s+covered)"
            ],
            "claims_obligations": [
                r"(?i)(claims?\s+process|filing\s+claims?)",
                r"(?i)(notice\s+of\s+claim|claim\s+notification)",
                r"(?i)(proof\s+of\s+loss|loss\s+documentation)",
                r"(?i)(claims?\s+settlement|settlement\s+process)"
            ],
            "premium_adjustments": [
                r"(?i)(premium\s+adjustment|adjustment\s+of\s+premium)",
                r"(?i)(rate\s+changes?|premium\s+changes?)",
                r"(?i)(surcharge|additional\s+premium)",
                r"(?i)(discount|premium\s+reduction)"
            ],
            "policy_limits": [
                r"(?i)(policy\s+limits?|coverage\s+limits?)",
                r"(?i)(maximum\s+benefit|benefit\s+limits?)",
                r"(?i)(aggregate\s+limits?|total\s+limits?)",
                r"(?i)(per\s+occurrence\s+limits?)"
            ],
            "deductibles": [
                r"(?i)(deductible|deductibles?)",
                r"(?i)(excess|excesses?)",
                r"(?i)(self\s+insured\s+retention)",
                r"(?i)(first\s+loss\s+payable)"
            ],
            "renewal_terms": [
                r"(?i)(renewal|renewals?)",
                r"(?i)(policy\s+renewal|renewal\s+terms?)",
                r"(?i)(automatic\s+renewal)",
                r"(?i)(renewal\s+notice)"
            ],
            "cancellation_clauses": [
                r"(?i)(cancellation|cancel)",
                r"(?i)(termination|terminate)",
                r"(?i)(policy\s+cancellation)",
                r"(?i)(cancellation\s+notice)"
            ],
            "force_majeure": [
                r"(?i)(force\s+majeure)",
                r"(?i)(act\s+of\s+god)",
                r"(?i)(unforeseeable\s+circumstances?)",
                r"(?i)(beyond\s+control)"
            ],
            "indemnification": [
                r"(?i)(indemnification|indemnify)",
                r"(?i)(hold\s+harmless)",
                r"(?i)(defense\s+and\s+indemnification)",
                r"(?i)(indemnity)"
            ],
            "subrogation": [
                r"(?i)(subrogation)",
                r"(?i)(right\s+of\s+subrogation)",
                r"(?i)(recovery\s+rights?)",
                r"(?i)(assignment\s+of\s+rights?)"
            ],
            "notice_requirements": [
                r"(?i)(notice\s+requirements?|notice\s+provisions?)",
                r"(?i)(notification\s+requirements?)",
                r"(?i)(timely\s+notice)",
                r"(?i)(notice\s+period)"
            ],
            "dispute_resolution": [
                r"(?i)(dispute\s+resolution)",
                r"(?i)(arbitration|arbitrate)",
                r"(?i)(mediation|mediate)",
                r"(?i)(litigation|legal\s+proceedings?)"
            ],
            "governing_law": [
                r"(?i)(governing\s+law|applicable\s+law)",
                r"(?i)(jurisdiction)",
                r"(?i)(choice\s+of\s+law)",
                r"(?i)(legal\s+framework)"
            ],
            "regulatory_compliance": [
                r"(?i)(regulatory\s+compliance|compliance)",
                r"(?i)(regulatory\s+requirements?)",
                r"(?i)(statutory\s+compliance)",
                r"(?i)(regulatory\s+framework)"
            ]
        }
        
        # Sample clause templates for similarity matching
        self.clause_templates = {
            "coverage_terms": [
                "This policy covers the following perils and risks as specified in the schedule",
                "Coverage is provided for the insured property against the risks listed",
                "The policy provides coverage for the following types of losses"
            ],
            "exclusions": [
                "The following are specifically excluded from coverage under this policy",
                "This policy does not cover losses arising from the following circumstances",
                "Coverage is not provided for the following exclusions"
            ],
            "claims_obligations": [
                "The insured must provide written notice of any claim within the specified time period",
                "All claims must be reported promptly and in accordance with the policy terms",
                "The insured is required to cooperate fully in the investigation of any claim"
            ]
        }
    
    def extract_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Extract clauses from document text using pattern matching and AI"""
        clauses = []
        
        # Split text into sentences and paragraphs
        sentences = self._split_into_sentences(text)
        
        for sentence in sentences:
            if len(sentence.strip()) < 20:  # Skip very short sentences
                continue
                
            # Check for clause patterns
            clause_type = self._identify_clause_type(sentence)
            
            if clause_type:
                clause_data = {
                    "text": sentence.strip(),
                    "type": clause_type,
                    "confidence": self._calculate_confidence(sentence, clause_type),
                    "position": text.find(sentence),
                    "word_count": len(sentence.split()),
                    "metadata": self._extract_metadata(sentence, clause_type)
                }
                clauses.append(clause_data)
        
        # Use AI to identify additional clauses
        ai_clauses = self._extract_clauses_with_ai(text)
        clauses.extend(ai_clauses)
        
        # Remove duplicates and sort by confidence
        clauses = self._deduplicate_clauses(clauses)
        clauses.sort(key=lambda x: x["confidence"], reverse=True)
        
        return clauses
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting - can be improved with NLTK
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _identify_clause_type(self, text: str) -> str:
        """Identify clause type using pattern matching"""
        text_lower = text.lower()
        
        for clause_type, patterns in self.clause_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return clause_type
        
        return None
    
    def _calculate_confidence(self, text: str, clause_type: str) -> float:
        """Calculate confidence score for clause classification"""
        if clause_type not in self.clause_templates:
            return 0.5
        
        # Use sentence transformer to calculate similarity
        text_embedding = self.sentence_model.encode([text])
        template_embeddings = self.sentence_model.encode(self.clause_templates[clause_type])
        
        similarities = cosine_similarity(text_embedding, template_embeddings)[0]
        max_similarity = np.max(similarities)
        
        return float(max_similarity)
    
    def _extract_metadata(self, text: str, clause_type: str) -> Dict[str, Any]:
        """Extract metadata from clause text"""
        metadata = {
            "contains_dates": bool(re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', text)),
            "contains_amounts": bool(re.search(r'\$[\d,]+|\d+\.\d{2}|\d+\s*(?:million|billion|thousand)', text)),
            "contains_percentages": bool(re.search(r'\d+%', text)),
            "contains_time_periods": bool(re.search(r'\d+\s*(?:days?|months?|years?)', text)),
            "contains_legal_terms": bool(re.search(r'(?i)(shall|must|required|obligated|liability)', text))
        }
        
        # Extract specific values
        amounts = re.findall(r'\$[\d,]+|\d+\.\d{2}', text)
        percentages = re.findall(r'\d+%', text)
        time_periods = re.findall(r'\d+\s*(?:days?|months?|years?)', text)
        
        metadata.update({
            "amounts": amounts,
            "percentages": percentages,
            "time_periods": time_periods
        })
        
        return metadata
    
    def _extract_clauses_with_ai(self, text: str) -> List[Dict[str, Any]]:
        """Use AI to identify additional clauses"""
        if not hasattr(self, 'model'):
            return []
        
        try:
            prompt = f"""
            Analyze the following insurance contract text and identify all clauses related to:
            1. Coverage terms and scope
            2. Exclusions and limitations
            3. Claims procedures and obligations
            4. Premium adjustments and payments
            5. Policy limits and deductibles
            6. Renewal and cancellation terms
            7. Force majeure provisions
            8. Indemnification clauses
            9. Subrogation rights
            10. Notice requirements
            11. Dispute resolution
            12. Governing law
            13. Regulatory compliance

            For each clause found, provide:
            - The exact text of the clause
            - The clause type/category
            - A confidence score (0-1)
            - Key metadata (amounts, dates, percentages, etc.)

            Text to analyze:
            {text[:3000]}  # Limit text length for API

            Return the results in JSON format.
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse AI response (this would need proper JSON parsing in production)
            # For now, return empty list
            return []
            
        except Exception as e:
            logger.error(f"Error in AI clause extraction: {str(e)}")
            return []
    
    def _deduplicate_clauses(self, clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate clauses based on similarity"""
        if not clauses:
            return []
        
        unique_clauses = []
        seen_embeddings = []
        
        for clause in clauses:
            clause_embedding = self.sentence_model.encode([clause["text"]])
            
            # Check similarity with existing clauses
            is_duplicate = False
            for seen_embedding in seen_embeddings:
                similarity = cosine_similarity(clause_embedding, seen_embedding)[0][0]
                if similarity > 0.8:  # 80% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_clauses.append(clause)
                seen_embeddings.append(clause_embedding)
        
        return unique_clauses
    
    def categorize_clauses(self, clauses: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Categorize clauses by type"""
        categorized = {}
        
        for clause in clauses:
            clause_type = clause["type"]
            if clause_type not in categorized:
                categorized[clause_type] = []
            categorized[clause_type].append(clause)
        
        return categorized
    
    def generate_clause_inventory(self, clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive clause inventory report"""
        categorized = self.categorize_clauses(clauses)
        
        inventory = {
            "total_clauses": len(clauses),
            "clause_categories": {},
            "summary": {
                "high_confidence_clauses": len([c for c in clauses if c["confidence"] > 0.8]),
                "medium_confidence_clauses": len([c for c in clauses if 0.5 <= c["confidence"] <= 0.8]),
                "low_confidence_clauses": len([c for c in clauses if c["confidence"] < 0.5])
            }
        }
        
        for category, category_clauses in categorized.items():
            inventory["clause_categories"][category] = {
                "count": len(category_clauses),
                "clauses": category_clauses,
                "avg_confidence": sum(c["confidence"] for c in category_clauses) / len(category_clauses)
            }
        
        return inventory

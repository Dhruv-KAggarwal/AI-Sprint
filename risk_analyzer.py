import re
import json
from typing import List, Dict, Any, Tuple
import google.generativeai as genai
import numpy as np
from datetime import datetime
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RiskAnalyzer:
    """Analyzes and prioritizes risks in insurance contracts"""
    
    def __init__(self, api_key: str = None):
        self.config = Config()
        
        # Initialize API key manager
        from api_key_manager import APIKeyManager
        self.api_key_manager = APIKeyManager()
        
        # Get API key for risk analysis
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = self.api_key_manager.get_api_key_for_task("risk_analysis")
        
        # Initialize Gemini AI
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.config.DEFAULT_MODEL)
            logger.info(f"RiskAnalyzer: Gemini AI initialized with {self.config.DEFAULT_MODEL} and dedicated API key")
        else:
            logger.warning("No Gemini API key available for risk analysis. Some features may not work.")
            self.model = None
        
        # Risk indicators and patterns
        self.risk_indicators = {
            "financial_exposure": [
                r"(?i)(unlimited\s+liability|unlimited\s+exposure)",
                r"(?i)(no\s+policy\s+limits?|unlimited\s+coverage)",
                r"(?i)(blanket\s+coverage|all\s+risks?)",
                r"(?i)(consequential\s+damages?|indirect\s+losses?)"
            ],
            "regulatory_risk": [
                r"(?i)(non\s*compliant|violation|breach)",
                r"(?i)(regulatory\s+penalty|fine|sanction)",
                r"(?i)(unauthorized\s+activity|illegal\s+practice)",
                r"(?i)(regulatory\s+investigation|audit\s+finding)"
            ],
            "operational_risk": [
                r"(?i)(insufficient\s+notice|short\s+notice\s+period)",
                r"(?i)(unclear\s+procedures?|ambiguous\s+terms?)",
                r"(?i)(no\s+dispute\s+resolution|unclear\s+process)",
                r"(?i)(insufficient\s+documentation|missing\s+requirements?)"
            ],
            "legal_risk": [
                r"(?i)(unenforceable|void|invalid)",
                r"(?i)(conflicting\s+terms?|contradictory\s+provisions?)",
                r"(?i)(unclear\s+governing\s+law|jurisdiction\s+issues?)",
                r"(?i)(waiver\s+of\s+rights?|unfair\s+terms?)"
            ],
            "reputational_risk": [
                r"(?i)(public\s+disclosure|media\s+attention)",
                r"(?i)(reputational\s+damage|brand\s+harm)",
                r"(?i)(customer\s+complaints?|negative\s+publicity)",
                r"(?i)(regulatory\s+action|enforcement\s+action)"
            ]
        }
        
        # Risk severity scoring factors
        self.severity_factors = {
            "financial_impact": {
                "weight": 0.3,
                "indicators": ["amounts", "percentages", "unlimited", "blanket"]
            },
            "regulatory_impact": {
                "weight": 0.25,
                "indicators": ["compliance", "regulatory", "penalty", "violation"]
            },
            "operational_impact": {
                "weight": 0.2,
                "indicators": ["process", "procedure", "notice", "documentation"]
            },
            "legal_impact": {
                "weight": 0.15,
                "indicators": ["unenforceable", "void", "conflicting", "unclear"]
            },
            "reputational_impact": {
                "weight": 0.1,
                "indicators": ["public", "media", "reputation", "disclosure"]
            }
        }
    
    def analyze_risks(self, clauses: List[Dict[str, Any]], document_text: str) -> List[Dict[str, Any]]:
        """Analyze risks in contract clauses"""
        risks = []
        
        for clause in clauses:
            clause_risks = self._analyze_clause_risks(clause, document_text)
            risks.extend(clause_risks)
        
        # Use AI for additional risk analysis
        ai_risks = self._analyze_risks_with_ai(document_text, clauses)
        risks.extend(ai_risks)
        
        # Remove duplicates and prioritize
        risks = self._deduplicate_risks(risks)
        risks = self._prioritize_risks(risks)
        
        return risks
    
    def _analyze_clause_risks(self, clause: Dict[str, Any], document_text: str) -> List[Dict[str, Any]]:
        """Analyze risks in a specific clause"""
        risks = []
        clause_text = clause["text"]
        
        for risk_type, patterns in self.risk_indicators.items():
            for pattern in patterns:
                if re.search(pattern, clause_text):
                    risk = {
                        "id": f"{clause['type']}_{len(risks)}",
                        "clause_id": clause.get("id", ""),
                        "clause_type": clause["type"],
                        "clause_text": clause_text,
                        "risk_type": risk_type,
                        "description": self._generate_risk_description(clause_text, risk_type),
                        "severity": self._calculate_risk_severity(clause_text, risk_type),
                        "confidence": clause.get("confidence", 0.5),
                        "financial_exposure": self._assess_financial_exposure(clause_text),
                        "regulatory_impact": self._assess_regulatory_impact(clause_text),
                        "operational_impact": self._assess_operational_impact(clause_text),
                        "legal_impact": self._assess_legal_impact(clause_text),
                        "reputational_impact": self._assess_reputational_impact(clause_text),
                        "recommendations": self._generate_recommendations(clause_text, risk_type),
                        "detected_at": datetime.now().isoformat()
                    }
                    risks.append(risk)
        
        return risks
    
    def _generate_risk_description(self, clause_text: str, risk_type: str) -> str:
        """Generate human-readable risk description"""
        descriptions = {
            "financial_exposure": f"Potential unlimited or high financial exposure identified in clause: '{clause_text[:100]}...'",
            "regulatory_risk": f"Regulatory compliance risk identified in clause: '{clause_text[:100]}...'",
            "operational_risk": f"Operational risk identified in clause: '{clause_text[:100]}...'",
            "legal_risk": f"Legal risk identified in clause: '{clause_text[:100]}...'",
            "reputational_risk": f"Reputational risk identified in clause: '{clause_text[:100]}...'"
        }
        return descriptions.get(risk_type, f"Risk identified in clause: '{clause_text[:100]}...'")
    
    def _calculate_risk_severity(self, clause_text: str, risk_type: str) -> str:
        """Calculate risk severity level"""
        severity_score = 0
        
        # Base severity by risk type
        base_scores = {
            "financial_exposure": 4,
            "regulatory_risk": 4,
            "operational_risk": 3,
            "legal_risk": 3,
            "reputational_risk": 2
        }
        
        severity_score = base_scores.get(risk_type, 2)
        
        # Adjust based on clause content
        if re.search(r'(?i)(unlimited|blanket|all\s+risks?)', clause_text):
            severity_score += 1
        if re.search(r'(?i)(penalty|fine|sanction)', clause_text):
            severity_score += 1
        if re.search(r'(?i)(void|unenforceable|invalid)', clause_text):
            severity_score += 1
        
        # Map to severity levels
        if severity_score >= 5:
            return "CRITICAL"
        elif severity_score >= 4:
            return "HIGH"
        elif severity_score >= 3:
            return "MEDIUM"
        elif severity_score >= 2:
            return "LOW"
        else:
            return "MINIMAL"
    
    def _assess_financial_exposure(self, clause_text: str) -> Dict[str, Any]:
        """Assess financial exposure risk"""
        exposure = {
            "level": "LOW",
            "amount": None,
            "unlimited": False,
            "factors": []
        }
        
        # Check for unlimited exposure
        if re.search(r'(?i)(unlimited|blanket)', clause_text):
            exposure["unlimited"] = True
            exposure["level"] = "CRITICAL"
            exposure["factors"].append("Unlimited liability exposure")
        
        # Extract monetary amounts
        amounts = re.findall(r'\$[\d,]+|\d+\.\d{2}|\d+\s*(?:million|billion|thousand)', clause_text)
        if amounts:
            exposure["amount"] = amounts[0]
            # Assess based on amount size
            if any(word in clause_text.lower() for word in ['million', 'billion']):
                exposure["level"] = "HIGH"
            elif any(word in clause_text.lower() for word in ['thousand']):
                exposure["level"] = "MEDIUM"
        
        return exposure
    
    def _assess_regulatory_impact(self, clause_text: str) -> Dict[str, Any]:
        """Assess regulatory compliance risk"""
        impact = {
            "level": "LOW",
            "frameworks_affected": [],
            "violations": [],
            "factors": []
        }
        
        # Check for regulatory frameworks
        frameworks = ["IRDAI", "GDPR", "HIPAA", "SOX", "BASEL", "IFRS"]
        for framework in frameworks:
            if re.search(framework, clause_text, re.IGNORECASE):
                impact["frameworks_affected"].append(framework)
                impact["level"] = "MEDIUM"
        
        # Check for compliance violations
        if re.search(r'(?i)(non\s*compliant|violation|breach)', clause_text):
            impact["violations"].append("Potential compliance violation")
            impact["level"] = "HIGH"
        
        return impact
    
    def _assess_operational_impact(self, clause_text: str) -> Dict[str, Any]:
        """Assess operational risk"""
        impact = {
            "level": "LOW",
            "process_issues": [],
            "documentation_gaps": [],
            "factors": []
        }
        
        # Check for process issues
        if re.search(r'(?i)(unclear|ambiguous|insufficient)', clause_text):
            impact["process_issues"].append("Unclear procedures")
            impact["level"] = "MEDIUM"
        
        # Check for documentation gaps
        if re.search(r'(?i)(missing|incomplete|insufficient\s+documentation)', clause_text):
            impact["documentation_gaps"].append("Insufficient documentation requirements")
            impact["level"] = "MEDIUM"
        
        return impact
    
    def _assess_legal_impact(self, clause_text: str) -> Dict[str, Any]:
        """Assess legal risk"""
        impact = {
            "level": "LOW",
            "enforceability_issues": [],
            "conflicts": [],
            "factors": []
        }
        
        # Check for enforceability issues
        if re.search(r'(?i)(unenforceable|void|invalid)', clause_text):
            impact["enforceability_issues"].append("Potential enforceability issues")
            impact["level"] = "HIGH"
        
        # Check for conflicting terms
        if re.search(r'(?i)(conflicting|contradictory)', clause_text):
            impact["conflicts"].append("Conflicting or contradictory terms")
            impact["level"] = "MEDIUM"
        
        return impact
    
    def _assess_reputational_impact(self, clause_text: str) -> Dict[str, Any]:
        """Assess reputational risk"""
        impact = {
            "level": "LOW",
            "public_exposure": False,
            "media_risk": False,
            "factors": []
        }
        
        # Check for public exposure
        if re.search(r'(?i)(public\s+disclosure|media)', clause_text):
            impact["public_exposure"] = True
            impact["level"] = "MEDIUM"
            impact["factors"].append("Public disclosure requirements")
        
        return impact
    
    def _generate_recommendations(self, clause_text: str, risk_type: str) -> List[str]:
        """Generate risk mitigation recommendations"""
        recommendations = []
        
        if risk_type == "financial_exposure":
            recommendations.extend([
                "Consider adding policy limits or caps",
                "Review coverage scope and exclusions",
                "Implement risk transfer mechanisms"
            ])
        elif risk_type == "regulatory_risk":
            recommendations.extend([
                "Review compliance with applicable regulations",
                "Consult with legal and compliance teams",
                "Update policy language to ensure compliance"
            ])
        elif risk_type == "operational_risk":
            recommendations.extend([
                "Clarify procedures and requirements",
                "Add detailed documentation requirements",
                "Implement clear notice periods"
            ])
        elif risk_type == "legal_risk":
            recommendations.extend([
                "Review clause enforceability",
                "Resolve conflicting terms",
                "Ensure clear governing law provisions"
            ])
        elif risk_type == "reputational_risk":
            recommendations.extend([
                "Review public disclosure requirements",
                "Implement confidentiality provisions",
                "Consider reputational risk mitigation"
            ])
        
        return recommendations
    
    def _analyze_risks_with_ai(self, document_text: str, clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Use AI for additional risk analysis"""
        if not hasattr(self, 'model'):
            return []
        
        try:
            prompt = f"""
            Analyze the following insurance contract for potential risks and compliance issues.
            Focus on:
            1. Financial exposure risks
            2. Regulatory compliance gaps
            3. Operational risks
            4. Legal risks
            5. Reputational risks

            For each risk identified, provide:
            - Risk type and description
            - Severity level (CRITICAL/HIGH/MEDIUM/LOW/MINIMAL)
            - Financial impact assessment
            - Regulatory impact assessment
            - Recommended mitigation actions

            Document text:
            {document_text[:2000]}  # Limit for API

            Return results in structured format.
            """
            
            response = self.model.generate_content(prompt)
            # Parse AI response and convert to risk objects
            # For now, return empty list
            return []
            
        except Exception as e:
            logger.error(f"Error in AI risk analysis: {str(e)}")
            return []
    
    def _deduplicate_risks(self, risks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate risks"""
        seen_risks = set()
        unique_risks = []
        
        for risk in risks:
            risk_key = f"{risk['clause_type']}_{risk['risk_type']}_{risk['clause_text'][:50]}"
            if risk_key not in seen_risks:
                seen_risks.add(risk_key)
                unique_risks.append(risk)
        
        return unique_risks
    
    def _prioritize_risks(self, risks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize risks by severity and impact"""
        def risk_priority_score(risk):
            severity_scores = {"CRITICAL": 5, "HIGH": 4, "MEDIUM": 3, "LOW": 2, "MINIMAL": 1}
            base_score = severity_scores.get(risk["severity"], 1)
            
            # Add bonus for high financial exposure
            if risk.get("financial_exposure", {}).get("unlimited"):
                base_score += 2
            
            # Add bonus for regulatory impact
            if risk.get("regulatory_impact", {}).get("level") in ["HIGH", "CRITICAL"]:
                base_score += 1
            
            return base_score
        
        risks.sort(key=risk_priority_score, reverse=True)
        return risks
    
    def generate_risk_report(self, risks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive risk analysis report"""
        if not risks:
            return {"message": "No risks identified"}
        
        # Categorize risks by severity
        risk_by_severity = {}
        for severity in self.config.RISK_LEVELS.keys():
            risk_by_severity[severity] = [r for r in risks if r["severity"] == severity]
        
        # Calculate risk metrics
        total_risks = len(risks)
        critical_risks = len(risk_by_severity["CRITICAL"])
        high_risks = len(risk_by_severity["HIGH"])
        
        # Calculate average financial exposure
        financial_exposures = [r.get("financial_exposure", {}) for r in risks]
        unlimited_exposures = sum(1 for exp in financial_exposures if exp.get("unlimited"))
        
        report = {
            "summary": {
                "total_risks": total_risks,
                "critical_risks": critical_risks,
                "high_risks": high_risks,
                "unlimited_financial_exposures": unlimited_exposures,
                "risk_score": self._calculate_overall_risk_score(risks)
            },
            "risks_by_severity": risk_by_severity,
            "top_risks": risks[:10],  # Top 10 highest priority risks
            "risk_distribution": {
                "financial_exposure": len([r for r in risks if r["risk_type"] == "financial_exposure"]),
                "regulatory_risk": len([r for r in risks if r["risk_type"] == "regulatory_risk"]),
                "operational_risk": len([r for r in risks if r["risk_type"] == "operational_risk"]),
                "legal_risk": len([r for r in risks if r["risk_type"] == "legal_risk"]),
                "reputational_risk": len([r for r in risks if r["risk_type"] == "reputational_risk"])
            },
            "recommendations": self._generate_overall_recommendations(risks),
            "generated_at": datetime.now().isoformat()
        }
        
        return report
    
    def _calculate_overall_risk_score(self, risks: List[Dict[str, Any]]) -> float:
        """Calculate overall risk score (0-100)"""
        if not risks:
            return 0.0
        
        severity_weights = {"CRITICAL": 5, "HIGH": 4, "MEDIUM": 3, "LOW": 2, "MINIMAL": 1}
        total_score = sum(severity_weights.get(r["severity"], 1) for r in risks)
        max_possible_score = len(risks) * 5
        
        return (total_score / max_possible_score) * 100 if max_possible_score > 0 else 0.0
    
    def _generate_overall_recommendations(self, risks: List[Dict[str, Any]]) -> List[str]:
        """Generate overall recommendations based on all risks"""
        recommendations = []
        
        # Count risk types
        risk_counts = {}
        for risk in risks:
            risk_type = risk["risk_type"]
            risk_counts[risk_type] = risk_counts.get(risk_type, 0) + 1
        
        # Generate recommendations based on risk patterns
        if risk_counts.get("financial_exposure", 0) > 0:
            recommendations.append("Review and implement financial exposure limits")
        
        if risk_counts.get("regulatory_risk", 0) > 0:
            recommendations.append("Conduct comprehensive regulatory compliance review")
        
        if risk_counts.get("operational_risk", 0) > 0:
            recommendations.append("Improve operational procedures and documentation")
        
        if risk_counts.get("legal_risk", 0) > 0:
            recommendations.append("Legal review of contract terms and enforceability")
        
        if risk_counts.get("reputational_risk", 0) > 0:
            recommendations.append("Implement reputational risk management measures")
        
        return recommendations

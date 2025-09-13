import json
import re
from typing import List, Dict, Any, Tuple
import google.generativeai as genai
from datetime import datetime
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComplianceMapper:
    """Maps contract clauses to insurance regulations and compliance frameworks"""
    
    def __init__(self, api_key: str = None):
        self.config = Config()
        
        # Initialize API key manager
        from api_key_manager import APIKeyManager
        self.api_key_manager = APIKeyManager()
        
        # Get API key for compliance mapping
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = self.api_key_manager.get_api_key_for_task("compliance_mapping")
        
        # Initialize Gemini AI
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.config.DEFAULT_MODEL)
            logger.info(f"ComplianceMapper: Gemini AI initialized with {self.config.DEFAULT_MODEL} and dedicated API key")
        else:
            logger.warning("No Gemini API key available for compliance mapping. Some features may not work.")
            self.model = None
        
        # Insurance regulation mappings
        self.regulation_mappings = {
            "IRDAI": {
                "name": "Insurance Regulatory and Development Authority of India",
                "requirements": {
                    "policy_disclosure": [
                        "Policy terms must be clearly disclosed",
                        "Premium calculation methodology must be transparent",
                        "Coverage exclusions must be prominently displayed"
                    ],
                    "claims_settlement": [
                        "Claims must be settled within 30 days of document submission",
                        "Rejection of claims must be communicated with reasons",
                        "Appeal mechanism must be provided"
                    ],
                    "data_protection": [
                        "Customer data must be protected",
                        "Consent must be obtained for data usage",
                        "Data breach notification requirements"
                    ],
                    "solvency_requirements": [
                        "Maintain minimum solvency margins",
                        "Regular reporting of financial position",
                        "Risk management framework requirements"
                    ]
                },
                "keywords": ["IRDAI", "insurance regulator", "solvency", "policy disclosure"]
            },
            "GDPR": {
                "name": "General Data Protection Regulation",
                "requirements": {
                    "data_processing": [
                        "Lawful basis for data processing must be established",
                        "Data minimization principle must be followed",
                        "Purpose limitation must be respected"
                    ],
                    "consent_management": [
                        "Explicit consent must be obtained",
                        "Consent must be freely given and specific",
                        "Right to withdraw consent must be provided"
                    ],
                    "data_subject_rights": [
                        "Right to access personal data",
                        "Right to rectification of inaccurate data",
                        "Right to erasure (right to be forgotten)",
                        "Right to data portability"
                    ],
                    "data_breach_notification": [
                        "Breach notification within 72 hours",
                        "Data subject notification without undue delay",
                        "Documentation of breach incidents"
                    ]
                },
                "keywords": ["GDPR", "personal data", "consent", "data protection", "privacy"]
            },
            "HIPAA": {
                "name": "Health Insurance Portability and Accountability Act",
                "requirements": {
                    "privacy_rule": [
                        "Protected health information (PHI) must be safeguarded",
                        "Minimum necessary standard for PHI disclosure",
                        "Patient authorization required for certain disclosures"
                    ],
                    "security_rule": [
                        "Administrative safeguards for PHI",
                        "Physical safeguards for PHI",
                        "Technical safeguards for PHI"
                    ],
                    "breach_notification": [
                        "Breach notification to individuals",
                        "Breach notification to HHS",
                        "Breach notification to media for large breaches"
                    ],
                    "business_associate_agreements": [
                        "Written agreements with business associates",
                        "Business associate compliance requirements",
                        "Termination procedures for non-compliance"
                    ]
                },
                "keywords": ["HIPAA", "PHI", "protected health information", "health insurance"]
            },
            "SOX": {
                "name": "Sarbanes-Oxley Act",
                "requirements": {
                    "financial_reporting": [
                        "Accurate financial reporting requirements",
                        "Internal controls over financial reporting",
                        "Management assessment of internal controls"
                    ],
                    "audit_requirements": [
                        "Independent audit requirements",
                        "Audit committee oversight",
                        "Auditor independence requirements"
                    ],
                    "disclosure_controls": [
                        "Disclosure controls and procedures",
                        "Management evaluation of disclosure controls",
                        "Periodic evaluation and testing"
                    ]
                },
                "keywords": ["SOX", "Sarbanes-Oxley", "financial reporting", "internal controls"]
            },
            "BASEL_III": {
                "name": "Basel III Capital Requirements",
                "requirements": {
                    "capital_adequacy": [
                        "Minimum capital adequacy ratios",
                        "Common Equity Tier 1 requirements",
                        "Tier 1 and Tier 2 capital requirements"
                    ],
                    "liquidity_requirements": [
                        "Liquidity Coverage Ratio (LCR)",
                        "Net Stable Funding Ratio (NSFR)",
                        "Liquidity risk management framework"
                    ],
                    "leverage_ratio": [
                        "Leverage ratio requirements",
                        "Risk-weighted asset calculations",
                        "Capital conservation buffer"
                    ]
                },
                "keywords": ["Basel III", "capital adequacy", "liquidity", "leverage ratio"]
            },
            "IFRS_17": {
                "name": "International Financial Reporting Standard 17",
                "requirements": {
                    "insurance_contracts": [
                        "Recognition and measurement of insurance contracts",
                        "Contractual service margin calculation",
                        "Risk adjustment for non-financial risk"
                    ],
                    "disclosure_requirements": [
                        "Comprehensive disclosure of insurance contracts",
                        "Reconciliation of insurance contract liabilities",
                        "Sensitivity analysis for key assumptions"
                    ],
                    "transition_requirements": [
                        "Transition to IFRS 17 requirements",
                        "Comparative information requirements",
                        "Implementation guidance"
                    ]
                },
                "keywords": ["IFRS 17", "insurance contracts", "contractual service margin", "risk adjustment"]
            }
        }
        
        # Compliance status levels
        self.compliance_status = {
            "ALIGNED": {"score": 1, "description": "Fully compliant with regulation"},
            "PARTIAL": {"score": 2, "description": "Partially compliant, minor gaps"},
            "GAP": {"score": 3, "description": "Significant compliance gaps identified"},
            "NON_COMPLIANT": {"score": 4, "description": "Non-compliant with regulation"}
        }
    
    def map_clauses_to_regulations(self, clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Map contract clauses to applicable regulations"""
        compliance_mapping = {
            "mapped_clauses": [],
            "compliance_gaps": [],
            "regulation_summary": {},
            "overall_compliance_score": 0
        }
        
        for clause in clauses:
            clause_mapping = self._map_single_clause(clause)
            compliance_mapping["mapped_clauses"].append(clause_mapping)
        
        # Analyze compliance gaps
        compliance_mapping["compliance_gaps"] = self._identify_compliance_gaps(clauses)
        
        # Generate regulation summary
        compliance_mapping["regulation_summary"] = self._generate_regulation_summary(
            compliance_mapping["mapped_clauses"]
        )
        
        # Calculate overall compliance score
        compliance_mapping["overall_compliance_score"] = self._calculate_compliance_score(
            compliance_mapping["mapped_clauses"]
        )
        
        return compliance_mapping
    
    def _map_single_clause(self, clause: Dict[str, Any]) -> Dict[str, Any]:
        """Map a single clause to applicable regulations"""
        clause_text = clause["text"]
        clause_type = clause["type"]
        
        mapping = {
            "clause_id": clause.get("id", ""),
            "clause_type": clause_type,
            "clause_text": clause_text,
            "applicable_regulations": [],
            "compliance_status": {},
            "recommendations": []
        }
        
        # Check each regulation for applicability
        for regulation, reg_data in self.regulation_mappings.items():
            relevance_score = self._calculate_regulation_relevance(clause_text, clause_type, regulation)
            
            if relevance_score > 0.3:  # Threshold for relevance
                compliance_status = self._assess_compliance_status(clause_text, regulation)
                
                regulation_mapping = {
                    "regulation": regulation,
                    "regulation_name": reg_data["name"],
                    "relevance_score": relevance_score,
                    "compliance_status": compliance_status["status"],
                    "compliance_score": compliance_status["score"],
                    "requirements_met": compliance_status["requirements_met"],
                    "requirements_missing": compliance_status["requirements_missing"],
                    "recommendations": compliance_status["recommendations"]
                }
                
                mapping["applicable_regulations"].append(regulation_mapping)
                mapping["compliance_status"][regulation] = compliance_status["status"]
        
        # Generate overall recommendations
        mapping["recommendations"] = self._generate_clause_recommendations(mapping)
        
        return mapping
    
    def _calculate_regulation_relevance(self, clause_text: str, clause_type: str, regulation: str) -> float:
        """Calculate how relevant a regulation is to a clause"""
        reg_data = self.regulation_mappings[regulation]
        relevance_score = 0.0
        
        # Check for regulation keywords
        for keyword in reg_data["keywords"]:
            if re.search(keyword, clause_text, re.IGNORECASE):
                relevance_score += 0.2
        
        # Check for regulation-specific requirements
        for requirement_category, requirements in reg_data["requirements"].items():
            for requirement in requirements:
                # Simple keyword matching - can be improved with NLP
                requirement_keywords = requirement.lower().split()
                matches = sum(1 for word in requirement_keywords if word in clause_text.lower())
                if matches > 0:
                    relevance_score += (matches / len(requirement_keywords)) * 0.1
        
        # Clause type specific relevance
        clause_type_relevance = {
            "coverage_terms": {"IRDAI": 0.8, "IFRS_17": 0.6},
            "exclusions": {"IRDAI": 0.7, "IFRS_17": 0.5},
            "claims_obligations": {"IRDAI": 0.9, "GDPR": 0.4, "HIPAA": 0.6},
            "premium_adjustments": {"IRDAI": 0.8, "IFRS_17": 0.7, "SOX": 0.5},
            "policy_limits": {"IRDAI": 0.7, "BASEL_III": 0.6, "IFRS_17": 0.6},
            "regulatory_compliance": {"IRDAI": 0.9, "GDPR": 0.8, "HIPAA": 0.8, "SOX": 0.7}
        }
        
        if clause_type in clause_type_relevance and regulation in clause_type_relevance[clause_type]:
            relevance_score += clause_type_relevance[clause_type][regulation]
        
        return min(relevance_score, 1.0)  # Cap at 1.0
    
    def _assess_compliance_status(self, clause_text: str, regulation: str) -> Dict[str, Any]:
        """Assess compliance status for a clause against a regulation"""
        reg_data = self.regulation_mappings[regulation]
        requirements_met = []
        requirements_missing = []
        recommendations = []
        
        # Check each requirement category
        for category, requirements in reg_data["requirements"].items():
            category_compliance = self._check_requirement_category(clause_text, requirements)
            
            if category_compliance["met"]:
                requirements_met.extend(category_compliance["met_requirements"])
            else:
                requirements_missing.extend(category_compliance["missing_requirements"])
                recommendations.extend(category_compliance["recommendations"])
        
        # Determine overall compliance status
        if len(requirements_missing) == 0:
            status = "ALIGNED"
            score = 1
        elif len(requirements_missing) <= 2:
            status = "PARTIAL"
            score = 2
        elif len(requirements_missing) <= 4:
            status = "GAP"
            score = 3
        else:
            status = "NON_COMPLIANT"
            score = 4
        
        return {
            "status": status,
            "score": score,
            "requirements_met": requirements_met,
            "requirements_missing": requirements_missing,
            "recommendations": recommendations
        }
    
    def _check_requirement_category(self, clause_text: str, requirements: List[str]) -> Dict[str, Any]:
        """Check compliance with a category of requirements"""
        met_requirements = []
        missing_requirements = []
        recommendations = []
        
        for requirement in requirements:
            # Simple keyword-based compliance checking
            # In production, this would use more sophisticated NLP
            requirement_keywords = requirement.lower().split()
            matches = sum(1 for word in requirement_keywords if word in clause_text.lower())
            
            if matches >= len(requirement_keywords) * 0.5:  # 50% keyword match threshold
                met_requirements.append(requirement)
            else:
                missing_requirements.append(requirement)
                recommendations.append(f"Consider adding: {requirement}")
        
        return {
            "met": len(missing_requirements) == 0,
            "met_requirements": met_requirements,
            "missing_requirements": missing_requirements,
            "recommendations": recommendations
        }
    
    def _generate_clause_recommendations(self, clause_mapping: Dict[str, Any]) -> List[str]:
        """Generate recommendations for a clause based on compliance mapping"""
        recommendations = []
        
        for reg_mapping in clause_mapping["applicable_regulations"]:
            if reg_mapping["compliance_status"] in ["GAP", "NON_COMPLIANT"]:
                recommendations.extend(reg_mapping["recommendations"])
        
        # Remove duplicates
        return list(set(recommendations))
    
    def _identify_compliance_gaps(self, clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify overall compliance gaps in the contract"""
        gaps = []
        
        # Check for missing regulatory requirements
        for regulation, reg_data in self.regulation_mappings.items():
            regulation_gaps = self._check_regulation_gaps(clauses, regulation, reg_data)
            gaps.extend(regulation_gaps)
        
        return gaps
    
    def _check_regulation_gaps(self, clauses: List[Dict[str, Any]], regulation: str, reg_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for gaps in a specific regulation"""
        gaps = []
        
        # Get all clause text
        all_clause_text = " ".join([clause["text"] for clause in clauses])
        
        for category, requirements in reg_data["requirements"].items():
            category_gaps = self._check_requirement_category(all_clause_text, requirements)
            
            if not category_gaps["met"]:
                gap = {
                    "regulation": regulation,
                    "regulation_name": reg_data["name"],
                    "category": category,
                    "missing_requirements": category_gaps["missing_requirements"],
                    "severity": self._assess_gap_severity(category_gaps["missing_requirements"]),
                    "recommendations": category_gaps["recommendations"]
                }
                gaps.append(gap)
        
        return gaps
    
    def _assess_gap_severity(self, missing_requirements: List[str]) -> str:
        """Assess severity of compliance gaps"""
        if len(missing_requirements) >= 3:
            return "HIGH"
        elif len(missing_requirements) >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_regulation_summary(self, mapped_clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of compliance across all regulations"""
        summary = {}
        
        for regulation in self.regulation_mappings.keys():
            regulation_clauses = [
                clause for clause in mapped_clauses 
                if regulation in clause["compliance_status"]
            ]
            
            if regulation_clauses:
                status_counts = {}
                for clause in regulation_clauses:
                    status = clause["compliance_status"][regulation]
                    status_counts[status] = status_counts.get(status, 0) + 1
                
                # Calculate compliance score
                total_clauses = len(regulation_clauses)
                compliance_score = sum(
                    self.compliance_status[status]["score"] * count 
                    for status, count in status_counts.items()
                ) / total_clauses if total_clauses > 0 else 0
                
                summary[regulation] = {
                    "regulation_name": self.regulation_mappings[regulation]["name"],
                    "total_clauses": total_clauses,
                    "status_distribution": status_counts,
                    "compliance_score": compliance_score,
                    "overall_status": self._determine_overall_status(compliance_score)
                }
        
        return summary
    
    def _determine_overall_status(self, compliance_score: float) -> str:
        """Determine overall compliance status based on score"""
        if compliance_score <= 1.5:
            return "ALIGNED"
        elif compliance_score <= 2.5:
            return "PARTIAL"
        elif compliance_score <= 3.5:
            return "GAP"
        else:
            return "NON_COMPLIANT"
    
    def _calculate_compliance_score(self, mapped_clauses: List[Dict[str, Any]]) -> float:
        """Calculate overall compliance score"""
        if not mapped_clauses:
            return 0.0
        
        total_score = 0
        total_regulations = 0
        
        for clause in mapped_clauses:
            for reg_mapping in clause["applicable_regulations"]:
                total_score += reg_mapping["compliance_score"]
                total_regulations += 1
        
        return total_score / total_regulations if total_regulations > 0 else 0.0
    
    def generate_compliance_report(self, compliance_mapping: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        report = {
            "executive_summary": {
                "overall_compliance_score": compliance_mapping["overall_compliance_score"],
                "total_clauses_analyzed": len(compliance_mapping["mapped_clauses"]),
                "total_compliance_gaps": len(compliance_mapping["compliance_gaps"]),
                "critical_gaps": len([gap for gap in compliance_mapping["compliance_gaps"] if gap["severity"] == "HIGH"])
            },
            "regulation_summary": compliance_mapping["regulation_summary"],
            "compliance_gaps": compliance_mapping["compliance_gaps"],
            "top_recommendations": self._generate_top_recommendations(compliance_mapping),
            "compliance_heat_map": self._generate_compliance_heat_map(compliance_mapping),
            "generated_at": datetime.now().isoformat()
        }
        
        return report
    
    def _generate_top_recommendations(self, compliance_mapping: Dict[str, Any]) -> List[str]:
        """Generate top priority recommendations"""
        all_recommendations = []
        
        # Collect recommendations from gaps
        for gap in compliance_mapping["compliance_gaps"]:
            all_recommendations.extend(gap["recommendations"])
        
        # Collect recommendations from clause mappings
        for clause in compliance_mapping["mapped_clauses"]:
            all_recommendations.extend(clause["recommendations"])
        
        # Count and prioritize recommendations
        recommendation_counts = {}
        for rec in all_recommendations:
            recommendation_counts[rec] = recommendation_counts.get(rec, 0) + 1
        
        # Sort by frequency and return top 10
        sorted_recommendations = sorted(
            recommendation_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return [rec[0] for rec in sorted_recommendations[:10]]
    
    def _generate_compliance_heat_map(self, compliance_mapping: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance heat map data"""
        heat_map = {
            "regulations": [],
            "clause_types": [],
            "compliance_matrix": []
        }
        
        # Get unique regulations and clause types
        regulations = set()
        clause_types = set()
        
        for clause in compliance_mapping["mapped_clauses"]:
            clause_types.add(clause["clause_type"])
            for reg_mapping in clause["applicable_regulations"]:
                regulations.add(reg_mapping["regulation"])
        
        heat_map["regulations"] = list(regulations)
        heat_map["clause_types"] = list(clause_types)
        
        # Create compliance matrix
        for clause_type in clause_types:
            row = []
            for regulation in regulations:
                # Find compliance status for this clause type and regulation
                status = "N/A"
                for clause in compliance_mapping["mapped_clauses"]:
                    if (clause["clause_type"] == clause_type and 
                        regulation in clause["compliance_status"]):
                        status = clause["compliance_status"][regulation]
                        break
                
                row.append({
                    "regulation": regulation,
                    "clause_type": clause_type,
                    "status": status,
                    "score": self.compliance_status.get(status, {}).get("score", 0)
                })
            heat_map["compliance_matrix"].append(row)
        
        return heat_map

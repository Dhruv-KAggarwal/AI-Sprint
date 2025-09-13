import json
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExplanationType(Enum):
    CLAUSE_CLASSIFICATION = "clause_classification"
    RISK_ASSESSMENT = "risk_assessment"
    COMPLIANCE_MAPPING = "compliance_mapping"
    DECISION_RATIONALE = "decision_rationale"

@dataclass
class Explanation:
    explanation_type: ExplanationType
    title: str
    description: str
    confidence_score: float
    supporting_evidence: List[str]
    decision_factors: Dict[str, float]
    recommendations: List[str]
    metadata: Dict[str, Any]

class ExplainabilitySystem:
    """System for generating explainable AI outputs and rationales"""
    
    def __init__(self):
        self.explanations = []
        self.heat_map_data = {}
        
    def generate_clause_explanation(self, clause: Dict[str, Any], 
                                  classification_result: Dict[str, Any]) -> Explanation:
        """Generate explanation for clause classification"""
        
        clause_type = classification_result.get("predicted_type", "unknown")
        confidence = classification_result.get("confidence", 0.0)
        
        # Extract supporting evidence
        supporting_evidence = self._extract_clause_evidence(clause, clause_type)
        
        # Generate decision factors
        decision_factors = self._calculate_clause_decision_factors(clause, clause_type)
        
        # Generate recommendations
        recommendations = self._generate_clause_recommendations(clause, clause_type)
        
        explanation = Explanation(
            explanation_type=ExplanationType.CLAUSE_CLASSIFICATION,
            title=f"Clause Classification: {clause_type.replace('_', ' ').title()}",
            description=f"This clause was classified as '{clause_type}' with {confidence:.2%} confidence based on the following analysis:",
            confidence_score=confidence,
            supporting_evidence=supporting_evidence,
            decision_factors=decision_factors,
            recommendations=recommendations,
            metadata={
                "clause_id": clause.get("id", ""),
                "clause_text": clause.get("text", "")[:200] + "..." if len(clause.get("text", "")) > 200 else clause.get("text", ""),
                "classification_confidence": confidence,
                "alternative_predictions": classification_result.get("all_predictions", {})
            }
        )
        
        self.explanations.append(explanation)
        return explanation
    
    def generate_risk_explanation(self, risk: Dict[str, Any]) -> Explanation:
        """Generate explanation for risk assessment"""
        
        risk_type = risk.get("risk_type", "unknown")
        severity = risk.get("severity", "UNKNOWN")
        
        # Extract supporting evidence
        supporting_evidence = self._extract_risk_evidence(risk)
        
        # Generate decision factors
        decision_factors = self._calculate_risk_decision_factors(risk)
        
        # Generate recommendations
        recommendations = risk.get("recommendations", [])
        
        explanation = Explanation(
            explanation_type=ExplanationType.RISK_ASSESSMENT,
            title=f"Risk Assessment: {risk_type.replace('_', ' ').title()} - {severity}",
            description=f"This risk was assessed as '{severity}' severity '{risk_type}' based on the following factors:",
            confidence_score=risk.get("confidence", 0.0),
            supporting_evidence=supporting_evidence,
            decision_factors=decision_factors,
            recommendations=recommendations,
            metadata={
                "risk_id": risk.get("id", ""),
                "clause_text": risk.get("clause_text", "")[:200] + "..." if len(risk.get("clause_text", "")) > 200 else risk.get("clause_text", ""),
                "financial_exposure": risk.get("financial_exposure", {}),
                "regulatory_impact": risk.get("regulatory_impact", {}),
                "operational_impact": risk.get("operational_impact", {}),
                "legal_impact": risk.get("legal_impact", {}),
                "reputational_impact": risk.get("reputational_impact", {})
            }
        )
        
        self.explanations.append(explanation)
        return explanation
    
    def generate_compliance_explanation(self, compliance_mapping: Dict[str, Any]) -> Explanation:
        """Generate explanation for compliance mapping"""
        
        regulation = compliance_mapping.get("regulation", "unknown")
        compliance_status = compliance_mapping.get("compliance_status", "UNKNOWN")
        
        # Extract supporting evidence
        supporting_evidence = self._extract_compliance_evidence(compliance_mapping)
        
        # Generate decision factors
        decision_factors = self._calculate_compliance_decision_factors(compliance_mapping)
        
        # Generate recommendations
        recommendations = compliance_mapping.get("recommendations", [])
        
        explanation = Explanation(
            explanation_type=ExplanationType.COMPLIANCE_MAPPING,
            title=f"Compliance Mapping: {regulation} - {compliance_status}",
            description=f"This clause was mapped to {regulation} with '{compliance_status}' compliance status based on:",
            confidence_score=compliance_mapping.get("relevance_score", 0.0),
            supporting_evidence=supporting_evidence,
            decision_factors=decision_factors,
            recommendations=recommendations,
            metadata={
                "regulation": regulation,
                "regulation_name": compliance_mapping.get("regulation_name", ""),
                "compliance_score": compliance_mapping.get("compliance_score", 0),
                "requirements_met": compliance_mapping.get("requirements_met", []),
                "requirements_missing": compliance_mapping.get("requirements_missing", [])
            }
        )
        
        self.explanations.append(explanation)
        return explanation
    
    def _extract_clause_evidence(self, clause: Dict[str, Any], clause_type: str) -> List[str]:
        """Extract supporting evidence for clause classification"""
        evidence = []
        clause_text = clause.get("text", "").lower()
        
        # Type-specific evidence extraction
        if clause_type == "coverage_terms":
            if "covered" in clause_text or "coverage" in clause_text:
                evidence.append("Contains coverage-related terminology")
            if "perils" in clause_text or "risks" in clause_text:
                evidence.append("Mentions specific perils or risks")
            if "insured" in clause_text or "policy" in clause_text:
                evidence.append("References insured property or policy terms")
        
        elif clause_type == "exclusions":
            if "excluded" in clause_text or "not covered" in clause_text:
                evidence.append("Contains exclusion language")
            if "limitations" in clause_text or "restrictions" in clause_text:
                evidence.append("Mentions limitations or restrictions")
        
        elif clause_type == "claims_obligations":
            if "claim" in clause_text or "notice" in clause_text:
                evidence.append("Contains claims-related terminology")
            if "cooperate" in clause_text or "investigation" in clause_text:
                evidence.append("Mentions cooperation or investigation requirements")
        
        elif clause_type == "premium_adjustments":
            if "premium" in clause_text or "adjustment" in clause_text:
                evidence.append("Contains premium-related terminology")
            if "rate" in clause_text or "surcharge" in clause_text:
                evidence.append("Mentions rate changes or surcharges")
        
        # General evidence
        metadata = clause.get("metadata", {})
        if metadata.get("contains_amounts"):
            evidence.append("Contains monetary amounts")
        if metadata.get("contains_percentages"):
            evidence.append("Contains percentage values")
        if metadata.get("contains_time_periods"):
            evidence.append("Contains time period specifications")
        if metadata.get("contains_legal_terms"):
            evidence.append("Contains legal terminology")
        
        return evidence
    
    def _extract_risk_evidence(self, risk: Dict[str, Any]) -> List[str]:
        """Extract supporting evidence for risk assessment"""
        evidence = []
        risk_text = risk.get("clause_text", "").lower()
        
        # Financial exposure evidence
        financial_exposure = risk.get("financial_exposure", {})
        if financial_exposure.get("unlimited"):
            evidence.append("Unlimited liability exposure identified")
        if financial_exposure.get("amount"):
            evidence.append(f"Specific financial amount: {financial_exposure['amount']}")
        
        # Regulatory impact evidence
        regulatory_impact = risk.get("regulatory_impact", {})
        if regulatory_impact.get("frameworks_affected"):
            evidence.append(f"Affects regulations: {', '.join(regulatory_impact['frameworks_affected'])}")
        if regulatory_impact.get("violations"):
            evidence.append(f"Potential violations: {', '.join(regulatory_impact['violations'])}")
        
        # Operational impact evidence
        operational_impact = risk.get("operational_impact", {})
        if operational_impact.get("process_issues"):
            evidence.append(f"Process issues: {', '.join(operational_impact['process_issues'])}")
        if operational_impact.get("documentation_gaps"):
            evidence.append(f"Documentation gaps: {', '.join(operational_impact['documentation_gaps'])}")
        
        # Legal impact evidence
        legal_impact = risk.get("legal_impact", {})
        if legal_impact.get("enforceability_issues"):
            evidence.append(f"Enforceability issues: {', '.join(legal_impact['enforceability_issues'])}")
        if legal_impact.get("conflicts"):
            evidence.append(f"Conflicting terms: {', '.join(legal_impact['conflicts'])}")
        
        # Reputational impact evidence
        reputational_impact = risk.get("reputational_impact", {})
        if reputational_impact.get("public_exposure"):
            evidence.append("Public exposure requirements identified")
        if reputational_impact.get("media_risk"):
            evidence.append("Media attention risk identified")
        
        return evidence
    
    def _extract_compliance_evidence(self, compliance_mapping: Dict[str, Any]) -> List[str]:
        """Extract supporting evidence for compliance mapping"""
        evidence = []
        
        # Requirements met
        requirements_met = compliance_mapping.get("requirements_met", [])
        if requirements_met:
            evidence.append(f"Requirements met: {len(requirements_met)} items")
            evidence.extend([f"✓ {req}" for req in requirements_met[:3]])  # Show first 3
        
        # Requirements missing
        requirements_missing = compliance_mapping.get("requirements_missing", [])
        if requirements_missing:
            evidence.append(f"Requirements missing: {len(requirements_missing)} items")
            evidence.extend([f"✗ {req}" for req in requirements_missing[:3]])  # Show first 3
        
        # Relevance score
        relevance_score = compliance_mapping.get("relevance_score", 0)
        if relevance_score > 0.7:
            evidence.append("High relevance to regulation")
        elif relevance_score > 0.4:
            evidence.append("Moderate relevance to regulation")
        else:
            evidence.append("Low relevance to regulation")
        
        return evidence
    
    def _calculate_clause_decision_factors(self, clause: Dict[str, Any], clause_type: str) -> Dict[str, float]:
        """Calculate decision factors for clause classification"""
        factors = {}
        clause_text = clause.get("text", "").lower()
        
        # Keyword matching factor
        keyword_patterns = {
            "coverage_terms": ["covered", "coverage", "perils", "risks", "insured"],
            "exclusions": ["excluded", "not covered", "limitations", "restrictions"],
            "claims_obligations": ["claim", "notice", "cooperate", "investigation"],
            "premium_adjustments": ["premium", "adjustment", "rate", "surcharge"]
        }
        
        if clause_type in keyword_patterns:
            keywords = keyword_patterns[clause_type]
            matches = sum(1 for keyword in keywords if keyword in clause_text)
            factors["keyword_matching"] = matches / len(keywords)
        
        # Metadata factors
        metadata = clause.get("metadata", {})
        factors["contains_amounts"] = 1.0 if metadata.get("contains_amounts") else 0.0
        factors["contains_percentages"] = 1.0 if metadata.get("contains_percentages") else 0.0
        factors["contains_time_periods"] = 1.0 if metadata.get("contains_time_periods") else 0.0
        factors["contains_legal_terms"] = 1.0 if metadata.get("contains_legal_terms") else 0.0
        
        # Text length factor
        text_length = len(clause.get("text", ""))
        factors["text_length"] = min(text_length / 500, 1.0)  # Normalize to 0-1
        
        return factors
    
    def _calculate_risk_decision_factors(self, risk: Dict[str, Any]) -> Dict[str, float]:
        """Calculate decision factors for risk assessment"""
        factors = {}
        
        # Severity factor
        severity_scores = {"CRITICAL": 1.0, "HIGH": 0.8, "MEDIUM": 0.6, "LOW": 0.4, "MINIMAL": 0.2}
        factors["severity"] = severity_scores.get(risk.get("severity", "MINIMAL"), 0.2)
        
        # Financial exposure factor
        financial_exposure = risk.get("financial_exposure", {})
        if financial_exposure.get("unlimited"):
            factors["financial_exposure"] = 1.0
        elif financial_exposure.get("amount"):
            factors["financial_exposure"] = 0.7
        else:
            factors["financial_exposure"] = 0.3
        
        # Regulatory impact factor
        regulatory_impact = risk.get("regulatory_impact", {})
        frameworks_count = len(regulatory_impact.get("frameworks_affected", []))
        violations_count = len(regulatory_impact.get("violations", []))
        factors["regulatory_impact"] = min((frameworks_count * 0.2 + violations_count * 0.3), 1.0)
        
        # Operational impact factor
        operational_impact = risk.get("operational_impact", {})
        process_issues = len(operational_impact.get("process_issues", []))
        doc_gaps = len(operational_impact.get("documentation_gaps", []))
        factors["operational_impact"] = min((process_issues * 0.3 + doc_gaps * 0.2), 1.0)
        
        # Legal impact factor
        legal_impact = risk.get("legal_impact", {})
        enforceability_issues = len(legal_impact.get("enforceability_issues", []))
        conflicts = len(legal_impact.get("conflicts", []))
        factors["legal_impact"] = min((enforceability_issues * 0.4 + conflicts * 0.3), 1.0)
        
        # Reputational impact factor
        reputational_impact = risk.get("reputational_impact", {})
        factors["reputational_impact"] = 0.8 if reputational_impact.get("public_exposure") else 0.2
        
        return factors
    
    def _calculate_compliance_decision_factors(self, compliance_mapping: Dict[str, Any]) -> Dict[str, float]:
        """Calculate decision factors for compliance mapping"""
        factors = {}
        
        # Relevance factor
        factors["relevance"] = compliance_mapping.get("relevance_score", 0.0)
        
        # Compliance score factor
        factors["compliance_score"] = compliance_mapping.get("compliance_score", 0.0)
        
        # Requirements coverage factor
        requirements_met = len(compliance_mapping.get("requirements_met", []))
        requirements_missing = len(compliance_mapping.get("requirements_missing", []))
        total_requirements = requirements_met + requirements_missing
        
        if total_requirements > 0:
            factors["requirements_coverage"] = requirements_met / total_requirements
        else:
            factors["requirements_coverage"] = 0.0
        
        return factors
    
    def _generate_clause_recommendations(self, clause: Dict[str, Any], clause_type: str) -> List[str]:
        """Generate recommendations for clause analysis"""
        recommendations = []
        
        # Type-specific recommendations
        if clause_type == "coverage_terms":
            recommendations.extend([
                "Review coverage scope for completeness",
                "Ensure all covered perils are clearly defined",
                "Verify coverage limits are appropriate"
            ])
        
        elif clause_type == "exclusions":
            recommendations.extend([
                "Review exclusions for clarity and completeness",
                "Ensure exclusions are not overly broad",
                "Consider adding specific examples for complex exclusions"
            ])
        
        elif clause_type == "claims_obligations":
            recommendations.extend([
                "Verify notice periods are reasonable",
                "Ensure claims procedures are clear and fair",
                "Review documentation requirements"
            ])
        
        elif clause_type == "premium_adjustments":
            recommendations.extend([
                "Review premium adjustment mechanisms",
                "Ensure transparency in rate changes",
                "Verify notice requirements for premium changes"
            ])
        
        # General recommendations based on metadata
        metadata = clause.get("metadata", {})
        if not metadata.get("contains_amounts") and clause_type in ["policy_limits", "deductibles"]:
            recommendations.append("Consider adding specific monetary amounts")
        
        if not metadata.get("contains_time_periods") and clause_type in ["claims_obligations", "notice_requirements"]:
            recommendations.append("Consider adding specific time periods")
        
        return recommendations
    
    def generate_compliance_heat_map(self, compliance_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance heat map data"""
        heat_map = {
            "regulations": [],
            "clause_types": [],
            "compliance_matrix": [],
            "color_scale": {
                "ALIGNED": "#4CAF50",
                "PARTIAL": "#FFC107", 
                "GAP": "#FF9800",
                "NON_COMPLIANT": "#F44336"
            }
        }
        
        # Extract data from compliance mapping
        mapped_clauses = compliance_data.get("mapped_clauses", [])
        
        # Get unique regulations and clause types
        regulations = set()
        clause_types = set()
        
        for clause in mapped_clauses:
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
                for clause in mapped_clauses:
                    if (clause["clause_type"] == clause_type and 
                        regulation in clause["compliance_status"]):
                        status = clause["compliance_status"][regulation]
                        break
                
                row.append({
                    "regulation": regulation,
                    "clause_type": clause_type,
                    "status": status,
                    "color": heat_map["color_scale"].get(status, "#CCCCCC")
                })
            heat_map["compliance_matrix"].append(row)
        
        self.heat_map_data = heat_map
        return heat_map
    
    def generate_explanation_report(self) -> Dict[str, Any]:
        """Generate comprehensive explanation report"""
        report = {
            "summary": {
                "total_explanations": len(self.explanations),
                "explanation_types": {
                    "clause_classification": len([e for e in self.explanations if e.explanation_type == ExplanationType.CLAUSE_CLASSIFICATION]),
                    "risk_assessment": len([e for e in self.explanations if e.explanation_type == ExplanationType.RISK_ASSESSMENT]),
                    "compliance_mapping": len([e for e in self.explanations if e.explanation_type == ExplanationType.COMPLIANCE_MAPPING])
                },
                "average_confidence": np.mean([e.confidence_score for e in self.explanations]) if self.explanations else 0.0
            },
            "explanations": [
                {
                    "type": e.explanation_type.value,
                    "title": e.title,
                    "description": e.description,
                    "confidence_score": e.confidence_score,
                    "supporting_evidence": e.supporting_evidence,
                    "decision_factors": e.decision_factors,
                    "recommendations": e.recommendations,
                    "metadata": e.metadata
                }
                for e in self.explanations
            ],
            "compliance_heat_map": self.heat_map_data,
            "generated_at": datetime.now().isoformat()
        }
        
        return report
    
    def create_visualization_data(self) -> Dict[str, Any]:
        """Create data for visualizations"""
        if not self.explanations:
            return {}
        
        # Confidence distribution
        confidence_scores = [e.confidence_score for e in self.explanations]
        
        # Decision factors analysis
        all_factors = {}
        for explanation in self.explanations:
            for factor, value in explanation.decision_factors.items():
                if factor not in all_factors:
                    all_factors[factor] = []
                all_factors[factor].append(value)
        
        # Average factor importance
        factor_importance = {
            factor: np.mean(values) 
            for factor, values in all_factors.items()
        }
        
        return {
            "confidence_distribution": {
                "mean": np.mean(confidence_scores),
                "std": np.std(confidence_scores),
                "min": np.min(confidence_scores),
                "max": np.max(confidence_scores),
                "scores": confidence_scores
            },
            "factor_importance": factor_importance,
            "explanation_types": {
                e.explanation_type.value: len([ex for ex in self.explanations if ex.explanation_type == e.explanation_type])
                for e in self.explanations
            }
        }
    
    def export_explanations(self, format: str = "json") -> str:
        """Export explanations in specified format"""
        if format == "json":
            return json.dumps(self.generate_explanation_report(), indent=2, default=str)
        elif format == "csv":
            # Convert to DataFrame and export as CSV
            data = []
            for explanation in self.explanations:
                data.append({
                    "type": explanation.explanation_type.value,
                    "title": explanation.title,
                    "confidence": explanation.confidence_score,
                    "evidence_count": len(explanation.supporting_evidence),
                    "recommendations_count": len(explanation.recommendations)
                })
            
            df = pd.DataFrame(data)
            return df.to_csv(index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def clear_explanations(self):
        """Clear all explanations"""
        self.explanations = []
        self.heat_map_data = {}

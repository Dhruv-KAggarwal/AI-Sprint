import json
import os
from typing import Dict, Any, List
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging
from pathlib import Path

from explainability_system import ExplainabilitySystem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generates comprehensive reports and visualizations"""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.explainability_system = ExplainabilitySystem()
        
    def generate_comprehensive_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        logger.info("Generating comprehensive report...")
        
        # Extract data from analysis result
        executive_summary = analysis_result.get("executive_summary", {})
        detailed_report = analysis_result.get("detailed_report", {})
        processing_summary = analysis_result.get("processing_summary", {})
        
        # Generate explainable insights
        explanations = self._generate_explanations(detailed_report)
        
        # Create comprehensive report
        comprehensive_report = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_version": "1.0",
                "analysis_type": "comprehensive_contract_analysis"
            },
            "executive_summary": executive_summary,
            "detailed_analysis": detailed_report,
            "explainable_insights": explanations,
            "visualizations": self._generate_visualizations(detailed_report),
            "recommendations": self._generate_actionable_recommendations(analysis_result),
            "compliance_heat_map": self._generate_compliance_heat_map(detailed_report),
            "processing_summary": processing_summary
        }
        
        # Save report
        self._save_report(comprehensive_report, "comprehensive_analysis_report.json")
        
        return comprehensive_report
    
    def generate_executive_summary_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate executive summary report"""
        executive_summary = analysis_result.get("executive_summary", {})
        
        # Create executive summary report
        exec_report = {
            "report_type": "executive_summary",
            "generated_at": datetime.now().isoformat(),
            "document_info": executive_summary.get("document_info", {}),
            "key_findings": {
                "clause_analysis": executive_summary.get("clause_summary", {}),
                "risk_analysis": executive_summary.get("risk_summary", {}),
                "compliance_analysis": executive_summary.get("compliance_summary", {})
            },
            "critical_issues": self._identify_critical_issues(analysis_result),
            "priority_recommendations": executive_summary.get("key_recommendations", [])[:5],
            "next_steps": self._generate_next_steps(analysis_result)
        }
        
        # Save report
        self._save_report(exec_report, "executive_summary_report.json")
        
        return exec_report
    
    def generate_risk_prioritization_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate risk prioritization report"""
        risk_analysis = analysis_result.get("detailed_report", {}).get("risk_analysis", {})
        
        if not risk_analysis:
            return {"error": "No risk analysis data available"}
        
        # Create risk prioritization report
        risk_report = {
            "report_type": "risk_prioritization",
            "generated_at": datetime.now().isoformat(),
            "risk_summary": risk_analysis.get("summary", {}),
            "risk_prioritization": self._prioritize_risks(risk_analysis),
            "risk_distribution": risk_analysis.get("risk_distribution", {}),
            "financial_exposure_analysis": self._analyze_financial_exposure(risk_analysis),
            "regulatory_risk_analysis": self._analyze_regulatory_risks(risk_analysis),
            "mitigation_strategies": self._generate_mitigation_strategies(risk_analysis),
            "risk_monitoring_recommendations": self._generate_risk_monitoring_recommendations(risk_analysis)
        }
        
        # Save report
        self._save_report(risk_report, "risk_prioritization_report.json")
        
        return risk_report
    
    def generate_compliance_gap_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance gap analysis report"""
        compliance_analysis = analysis_result.get("detailed_report", {}).get("compliance_analysis", {})
        
        if not compliance_analysis:
            return {"error": "No compliance analysis data available"}
        
        # Create compliance gap report
        compliance_report = {
            "report_type": "compliance_gap_analysis",
            "generated_at": datetime.now().isoformat(),
            "compliance_summary": compliance_analysis.get("executive_summary", {}),
            "regulation_analysis": compliance_analysis.get("regulation_summary", {}),
            "compliance_gaps": compliance_analysis.get("compliance_gaps", []),
            "gap_prioritization": self._prioritize_compliance_gaps(compliance_analysis),
            "remediation_plan": self._generate_remediation_plan(compliance_analysis),
            "compliance_roadmap": self._generate_compliance_roadmap(compliance_analysis)
        }
        
        # Save report
        self._save_report(compliance_report, "compliance_gap_report.json")
        
        return compliance_report
    
    def generate_clause_inventory_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate clause inventory report"""
        clause_analysis = analysis_result.get("detailed_report", {}).get("clause_analysis", {})
        
        if not clause_analysis:
            return {"error": "No clause analysis data available"}
        
        # Create clause inventory report
        clause_report = {
            "report_type": "clause_inventory",
            "generated_at": datetime.now().isoformat(),
            "clause_summary": clause_analysis.get("summary", {}),
            "clause_categories": clause_analysis.get("clause_categories", {}),
            "clause_quality_assessment": self._assess_clause_quality(clause_analysis),
            "missing_clause_analysis": self._analyze_missing_clauses(clause_analysis),
            "clause_standardization_recommendations": self._generate_clause_standardization_recommendations(clause_analysis)
        }
        
        # Save report
        self._save_report(clause_report, "clause_inventory_report.json")
        
        return clause_report
    
    def _generate_explanations(self, detailed_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate explainable insights"""
        explanations = {}
        
        # Clause explanations
        clause_analysis = detailed_report.get("clause_analysis", {})
        if clause_analysis:
            clause_categories = clause_analysis.get("clause_categories", {})
            for category, data in clause_categories.items():
                for clause in data.get("clauses", []):
                    # Generate explanation for each clause
                    explanation = self.explainability_system.generate_clause_explanation(
                        clause, {"predicted_type": category, "confidence": clause.get("confidence", 0.5)}
                    )
                    if category not in explanations:
                        explanations[category] = []
                    explanations[category].append(explanation)
        
        # Risk explanations
        risk_analysis = detailed_report.get("risk_analysis", {})
        if risk_analysis:
            top_risks = risk_analysis.get("top_risks", [])
            explanations["risk_explanations"] = []
            for risk in top_risks:
                explanation = self.explainability_system.generate_risk_explanation(risk)
                explanations["risk_explanations"].append(explanation)
        
        # Compliance explanations
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        if compliance_analysis:
            compliance_gaps = compliance_analysis.get("compliance_gaps", [])
            explanations["compliance_explanations"] = []
            for gap in compliance_gaps:
                explanation = self.explainability_system.generate_compliance_explanation(gap)
                explanations["compliance_explanations"].append(explanation)
        
        return explanations
    
    def _generate_visualizations(self, detailed_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate visualization data"""
        visualizations = {}
        
        # Risk distribution chart
        risk_analysis = detailed_report.get("risk_analysis", {})
        if risk_analysis:
            risk_distribution = risk_analysis.get("risk_distribution", {})
            if risk_distribution:
                visualizations["risk_distribution_chart"] = {
                    "type": "pie_chart",
                    "data": {
                        "labels": list(risk_distribution.keys()),
                        "values": list(risk_distribution.values())
                    },
                    "title": "Risk Types Distribution"
                }
        
        # Compliance status chart
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        if compliance_analysis:
            regulation_summary = compliance_analysis.get("regulation_summary", {})
            if regulation_summary:
                visualizations["compliance_status_chart"] = {
                    "type": "bar_chart",
                    "data": {
                        "regulations": list(regulation_summary.keys()),
                        "compliance_scores": [reg_data.get("compliance_score", 0) for reg_data in regulation_summary.values()]
                    },
                    "title": "Compliance Scores by Regulation"
                }
        
        # Clause categories chart
        clause_analysis = detailed_report.get("clause_analysis", {})
        if clause_analysis:
            clause_categories = clause_analysis.get("clause_categories", {})
            if clause_categories:
                visualizations["clause_categories_chart"] = {
                    "type": "bar_chart",
                    "data": {
                        "categories": list(clause_categories.keys()),
                        "counts": [data.get("count", 0) for data in clause_categories.values()]
                    },
                    "title": "Clause Categories Distribution"
                }
        
        return visualizations
    
    def _generate_actionable_recommendations(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate actionable recommendations"""
        recommendations = {
            "immediate_actions": [],
            "short_term_actions": [],
            "long_term_actions": [],
            "priority_matrix": {}
        }
        
        # Extract recommendations from different analyses
        executive_summary = analysis_result.get("executive_summary", {})
        key_recommendations = executive_summary.get("key_recommendations", [])
        
        # Categorize recommendations by priority
        for rec in key_recommendations:
            if any(keyword in rec.lower() for keyword in ["critical", "urgent", "immediate"]):
                recommendations["immediate_actions"].append(rec)
            elif any(keyword in rec.lower() for keyword in ["review", "assess", "evaluate"]):
                recommendations["short_term_actions"].append(rec)
            else:
                recommendations["long_term_actions"].append(rec)
        
        # Create priority matrix
        risk_analysis = analysis_result.get("detailed_report", {}).get("risk_analysis", {})
        if risk_analysis:
            critical_risks = risk_analysis.get("summary", {}).get("critical_risks", 0)
            high_risks = risk_analysis.get("summary", {}).get("high_risks", 0)
            
            if critical_risks > 0:
                recommendations["priority_matrix"]["critical"] = "Address critical risks immediately"
            if high_risks > 0:
                recommendations["priority_matrix"]["high"] = "Address high-priority risks within 30 days"
        
        compliance_analysis = analysis_result.get("detailed_report", {}).get("compliance_analysis", {})
        if compliance_analysis:
            critical_gaps = compliance_analysis.get("executive_summary", {}).get("critical_gaps", 0)
            if critical_gaps > 0:
                recommendations["priority_matrix"]["compliance"] = "Address critical compliance gaps"
        
        return recommendations
    
    def _generate_compliance_heat_map(self, detailed_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance heat map"""
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        if not compliance_analysis:
            return {}
        
        return self.explainability_system.generate_compliance_heat_map(compliance_analysis)
    
    def _identify_critical_issues(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify critical issues requiring immediate attention"""
        critical_issues = []
        
        # Check for critical risks
        risk_analysis = analysis_result.get("detailed_report", {}).get("risk_analysis", {})
        if risk_analysis:
            top_risks = risk_analysis.get("top_risks", [])
            for risk in top_risks:
                if risk.get("severity") == "CRITICAL":
                    critical_issues.append({
                        "type": "critical_risk",
                        "description": risk.get("description", "Critical risk identified"),
                        "impact": "High financial or operational impact",
                        "urgency": "Immediate"
                    })
        
        # Check for critical compliance gaps
        compliance_analysis = analysis_result.get("detailed_report", {}).get("compliance_analysis", {})
        if compliance_analysis:
            compliance_gaps = compliance_analysis.get("compliance_gaps", [])
            for gap in compliance_gaps:
                if gap.get("severity") == "HIGH":
                    critical_issues.append({
                        "type": "compliance_gap",
                        "description": f"Critical compliance gap in {gap.get('regulation', 'Unknown regulation')}",
                        "impact": "Regulatory non-compliance risk",
                        "urgency": "High"
                    })
        
        return critical_issues
    
    def _generate_next_steps(self, analysis_result: Dict[str, Any]) -> List[str]:
        """Generate next steps for stakeholders"""
        next_steps = []
        
        # Immediate steps
        critical_issues = self._identify_critical_issues(analysis_result)
        if critical_issues:
            next_steps.append("Address critical issues identified in the analysis")
        
        # Risk management steps
        risk_analysis = analysis_result.get("detailed_report", {}).get("risk_analysis", {})
        if risk_analysis:
            next_steps.append("Implement risk mitigation strategies for high-priority risks")
            next_steps.append("Establish risk monitoring and reporting procedures")
        
        # Compliance steps
        compliance_analysis = analysis_result.get("detailed_report", {}).get("compliance_analysis", {})
        if compliance_analysis:
            next_steps.append("Develop compliance remediation plan")
            next_steps.append("Schedule regular compliance reviews")
        
        # General steps
        next_steps.extend([
            "Review and approve recommended changes",
            "Update contract templates based on findings",
            "Train staff on new procedures and requirements",
            "Schedule follow-up analysis in 6 months"
        ])
        
        return next_steps
    
    def _prioritize_risks(self, risk_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prioritize risks by severity and impact"""
        top_risks = risk_analysis.get("top_risks", [])
        
        # Sort by severity and add priority score
        for i, risk in enumerate(top_risks):
            severity_scores = {"CRITICAL": 5, "HIGH": 4, "MEDIUM": 3, "LOW": 2, "MINIMAL": 1}
            risk["priority_score"] = severity_scores.get(risk.get("severity", "MINIMAL"), 1)
            risk["priority_rank"] = i + 1
        
        return top_risks
    
    def _analyze_financial_exposure(self, risk_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze financial exposure risks"""
        top_risks = risk_analysis.get("top_risks", [])
        
        financial_risks = [risk for risk in top_risks if risk.get("risk_type") == "financial_exposure"]
        
        analysis = {
            "total_financial_risks": len(financial_risks),
            "unlimited_exposures": sum(1 for risk in financial_risks if risk.get("financial_exposure", {}).get("unlimited")),
            "high_value_exposures": sum(1 for risk in financial_risks if risk.get("financial_exposure", {}).get("amount")),
            "recommendations": [
                "Implement financial exposure limits",
                "Review coverage adequacy",
                "Consider risk transfer mechanisms"
            ]
        }
        
        return analysis
    
    def _analyze_regulatory_risks(self, risk_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze regulatory risks"""
        top_risks = risk_analysis.get("top_risks", [])
        
        regulatory_risks = [risk for risk in top_risks if risk.get("risk_type") == "regulatory_risk"]
        
        analysis = {
            "total_regulatory_risks": len(regulatory_risks),
            "affected_frameworks": set(),
            "violation_risks": sum(1 for risk in regulatory_risks if risk.get("regulatory_impact", {}).get("violations")),
            "recommendations": [
                "Conduct regulatory compliance review",
                "Update policies to ensure compliance",
                "Implement compliance monitoring"
            ]
        }
        
        for risk in regulatory_risks:
            frameworks = risk.get("regulatory_impact", {}).get("frameworks_affected", [])
            analysis["affected_frameworks"].update(frameworks)
        
        analysis["affected_frameworks"] = list(analysis["affected_frameworks"])
        
        return analysis
    
    def _generate_mitigation_strategies(self, risk_analysis: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate risk mitigation strategies"""
        strategies = {
            "financial_exposure": [
                "Implement policy limits and caps",
                "Use risk transfer mechanisms (reinsurance)",
                "Establish financial reserves",
                "Regular financial exposure reviews"
            ],
            "regulatory_risk": [
                "Regular compliance audits",
                "Staff training on regulations",
                "Legal review of contract terms",
                "Regulatory change monitoring"
            ],
            "operational_risk": [
                "Improve process documentation",
                "Implement quality controls",
                "Staff training and certification",
                "Regular process reviews"
            ],
            "legal_risk": [
                "Legal review of contract terms",
                "Resolve conflicting provisions",
                "Ensure enforceability",
                "Regular legal updates"
            ],
            "reputational_risk": [
                "Implement reputation monitoring",
                "Crisis communication planning",
                "Customer satisfaction programs",
                "Media relations management"
            ]
        }
        
        return strategies
    
    def _generate_risk_monitoring_recommendations(self, risk_analysis: Dict[str, Any]) -> List[str]:
        """Generate risk monitoring recommendations"""
        return [
            "Establish monthly risk review meetings",
            "Implement automated risk monitoring systems",
            "Create risk dashboard for management",
            "Regular risk assessment updates",
            "Stakeholder communication protocols"
        ]
    
    def _prioritize_compliance_gaps(self, compliance_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prioritize compliance gaps"""
        compliance_gaps = compliance_analysis.get("compliance_gaps", [])
        
        # Sort by severity
        severity_scores = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        for gap in compliance_gaps:
            gap["priority_score"] = severity_scores.get(gap.get("severity", "LOW"), 1)
        
        compliance_gaps.sort(key=lambda x: x["priority_score"], reverse=True)
        
        return compliance_gaps
    
    def _generate_remediation_plan(self, compliance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance remediation plan"""
        compliance_gaps = compliance_analysis.get("compliance_gaps", [])
        
        plan = {
            "immediate_actions": [],
            "short_term_actions": [],
            "long_term_actions": [],
            "timeline": {
                "immediate": "0-30 days",
                "short_term": "30-90 days",
                "long_term": "90+ days"
            }
        }
        
        for gap in compliance_gaps:
            severity = gap.get("severity", "LOW")
            if severity == "HIGH":
                plan["immediate_actions"].extend(gap.get("recommendations", []))
            elif severity == "MEDIUM":
                plan["short_term_actions"].extend(gap.get("recommendations", []))
            else:
                plan["long_term_actions"].extend(gap.get("recommendations", []))
        
        return plan
    
    def _generate_compliance_roadmap(self, compliance_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate compliance roadmap"""
        roadmap = [
            {
                "phase": "Assessment",
                "duration": "30 days",
                "activities": [
                    "Complete compliance gap analysis",
                    "Prioritize compliance issues",
                    "Develop remediation plan"
                ]
            },
            {
                "phase": "Remediation",
                "duration": "90 days",
                "activities": [
                    "Address critical compliance gaps",
                    "Update policies and procedures",
                    "Implement compliance controls"
                ]
            },
            {
                "phase": "Monitoring",
                "duration": "Ongoing",
                "activities": [
                    "Regular compliance reviews",
                    "Staff training and awareness",
                    "Continuous improvement"
                ]
            }
        ]
        
        return roadmap
    
    def _assess_clause_quality(self, clause_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Assess clause quality"""
        clause_categories = clause_analysis.get("clause_categories", {})
        
        quality_assessment = {
            "total_clauses": clause_analysis.get("total_clauses", 0),
            "high_quality_clauses": 0,
            "medium_quality_clauses": 0,
            "low_quality_clauses": 0,
            "quality_issues": []
        }
        
        for category, data in clause_categories.items():
            clauses = data.get("clauses", [])
            for clause in clauses:
                confidence = clause.get("confidence", 0)
                if confidence > 0.8:
                    quality_assessment["high_quality_clauses"] += 1
                elif confidence > 0.5:
                    quality_assessment["medium_quality_clauses"] += 1
                else:
                    quality_assessment["low_quality_clauses"] += 1
                    
                    # Identify quality issues
                    if not clause.get("metadata", {}).get("contains_legal_terms"):
                        quality_assessment["quality_issues"].append("Missing legal terminology")
        
        return quality_assessment
    
    def _analyze_missing_clauses(self, clause_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze missing clause types"""
        clause_categories = clause_analysis.get("clause_categories", {})
        
        # Expected clause types for insurance contracts
        expected_clauses = [
            "coverage_terms", "exclusions", "claims_obligations", 
            "premium_adjustments", "policy_limits", "deductibles"
        ]
        
        missing_clauses = []
        for expected in expected_clauses:
            if expected not in clause_categories or clause_categories[expected].get("count", 0) == 0:
                missing_clauses.append(expected)
        
        return {
            "missing_clause_types": missing_clauses,
            "recommendations": [
                f"Add {clause.replace('_', ' ')} clause" for clause in missing_clauses
            ]
        }
    
    def _generate_clause_standardization_recommendations(self, clause_analysis: Dict[str, Any]) -> List[str]:
        """Generate clause standardization recommendations"""
        return [
            "Standardize clause language across all contracts",
            "Create clause templates for common provisions",
            "Implement clause review and approval process",
            "Regular clause library updates",
            "Staff training on clause standards"
        ]
    
    def _save_report(self, report: Dict[str, Any], filename: str):
        """Save report to file"""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, default=str)
        logger.info(f"Report saved to {filepath}")
    
    def generate_all_reports(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate all types of reports"""
        logger.info("Generating all reports...")
        
        reports = {
            "comprehensive_report": self.generate_comprehensive_report(analysis_result),
            "executive_summary": self.generate_executive_summary_report(analysis_result),
            "risk_prioritization": self.generate_risk_prioritization_report(analysis_result),
            "compliance_gap_analysis": self.generate_compliance_gap_report(analysis_result),
            "clause_inventory": self.generate_clause_inventory_report(analysis_result)
        }
        
        # Generate summary of all reports
        summary = {
            "report_generation_summary": {
                "total_reports_generated": len(reports),
                "generated_at": datetime.now().isoformat(),
                "reports": list(reports.keys())
            }
        }
        
        self._save_report(summary, "report_generation_summary.json")
        
        return reports

#!/usr/bin/env python3
"""
Simple PDF Processor - No async, direct processing
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List

from document_processor import DocumentProcessor
from clause_extractor import ClauseExtractor
from risk_analyzer import RiskAnalyzer
from compliance_mapper import ComplianceMapper
from api_key_manager import APIKeyManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleProcessor:
    """Simple PDF processor without async complexity"""
    
    def __init__(self):
        self.pdf_path = "My-Health-Care-Plan1-PW.pdf"
        self.data_dir = Path("processed_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize API key manager
        self.api_manager = APIKeyManager()
        
        # Load existing data
        self.processed_data = self._load_processed_data()
    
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
    
    def process_pdf(self) -> Dict[str, Any]:
        """Process PDF step by step"""
        if self.processed_data and "document_analysis" in self.processed_data:
            logger.info("📄 PDF already processed, using cached data")
            return self.processed_data
        
        logger.info("🔄 Processing PDF step by step...")
        
        # Check if PDF exists
        if not os.path.exists(self.pdf_path):
            logger.error(f"❌ PDF file not found: {self.pdf_path}")
            return {}
        
        try:
            # Step 1: Document Processing
            logger.info("📄 Step 1: Processing document...")
            doc_processor = DocumentProcessor()
            document_data = doc_processor.process_document(self.pdf_path)
            
            # Step 2: Clause Extraction
            logger.info("🔍 Step 2: Extracting clauses...")
            clause_extractor = ClauseExtractor()
            clauses = clause_extractor.extract_clauses(document_data["cleaned_text"])
            clause_inventory = clause_extractor.generate_clause_inventory(clauses)
            
            # Step 3: Risk Analysis
            logger.info("⚠️ Step 3: Analyzing risks...")
            risk_analyzer = RiskAnalyzer()
            risks = risk_analyzer.analyze_risks(clauses, document_data["cleaned_text"])
            risk_report = risk_analyzer.generate_risk_report(risks)
            
            # Step 4: Compliance Mapping
            logger.info("📋 Step 4: Mapping compliance...")
            compliance_mapper = ComplianceMapper()
            compliance_mapping = compliance_mapper.map_clauses_to_regulations(clauses)
            compliance_report = compliance_mapper.generate_compliance_report(compliance_mapping)
            
            # Create comprehensive result
            result = {
                "executive_summary": {
                    "document_info": {
                        "file_name": document_data["file_name"],
                        "file_type": document_data["file_type"],
                        "word_count": document_data["word_count"],
                        "character_count": document_data["character_count"]
                    },
                    "clause_summary": {
                        "total_clauses": clause_inventory.get("total_clauses", 0),
                        "high_confidence_clauses": clause_inventory.get("summary", {}).get("high_confidence_clauses", 0),
                        "clause_categories": len(clause_inventory.get("clause_categories", {}))
                    },
                    "risk_summary": {
                        "total_risks": risk_report.get("summary", {}).get("total_risks", 0),
                        "critical_risks": risk_report.get("summary", {}).get("critical_risks", 0),
                        "high_risks": risk_report.get("summary", {}).get("high_risks", 0),
                        "risk_score": risk_report.get("summary", {}).get("risk_score", 0)
                    },
                    "compliance_summary": {
                        "overall_compliance_score": compliance_report.get("executive_summary", {}).get("overall_compliance_score", 0),
                        "total_gaps": compliance_report.get("executive_summary", {}).get("total_compliance_gaps", 0),
                        "critical_gaps": compliance_report.get("executive_summary", {}).get("critical_gaps", 0)
                    },
                    "key_recommendations": self._extract_recommendations(risk_report, compliance_report)
                },
                "detailed_report": {
                    "document_analysis": document_data,
                    "clause_analysis": clause_inventory,
                    "risk_analysis": risk_report,
                    "compliance_analysis": compliance_report
                },
                "processing_summary": {
                    "total_processing_time": 0,  # We'll calculate this
                    "completed_at": "2025-09-14T00:00:00"
                }
            }
            
            # Save the processed data
            self.processed_data = result
            self._save_processed_data(result)
            
            logger.info("✅ PDF processing completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error processing PDF: {str(e)}")
            return {}
    
    def _extract_recommendations(self, risk_report: Dict[str, Any], compliance_report: Dict[str, Any]) -> List[str]:
        """Extract key recommendations"""
        recommendations = []
        
        # Add risk recommendations
        risk_recommendations = risk_report.get("recommendations", [])
        recommendations.extend(risk_recommendations[:3])
        
        # Add compliance recommendations
        compliance_recommendations = compliance_report.get("top_recommendations", [])
        recommendations.extend(compliance_recommendations[:3])
        
        # Remove duplicates and return top 5
        unique_recommendations = list(dict.fromkeys(recommendations))
        return unique_recommendations[:5]
    
    def get_contract_summary(self) -> str:
        """Get contract summary"""
        if not self.processed_data:
            return "No contract data available."
        
        exec_summary = self.processed_data.get("executive_summary", {})
        
        summary = f"""
📋 **Contract Analysis Summary**

**Document**: {exec_summary.get('document_info', {}).get('file_name', 'Unknown')}
**Type**: {exec_summary.get('document_info', {}).get('file_type', 'Unknown')}
**Word Count**: {exec_summary.get('document_info', {}).get('word_count', 0)}

**Key Findings:**
• **Total Clauses**: {exec_summary.get('clause_summary', {}).get('total_clauses', 0)}
• **Critical Risks**: {exec_summary.get('risk_summary', {}).get('critical_risks', 0)}
• **High Risks**: {exec_summary.get('risk_summary', {}).get('high_risks', 0)}
• **Compliance Gaps**: {exec_summary.get('compliance_summary', {}).get('total_gaps', 0)}
• **Risk Score**: {exec_summary.get('risk_summary', {}).get('risk_score', 0):.1f}%

**Top Recommendations:**
"""
        
        recommendations = exec_summary.get("key_recommendations", [])
        for i, rec in enumerate(recommendations, 1):
            summary += f"{i}. {rec}\n"
        
        return summary
    
    def search_clauses(self, query: str) -> List[Dict[str, Any]]:
        """Search clauses"""
        if not self.processed_data:
            return []
        
        results = []
        detailed_report = self.processed_data.get("detailed_report", {})
        clause_analysis = detailed_report.get("clause_analysis", {})
        
        if clause_analysis:
            clause_categories = clause_analysis.get("clause_categories", {})
            query_lower = query.lower()
            
            for category, data in clause_categories.items():
                for clause in data.get("clauses", []):
                    clause_text = clause.get("text", "").lower()
                    if query_lower in clause_text or query_lower in category.lower():
                        results.append({
                            "category": category,
                            "text": clause.get("text", ""),
                            "confidence": clause.get("confidence", 0)
                        })
        
        return results[:10]
    
    def get_risks(self) -> List[Dict[str, Any]]:
        """Get risk analysis"""
        if not self.processed_data:
            return []
        
        detailed_report = self.processed_data.get("detailed_report", {})
        risk_analysis = detailed_report.get("risk_analysis", {})
        return risk_analysis.get("top_risks", [])
    
    def get_compliance(self) -> List[Dict[str, Any]]:
        """Get compliance status"""
        if not self.processed_data:
            return []
        
        detailed_report = self.processed_data.get("detailed_report", {})
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        regulation_summary = compliance_analysis.get("regulation_summary", {})
        
        results = []
        for reg, data in regulation_summary.items():
            results.append({
                "regulation": reg,
                "name": data.get("regulation_name", ""),
                "status": data.get("overall_status", ""),
                "score": data.get("compliance_score", 0)
            })
        
        return results

def main():
    """Main function"""
    print("🚀 Simple PDF Processor")
    print("=" * 30)
    
    processor = SimpleProcessor()
    result = processor.process_pdf()
    
    if result:
        print("✅ PDF processed successfully!")
        print(processor.get_contract_summary())
    else:
        print("❌ Failed to process PDF")

if __name__ == "__main__":
    main()

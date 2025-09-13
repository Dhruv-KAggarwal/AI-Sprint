#!/usr/bin/env python3
"""
Automatic PDF Processing and Chatbot System
Processes My-Health-Care-Plan1-PW.pdf automatically and creates a chatbot interface
"""

import os
import json
import pickle
from datetime import datetime
from typing import Dict, Any, List
import logging
from pathlib import Path

from document_processor import DocumentProcessor
from clause_extractor import ClauseExtractor
from risk_analyzer import RiskAnalyzer
from compliance_mapper import ComplianceMapper
from multi_agent_system import MultiAgentSystem
from api_key_manager import APIKeyManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoProcessor:
    """Automatically processes PDF and creates chatbot interface"""
    
    def __init__(self):
        self.pdf_path = "My-Health-Care-Plan1-PW.pdf"
        self.data_dir = Path("processed_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize API key manager for efficient usage
        self.api_manager = APIKeyManager()
        
        # Check if data already exists
        self.processed_data = self._load_processed_data()
        
    def _load_processed_data(self) -> Dict[str, Any]:
        """Load previously processed data if available"""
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
        """Save processed data for future use"""
        data_file = self.data_dir / "contract_data.json"
        try:
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info("✅ Saved processed data")
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def process_pdf_automatically(self) -> Dict[str, Any]:
        """Automatically process the PDF if not already done"""
        if self.processed_data and "document_analysis" in self.processed_data:
            logger.info("📄 PDF already processed, using cached data")
            return self.processed_data
        
        logger.info("🔄 Processing PDF automatically...")
        
        # Check if PDF exists
        if not os.path.exists(self.pdf_path):
            logger.error(f"❌ PDF file not found: {self.pdf_path}")
            return {}
        
        try:
            import asyncio
            
            # Initialize multi-agent system
            multi_agent = MultiAgentSystem()
            
            # Process the PDF with async
            result = asyncio.run(multi_agent.analyze_contract(self.pdf_path))
            
            if "error" in result:
                logger.error(f"❌ Processing failed: {result['error']}")
                return {}
            
            # Save the processed data
            self.processed_data = result
            self._save_processed_data(result)
            
            logger.info("✅ PDF processing completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error processing PDF: {str(e)}")
            return {}
    
    def create_knowledge_base(self) -> Dict[str, Any]:
        """Create a searchable knowledge base from processed data"""
        if not self.processed_data:
            logger.error("❌ No processed data available")
            return {}
        
        knowledge_base = {
            "document_info": self.processed_data.get("executive_summary", {}).get("document_info", {}),
            "clauses": [],
            "risks": [],
            "compliance_info": [],
            "key_findings": [],
            "processed_at": datetime.now().isoformat()
        }
        
        # Extract clauses
        detailed_report = self.processed_data.get("detailed_report", {})
        clause_analysis = detailed_report.get("clause_analysis", {})
        
        if clause_analysis:
            clause_categories = clause_analysis.get("clause_categories", {})
            for category, data in clause_categories.items():
                for clause in data.get("clauses", []):
                    knowledge_base["clauses"].append({
                        "type": category,
                        "text": clause.get("text", ""),
                        "confidence": clause.get("confidence", 0),
                        "metadata": clause.get("metadata", {})
                    })
        
        # Extract risks
        risk_analysis = detailed_report.get("risk_analysis", {})
        if risk_analysis:
            top_risks = risk_analysis.get("top_risks", [])
            for risk in top_risks:
                knowledge_base["risks"].append({
                    "type": risk.get("risk_type", ""),
                    "severity": risk.get("severity", ""),
                    "description": risk.get("description", ""),
                    "recommendations": risk.get("recommendations", [])
                })
        
        # Extract compliance info
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        if compliance_analysis:
            regulation_summary = compliance_analysis.get("regulation_summary", {})
            for regulation, data in regulation_summary.items():
                knowledge_base["compliance_info"].append({
                    "regulation": regulation,
                    "name": data.get("regulation_name", ""),
                    "status": data.get("overall_status", ""),
                    "score": data.get("compliance_score", 0)
                })
        
        # Extract key findings
        exec_summary = self.processed_data.get("executive_summary", {})
        if exec_summary:
            knowledge_base["key_findings"] = exec_summary.get("key_recommendations", [])
        
        # Save knowledge base
        kb_file = self.data_dir / "knowledge_base.json"
        with open(kb_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, indent=2, default=str)
        
        logger.info("✅ Knowledge base created successfully")
        return knowledge_base
    
    def get_contract_summary(self) -> str:
        """Get a comprehensive summary of the contract"""
        if not self.processed_data:
            return "No contract data available. Please process the PDF first."
        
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
        for i, rec in enumerate(recommendations[:5], 1):
            summary += f"{i}. {rec}\n"
        
        return summary
    
    def search_clauses(self, query: str) -> List[Dict[str, Any]]:
        """Search for clauses matching the query"""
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
                            "confidence": clause.get("confidence", 0),
                            "relevance": clause_text.count(query_lower)
                        })
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results[:10]  # Return top 10 results
    
    def get_risk_analysis(self, risk_type: str = None) -> List[Dict[str, Any]]:
        """Get risk analysis, optionally filtered by risk type"""
        if not self.processed_data:
            return []
        
        detailed_report = self.processed_data.get("detailed_report", {})
        risk_analysis = detailed_report.get("risk_analysis", {})
        top_risks = risk_analysis.get("top_risks", [])
        
        if risk_type:
            return [risk for risk in top_risks if risk.get("risk_type", "").lower() == risk_type.lower()]
        
        return top_risks
    
    def get_compliance_status(self, regulation: str = None) -> List[Dict[str, Any]]:
        """Get compliance status, optionally filtered by regulation"""
        if not self.processed_data:
            return []
        
        detailed_report = self.processed_data.get("detailed_report", {})
        compliance_analysis = detailed_report.get("compliance_analysis", {})
        regulation_summary = compliance_analysis.get("regulation_summary", {})
        
        results = []
        for reg, data in regulation_summary.items():
            if not regulation or reg.lower() == regulation.lower():
                results.append({
                    "regulation": reg,
                    "name": data.get("regulation_name", ""),
                    "status": data.get("overall_status", ""),
                    "score": data.get("compliance_score", 0),
                    "clauses_analyzed": data.get("total_clauses", 0)
                })
        
        return results

def main():
    """Main function to process PDF and create chatbot interface"""
    print("🚀 Auto PDF Processor & Chatbot System")
    print("=" * 50)
    
    # Initialize processor
    processor = AutoProcessor()
    
    # Process PDF automatically
    print("📄 Processing My-Health-Care-Plan1-PW.pdf...")
    result = processor.process_pdf_automatically()
    
    if not result:
        print("❌ Failed to process PDF")
        return
    
    print("✅ PDF processed successfully!")
    
    # Create knowledge base
    print("🧠 Creating knowledge base...")
    kb = processor.create_knowledge_base()
    
    if kb:
        print("✅ Knowledge base created!")
        print(f"📊 Found {len(kb['clauses'])} clauses, {len(kb['risks'])} risks, {len(kb['compliance_info'])} compliance items")
    
    # Show summary
    print("\n📋 Contract Summary:")
    print(processor.get_contract_summary())
    
    print("\n🎉 System ready! You can now ask questions about the contract.")
    print("Use the chatbot interface to query the processed data.")

if __name__ == "__main__":
    main()

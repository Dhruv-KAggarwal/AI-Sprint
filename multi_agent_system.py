import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from dataclasses import dataclass
from enum import Enum

from document_processor import DocumentProcessor
from clause_extractor import ClauseExtractor
from risk_analyzer import RiskAnalyzer
from compliance_mapper import ComplianceMapper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentStatus(Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"

@dataclass
class AgentResult:
    agent_name: str
    status: AgentStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None

class DocumentIngestionAgent:
    """Agent responsible for document ingestion and preprocessing"""
    
    def __init__(self):
        self.name = "DocumentIngestionAgent"
        self.processor = DocumentProcessor()
        self.status = AgentStatus.IDLE
    
    async def process(self, file_path: str) -> AgentResult:
        """Process document ingestion"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info(f"DocumentIngestionAgent: Processing {file_path}")
            
            # Process the document
            document_data = self.processor.process_document(file_path)
            
            # Split into sections
            sections = self.processor.split_into_sections(document_data["cleaned_text"])
            document_data["sections"] = sections
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.COMPLETED,
                result=document_data,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"DocumentIngestionAgent: Completed in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in document ingestion: {str(e)}"
            logger.error(error_msg)
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                error=error_msg,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.ERROR
            return result

class ClauseExtractionAgent:
    """Agent responsible for clause extraction and categorization"""
    
    def __init__(self, api_key: str = None):
        self.name = "ClauseExtractionAgent"
        self.extractor = ClauseExtractor(api_key)
        self.status = AgentStatus.IDLE
    
    async def process(self, document_data: Dict[str, Any]) -> AgentResult:
        """Process clause extraction"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info("ClauseExtractionAgent: Starting clause extraction")
            
            # Extract clauses from document text
            clauses = self.extractor.extract_clauses(document_data["cleaned_text"])
            
            # Generate clause inventory
            clause_inventory = self.extractor.generate_clause_inventory(clauses)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.COMPLETED,
                result={
                    "clauses": clauses,
                    "clause_inventory": clause_inventory
                },
                processing_time=processing_time
            )
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"ClauseExtractionAgent: Extracted {len(clauses)} clauses in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in clause extraction: {str(e)}"
            logger.error(error_msg)
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                error=error_msg,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.ERROR
            return result

class RiskAnalysisAgent:
    """Agent responsible for risk analysis and prioritization"""
    
    def __init__(self, api_key: str = None):
        self.name = "RiskAnalysisAgent"
        self.analyzer = RiskAnalyzer(api_key)
        self.status = AgentStatus.IDLE
    
    async def process(self, document_data: Dict[str, Any], clauses: List[Dict[str, Any]]) -> AgentResult:
        """Process risk analysis"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info("RiskAnalysisAgent: Starting risk analysis")
            
            # Analyze risks
            risks = self.analyzer.analyze_risks(clauses, document_data["cleaned_text"])
            
            # Generate risk report
            risk_report = self.analyzer.generate_risk_report(risks)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.COMPLETED,
                result={
                    "risks": risks,
                    "risk_report": risk_report
                },
                processing_time=processing_time
            )
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"RiskAnalysisAgent: Analyzed {len(risks)} risks in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in risk analysis: {str(e)}"
            logger.error(error_msg)
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                error=error_msg,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.ERROR
            return result

class ComplianceMappingAgent:
    """Agent responsible for compliance mapping and analysis"""
    
    def __init__(self, api_key: str = None):
        self.name = "ComplianceMappingAgent"
        self.mapper = ComplianceMapper(api_key)
        self.status = AgentStatus.IDLE
    
    async def process(self, clauses: List[Dict[str, Any]]) -> AgentResult:
        """Process compliance mapping"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info("ComplianceMappingAgent: Starting compliance mapping")
            
            # Map clauses to regulations
            compliance_mapping = self.mapper.map_clauses_to_regulations(clauses)
            
            # Generate compliance report
            compliance_report = self.mapper.generate_compliance_report(compliance_mapping)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.COMPLETED,
                result={
                    "compliance_mapping": compliance_mapping,
                    "compliance_report": compliance_report
                },
                processing_time=processing_time
            )
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"ComplianceMappingAgent: Completed compliance mapping in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in compliance mapping: {str(e)}"
            logger.error(error_msg)
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                error=error_msg,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.ERROR
            return result

class ReportGenerationAgent:
    """Agent responsible for generating comprehensive reports"""
    
    def __init__(self):
        self.name = "ReportGenerationAgent"
        self.status = AgentStatus.IDLE
    
    async def process(self, 
                     document_data: Dict[str, Any],
                     clause_result: AgentResult,
                     risk_result: AgentResult,
                     compliance_result: AgentResult) -> AgentResult:
        """Generate comprehensive report"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info("ReportGenerationAgent: Generating comprehensive report")
            
            # Extract data from agent results
            clause_inventory = clause_result.result["clause_inventory"] if clause_result.status == AgentStatus.COMPLETED else {}
            risk_report = risk_result.result["risk_report"] if risk_result.status == AgentStatus.COMPLETED else {}
            compliance_report = compliance_result.result["compliance_report"] if compliance_result.status == AgentStatus.COMPLETED else {}
            
            # Generate executive summary
            executive_summary = self._generate_executive_summary(
                document_data, clause_inventory, risk_report, compliance_report
            )
            
            # Generate detailed report
            detailed_report = self._generate_detailed_report(
                document_data, clause_inventory, risk_report, compliance_report
            )
            
            # Generate compliance heat map
            compliance_heat_map = self._generate_compliance_heat_map(compliance_report)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.COMPLETED,
                result={
                    "executive_summary": executive_summary,
                    "detailed_report": detailed_report,
                    "compliance_heat_map": compliance_heat_map,
                    "agent_results": {
                        "document_ingestion": {"status": "completed", "processing_time": 0},
                        "clause_extraction": {"status": clause_result.status.value, "processing_time": clause_result.processing_time},
                        "risk_analysis": {"status": risk_result.status.value, "processing_time": risk_result.processing_time},
                        "compliance_mapping": {"status": compliance_result.status.value, "processing_time": compliance_result.processing_time}
                    }
                },
                processing_time=processing_time
            )
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"ReportGenerationAgent: Generated comprehensive report in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in report generation: {str(e)}"
            logger.error(error_msg)
            
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                error=error_msg,
                processing_time=processing_time
            )
            
            self.status = AgentStatus.ERROR
            return result
    
    def _generate_executive_summary(self, document_data: Dict[str, Any], 
                                  clause_inventory: Dict[str, Any],
                                  risk_report: Dict[str, Any],
                                  compliance_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate executive summary"""
        return {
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
            "key_recommendations": self._extract_key_recommendations(risk_report, compliance_report),
            "generated_at": datetime.now().isoformat()
        }
    
    def _generate_detailed_report(self, document_data: Dict[str, Any],
                                clause_inventory: Dict[str, Any],
                                risk_report: Dict[str, Any],
                                compliance_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed report"""
        return {
            "document_analysis": document_data,
            "clause_analysis": clause_inventory,
            "risk_analysis": risk_report,
            "compliance_analysis": compliance_report,
            "generated_at": datetime.now().isoformat()
        }
    
    def _generate_compliance_heat_map(self, compliance_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance heat map data"""
        return compliance_report.get("compliance_heat_map", {})
    
    def _extract_key_recommendations(self, risk_report: Dict[str, Any], 
                                   compliance_report: Dict[str, Any]) -> List[str]:
        """Extract key recommendations from reports"""
        recommendations = []
        
        # Add risk recommendations
        risk_recommendations = risk_report.get("recommendations", [])
        recommendations.extend(risk_recommendations[:5])  # Top 5 risk recommendations
        
        # Add compliance recommendations
        compliance_recommendations = compliance_report.get("top_recommendations", [])
        recommendations.extend(compliance_recommendations[:5])  # Top 5 compliance recommendations
        
        # Remove duplicates and return top 10
        unique_recommendations = list(dict.fromkeys(recommendations))
        return unique_recommendations[:10]

class MultiAgentSystem:
    """Orchestrates multiple agents for comprehensive contract analysis"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        
        # Initialize API key manager for load distribution
        from api_key_manager import APIKeyManager
        self.api_key_manager = APIKeyManager()
        
        # Initialize agents with distributed API keys
        self.agents = {
            "document_ingestion": DocumentIngestionAgent(),
            "clause_extraction": ClauseExtractionAgent(api_key),  # Uses API_KEY_1
            "risk_analysis": RiskAnalysisAgent(api_key),          # Uses API_KEY_2
            "compliance_mapping": ComplianceMappingAgent(api_key), # Uses API_KEY_3
            "report_generation": ReportGenerationAgent()
        }
        self.status = AgentStatus.IDLE
    
    async def analyze_contract(self, file_path: str) -> Dict[str, Any]:
        """Orchestrate complete contract analysis"""
        start_time = datetime.now()
        self.status = AgentStatus.PROCESSING
        
        try:
            logger.info(f"MultiAgentSystem: Starting contract analysis for {file_path}")
            
            # Step 1: Document Ingestion
            doc_result = await self.agents["document_ingestion"].process(file_path)
            if doc_result.status != AgentStatus.COMPLETED:
                raise Exception(f"Document ingestion failed: {doc_result.error}")
            
            document_data = doc_result.result
            
            # Step 2: Clause Extraction
            clause_result = await self.agents["clause_extraction"].process(document_data)
            if clause_result.status != AgentStatus.COMPLETED:
                raise Exception(f"Clause extraction failed: {clause_result.error}")
            
            clauses = clause_result.result["clauses"]
            
            # Step 3: Risk Analysis (can run in parallel with compliance mapping)
            risk_result = await self.agents["risk_analysis"].process(document_data, clauses)
            
            # Step 4: Compliance Mapping (can run in parallel with risk analysis)
            compliance_result = await self.agents["compliance_mapping"].process(clauses)
            
            # Step 5: Report Generation
            report_result = await self.agents["report_generation"].process(
                document_data, clause_result, risk_result, compliance_result
            )
            
            if report_result.status != AgentStatus.COMPLETED:
                raise Exception(f"Report generation failed: {report_result.error}")
            
            total_processing_time = (datetime.now() - start_time).total_seconds()
            
            # Add processing summary
            final_result = report_result.result
            final_result["processing_summary"] = {
                "total_processing_time": total_processing_time,
                "document_ingestion_time": doc_result.processing_time,
                "clause_extraction_time": clause_result.processing_time,
                "risk_analysis_time": risk_result.processing_time,
                "compliance_mapping_time": compliance_result.processing_time,
                "report_generation_time": report_result.processing_time,
                "completed_at": datetime.now().isoformat()
            }
            
            self.status = AgentStatus.COMPLETED
            logger.info(f"MultiAgentSystem: Completed contract analysis in {total_processing_time:.2f}s")
            
            return final_result
            
        except Exception as e:
            total_processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Error in contract analysis: {str(e)}"
            logger.error(error_msg)
            
            self.status = AgentStatus.ERROR
            
            return {
                "error": error_msg,
                "processing_time": total_processing_time,
                "status": "error",
                "completed_at": datetime.now().isoformat()
            }
    
    def get_agent_status(self) -> Dict[str, str]:
        """Get status of all agents"""
        return {name: agent.status.value for name, agent in self.agents.items()}
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        return {
            "system_status": self.status.value,
            "agent_statuses": self.get_agent_status(),
            "timestamp": datetime.now().isoformat()
        }

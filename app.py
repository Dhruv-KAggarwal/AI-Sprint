import streamlit as st
import asyncio
import json
import os
import tempfile
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, Any
import logging

from multi_agent_system import MultiAgentSystem
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="AI-Powered Contract Compliance & Risk Prioritization System",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .risk-critical {
        background-color: #ffebee;
        border-left-color: #f44336;
    }
    .risk-high {
        background-color: #fff3e0;
        border-left-color: #ff9800;
    }
    .risk-medium {
        background-color: #fffde7;
        border-left-color: #ffc107;
    }
    .risk-low {
        background-color: #e8f5e8;
        border-left-color: #4caf50;
    }
    .compliance-aligned {
        background-color: #e8f5e8;
        border-left-color: #4caf50;
    }
    .compliance-partial {
        background-color: #fffde7;
        border-left-color: #ffc107;
    }
    .compliance-gap {
        background-color: #fff3e0;
        border-left-color: #ff9800;
    }
    .compliance-non-compliant {
        background-color: #ffebee;
        border-left-color: #f44336;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'processing_status' not in st.session_state:
        st.session_state.processing_status = "idle"
    if 'api_key' not in st.session_state:
        st.session_state.api_key = None

def display_header():
    """Display application header"""
    st.markdown('<h1 class="main-header">📋 AI-Powered Contract Compliance & Risk Prioritization System</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Analyze insurance contracts for compliance, risks, and regulatory alignment
        </p>
    </div>
    """, unsafe_allow_html=True)

def display_sidebar():
    """Display sidebar with configuration options"""
    st.sidebar.title("⚙️ Configuration")
    
    # Multiple API Keys input
    st.sidebar.markdown("### 🔑 API Keys Configuration")
    
    api_key_1 = st.sidebar.text_input(
        "Gemini API Key 1 (Clause Extraction)",
        type="password",
        help="Primary API key for clause extraction and categorization"
    )
    
    api_key_2 = st.sidebar.text_input(
        "Gemini API Key 2 (Risk Analysis)",
        type="password",
        help="Secondary API key for risk analysis and prioritization"
    )
    
    api_key_3 = st.sidebar.text_input(
        "Gemini API Key 3 (Compliance Mapping)",
        type="password",
        help="Tertiary API key for compliance mapping and analysis"
    )
    
    # Fallback single key
    fallback_key = st.sidebar.text_input(
        "Fallback API Key (Optional)",
        type="password",
        help="Fallback API key if others are not available"
    )
    
    # Store API keys in session state
    api_keys = {
        "GEMINI_API_KEY_1": api_key_1,
        "GEMINI_API_KEY_2": api_key_2,
        "GEMINI_API_KEY_3": api_key_3,
        "GEMINI_API_KEY": fallback_key
    }
    
    # Filter out empty keys
    valid_keys = {k: v for k, v in api_keys.items() if v}
    
    if valid_keys:
        st.session_state.api_keys = valid_keys
        st.sidebar.success(f"✅ {len(valid_keys)} API Key(s) configured")
        
        # Show API key usage distribution
        st.sidebar.markdown("### 📊 API Key Distribution")
        if api_key_1:
            st.sidebar.info("🔍 Key 1: Clause Extraction")
        if api_key_2:
            st.sidebar.info("⚠️ Key 2: Risk Analysis")
        if api_key_3:
            st.sidebar.info("📋 Key 3: Compliance Mapping")
        if fallback_key:
            st.sidebar.info("🔄 Fallback: General Use")
    else:
        st.sidebar.warning("⚠️ At least one API Key required for full functionality")
    
    # Analysis options
    st.sidebar.markdown("### 📊 Analysis Options")
    
    include_ai_analysis = st.sidebar.checkbox(
        "Enable AI Analysis",
        value=True,
        help="Use AI for enhanced clause extraction and risk analysis"
    )
    
    include_compliance_mapping = st.sidebar.checkbox(
        "Include Compliance Mapping",
        value=True,
        help="Map clauses to insurance regulations (IRDAI, GDPR, HIPAA, etc.)"
    )
    
    include_risk_analysis = st.sidebar.checkbox(
        "Include Risk Analysis",
        value=True,
        help="Analyze and prioritize risks in the contract"
    )
    
    # File upload limits
    st.sidebar.markdown("### 📁 File Upload")
    st.sidebar.info("""
    **Supported formats:**
    - PDF documents
    - DOCX files
    - TXT files
    
    **Maximum file size:** 10MB
    """)

def display_file_upload():
    """Display file upload section"""
    st.markdown('<h2 class="section-header">📁 Upload Contract Document</h2>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose a contract file",
        type=['pdf', 'docx', 'txt'],
        help="Upload an insurance contract, policy, or endorsement form for analysis"
    )
    
    if uploaded_file is not None:
        # Display file information
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("File Name", uploaded_file.name)
        
        with col2:
            st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
        
        with col3:
            st.metric("File Type", uploaded_file.name.split('.')[-1].upper())
        
        # Analyze button
        if st.button("🔍 Analyze Contract", type="primary", use_container_width=True):
            if not hasattr(st.session_state, 'api_keys') or not st.session_state.api_keys:
                st.error("⚠️ Please enter at least one Gemini API key in the sidebar to enable AI analysis.")
                return
            
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_file_path = tmp_file.name
            
            try:
                # Update processing status
                st.session_state.processing_status = "processing"
                
                # Set environment variables for API keys
                for key_name, key_value in st.session_state.api_keys.items():
                    os.environ[key_name] = key_value
                
                # Show progress
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Initialize multi-agent system (will use distributed API keys)
                multi_agent = MultiAgentSystem()
                
                # Run analysis
                status_text.text("🔄 Initializing analysis agents...")
                progress_bar.progress(10)
                
                status_text.text("📄 Processing document...")
                progress_bar.progress(25)
                
                status_text.text("🔍 Extracting clauses...")
                progress_bar.progress(50)
                
                status_text.text("⚠️ Analyzing risks...")
                progress_bar.progress(75)
                
                status_text.text("📋 Mapping compliance...")
                progress_bar.progress(90)
                
                # Run the analysis
                result = asyncio.run(multi_agent.analyze_contract(tmp_file_path))
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis completed!")
                
                # Store result
                st.session_state.analysis_result = result
                st.session_state.processing_status = "completed"
                
                # Clean up temporary file
                os.unlink(tmp_file_path)
                
                # Refresh the page to show results
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.session_state.processing_status = "error"
                
                # Clean up temporary file
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)

def display_executive_summary(result: Dict[str, Any]):
    """Display executive summary"""
    st.markdown('<h2 class="section-header">📊 Executive Summary</h2>', unsafe_allow_html=True)
    
    summary = result.get("executive_summary", {})
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Clauses",
            summary.get("clause_summary", {}).get("total_clauses", 0)
        )
    
    with col2:
        st.metric(
            "Critical Risks",
            summary.get("risk_summary", {}).get("critical_risks", 0)
        )
    
    with col3:
        st.metric(
            "Compliance Gaps",
            summary.get("compliance_summary", {}).get("total_gaps", 0)
        )
    
    with col4:
        risk_score = summary.get("risk_summary", {}).get("risk_score", 0)
        st.metric(
            "Risk Score",
            f"{risk_score:.1f}%"
        )
    
    # Key recommendations
    st.markdown("### 🎯 Key Recommendations")
    recommendations = summary.get("key_recommendations", [])
    
    if recommendations:
        for i, rec in enumerate(recommendations[:5], 1):
            st.markdown(f"{i}. {rec}")
    else:
        st.info("No specific recommendations generated.")

def display_risk_analysis(result: Dict[str, Any]):
    """Display risk analysis results"""
    st.markdown('<h2 class="section-header">⚠️ Risk Analysis</h2>', unsafe_allow_html=True)
    
    risk_report = result.get("detailed_report", {}).get("risk_analysis", {})
    
    if not risk_report:
        st.warning("No risk analysis data available.")
        return
    
    # Risk summary
    risk_summary = risk_report.get("summary", {})
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Risks", risk_summary.get("total_risks", 0))
    
    with col2:
        critical_risks = risk_summary.get("critical_risks", 0)
        st.metric("Critical", critical_risks, delta=None if critical_risks == 0 else f"+{critical_risks}")
    
    with col3:
        high_risks = risk_summary.get("high_risks", 0)
        st.metric("High", high_risks, delta=None if high_risks == 0 else f"+{high_risks}")
    
    with col4:
        unlimited_exposures = risk_summary.get("unlimited_financial_exposures", 0)
        st.metric("Unlimited Exposures", unlimited_exposures)
    
    with col5:
        risk_score = risk_summary.get("risk_score", 0)
        st.metric("Risk Score", f"{risk_score:.1f}%")
    
    # Risk distribution chart
    risk_distribution = risk_report.get("risk_distribution", {})
    if risk_distribution:
        st.markdown("### 📈 Risk Distribution")
        
        risk_types = list(risk_distribution.keys())
        risk_counts = list(risk_distribution.values())
        
        fig = px.pie(
            values=risk_counts,
            names=risk_types,
            title="Risk Types Distribution",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Top risks
    top_risks = risk_report.get("top_risks", [])
    if top_risks:
        st.markdown("### 🚨 Top Priority Risks")
        
        for i, risk in enumerate(top_risks[:10], 1):
            severity = risk.get("severity", "UNKNOWN")
            risk_class = f"risk-{severity.lower()}"
            
            st.markdown(f"""
            <div class="metric-card {risk_class}">
                <strong>{i}. {risk.get('description', 'Risk identified')}</strong><br>
                <small>Type: {risk.get('risk_type', 'Unknown')} | Severity: {severity}</small>
            </div>
            """, unsafe_allow_html=True)

def display_compliance_analysis(result: Dict[str, Any]):
    """Display compliance analysis results"""
    st.markdown('<h2 class="section-header">📋 Compliance Analysis</h2>', unsafe_allow_html=True)
    
    compliance_report = result.get("detailed_report", {}).get("compliance_analysis", {})
    
    if not compliance_report:
        st.warning("No compliance analysis data available.")
        return
    
    # Compliance summary
    exec_summary = compliance_report.get("executive_summary", {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        overall_score = exec_summary.get("overall_compliance_score", 0)
        st.metric("Overall Compliance Score", f"{overall_score:.1f}")
    
    with col2:
        total_gaps = exec_summary.get("total_compliance_gaps", 0)
        st.metric("Compliance Gaps", total_gaps)
    
    with col3:
        critical_gaps = exec_summary.get("critical_gaps", 0)
        st.metric("Critical Gaps", critical_gaps)
    
    with col4:
        clauses_analyzed = exec_summary.get("total_clauses_analyzed", 0)
        st.metric("Clauses Analyzed", clauses_analyzed)
    
    # Regulation summary
    regulation_summary = compliance_report.get("regulation_summary", {})
    if regulation_summary:
        st.markdown("### 🏛️ Regulation Compliance Status")
        
        for regulation, reg_data in regulation_summary.items():
            status = reg_data.get("overall_status", "UNKNOWN")
            compliance_class = f"compliance-{status.lower().replace('_', '-')}"
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"**{reg_data.get('regulation_name', regulation)}**")
            
            with col2:
                st.markdown(f"Status: **{status}**")
            
            with col3:
                score = reg_data.get("compliance_score", 0)
                st.markdown(f"Score: **{score:.1f}**")
    
    # Compliance gaps
    compliance_gaps = compliance_report.get("compliance_gaps", [])
    if compliance_gaps:
        st.markdown("### ⚠️ Compliance Gaps")
        
        for gap in compliance_gaps[:10]:
            severity = gap.get("severity", "UNKNOWN")
            gap_class = f"compliance-{severity.lower()}"
            
            st.markdown(f"""
            <div class="metric-card {gap_class}">
                <strong>{gap.get('regulation_name', 'Unknown Regulation')}</strong><br>
                <small>Category: {gap.get('category', 'Unknown')} | Severity: {severity}</small><br>
                <small>Missing: {', '.join(gap.get('missing_requirements', [])[:3])}</small>
            </div>
            """, unsafe_allow_html=True)

def display_clause_analysis(result: Dict[str, Any]):
    """Display clause analysis results"""
    st.markdown('<h2 class="section-header">📝 Clause Analysis</h2>', unsafe_allow_html=True)
    
    clause_inventory = result.get("detailed_report", {}).get("clause_analysis", {})
    
    if not clause_inventory:
        st.warning("No clause analysis data available.")
        return
    
    # Clause summary
    clause_summary = clause_inventory.get("summary", {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Clauses", clause_inventory.get("total_clauses", 0))
    
    with col2:
        high_confidence = clause_summary.get("high_confidence_clauses", 0)
        st.metric("High Confidence", high_confidence)
    
    with col3:
        categories = clause_summary.get("clause_categories", 0)
        st.metric("Categories", categories)
    
    # Clause categories
    clause_categories = clause_inventory.get("clause_categories", {})
    if clause_categories:
        st.markdown("### 📊 Clause Categories")
        
        # Create DataFrame for visualization
        category_data = []
        for category, data in clause_categories.items():
            category_data.append({
                "Category": category.replace("_", " ").title(),
                "Count": data.get("count", 0),
                "Avg Confidence": data.get("avg_confidence", 0)
            })
        
        if category_data:
            df = pd.DataFrame(category_data)
            
            # Bar chart
            fig = px.bar(
                df,
                x="Category",
                y="Count",
                title="Clause Categories Distribution",
                color="Avg Confidence",
                color_continuous_scale="Viridis"
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Table
            st.markdown("### 📋 Detailed Clause Categories")
            st.dataframe(df, use_container_width=True)

def display_processing_summary(result: Dict[str, Any]):
    """Display processing summary"""
    st.markdown('<h2 class="section-header">⏱️ Processing Summary</h2>', unsafe_allow_html=True)
    
    processing_summary = result.get("processing_summary", {})
    
    if not processing_summary:
        st.warning("No processing summary available.")
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_time = processing_summary.get("total_processing_time", 0)
        st.metric("Total Processing Time", f"{total_time:.2f}s")
    
    with col2:
        completed_at = processing_summary.get("completed_at", "Unknown")
        st.metric("Completed At", completed_at.split("T")[0] if "T" in completed_at else completed_at)
    
    with col3:
        st.metric("Status", "✅ Completed")
    
    # Agent processing times
    agent_results = result.get("agent_results", {})
    if agent_results:
        st.markdown("### 🤖 Agent Processing Times")
        
        agent_data = []
        for agent, data in agent_results.items():
            agent_data.append({
                "Agent": agent.replace("_", " ").title(),
                "Status": data.get("status", "Unknown"),
                "Processing Time": f"{data.get('processing_time', 0):.2f}s"
            })
        
        df = pd.DataFrame(agent_data)
        st.dataframe(df, use_container_width=True)

def display_download_section(result: Dict[str, Any]):
    """Display download section for reports"""
    st.markdown('<h2 class="section-header">💾 Download Reports</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Download full report as JSON
        json_data = json.dumps(result, indent=2, default=str)
        st.download_button(
            label="📄 Download Full Report (JSON)",
            data=json_data,
            file_name=f"contract_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col2:
        # Download executive summary
        exec_summary = result.get("executive_summary", {})
        summary_text = f"""
# Contract Analysis Executive Summary

## Document Information
- File: {exec_summary.get('document_info', {}).get('file_name', 'Unknown')}
- Type: {exec_summary.get('document_info', {}).get('file_type', 'Unknown')}
- Word Count: {exec_summary.get('document_info', {}).get('word_count', 0)}

## Key Findings
- Total Clauses: {exec_summary.get('clause_summary', {}).get('total_clauses', 0)}
- Critical Risks: {exec_summary.get('risk_summary', {}).get('critical_risks', 0)}
- Compliance Gaps: {exec_summary.get('compliance_summary', {}).get('total_gaps', 0)}

## Key Recommendations
{chr(10).join([f"- {rec}" for rec in exec_summary.get('key_recommendations', [])])}

Generated on: {exec_summary.get('generated_at', 'Unknown')}
        """
        
        st.download_button(
            label="📋 Download Executive Summary",
            data=summary_text,
            file_name=f"executive_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown"
        )
    
    with col3:
        # Download risk report
        risk_report = result.get("detailed_report", {}).get("risk_analysis", {})
        if risk_report:
            risk_text = f"""
# Risk Analysis Report

## Risk Summary
- Total Risks: {risk_report.get('summary', {}).get('total_risks', 0)}
- Critical Risks: {risk_report.get('summary', {}).get('critical_risks', 0)}
- High Risks: {risk_report.get('summary', {}).get('high_risks', 0)}
- Risk Score: {risk_report.get('summary', {}).get('risk_score', 0):.1f}%

## Top Risks
{chr(10).join([f"- {risk.get('description', 'Unknown risk')}" for risk in risk_report.get('top_risks', [])[:10]])}
            """
            
            st.download_button(
                label="⚠️ Download Risk Report",
                data=risk_text,
                file_name=f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown"
            )

def main():
    """Main application function"""
    initialize_session_state()
    display_header()
    display_sidebar()
    
    # Main content area
    if st.session_state.processing_status == "processing":
        st.info("🔄 Analysis in progress... Please wait.")
        return
    
    # File upload section
    display_file_upload()
    
    # Display results if analysis is completed
    if st.session_state.analysis_result and st.session_state.processing_status == "completed":
        result = st.session_state.analysis_result
        
        # Check if there's an error
        if "error" in result:
            st.error(f"❌ Analysis failed: {result['error']}")
            return
        
        # Display results in tabs
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📊 Executive Summary",
            "⚠️ Risk Analysis", 
            "📋 Compliance Analysis",
            "📝 Clause Analysis",
            "⏱️ Processing Summary",
            "💾 Download Reports"
        ])
        
        with tab1:
            display_executive_summary(result)
        
        with tab2:
            display_risk_analysis(result)
        
        with tab3:
            display_compliance_analysis(result)
        
        with tab4:
            display_clause_analysis(result)
        
        with tab5:
            display_processing_summary(result)
        
        with tab6:
            display_download_section(result)

if __name__ == "__main__":
    main()

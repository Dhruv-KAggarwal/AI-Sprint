#!/usr/bin/env python3
"""
Contract Chatbot Interface
Allows users to ask questions about the processed contract data
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import List, Dict, Any
import logging

from auto_processor import AutoProcessor
from api_key_manager import APIKeyManager
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Contract Compliance Chatbot",
    page_icon="🤖",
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
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .bot-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .system-message {
        background-color: #e8f5e8;
        border-left: 4px solid #4caf50;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'processor' not in st.session_state:
        st.session_state.processor = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'api_manager' not in st.session_state:
        st.session_state.api_manager = None
    if 'gemini_model' not in st.session_state:
        st.session_state.gemini_model = None

def display_header():
    """Display application header"""
    st.markdown('<h1 class="main-header">🤖 Contract Compliance Chatbot</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Ask questions about your processed insurance contract
        </p>
    </div>
    """, unsafe_allow_html=True)

def initialize_system():
    """Initialize the system components"""
    if st.session_state.processor is None:
        with st.spinner("🔄 Initializing system..."):
            try:
                # Initialize processor
                st.session_state.processor = AutoProcessor()
                
                # Initialize API manager
                st.session_state.api_manager = APIKeyManager()
                
                # Get API key for chatbot
                api_key = st.session_state.api_manager.get_api_key_for_task("clause_extraction")
                if api_key:
                    genai.configure(api_key=api_key)
                    st.session_state.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                
                # Process PDF if not already done
                if not st.session_state.processor.processed_data:
                    st.session_state.processor.process_pdf_automatically()
                
                st.success("✅ System initialized successfully!")
                
            except Exception as e:
                st.error(f"❌ Error initializing system: {str(e)}")
                return False
    
    return True

def display_contract_summary():
    """Display contract summary in sidebar"""
    st.sidebar.markdown("### 📋 Contract Summary")
    
    if st.session_state.processor and st.session_state.processor.processed_data:
        exec_summary = st.session_state.processor.processed_data.get("executive_summary", {})
        
        # Key metrics
        col1, col2 = st.sidebar.columns(2)
        
        with col1:
            st.metric("Clauses", exec_summary.get("clause_summary", {}).get("total_clauses", 0))
            st.metric("Critical Risks", exec_summary.get("risk_summary", {}).get("critical_risks", 0))
        
        with col2:
            st.metric("High Risks", exec_summary.get("risk_summary", {}).get("high_risks", 0))
            st.metric("Compliance Gaps", exec_summary.get("compliance_summary", {}).get("total_gaps", 0))
        
        # Risk score
        risk_score = exec_summary.get("risk_summary", {}).get("risk_score", 0)
        st.sidebar.metric("Risk Score", f"{risk_score:.1f}%")
        
        # Document info
        doc_info = exec_summary.get("document_info", {})
        st.sidebar.markdown(f"**File**: {doc_info.get('file_name', 'Unknown')}")
        st.sidebar.markdown(f"**Type**: {doc_info.get('file_type', 'Unknown')}")
        st.sidebar.markdown(f"**Words**: {doc_info.get('word_count', 0):,}")
    else:
        st.sidebar.warning("No contract data available")

def get_ai_response(question: str, context: str) -> str:
    """Get AI response using Gemini"""
    if not st.session_state.gemini_model:
        return "AI model not available. Please check API key configuration."
    
    try:
        prompt = f"""
        You are an expert insurance contract analyst. Based on the following contract analysis data, answer the user's question clearly and concisely.

        Contract Analysis Data:
        {context}

        User Question: {question}

        Please provide a helpful, accurate answer based on the contract data. If the question cannot be answered from the available data, say so clearly.
        """
        
        response = st.session_state.gemini_model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        return f"Error generating response: {str(e)}"

def search_contract_data(question: str) -> str:
    """Search contract data and return relevant information"""
    if not st.session_state.processor:
        return "System not initialized"
    
    # Search clauses
    clause_results = st.session_state.processor.search_clauses(question)
    
    # Get risks
    risk_results = st.session_state.processor.get_risk_analysis()
    
    # Get compliance info
    compliance_results = st.session_state.processor.get_compliance_status()
    
    # Build context
    context = "Contract Analysis Data:\n\n"
    
    if clause_results:
        context += "Relevant Clauses:\n"
        for i, clause in enumerate(clause_results[:3], 1):
            context += f"{i}. [{clause['category']}] {clause['text'][:200]}...\n"
        context += "\n"
    
    if risk_results:
        context += "Risk Analysis:\n"
        for i, risk in enumerate(risk_results[:3], 1):
            context += f"{i}. [{risk['severity']}] {risk['description'][:200]}...\n"
        context += "\n"
    
    if compliance_results:
        context += "Compliance Status:\n"
        for comp in compliance_results[:3]:
            context += f"- {comp['name']}: {comp['status']} (Score: {comp['score']:.1f})\n"
        context += "\n"
    
    return context

def display_chat_interface():
    """Display the chat interface"""
    st.markdown("### 💬 Chat with Your Contract")
    
    # Chat input
    user_input = st.chat_input("Ask a question about your contract...")
    
    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({
            "type": "user",
            "message": user_input,
            "timestamp": datetime.now().isoformat()
        })
        
        # Process the question
        with st.spinner("🤔 Thinking..."):
            # Search for relevant data
            context = search_contract_data(user_input)
            
            # Get AI response
            ai_response = get_ai_response(user_input, context)
            
            # Add bot response to history
            st.session_state.chat_history.append({
                "type": "bot",
                "message": ai_response,
                "timestamp": datetime.now().isoformat()
            })
    
    # Display chat history
    for message in st.session_state.chat_history:
        if message["type"] == "user":
            st.markdown(f"""
            <div class="chat-message user-message">
                <strong>You:</strong> {message["message"]}
            </div>
            """, unsafe_allow_html=True)
        elif message["type"] == "bot":
            st.markdown(f"""
            <div class="chat-message bot-message">
                <strong>🤖 Bot:</strong> {message["message"]}
            </div>
            """, unsafe_allow_html=True)

def display_quick_questions():
    """Display quick question buttons"""
    st.markdown("### 🚀 Quick Questions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📋 What are the main coverage terms?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What are the main coverage terms?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()
        
        if st.button("⚠️ What are the critical risks?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What are the critical risks?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()
        
        if st.button("🚫 What are the exclusions?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What are the exclusions?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()
    
    with col2:
        if st.button("📊 What's the compliance status?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What's the compliance status?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()
        
        if st.button("💰 What are the premium terms?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What are the premium terms?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()
        
        if st.button("📝 What are the claims procedures?"):
            st.session_state.chat_history.append({
                "type": "user",
                "message": "What are the claims procedures?",
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()

def display_system_status():
    """Display system status in sidebar"""
    st.sidebar.markdown("### 🔧 System Status")
    
    if st.session_state.processor:
        st.sidebar.success("✅ Processor Ready")
    else:
        st.sidebar.error("❌ Processor Not Ready")
    
    if st.session_state.gemini_model:
        st.sidebar.success("✅ AI Model Ready")
    else:
        st.sidebar.error("❌ AI Model Not Ready")
    
    if st.session_state.api_manager:
        health_status = st.session_state.api_manager.get_health_status()
        if health_status["status"] == "healthy":
            st.sidebar.success(f"✅ API Keys: {health_status['available_keys']}/4")
        else:
            st.sidebar.error("❌ API Keys Issue")
    
    # Chat history count
    st.sidebar.metric("Chat Messages", len(st.session_state.chat_history))

def main():
    """Main application function"""
    initialize_session_state()
    display_header()
    
    # Initialize system
    if not initialize_system():
        st.error("Failed to initialize system. Please check your configuration.")
        return
    
    # Display sidebar
    display_contract_summary()
    display_system_status()
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        display_chat_interface()
    
    with col2:
        display_quick_questions()
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()
        
        # Export chat button
        if st.button("📥 Export Chat"):
            if st.session_state.chat_history:
                chat_data = {
                    "exported_at": datetime.now().isoformat(),
                    "chat_history": st.session_state.chat_history
                }
                st.download_button(
                    label="Download Chat History",
                    data=json.dumps(chat_data, indent=2),
                    file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )

if __name__ == "__main__":
    main()

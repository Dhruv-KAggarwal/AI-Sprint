#!/usr/bin/env python3
"""
Streamlit Frontend for FAISS + Gemini Contract Chatbot
"""

import streamlit as st
import json
import time
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, List

# Import our FAISS + Gemini chatbot
try:
    from faiss_gemini_chatbot import FAISSGeminiChatbot
except ImportError:
    st.error("❌ FAISS + Gemini chatbot module not found. Please ensure faiss_gemini_chatbot.py is in the same directory.")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="FAISS + Gemini Contract Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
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
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #1f77b4;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left-color: #2196f3;
    }
    .bot-message {
        background-color: #f3e5f5;
        border-left-color: #9c27b0;
    }
    .search-result {
        background-color: #f5f5f5;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border-left: 3px solid #4caf50;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #dee2e6;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'initialized' not in st.session_state:
    st.session_state.initialized = False

def initialize_chatbot():
    """Initialize the FAISS + Gemini chatbot"""
    if not st.session_state.initialized:
        with st.spinner("🔄 Initializing FAISS + Gemini chatbot..."):
            try:
                st.session_state.chatbot = FAISSGeminiChatbot()
                st.session_state.initialized = True
                st.success("✅ Chatbot initialized successfully!")
                return True
            except Exception as e:
                st.error(f"❌ Error initializing chatbot: {e}")
                return False
    return True

def display_chat_message(role: str, content: str, metadata: Dict = None):
    """Display a chat message with proper styling"""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>👤 You:</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message bot-message">
            <strong>🤖 Assistant:</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
        
        if metadata:
            with st.expander("📊 Response Metadata"):
                st.json(metadata)

def display_search_results(results: List[Dict[str, Any]]):
    """Display search results in a formatted way"""
    if not results:
        st.info("No search results found.")
        return
    
    st.subheader(f"🔍 Search Results ({len(results)} found)")
    
    for i, result in enumerate(results[:10], 1):  # Show top 10 results
        with st.expander(f"Result {i} - Score: {result['similarity_score']:.3f}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write("**Content:**")
                st.write(result['content'][:500] + "..." if len(result['content']) > 500 else result['content'])
            
            with col2:
                st.write("**Metadata:**")
                st.write(f"**Category:** {result.get('category', 'Unknown')}")
                st.write(f"**Page:** {result.get('page_number', 'Unknown')}")
                st.write(f"**Search Type:** {result.get('search_type', 'Unknown')}")
                st.write(f"**Score:** {result['similarity_score']:.3f}")

def create_analytics_dashboard(chatbot):
    """Create analytics dashboard"""
    st.subheader("📊 Contract Analytics")
    
    if not chatbot.document_chunks:
        st.warning("No contract data available for analytics.")
        return
    
    # Basic statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Chunks", len(chatbot.document_chunks))
    
    with col2:
        total_words = sum(len(chunk.split()) for chunk in chatbot.document_chunks)
        st.metric("Total Words", f"{total_words:,}")
    
    with col3:
        avg_chunk_size = total_words // len(chatbot.document_chunks) if chatbot.document_chunks else 0
        st.metric("Avg Chunk Size", f"{avg_chunk_size} words")
    
    with col4:
        st.metric("Search Engine", "FAISS + Vector")
    
    # Category distribution
    if chatbot.chunk_metadata:
        categories = {}
        for metadata in chatbot.chunk_metadata:
            category = metadata.get("category", "general")
            categories[category] = categories.get(category, 0) + 1
        
        if categories:
            st.subheader("📈 Content Categories")
            
            # Create pie chart
            fig = px.pie(
                values=list(categories.values()),
                names=list(categories.keys()),
                title="Distribution of Content Categories"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Create bar chart
            fig_bar = px.bar(
                x=list(categories.keys()),
                y=list(categories.values()),
                title="Content Categories Count",
                labels={'x': 'Category', 'y': 'Number of Chunks'}
            )
            st.plotly_chart(fig_bar, use_container_width=True)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🤖 FAISS + Gemini Contract Chatbot</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Initialize chatbot
        if st.button("🚀 Initialize Chatbot", type="primary"):
            initialize_chatbot()
        
        if st.session_state.initialized:
            st.success("✅ Chatbot Ready")
            
            # Chat controls
            st.header("💬 Chat Controls")
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()
            
            # Search settings
            st.header("🔍 Search Settings")
            search_top_k = st.slider("Number of search results", 5, 20, 10)
            
            # Display chatbot info
            if st.session_state.chatbot:
                st.header("📊 Chatbot Info")
                st.write(f"**Total Chunks:** {len(st.session_state.chatbot.document_chunks)}")
                st.write(f"**Embedding Model:** all-MiniLM-L6-v2")
                st.write(f"**Search Engine:** FAISS Vector Search")
                st.write(f"**AI Model:** Gemini 1.5 Flash")
        else:
            st.warning("⚠️ Chatbot not initialized")
    
    # Main content area
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "🔍 Search", "📊 Analytics", "ℹ️ About"])
    
    with tab1:
        st.header("💬 Chat with Your Contract")
        
        if not st.session_state.initialized:
            st.info("👆 Please initialize the chatbot using the sidebar button.")
        else:
            # Chat interface
            chat_container = st.container()
            
            # Display chat history
            with chat_container:
                for message in st.session_state.chat_history:
                    display_chat_message(message["role"], message["content"], message.get("metadata"))
            
            # Chat input
            user_input = st.chat_input("Ask a question about your contract...")
            
            if user_input:
                # Add user message to history
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_input,
                    "timestamp": time.time()
                })
                
                # Get bot response
                with st.spinner("🤖 Thinking..."):
                    try:
                        response = st.session_state.chatbot.ask_question(user_input)
                        
                        # Add bot response to history
                        st.session_state.chat_history.append({
                            "role": "bot",
                            "content": response,
                            "timestamp": time.time(),
                            "metadata": {
                                "model": "Gemini 1.5 Flash",
                                "search_engine": "FAISS Vector Search"
                            }
                        })
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error getting response: {e}")
    
    with tab2:
        st.header("🔍 Advanced Search")
        
        if not st.session_state.initialized:
            st.info("👆 Please initialize the chatbot using the sidebar button.")
        else:
            # Search interface
            col1, col2 = st.columns([3, 1])
            
            with col1:
                search_query = st.text_input("Enter your search query:", placeholder="e.g., coverage limits, premium terms, exclusions")
            
            with col2:
                search_button = st.button("🔍 Search", type="primary")
            
            if search_button and search_query:
                with st.spinner("🔍 Searching..."):
                    try:
                        results = st.session_state.chatbot.hybrid_search(search_query, top_k=search_top_k)
                        st.session_state.search_results = results
                        display_search_results(results)
                    except Exception as e:
                        st.error(f"❌ Search error: {e}")
            
            # Display previous search results
            if st.session_state.search_results:
                st.subheader("📋 Previous Search Results")
                display_search_results(st.session_state.search_results)
    
    with tab3:
        st.header("📊 Contract Analytics")
        
        if not st.session_state.initialized:
            st.info("👆 Please initialize the chatbot using the sidebar button.")
        else:
            create_analytics_dashboard(st.session_state.chatbot)
    
    with tab4:
        st.header("ℹ️ About This Application")
        
        st.markdown("""
        ## 🤖 FAISS + Gemini Contract Chatbot
        
        This application combines the power of **FAISS vector search** with **Gemini AI** to provide intelligent contract analysis.
        
        ### 🚀 Features:
        - **Vector Similarity Search**: Uses FAISS for fast semantic search
        - **AI-Powered Responses**: Gemini 1.5 Flash for intelligent answers
        - **Hybrid Search**: Combines vector and keyword matching
        - **Context-Aware**: Provides page references and metadata
        - **Interactive Chat**: Real-time conversation with your contract
        - **Advanced Analytics**: Visual insights into contract content
        
        ### 🔧 Technology Stack:
        - **Frontend**: Streamlit
        - **Vector Search**: FAISS
        - **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
        - **AI Model**: Google Gemini 1.5 Flash
        - **Document Processing**: PyPDF2
        
        ### 📝 How to Use:
        1. **Initialize** the chatbot using the sidebar button
        2. **Chat** with your contract in the Chat tab
        3. **Search** for specific information in the Search tab
        4. **Analyze** contract statistics in the Analytics tab
        
        ### 💡 Tips:
        - Ask specific questions for better results
        - Use natural language queries
        - Check the Analytics tab for contract insights
        - Use the Search tab for detailed exploration
        """)
        
        # Technical details
        with st.expander("🔧 Technical Details"):
            st.code("""
# Key Components:
- FAISS Index: IndexFlatIP (cosine similarity)
- Embedding Model: all-MiniLM-L6-v2
- Chunk Size: 200-400 words
- Search Type: Hybrid (vector + keyword)
- AI Model: gemini-1.5-flash
            """, language="python")

if __name__ == "__main__":
    main()

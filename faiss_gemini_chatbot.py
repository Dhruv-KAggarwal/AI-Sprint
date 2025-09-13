#!/usr/bin/env python3
"""
FAISS + Gemini Chatbot - Advanced vector search with AI responses
"""

import os
import json
import logging
import re
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Tuple
import google.generativeai as genai
import faiss
from sentence_transformers import SentenceTransformer
import pickle

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FAISSGeminiChatbot:
    """Advanced chatbot using FAISS for vector search and Gemini for responses"""
    
    def __init__(self):
        self.pdf_path = "My-Health-Care-Plan1-PW.pdf"
        self.data_dir = Path("processed_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # FAISS and embedding setup
        self.embedding_model = None
        self.index = None
        self.document_chunks = []
        self.chunk_metadata = []
        
        # Initialize components
        self._initialize_embedding_model()
        self._initialize_ai()
        
        # Load or create FAISS index
        self._load_or_create_faiss_index()
    
    def _initialize_embedding_model(self):
        """Initialize sentence transformer for embeddings"""
        try:
            print("🔄 Loading embedding model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Embedding model ready")
        except Exception as e:
            print(f"❌ Error loading embedding model: {e}")
            self.embedding_model = None
    
    def _initialize_ai(self):
        """Initialize Gemini AI model"""
        try:
            from api_key_manager import APIKeyManager
            api_manager = APIKeyManager()
            api_key = api_manager.get_api_key_for_task("clause_extraction")
            
            if api_key:
                genai.configure(api_key=api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ Gemini AI model ready")
            else:
                print("⚠️ No API key available - using basic responses")
                self.gemini_model = None
        except Exception as e:
            print(f"⚠️ AI initialization failed: {e}")
            self.gemini_model = None
    
    def _load_or_create_faiss_index(self):
        """Load existing FAISS index or create new one"""
        index_file = self.data_dir / "faiss_index.bin"
        chunks_file = self.data_dir / "document_chunks.json"
        metadata_file = self.data_dir / "chunk_metadata.json"
        
        if index_file.exists() and chunks_file.exists() and metadata_file.exists():
            try:
                print("🔄 Loading existing FAISS index...")
                self.index = faiss.read_index(str(index_file))
                
                with open(chunks_file, 'r', encoding='utf-8') as f:
                    self.document_chunks = json.load(f)
                
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.chunk_metadata = json.load(f)
                
                print(f"✅ FAISS index loaded with {len(self.document_chunks)} chunks")
                return
            except Exception as e:
                print(f"⚠️ Error loading FAISS index: {e}")
        
        # Create new index
        print("🔄 Creating new FAISS index...")
        self._create_faiss_index()
    
    def _create_faiss_index(self):
        """Create FAISS index from PDF content"""
        if not os.path.exists(self.pdf_path):
            print(f"❌ PDF file not found: {self.pdf_path}")
            return
        
        try:
            # Extract text from PDF
            print("📄 Extracting text from PDF...")
            import PyPDF2
            
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += f"[PAGE {page_num + 1}] {page_text}\n"
            
            # Clean text
            text = text.replace('\n', ' ').replace('\r', ' ')
            while '  ' in text:
                text = text.replace('  ', ' ')
            
            # Create document chunks
            print("🔄 Creating document chunks...")
            self._create_document_chunks(text)
            
            # Generate embeddings
            if self.embedding_model and self.document_chunks:
                print("🔄 Generating embeddings...")
                embeddings = self.embedding_model.encode(self.document_chunks)
                
                # Create FAISS index
                dimension = embeddings.shape[1]
                self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
                
                # Normalize embeddings for cosine similarity
                faiss.normalize_L2(embeddings)
                self.index.add(embeddings.astype('float32'))
                
                # Save index and data
                self._save_faiss_index()
                print(f"✅ FAISS index created with {len(self.document_chunks)} chunks")
            else:
                print("❌ No embedding model or chunks available")
                
        except Exception as e:
            print(f"❌ Error creating FAISS index: {e}")
    
    def _create_document_chunks(self, text: str):
        """Create document chunks for better search"""
        # Split into sentences first
        sentences = re.split(r'[.!?]+', text)
        
        chunks = []
        metadata = []
        current_chunk = ""
        chunk_id = 0
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if len(sentence) < 20:  # Skip very short sentences
                continue
            
            # Add sentence to current chunk
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
            
            # Create chunk when it reaches optimal size (200-400 words)
            word_count = len(current_chunk.split())
            if word_count >= 200 or i == len(sentences) - 1:
                if current_chunk and word_count >= 50:  # Minimum chunk size
                    chunks.append(current_chunk)
                    
                    # Extract metadata
                    chunk_metadata = {
                        "chunk_id": chunk_id,
                        "word_count": word_count,
                        "char_count": len(current_chunk),
                        "sentence_count": len(current_chunk.split('.'))
                    }
                    
                    # Try to extract page number
                    page_match = re.search(r'\[PAGE (\d+)\]', current_chunk)
                    if page_match:
                        chunk_metadata["page_number"] = int(page_match.group(1))
                    
                    # Try to extract section information
                    if "coverage" in current_chunk.lower():
                        chunk_metadata["category"] = "coverage"
                    elif "premium" in current_chunk.lower():
                        chunk_metadata["category"] = "premium"
                    elif "claim" in current_chunk.lower():
                        chunk_metadata["category"] = "claims"
                    elif "exclusion" in current_chunk.lower():
                        chunk_metadata["category"] = "exclusions"
                    elif "limit" in current_chunk.lower():
                        chunk_metadata["category"] = "limits"
                    else:
                        chunk_metadata["category"] = "general"
                    
                    metadata.append(chunk_metadata)
                    chunk_id += 1
                
                current_chunk = ""
        
        self.document_chunks = chunks
        self.chunk_metadata = metadata
        
        print(f"📊 Created {len(chunks)} document chunks")
    
    def _save_faiss_index(self):
        """Save FAISS index and related data"""
        try:
            # Save FAISS index
            index_file = self.data_dir / "faiss_index.bin"
            faiss.write_index(self.index, str(index_file))
            
            # Save document chunks
            chunks_file = self.data_dir / "document_chunks.json"
            with open(chunks_file, 'w', encoding='utf-8') as f:
                json.dump(self.document_chunks, f, indent=2, ensure_ascii=False)
            
            # Save metadata
            metadata_file = self.data_dir / "chunk_metadata.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.chunk_metadata, f, indent=2, ensure_ascii=False)
            
            print("✅ FAISS index and data saved")
            
        except Exception as e:
            print(f"❌ Error saving FAISS index: {e}")
    
    def vector_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Perform vector similarity search using FAISS"""
        if not self.index or not self.embedding_model:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])
            faiss.normalize_L2(query_embedding)
            
            # Search FAISS index
            scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            # Prepare results
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.document_chunks):
                    result = {
                        "chunk_id": idx,
                        "content": self.document_chunks[idx],
                        "similarity_score": float(score),
                        "rank": i + 1
                    }
                    
                    # Add metadata if available
                    if idx < len(self.chunk_metadata):
                        result.update(self.chunk_metadata[idx])
                    
                    results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search error: {e}")
            return []
    
    def hybrid_search(self, query: str, top_k: int = 15) -> List[Dict[str, Any]]:
        """Combined vector search and keyword search"""
        results = []
        
        # Vector search
        vector_results = self.vector_search(query, top_k=top_k)
        for result in vector_results:
            result["search_type"] = "vector"
            results.append(result)
        
        # Keyword search for additional context
        query_lower = query.lower()
        query_terms = query_lower.split()
        
        for i, chunk in enumerate(self.document_chunks):
            chunk_lower = chunk.lower()
            
            # Check for exact phrase match
            if query_lower in chunk_lower:
                keyword_result = {
                    "chunk_id": i,
                    "content": chunk,
                    "similarity_score": 1.0,  # High score for exact match
                    "search_type": "keyword_exact",
                    "rank": len(results) + 1
                }
                
                # Add metadata
                if i < len(self.chunk_metadata):
                    keyword_result.update(self.chunk_metadata[i])
                
                results.append(keyword_result)
            
            # Check for individual term matches
            elif any(term in chunk_lower for term in query_terms if len(term) > 3):
                term_matches = sum(1 for term in query_terms if term in chunk_lower and len(term) > 3)
                keyword_result = {
                    "chunk_id": i,
                    "content": chunk,
                    "similarity_score": term_matches / len(query_terms),  # Partial match score
                    "search_type": "keyword_partial",
                    "rank": len(results) + 1
                }
                
                # Add metadata
                if i < len(self.chunk_metadata):
                    keyword_result.update(self.chunk_metadata[i])
                
                results.append(keyword_result)
        
        # Remove duplicates and sort by score
        unique_results = []
        seen_chunks = set()
        
        for result in results:
            chunk_id = result["chunk_id"]
            if chunk_id not in seen_chunks:
                seen_chunks.add(chunk_id)
                unique_results.append(result)
        
        # Sort by similarity score
        unique_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return unique_results[:top_k]
    
    def get_ai_response(self, question: str) -> str:
        """Get AI response using FAISS search results"""
        if not self.gemini_model:
            return self._get_basic_response(question)
        
        try:
            # Perform hybrid search
            search_results = self.hybrid_search(question, top_k=10)
            
            if not search_results:
                return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
            
            # Prepare context for AI
            context = self._prepare_ai_context(question, search_results)
            
            prompt = f"""
            You are an expert insurance contract analyst. Based on the contract data below, provide a comprehensive and accurate answer to the user's question.

            Contract Data:
            {context}

            Question: {question}

            Instructions:
            1. Provide a detailed, helpful answer based on the contract data provided above
            2. If the information is incomplete, mention what additional details might be needed
            3. If you cannot find specific information, clearly state "No specific information found in the contract"
            4. Use the exact language from the contract when quoting
            5. Organize your response clearly with bullet points or numbered lists when appropriate
            6. Be specific about what the contract says vs. what it doesn't say
            7. Focus on the most relevant information from the search results
            8. Include page numbers or section references when available
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"AI response error: {e}")
            return self._get_basic_response(question)
    
    def _prepare_ai_context(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """Prepare context for AI from search results"""
        context = f"Document: {self.pdf_path}\n"
        context += f"Total chunks indexed: {len(self.document_chunks)}\n\n"
        
        if search_results:
            context += "Most Relevant Information Found:\n\n"
            
            for i, result in enumerate(search_results[:8], 1):  # Top 8 results
                content = result["content"]
                score = result["similarity_score"]
                search_type = result.get("search_type", "unknown")
                category = result.get("category", "general")
                page = result.get("page_number", "unknown")
                
                context += f"{i}. [Score: {score:.3f}] [{search_type}] [{category}]"
                if page != "unknown":
                    context += f" [Page {page}]"
                context += "\n"
                context += f"   {content[:300]}{'...' if len(content) > 300 else ''}\n\n"
        
        return context
    
    def _get_basic_response(self, question: str) -> str:
        """Get basic response without AI"""
        search_results = self.hybrid_search(question, top_k=5)
        
        if not search_results:
            return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
        
        response = "📋 **Information Found in Contract:**\n\n"
        
        for i, result in enumerate(search_results, 1):
            content = result["content"]
            score = result["similarity_score"]
            category = result.get("category", "general")
            page = result.get("page_number", "")
            
            response += f"**{i}. [{category.title()}]"
            if page:
                response += f" [Page {page}]"
            response += f" (Relevance: {score:.2f})**\n"
            response += f"{content[:200]}{'...' if len(content) > 200 else ''}\n\n"
        
        response += "\n💡 **Tip**: Try asking more specific questions for better results!"
        
        return response
    
    def get_contract_summary(self) -> str:
        """Get contract summary"""
        if not self.document_chunks:
            return "No contract data available."
        
        # Analyze chunks by category
        categories = {}
        total_chunks = len(self.document_chunks)
        total_words = sum(len(chunk.split()) for chunk in self.document_chunks)
        
        for metadata in self.chunk_metadata:
            category = metadata.get("category", "general")
            categories[category] = categories.get(category, 0) + 1
        
        summary = f"""
📋 **FAISS + Gemini Contract Analysis**

**Document**: {self.pdf_path}
**Total Chunks**: {total_chunks}
**Total Words**: {total_words:,}
**Embedding Model**: all-MiniLM-L6-v2
**Search Engine**: FAISS Vector Search + Keyword Search

**Content Categories:**
"""
        
        for category, count in sorted(categories.items()):
            percentage = (count / total_chunks) * 100
            summary += f"• {category.title()}: {count} chunks ({percentage:.1f}%)\n"
        
        summary += f"\n**Search Capabilities:**\n"
        summary += f"• Vector similarity search using sentence embeddings\n"
        summary += f"• Hybrid search combining vector and keyword matching\n"
        summary += f"• AI-powered responses using Gemini 1.5 Flash\n"
        summary += f"• Context-aware answers with page references\n"
        
        return summary
    
    def ask_question(self, question: str) -> str:
        """Ask a question and get a comprehensive answer"""
        print(f"\n🤔 Question: {question}")
        print("🔍 Performing vector similarity search...")
        
        # Perform hybrid search
        search_results = self.hybrid_search(question, top_k=10)
        
        if not search_results:
            return "❌ No relevant information found in the contract for this question. Please try rephrasing your question or ask about different aspects of the contract."
        
        print(f"✅ Found {len(search_results)} relevant chunks")
        print("🤖 Generating AI response...")
        
        # Get AI response
        response = self.get_ai_response(question)
        
        return response
    
    def run(self):
        """Run the FAISS + Gemini chatbot"""
        print("🤖 FAISS + Gemini Contract Chatbot")
        print("=" * 40)
        
        # Show summary
        print(self.get_contract_summary())
        
        print("\n💬 You can now ask detailed questions about your contract!")
        print("Type 'help' for commands, 'quit' to exit")
        print("💡 Tip: Ask specific questions for better vector search results!")
        
        while True:
            try:
                question = input("\n❓ Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if question.lower() == 'help':
                    print("\n📚 Available commands:")
                    print("- Ask any specific question about the contract")
                    print("- 'summary' - Show contract summary")
                    print("- 'search [term]' - Search for specific terms")
                    print("- 'categories' - Show content categories")
                    print("- 'stats' - Show search statistics")
                    print("- 'quit' - Exit chatbot")
                    print("\n💡 Example questions:")
                    print("- 'What are the coverage limits?'")
                    print("- 'What is excluded from coverage?'")
                    print("- 'What are the premium payment terms?'")
                    print("- 'What are the claims procedures?'")
                    continue
                
                if question.lower() == 'summary':
                    print(self.get_contract_summary())
                    continue
                
                if question.lower().startswith('search '):
                    search_term = question[7:].strip()
                    results = self.hybrid_search(search_term, top_k=5)
                    if results:
                        print(f"\n🔍 Search results for '{search_term}':")
                        for i, result in enumerate(results, 1):
                            print(f"{i}. [Score: {result['similarity_score']:.3f}] {result['content'][:100]}...")
                    else:
                        print(f"❌ No results found for '{search_term}'")
                    continue
                
                if question.lower() == 'categories':
                    categories = {}
                    for metadata in self.chunk_metadata:
                        category = metadata.get("category", "general")
                        categories[category] = categories.get(category, 0) + 1
                    
                    print("\n📊 Content Categories:")
                    for category, count in sorted(categories.items()):
                        print(f"• {category.title()}: {count} chunks")
                    continue
                
                if question.lower() == 'stats':
                    print(f"\n📊 Search Statistics:")
                    print(f"• Total chunks: {len(self.document_chunks)}")
                    print(f"• Total words: {sum(len(chunk.split()) for chunk in self.document_chunks):,}")
                    print(f"• Average chunk size: {sum(len(chunk.split()) for chunk in self.document_chunks) // len(self.document_chunks)} words")
                    print(f"• Embedding model: all-MiniLM-L6-v2")
                    print(f"• FAISS index type: IndexFlatIP (cosine similarity)")
                    continue
                
                if not question:
                    continue
                
                # Get comprehensive answer
                answer = self.ask_question(question)
                print(f"\n🤖 Answer:\n{answer}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function"""
    chatbot = FAISSGeminiChatbot()
    chatbot.run()

if __name__ == "__main__":
    main()

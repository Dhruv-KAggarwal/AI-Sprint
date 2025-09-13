# 🤖 FAISS + Gemini Contract Chatbot - Frontend

A modern, interactive web interface for the FAISS + Gemini contract analysis chatbot.

## 🚀 Features

### 💬 Interactive Chat Interface
- Real-time conversation with your contract
- Chat history management
- Context-aware responses
- Message metadata display

### 🔍 Advanced Search
- Vector similarity search using FAISS
- Hybrid search (vector + keyword)
- Configurable search results
- Detailed result metadata

### 📊 Analytics Dashboard
- Contract statistics and metrics
- Content category distribution
- Interactive charts and visualizations
- Search performance insights

### 🎨 Modern UI/UX
- Clean, responsive design
- Tabbed interface for easy navigation
- Real-time status updates
- Custom styling and animations

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Vector Search**: FAISS
- **Embeddings**: Sentence Transformers
- **AI Model**: Google Gemini 1.5 Flash
- **Visualization**: Plotly
- **Styling**: Custom CSS

## 📦 Installation

1. **Install Dependencies**:
   ```bash
   pip install streamlit plotly faiss-cpu sentence-transformers google-generativeai
   ```

2. **Ensure Required Files**:
   - `My-Health-Care-Plan1-PW.pdf` (your contract)
   - `faiss_gemini_chatbot.py` (chatbot backend)
   - `streamlit_app.py` (frontend)
   - API keys in `.env` file

## 🚀 Quick Start

### Option 1: Batch File (Windows)
```bash
.\start_frontend.bat
```

### Option 2: Direct Command
```bash
python -m streamlit run streamlit_app.py
```

### Option 3: Test First
```bash
python test_frontend.py
```

## 🌐 Access the Application

Once started, open your browser and go to:
**http://localhost:8501**

## 📱 Interface Overview

### 💬 Chat Tab
- **Initialize Chatbot**: Click the sidebar button to start
- **Ask Questions**: Type natural language questions
- **View Responses**: Get AI-powered answers with metadata
- **Clear History**: Reset chat conversation

### 🔍 Search Tab
- **Advanced Search**: Vector similarity search
- **Configurable Results**: Adjust number of results
- **Detailed Metadata**: View scores, categories, pages
- **Previous Results**: Access search history

### 📊 Analytics Tab
- **Contract Statistics**: Total chunks, words, categories
- **Visual Charts**: Pie charts and bar graphs
- **Content Distribution**: Category breakdown
- **Performance Metrics**: Search engine stats

### ℹ️ About Tab
- **Feature Overview**: Complete feature list
- **Technology Stack**: Technical details
- **Usage Instructions**: How to use the app
- **Tips and Tricks**: Best practices

## ⚙️ Configuration

### Sidebar Settings
- **Initialize Chatbot**: Start the FAISS + Gemini system
- **Search Results**: Configure number of results (5-20)
- **Clear Chat**: Reset conversation history
- **Chatbot Info**: View system status

### Search Settings
- **Top K Results**: Number of search results to return
- **Search Type**: Vector similarity + keyword matching
- **Result Format**: Detailed metadata display

## 🎯 Usage Examples

### Chat Questions
```
"What are the coverage limits?"
"What is excluded from coverage?"
"What are the premium payment terms?"
"What are the claims procedures?"
"How do I file a claim?"
"What is the policy renewal process?"
```

### Search Queries
```
"coverage limits"
"premium payment"
"exclusions"
"claims process"
"deductible"
"renewal terms"
```

## 🔧 Technical Details

### Vector Search
- **Index Type**: FAISS IndexFlatIP (cosine similarity)
- **Embedding Model**: all-MiniLM-L6-v2
- **Chunk Size**: 200-400 words
- **Search Method**: Hybrid (vector + keyword)

### AI Integration
- **Model**: Gemini 1.5 Flash
- **Context**: Top 10 search results
- **Response Type**: Structured, contextual answers
- **Metadata**: Page references, categories, scores

### Performance
- **Search Speed**: Sub-second vector search
- **Response Time**: 2-5 seconds for AI responses
- **Memory Usage**: Optimized for free tier limits
- **Caching**: FAISS index and embeddings cached

## 🐛 Troubleshooting

### Common Issues

1. **"Chatbot not initialized"**
   - Click "Initialize Chatbot" in sidebar
   - Ensure PDF file exists
   - Check API keys in `.env`

2. **"No search results found"**
   - Try different query terms
   - Check if PDF was processed correctly
   - Verify FAISS index exists

3. **"Error getting response"**
   - Check Gemini API key
   - Verify internet connection
   - Check API rate limits

4. **Frontend not loading**
   - Ensure Streamlit is installed
   - Check port 8501 is available
   - Try different browser

### Debug Steps

1. **Test Backend**:
   ```bash
   python test_faiss_gemini.py
   ```

2. **Test Frontend**:
   ```bash
   python test_frontend.py
   ```

3. **Check Dependencies**:
   ```bash
   pip list | grep -E "(streamlit|faiss|sentence|google)"
   ```

## 📈 Performance Tips

1. **Optimize Queries**: Use specific, clear questions
2. **Batch Processing**: Initialize chatbot once per session
3. **Search Limits**: Use appropriate top-k values
4. **Cache Management**: FAISS index is cached for speed

## 🔒 Security Notes

- API keys stored in `.env` file
- No data sent to external services except Gemini
- Local processing for document analysis
- Session-based chat history

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all dependencies are installed
3. Ensure PDF file is accessible
4. Check API key configuration

## 🎉 Enjoy Your Advanced Contract Chatbot!

The frontend provides a modern, intuitive interface for interacting with your contract using cutting-edge AI and vector search technology.

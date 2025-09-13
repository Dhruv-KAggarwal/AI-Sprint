# AI-Powered Contract Compliance & Risk Prioritization System

A comprehensive AI system for analyzing insurance contracts, policies, and regulatory filings with multi-agent architecture and distributed API key management.

## 🚀 Features

- **Document Processing**: Extract text from PDF, DOCX, and TXT files
- **Clause Extraction**: AI-powered clause identification and categorization
- **Risk Analysis**: Comprehensive risk assessment and prioritization
- **Compliance Mapping**: Map clauses to insurance regulations (IRDAI, GDPR, HIPAA, etc.)
- **Multi-Agent Architecture**: Distributed processing with specialized agents
- **Explainable AI**: Detailed explanations and rationales for all decisions
- **Comprehensive Reporting**: Executive summaries, risk reports, and compliance heat maps
- **API Key Distribution**: Load balancing across multiple Gemini API keys

## 🔑 API Key Configuration

The system supports multiple Gemini API keys for load distribution to prevent rate limiting:

### Environment Variables Setup

Create a `.env` file in the project root with your API keys:

```bash
# Primary API Keys for Load Distribution
GEMINI_API_KEY_1=your_first_gemini_api_key_here
GEMINI_API_KEY_2=your_second_gemini_api_key_here  
GEMINI_API_KEY_3=your_third_gemini_api_key_here

# Fallback API Key (optional)
GEMINI_API_KEY=your_fallback_gemini_api_key_here
```

### API Key Usage Distribution

- **GEMINI_API_KEY_1**: Clause Extraction & Categorization
- **GEMINI_API_KEY_2**: Risk Analysis & Prioritization
- **GEMINI_API_KEY_3**: Compliance Mapping & Analysis
- **GEMINI_API_KEY**: Fallback for any task

### Benefits of Multiple API Keys

1. **Rate Limit Avoidance**: Distribute API calls across multiple keys
2. **Load Balancing**: Automatic selection of least-used key
3. **Fault Tolerance**: Fallback to other keys if one fails
4. **Usage Monitoring**: Track usage per key for optimization

## 📦 Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd contract-compliance-system
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:
```bash
cp env_example.txt .env
# Edit .env with your API keys
```

4. **Test API key configuration**:
```bash
python test_api_keys.py
```

## 🖥️ Usage

### Web Interface (Recommended)

1. **Start the Streamlit app**:
```bash
streamlit run app.py
```

2. **Open your browser** to `http://localhost:8501`

3. **Configure API keys** in the sidebar:
   - Enter your 3 Gemini API keys
   - Optionally add a fallback key

4. **Upload and analyze** your insurance contract

### Command Line Usage

```python
from multi_agent_system import MultiAgentSystem

# Initialize system (will use distributed API keys)
system = MultiAgentSystem()

# Analyze contract
result = await system.analyze_contract("path/to/contract.pdf")
```

### Training Custom Models

```python
from model_training import ModelTrainer

# Initialize trainer
trainer = ModelTrainer()

# Train models with synthetic data
results = trainer.train_models(use_synthetic_data=True)
```

## 🏗️ System Architecture

### Multi-Agent System

1. **Document Ingestion Agent**: Processes PDF/DOCX files
2. **Clause Extraction Agent**: Identifies and categorizes clauses
3. **Risk Analysis Agent**: Assesses and prioritizes risks
4. **Compliance Mapping Agent**: Maps to regulations
5. **Report Generation Agent**: Creates comprehensive reports

### API Key Management

- **APIKeyManager**: Distributes API calls across multiple keys
- **Load Balancing**: Automatic selection of least-used key
- **Usage Tracking**: Monitor API usage per key
- **Health Monitoring**: Validate and monitor key status

## 📊 Output Reports

The system generates multiple types of reports:

1. **Executive Summary**: High-level findings and recommendations
2. **Risk Prioritization Report**: Detailed risk analysis with mitigation strategies
3. **Compliance Gap Report**: Regulatory compliance analysis and remediation plan
4. **Clause Inventory Report**: Comprehensive clause analysis and standardization recommendations
5. **Comprehensive Report**: All analyses combined with visualizations

## 🔧 Configuration

### Model Configuration

```python
# config.py
DEFAULT_MODEL = "gemini-pro"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
```

### Insurance-Specific Categories

The system recognizes 15 insurance-specific clause categories:
- Coverage Terms, Exclusions, Claims Obligations
- Premium Adjustments, Policy Limits, Deductibles
- Renewal Terms, Cancellation Clauses, Force Majeure
- Indemnification, Subrogation, Notice Requirements
- Dispute Resolution, Governing Law, Regulatory Compliance

### Compliance Frameworks

Supports major insurance regulations:
- **IRDAI**: Insurance Regulatory and Development Authority of India
- **GDPR**: General Data Protection Regulation
- **HIPAA**: Health Insurance Portability and Accountability Act
- **SOX**: Sarbanes-Oxley Act
- **Basel III**: Capital Requirements
- **IFRS 17**: Insurance Contracts Standard

## 🧪 Testing

### Test API Key Distribution

```bash
python test_api_keys.py
```

### Test Individual Components

```python
# Test document processing
from document_processor import DocumentProcessor
processor = DocumentProcessor()
result = processor.process_document("test.pdf")

# Test clause extraction
from clause_extractor import ClauseExtractor
extractor = ClauseExtractor()
clauses = extractor.extract_clauses(text)

# Test risk analysis
from risk_analyzer import RiskAnalyzer
analyzer = RiskAnalyzer()
risks = analyzer.analyze_risks(clauses, text)
```

## 📈 Performance Optimization

### API Key Usage Tips

1. **Monitor Usage**: Check usage stats regularly
2. **Balance Load**: Ensure even distribution across keys
3. **Set Limits**: Monitor rate limits per key
4. **Fallback Strategy**: Always have backup keys

### System Optimization

1. **Batch Processing**: Process multiple documents together
2. **Caching**: Cache results for similar documents
3. **Parallel Processing**: Use async operations
4. **Model Caching**: Cache trained models

## 🚨 Troubleshooting

### Common Issues

1. **No API Keys Available**:
   - Check environment variables
   - Verify API key format
   - Test with `test_api_keys.py`

2. **Rate Limiting**:
   - Add more API keys
   - Implement request throttling
   - Use fallback keys

3. **Model Loading Errors**:
   - Check internet connection
   - Verify API key permissions
   - Update dependencies

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation

## 🔄 Updates

### Version 1.0 Features
- Multi-agent architecture
- Distributed API key management
- Comprehensive reporting
- Explainable AI outputs
- Insurance-specific analysis
- Web interface with Streamlit

### Future Enhancements
- Real-time collaboration
- Advanced visualizations
- Custom model training
- API endpoints
- Cloud deployment
# AI-Sprint

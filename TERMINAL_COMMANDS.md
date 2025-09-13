# 🚀 Terminal Commands Guide - AI Contract Compliance System

## 📋 Quick Start Commands

### 1. Initial Setup
```bash
# Navigate to project directory
cd "E:\Hackathon\AI Sprint\Cursor\001"

# Install Python dependencies
pip install -r requirements.txt

# Create .env file from template
copy env_example.txt .env
```

### 2. Test API Key Configuration
```bash
# Test your API keys are working
python test_api_keys.py
```

### 3. Start the Web Application
```bash
# Launch Streamlit web interface
streamlit run app.py
```

## 🔧 Detailed Setup Commands

### Environment Setup
```bash
# Check Python version (requires 3.8+)
python --version

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt

# Upgrade pip if needed
python -m pip install --upgrade pip
```

### API Key Configuration
```bash
# Interactive setup (recommended for first time)
python setup_api_keys.py

# Or manually edit .env file
notepad .env  # Windows
nano .env     # Linux/macOS
```

### Test Individual Components
```bash
# Test API key distribution
python test_api_keys.py

# Test document processing
python -c "from document_processor import DocumentProcessor; print('Document processor ready')"

# Test clause extraction
python -c "from clause_extractor import ClauseExtractor; print('Clause extractor ready')"

# Test risk analysis
python -c "from risk_analyzer import RiskAnalyzer; print('Risk analyzer ready')"

# Test compliance mapping
python -c "from compliance_mapper import ComplianceMapper; print('Compliance mapper ready')"
```

## 🖥️ Running the Application

### Web Interface (Recommended)
```bash
# Start Streamlit app
streamlit run app.py

# Start with custom port
streamlit run app.py --server.port 8502

# Start with custom host
streamlit run app.py --server.address 0.0.0.0
```

### Command Line Usage
```bash
# Run multi-agent analysis
python -c "
import asyncio
from multi_agent_system import MultiAgentSystem

async def main():
    system = MultiAgentSystem()
    result = await system.analyze_contract('path/to/your/contract.pdf')
    print('Analysis completed!')

asyncio.run(main())
"
```

### Training Custom Models
```bash
# Train models with synthetic data
python model_training.py

# Train with custom data
python -c "
from model_training import ModelTrainer
trainer = ModelTrainer()
results = trainer.train_models(use_synthetic_data=True)
print('Training completed!')
"
```

## 📊 Monitoring and Debugging

### Check System Status
```bash
# Check API key health
python -c "
from api_key_manager import APIKeyManager
manager = APIKeyManager()
status = manager.get_health_status()
print(f'Status: {status[\"status\"]}')
print(f'Available keys: {status[\"available_keys\"]}')
"

# Check usage statistics
python -c "
from api_key_manager import APIKeyManager
manager = APIKeyManager()
stats = manager.get_usage_stats()
print(f'Total calls: {stats[\"total_calls\"]}')
for key, usage in stats['usage_stats'].items():
    if usage['calls'] > 0:
        print(f'{key}: {usage[\"calls\"]} calls')
"
```

### Debug Mode
```bash
# Run with debug logging
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
exec(open('app.py').read())
"

# Test specific component with debug
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from clause_extractor import ClauseExtractor
extractor = ClauseExtractor()
print('Clause extractor initialized with debug logging')
"
```

## 🔄 Development Commands

### Code Quality Checks
```bash
# Check for syntax errors
python -m py_compile *.py

# Run linting (if you have flake8 installed)
pip install flake8
flake8 *.py

# Check imports
python -c "import sys; [print(f'✓ {mod}') for mod in ['streamlit', 'pandas', 'numpy', 'transformers', 'torch', 'google.generativeai'] if mod in sys.modules or __import__(mod)]"
```

### File Management
```bash
# Create necessary directories
mkdir models
mkdir reports
mkdir outputs

# Clean up temporary files
del *.tmp  # Windows
rm *.tmp   # Linux/macOS

# Backup your .env file
copy .env .env.backup  # Windows
cp .env .env.backup    # Linux/macOS
```

## 🚨 Troubleshooting Commands

### Common Issues
```bash
# Check if all dependencies are installed
pip list | findstr -i "streamlit pandas numpy transformers torch google"

# Reinstall problematic packages
pip uninstall google-generativeai
pip install google-generativeai

# Clear Python cache
python -c "import shutil; shutil.rmtree('__pycache__', ignore_errors=True)"

# Check environment variables
python -c "import os; print('API Keys:', [k for k in os.environ.keys() if 'GEMINI' in k])"
```

### Network and API Issues
```bash
# Test internet connectivity
ping google.com

# Test API connectivity
python -c "
import google.generativeai as genai
import os
genai.configure(api_key=os.getenv('GEMINI_API_KEY_1'))
try:
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content('Hello')
    print('✓ API connection successful')
except Exception as e:
    print(f'✗ API connection failed: {e}')
"
```

## 📈 Performance Testing

### Load Testing
```bash
# Test multiple API keys
python -c "
from api_key_manager import APIKeyManager
manager = APIKeyManager()
for i in range(10):
    key = manager.get_balanced_api_key()
    print(f'Request {i+1}: Key assigned')
"

# Test document processing speed
python -c "
import time
from document_processor import DocumentProcessor
processor = DocumentProcessor()
start = time.time()
# Add your test document path here
# result = processor.process_document('test.pdf')
end = time.time()
print(f'Processing time: {end-start:.2f} seconds')
"
```

## 🔧 Maintenance Commands

### Update Dependencies
```bash
# Update all packages
pip install --upgrade -r requirements.txt

# Update specific packages
pip install --upgrade streamlit google-generativeai

# Check for outdated packages
pip list --outdated
```

### Clean Up
```bash
# Remove virtual environment
rmdir /s venv  # Windows
rm -rf venv    # Linux/macOS

# Clear pip cache
pip cache purge

# Remove compiled Python files
find . -name "*.pyc" -delete  # Linux/macOS
for /r . %i in (*.pyc) do del "%i"  # Windows
```

## 📱 Production Deployment

### Docker Commands (if using Docker)
```bash
# Build Docker image
docker build -t contract-compliance-system .

# Run Docker container
docker run -p 8501:8501 contract-compliance-system

# Run with environment variables
docker run -p 8501:8501 -e GEMINI_API_KEY_1=your_key contract-compliance-system
```

### System Service (Linux)
```bash
# Create systemd service
sudo nano /etc/systemd/system/contract-compliance.service

# Enable and start service
sudo systemctl enable contract-compliance
sudo systemctl start contract-compliance
sudo systemctl status contract-compliance
```

## 🎯 Quick Reference

### Most Common Commands
```bash
# Start the app
streamlit run app.py

# Test API keys
python test_api_keys.py

# Setup API keys
python setup_api_keys.py

# Check system health
python -c "from api_key_manager import APIKeyManager; print(APIKeyManager().get_health_status())"
```

### Emergency Commands
```bash
# Reset API key usage stats
python -c "from api_key_manager import APIKeyManager; APIKeyManager().reset_usage_stats()"

# Force restart Streamlit
taskkill /f /im streamlit.exe  # Windows
pkill -f streamlit            # Linux/macOS
streamlit run app.py

# Clear all caches
python -c "import shutil; [shutil.rmtree(d, ignore_errors=True) for d in ['__pycache__', '.streamlit', 'models']]"
```

## 📞 Support Commands

### Get System Information
```bash
# Python version and packages
python --version
pip list

# System information
systeminfo  # Windows
uname -a    # Linux/macOS

# Disk space
dir         # Windows
df -h       # Linux/macOS
```

### Log Analysis
```bash
# View Streamlit logs
streamlit run app.py --logger.level debug

# Save logs to file
streamlit run app.py > app.log 2>&1

# Monitor logs in real-time
tail -f app.log  # Linux/macOS
Get-Content app.log -Wait  # Windows PowerShell
```

---

## 🎉 You're Ready!

After running the setup commands, your AI-Powered Contract Compliance System will be ready to analyze insurance contracts with:

- ✅ **3 Distributed Gemini API Keys** for optimal performance
- ✅ **Gemini 2.0 Flash** for fast, accurate analysis
- ✅ **Multi-Agent Architecture** for comprehensive processing
- ✅ **Web Interface** for easy document upload and analysis
- ✅ **Comprehensive Reporting** with explainable AI outputs

**Start with:** `streamlit run app.py` and open `http://localhost:8501` in your browser!

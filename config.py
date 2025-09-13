import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys - Multiple Gemini keys for load distribution
    GEMINI_API_KEY_1 = os.getenv("GEMINI_API_KEY_1")  # For clause extraction
    GEMINI_API_KEY_2 = os.getenv("GEMINI_API_KEY_2")  # For risk analysis
    GEMINI_API_KEY_3 = os.getenv("GEMINI_API_KEY_3")  # For compliance mapping
    
    # Fallback to single key if multiple keys not provided
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    
    # API Key usage mapping
    API_KEY_USAGE = {
        "clause_extraction": "GEMINI_API_KEY_1",
        "risk_analysis": "GEMINI_API_KEY_2", 
        "compliance_mapping": "GEMINI_API_KEY_3",
        "fallback": "GEMINI_API_KEY"
    }
    
    # Model Configuration
    DEFAULT_MODEL = "gemini-1.5-flash"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Insurance-specific clause categories
    INSURANCE_CLAUSE_CATEGORIES = [
        "coverage_terms",
        "exclusions", 
        "claims_obligations",
        "premium_adjustments",
        "policy_limits",
        "deductibles",
        "renewal_terms",
        "cancellation_clauses",
        "force_majeure",
        "indemnification",
        "subrogation",
        "notice_requirements",
        "dispute_resolution",
        "governing_law",
        "regulatory_compliance"
    ]
    
    # Risk severity levels
    RISK_LEVELS = {
        "CRITICAL": {"score": 5, "color": "#FF0000"},
        "HIGH": {"score": 4, "color": "#FF6600"},
        "MEDIUM": {"score": 3, "color": "#FFCC00"},
        "LOW": {"score": 2, "color": "#00CC00"},
        "MINIMAL": {"score": 1, "color": "#0066CC"}
    }
    
    # Compliance frameworks
    COMPLIANCE_FRAMEWORKS = {
        "IRDAI": "Insurance Regulatory and Development Authority of India",
        "GDPR": "General Data Protection Regulation",
        "HIPAA": "Health Insurance Portability and Accountability Act",
        "SOX": "Sarbanes-Oxley Act",
        "BASEL_III": "Basel III Capital Requirements",
        "IFRS_17": "International Financial Reporting Standard 17"
    }
    
    # File upload settings
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt']
    
    # Database settings
    DATABASE_URL = "sqlite:///compliance_review.db"
    
    # Output settings
    OUTPUT_DIR = "outputs"
    REPORTS_DIR = "reports"

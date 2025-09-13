import os
import PyPDF2
import docx
import re
from typing import List, Dict, Any
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles extraction of text from various document formats"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
            return ""
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {str(e)}")
            return ""
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error extracting text from TXT {file_path}: {str(e)}")
            return ""
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        """Process document and extract text with metadata"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        # Extract text based on file type
        if file_extension == '.pdf':
            text = self.extract_text_from_pdf(str(file_path))
        elif file_extension == '.docx':
            text = self.extract_text_from_docx(str(file_path))
        elif file_extension == '.txt':
            text = self.extract_text_from_txt(str(file_path))
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        # Clean and preprocess text
        cleaned_text = self.clean_text(text)
        
        return {
            "file_name": file_path.name,
            "file_path": str(file_path),
            "file_size": file_path.stat().st_size,
            "file_type": file_extension,
            "raw_text": text,
            "cleaned_text": cleaned_text,
            "word_count": len(cleaned_text.split()),
            "character_count": len(cleaned_text)
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\(\)\[\]\{\}\-\'\"]', ' ', text)
        
        # Remove page numbers and headers/footers
        text = re.sub(r'Page \d+ of \d+', '', text)
        text = re.sub(r'\d+\s*$', '', text, flags=re.MULTILINE)
        
        return text.strip()
    
    def split_into_sections(self, text: str) -> List[Dict[str, Any]]:
        """Split document into logical sections"""
        sections = []
        
        # Common section patterns in insurance contracts
        section_patterns = [
            r'(?i)(definitions?|definition)',
            r'(?i)(coverage|coverages?)',
            r'(?i)(exclusions?|exclusion)',
            r'(?i)(claims?|claim)',
            r'(?i)(premium|premiums?)',
            r'(?i)(deductible|deductibles?)',
            r'(?i)(policy\s+limits?|limit)',
            r'(?i)(renewal|renewals?)',
            r'(?i)(cancellation|cancel)',
            r'(?i)(force\s+majeure)',
            r'(?i)(indemnification|indemnify)',
            r'(?i)(subrogation)',
            r'(?i)(notice|notices?)',
            r'(?i)(dispute\s+resolution)',
            r'(?i)(governing\s+law)',
            r'(?i)(compliance|regulatory)'
        ]
        
        # Find section boundaries
        section_boundaries = []
        for pattern in section_patterns:
            matches = list(re.finditer(pattern, text))
            for match in matches:
                section_boundaries.append({
                    'start': match.start(),
                    'end': match.end(),
                    'title': match.group().strip(),
                    'pattern': pattern
                })
        
        # Sort by position
        section_boundaries.sort(key=lambda x: x['start'])
        
        # Create sections
        for i, boundary in enumerate(section_boundaries):
            start = boundary['start']
            end = section_boundaries[i + 1]['start'] if i + 1 < len(section_boundaries) else len(text)
            
            section_text = text[start:end].strip()
            
            if len(section_text) > 50:  # Only include substantial sections
                sections.append({
                    'title': boundary['title'],
                    'content': section_text,
                    'start_pos': start,
                    'end_pos': end,
                    'word_count': len(section_text.split())
                })
        
        return sections

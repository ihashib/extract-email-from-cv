import re
import sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from docx import Document
except ImportError:
    Document = None

def extract_emails_from_text(text):
    """Extract email addresses from text using regex"""
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(pattern, text)

def extract_from_txt(file_path):
    """Extract text from .txt file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def extract_from_pdf(file_path):
    """Extract text from PDF using pdfplumber"""
    if pdfplumber is None:
        raise ImportError("pdfplumber is not installed")
    
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def extract_from_docx(file_path):
    """Extract text from .docx file"""
    if Document is None:
        raise ImportError("python-docx is not installed")
    
    doc = Document(file_path)
    return "\n".join([paragraph.text for paragraph in doc.paragraphs])

def main():
    if len(sys.argv) != 2:
        print("Usage: python extract_emails.py <cv_file>")
        sys.exit(1)

    file_path = Path(sys.argv[1])
    
    if not file_path.exists():
        print(f"Error: File '{file_path}' not found")
        sys.exit(1)

    # Read file based on extension
    try:
        if file_path.suffix.lower() == '.txt':
            text = extract_from_txt(file_path)
        elif file_path.suffix.lower() == '.pdf':
            text = extract_from_pdf(file_path)
        elif file_path.suffix.lower() == '.docx':
            text = extract_from_docx(file_path)
        else:
            print("Error: Unsupported file format. Please use .txt, .pdf, or .docx")
            sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {str(e)}")
        sys.exit(1)

    # Extract and display emails
    emails = extract_emails_from_text(text)
    
    if emails:
        print("Found email addresses:")
        for email in set(emails):  # Remove duplicates
            print(f"  - {email}")
    else:
        print("No email addresses found")

if __name__ == "__main__":
    main()
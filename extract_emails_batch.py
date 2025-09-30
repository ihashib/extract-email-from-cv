import re
import os
import csv
from pathlib import Path
import argparse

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
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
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

def process_single_file(file_path):
    """Process a single file and return emails found"""
    file_path = Path(file_path)
    
    try:
        if file_path.suffix.lower() == '.txt':
            text = extract_from_txt(file_path)
        elif file_path.suffix.lower() == '.pdf':
            text = extract_from_pdf(file_path)
        elif file_path.suffix.lower() == '.docx':
            text = extract_from_docx(file_path)
        else:
            return None, f"Unsupported format: {file_path.suffix}"
        
        emails = extract_emails_from_text(text)
        return emails, "Success"
        
    except Exception as e:
        return None, f"Error: {str(e)}"

def find_cv_files(directory, extensions=['.pdf', '.docx', '.txt']):
    """Find all CV files in directory and subdirectories"""
    directory = Path(directory)
    cv_files = []
    
    for ext in extensions:
        cv_files.extend(directory.rglob(f'*{ext}'))
        cv_files.extend(directory.rglob(f'*{ext.upper()}'))
    
    return cv_files

def save_results_to_csv(results, output_file):
    """Save results to CSV file"""
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Filename', 'Email', 'Status'])
        
        for filename, emails, status in results:
            if emails:
                for email in emails:
                    writer.writerow([filename, email, status])
            else:
                writer.writerow([filename, '', status])

def main():
    parser = argparse.ArgumentParser(description='Extract emails from multiple CV files')
    parser.add_argument('directory', help='Directory containing CV files')
    parser.add_argument('--output', '-o', help='Output CSV file (default: emails_output.csv)',
                       default='emails_output.csv')
    parser.add_argument('--recursive', '-r', action='store_true',
                       help='Search recursively in subdirectories')
    
    args = parser.parse_args()
    
    directory = Path(args.directory)
    
    if not directory.exists():
        print(f"Error: Directory '{directory}' not found")
        return
    
    # Find CV files
    if args.recursive:
        cv_files = find_cv_files(directory)
    else:
        cv_files = find_cv_files(directory)
        cv_files = [f for f in cv_files if f.parent == directory]
    
    if not cv_files:
        print("No CV files found in the specified directory")
        return
    
    print(f"Found {len(cv_files)} CV files to process...")
    print("-" * 60)
    
    results = []
    all_emails = set()
    
    for i, cv_file in enumerate(cv_files, 1):
        print(f"Processing [{i}/{len(cv_files)}]: {cv_file.name}")
        
        emails, status = process_single_file(cv_file)
        
        if emails:
            results.append((cv_file.name, emails, status))
            all_emails.update(emails)
            print(f"  ✓ Found {len(emails)} email(s): {', '.join(emails)}")
        else:
            results.append((cv_file.name, [], status))
            print(f"  ✗ No emails found - {status}")
    
    print("-" * 60)
    
    # Save results to CSV
    save_results_to_csv(results, args.output)
    
    # Display summary
    files_with_emails = sum(1 for _, emails, _ in results if emails)
    total_emails_found = len(all_emails)
    
    print(f"\nSUMMARY:")
    print(f"Files processed: {len(cv_files)}")
    print(f"Files with emails: {files_with_emails}")
    print(f"Total unique emails found: {total_emails_found}")
    print(f"Results saved to: {args.output}")
    
    # Show all unique emails
    if all_emails:
        print(f"\nALL UNIQUE EMAILS FOUND:")
        for email in sorted(all_emails):
            print(f"  - {email}")

if __name__ == "__main__":
    main()
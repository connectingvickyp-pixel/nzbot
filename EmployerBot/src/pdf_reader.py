import pdfplumber
import os
import re
from src import config

class PDFReader:
    """Handles extraction of company names from PDF files."""

    def __init__(self, pdf_path):
        self.pdf_path = pdf_path

    def is_valid_company_name(self, name):
        """Filters out non-company names based on keywords and patterns."""
        if not name or len(name) < 2:
            return False

        # Remove lines that match ignore keywords
        for keyword in config.PDF_IGNORE_KEYWORDS:
            if keyword.lower() in name.lower():
                return False

        # Remove page numbers (e.g., "Page 1 of 10")
        if re.search(r'Page\s+\d+', name, re.IGNORECASE):
            return False

        # Remove dates (very basic check)
        if re.search(r'\d{1,2}/\d{1,2}/\d{2,4}', name):
            return False

        return True

    def get_companies(self):
        """
        Extracts company names from the PDF file.
        Removes duplicates, trims whitespace, and ignores blank rows and metadata.
        """
        if not os.path.exists(self.pdf_path):
            return []

        company_names = set()
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        for line in text.split('\n'):
                            clean_line = line.strip()
                            if self.is_valid_company_name(clean_line):
                                company_names.add(clean_line)
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return []

        return sorted(list(company_names))

import pdfplumber
import os

class PDFReader:
    """Handles extraction of company names from PDF files."""

    def __init__(self, pdf_path):
        self.pdf_path = pdf_path

    def get_companies(self):
        """
        Extracts company names from the PDF file.
        Removes duplicates, trims whitespace, and ignores blank rows.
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
                            if clean_line:
                                company_names.add(clean_line)
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return []

        return sorted(list(company_names))

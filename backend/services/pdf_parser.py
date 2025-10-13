"""
PDF parsing utility to extract text from CV/resume PDFs
"""

import PyPDF2
from io import BytesIO


def extract_text_from_pdf(pdf_file: bytes) -> str:
    """
    Extract text content from a PDF file

    Args:
        pdf_file: PDF file as bytes

    Returns:
        Extracted text as string
    """
    try:
        # Create a PDF reader object
        pdf_reader = PyPDF2.PdfReader(BytesIO(pdf_file))

        # Extract text from all pages
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"

        # Clean up the text
        text = text.strip()

        if not text:
            return "Error: No text could be extracted from the PDF"

        print(f"✅ Extracted {len(text)} characters from PDF")
        return text

    except Exception as e:
        print(f"❌ Error extracting text from PDF: {e}")
        return f"Error parsing PDF: {str(e)}"

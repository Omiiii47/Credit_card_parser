"""
Credit Card Statement Parser - Main Script

This script automatically detects the bank from PDF statements and extracts
key information like cardholder name, card number, dates, and amounts.

Usage:
    python main.py

The script will process all PDF files in the 'samples' folder.
"""

import os
import sys
from pathlib import Path
from typing import Optional, Type

from parsers import (
    BaseParser,
    HDFCParser,
    SBIParser,
    ICICIParser,
    AxisParser,
    CitiParser,
)


# List of all available parsers
AVAILABLE_PARSERS = [
    HDFCParser,
    SBIParser,
    ICICIParser,
    AxisParser,
    CitiParser,
]


def detect_bank_parser(pdf_path: str) -> Optional[Type[BaseParser]]:
    """
    Automatically detect which bank's statement this PDF is.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        Optional[Type[BaseParser]]: Parser class for the detected bank, or None
    """
    # Create a temporary parser to extract text
    try:
        from parsers.base_parser import BaseParser
        import pdfplumber
        
        # Extract text from first few pages
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            # Check first 3 pages or all pages if less than 3
            pages_to_check = min(3, len(pdf.pages))
            for i in range(pages_to_check):
                page_text = pdf.pages[i].extract_text()
                if page_text:
                    text += page_text + "\n"
        
        # Try each parser's detection method
        for parser_class in AVAILABLE_PARSERS:
            # Create a temporary instance just for detection
            temp_parser = parser_class(pdf_path)
            if temp_parser.detect_bank(text):
                return parser_class
        
        return None
    
    except Exception as e:
        print(f"Error detecting bank for {pdf_path}: {e}")
        return None


def process_pdf(pdf_path: str) -> bool:
    """
    Process a single PDF file.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        bool: True if successful, False otherwise
    """
    print(f"\nProcessing: {os.path.basename(pdf_path)}")
    print("-" * 60)
    
    # Detect the bank
    parser_class = detect_bank_parser(pdf_path)
    
    if parser_class is None:
        print(f"ERROR: Could not detect bank for {os.path.basename(pdf_path)}")
        print("   The PDF might not be from a supported bank.")
        return False
    
    # Create parser instance and parse
    try:
        parser = parser_class(pdf_path)
        data = parser.parse()
        
        # Print results
        parser.print_results()
        
        return True
    
    except Exception as e:
        print(f"ERROR: Error parsing {os.path.basename(pdf_path)}: {e}")
        return False


def main():
    """Main function to process all PDFs in the samples folder."""
    # Get the samples directory
    script_dir = Path(__file__).parent
    samples_dir = script_dir / "samples"
    
    # Check if samples directory exists
    if not samples_dir.exists():
        print(f"Error: 'samples' directory not found at {samples_dir}")
        print("Please create the 'samples' folder and add PDF files to it.")
        return
    
    # Find all PDF files
    pdf_files = list(samples_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {samples_dir}")
        print("\nPlease add credit card statement PDF files to the 'samples' folder.")
        print("Supported banks: HDFC, SBI, ICICI, Axis, Citibank")
        return
    
    print("=" * 60)
    print("Credit Card Statement Parser")
    print("=" * 60)
    print(f"Found {len(pdf_files)} PDF file(s) in samples folder")
    
    # Process each PDF
    successful = 0
    failed = 0
    
    for pdf_path in pdf_files:
        if process_pdf(str(pdf_path)):
            successful += 1
        else:
            failed += 1
    
    # Print summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Total PDFs processed: {len(pdf_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print("=" * 60)


if __name__ == "__main__":
    main()

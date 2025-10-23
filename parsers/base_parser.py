"""
Base parser class for credit card statement parsing.

This module provides an abstract base class that defines the interface
for all bank-specific parsers.
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional
import pdfplumber
import re


class BaseParser(ABC):
    """
    Abstract base class for credit card statement parsers.
    
    Each bank-specific parser should inherit from this class and implement
    the required methods to extract data from their specific PDF format.
    """
    
    def __init__(self, pdf_path: str):
        """
        Initialize the parser with a PDF file path.
        
        Args:
            pdf_path (str): Path to the PDF file to parse
        """
        self.pdf_path = pdf_path
        self.text = ""
        self.extracted_data = {
            "bank_name": self.get_bank_name(),
            "cardholder_name": None,
            "last_4_digits": None,
            "statement_date": None,
            "payment_due_date": None,
            "total_amount_due": None
        }
    
    @abstractmethod
    def get_bank_name(self) -> str:
        """
        Return the name of the bank.
        
        Returns:
            str: Bank name (e.g., "HDFC", "SBI", "ICICI", "Axis", "Citibank")
        """
        pass
    
    @abstractmethod
    def detect_bank(self, text: str) -> bool:
        """
        Detect if the PDF belongs to this bank.
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            bool: True if the PDF belongs to this bank, False otherwise
        """
        pass
    
    def extract_text_from_pdf(self) -> str:
        """
        Extract all text from the PDF file.
        
        Returns:
            str: Extracted text from all pages
        """
        text_content = []
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            return "\n".join(text_content)
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_with_regex(self, pattern: str, text: str, group: int = 1) -> Optional[str]:
        """
        Extract data using a regex pattern.
        
        Args:
            pattern (str): Regex pattern to match
            text (str): Text to search in
            group (int): Regex group to extract (default: 1)
            
        Returns:
            Optional[str]: Extracted value or None if not found
        """
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(group).strip()
        return None
    
    @abstractmethod
    def extract_cardholder_name(self) -> Optional[str]:
        """
        Extract cardholder name from the statement.
        
        Returns:
            Optional[str]: Cardholder name or None if not found
        """
        pass
    
    @abstractmethod
    def extract_last_4_digits(self) -> Optional[str]:
        """
        Extract last 4 digits of card number.
        
        Returns:
            Optional[str]: Last 4 digits or None if not found
        """
        pass
    
    @abstractmethod
    def extract_statement_date(self) -> Optional[str]:
        """
        Extract statement or billing date.
        
        Returns:
            Optional[str]: Statement date or None if not found
        """
        pass
    
    @abstractmethod
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date.
        
        Returns:
            Optional[str]: Due date or None if not found
        """
        pass
    
    @abstractmethod
    def extract_total_amount_due(self) -> Optional[str]:
        """
        Extract total amount due.
        
        Returns:
            Optional[str]: Total amount or None if not found
        """
        pass
    
    def parse(self) -> Dict[str, Optional[str]]:
        """
        Parse the PDF and extract all required fields.
        
        Returns:
            Dict[str, Optional[str]]: Dictionary containing extracted data
        """
        # Extract text from PDF
        self.text = self.extract_text_from_pdf()
        
        if not self.text:
            print(f"Warning: No text extracted from {self.pdf_path}")
            return self.extracted_data
        
        # Extract all fields
        self.extracted_data["cardholder_name"] = self.extract_cardholder_name()
        self.extracted_data["last_4_digits"] = self.extract_last_4_digits()
        self.extracted_data["statement_date"] = self.extract_statement_date()
        self.extracted_data["payment_due_date"] = self.extract_payment_due_date()
        self.extracted_data["total_amount_due"] = self.extract_total_amount_due()
        
        return self.extracted_data
    
    def print_results(self) -> None:
        """Print the extracted data in a formatted way."""
        print(f"\n{'='*60}")
        print(f"Bank: {self.extracted_data['bank_name']}")
        print(f"{'='*60}")
        print(f"Cardholder Name:      {self.extracted_data['cardholder_name']}")
        print(f"Last 4 Digits:        {self.extracted_data['last_4_digits']}")
        print(f"Statement Date:       {self.extracted_data['statement_date']}")
        print(f"Payment Due Date:     {self.extracted_data['payment_due_date']}")
        print(f"Total Amount Due:     {self.extracted_data['total_amount_due']}")
        print(f"{'='*60}\n")

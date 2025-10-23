"""
HDFC Bank credit card statement parser.

This module implements the parser for HDFC Bank credit card statements.
"""

from typing import Optional
from .base_parser import BaseParser


class HDFCParser(BaseParser):
    """Parser for HDFC Bank credit card statements."""
    
    def get_bank_name(self) -> str:
        """Return the bank name."""
        return "HDFC Bank"
    
    def detect_bank(self, text: str) -> bool:
        """
        Detect if the PDF is an HDFC Bank statement.
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            bool: True if HDFC Bank statement
        """
        keywords = ["hdfc", "hdfc bank", "housing development finance corporation"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)
    
    def extract_cardholder_name(self) -> Optional[str]:
        """
        Extract cardholder name from HDFC statement.
        
        Common patterns in HDFC statements:
        - "Dear [NAME]"
        - "Name: [NAME]"
        - "Card Member: [NAME]"
        - "[NAME] Credit Card No."
        
        Returns:
            Optional[str]: Cardholder name or None
        """
        patterns = [
            r"^([A-Z][A-Z\s]+?)\s+Credit Card No\.",  # New pattern for this format
            r"Dear\s+([A-Z][A-Za-z\s]+?)(?:\n|,)",
            r"Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card)",
            r"Card\s+Member\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|$)",
            r"(?:Mr|Ms|Mrs|Dr)\.?\s+([A-Z][A-Za-z\s]+?)(?:\n|Card Number)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                # Clean up common suffixes
                result = result.replace("Card Number", "").replace("Credit Card", "").strip()
                return result
        return None
    
    def extract_last_4_digits(self) -> Optional[str]:
        """
        Extract last 4 digits of card number from HDFC statement.
        
        Common patterns:
        - "Card ending [xxxx]"
        - "xxxx xxxx xxxx 1234"
        - "Card No: xxxx 1234"
        
        Returns:
            Optional[str]: Last 4 digits or None
        """
        patterns = [
            r"Card\s+(?:Number|No\.?|ending)\s*:?\s*(?:xxxx\s+)*(\d{4})",
            r"(?:xxxx\s+){3}(\d{4})",
            r"Card\s+ending\s+(?:in\s+)?(\d{4})",
            r"\*{4}\s*(\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result and len(result) == 4:
                return result
        return None
    
    def extract_statement_date(self) -> Optional[str]:
        """
        Extract statement date from HDFC statement.
        
        Common patterns:
        - "Statement Date: DD/MM/YYYY"
        - "Billing Date: DD-MM-YYYY"
        - "Date: DD MMM YYYY"
        - "Statement Date 19 Sep, 2025"
        
        Returns:
            Optional[str]: Statement date or None
        """
        patterns = [
            r"Statement\s+Date\s+(\d{1,2}\s+[A-Za-z]{3,9},?\s+\d{4})",  # New pattern
            r"Statement\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Billing\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+Date\s*:?\s*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
            r"Date\s+of\s+Statement\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date from HDFC statement.
        
        Common patterns:
        - "Payment Due Date: DD/MM/YYYY"
        - "Due Date: DD-MM-YYYY"
        - "Pay by: DD MMM YYYY"
        - "DUE DATE\nC61.00 09 Oct, 2025"
        
        Returns:
            Optional[str]: Payment due date or None
        """
        patterns = [
            r"DUE DATE\s+[C₹\d,\.]+\s+(\d{1,2}\s+[A-Za-z]{3,9},?\s+\d{4})",  # Updated pattern
            r"DUE DATE\s+(\d{1,2}\s+[A-Za-z]{3,9},?\s+\d{4})",
            r"Payment\s+Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Pay\s+by\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Payment\s+Due\s+Date\s*:?\s*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_total_amount_due(self) -> Optional[str]:
        """
        Extract total amount due from HDFC statement.
        
        Common patterns:
        - "Total Amount Due: Rs. 12,345.67"
        - "Amount Due: ₹12,345.67"
        - "Minimum Amount Due" (we want total, not minimum)
        - "TOTAL AMOUNT DUE\n...\n_ C61.00"
        
        Returns:
            Optional[str]: Total amount due or None
        """
        patterns = [
            r"_\s+C([\d,]+\.?\d*)",  # Simple pattern for "_ C61.00" format
            r"TOTAL\s+AMOUNT\s+DUE.*?[_\s]+C\s*([\d,]+\.?\d*)",  # Multi-line pattern with C symbol
            r"TOTAL\s+AMOUNT\s+DUE\s+[_\s]*[C₹]\s*([\d,]+\.?\d*)",
            r"Total\s+Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR|C)?\s*([\d,]+\.?\d*)",
            r"Total\s+Due\s*:?\s*(?:Rs\.?|₹|INR|C)?\s*([\d,]+\.?\d*)",
            r"Payment\s+Amount\s*:?\s*(?:Rs\.?|₹|INR|C)?\s*([\d,]+\.?\d*)",
            r"Amount\s+Payable\s*:?\s*(?:Rs\.?|₹|INR|C)?\s*([\d,]+\.?\d*)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return f"Rs. {result}"
        return None

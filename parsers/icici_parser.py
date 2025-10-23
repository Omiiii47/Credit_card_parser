"""
ICICI Bank credit card statement parser.

This module implements the parser for ICICI Bank credit card statements.
"""

from typing import Optional
from .base_parser import BaseParser


class ICICIParser(BaseParser):
    """Parser for ICICI Bank credit card statements."""
    
    def get_bank_name(self) -> str:
        """Return the bank name."""
        return "ICICI Bank"
    
    def detect_bank(self, text: str) -> bool:
        """
        Detect if the PDF is an ICICI Bank statement.
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            bool: True if ICICI Bank statement
        """
        keywords = ["icici", "icici bank"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)
    
    def extract_cardholder_name(self) -> Optional[str]:
        """
        Extract cardholder name from ICICI statement.
        
        Common patterns in ICICI statements:
        - "Primary Cardholder: [NAME]"
        - "Name: [NAME]"
        - "[NAME] Card Member Since"
        
        Returns:
            Optional[str]: Cardholder name or None
        """
        patterns = [
            r"Primary\s+(?:Card\s+)?(?:Holder|Member)\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card)",
            r"Cardholder\s+Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card)",
            r"Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card Number|Address)",
            r"Dear\s+(?:Mr|Ms|Mrs|Dr)?\.?\s*([A-Z][A-Za-z\s]+?)(?:\n|,)",
            r"([A-Z][A-Za-z\s]{5,40})\s+Card\s+Member\s+Since",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                result = result.replace("Card Number", "").replace("Address", "").strip()
                return result
        return None
    
    def extract_last_4_digits(self) -> Optional[str]:
        """
        Extract last 4 digits of card number from ICICI statement.
        
        Common patterns:
        - "Card Number: XXXX-XXXX-XXXX-1234"
        - "Card No.: xxxx xxxx xxxx 1234"
        - "ending 1234"
        
        Returns:
            Optional[str]: Last 4 digits or None
        """
        patterns = [
            r"Card\s+Number\s*:?\s*(?:X{4}[-\s]){3}(\d{4})",
            r"Card\s+No\.?\s*:?\s*(?:xxxx[-\s])*(\d{4})",
            r"Card\s+ending\s+(?:in\s+)?(\d{4})",
            r"(?:XXXX[-\s]){3}(\d{4})",
            r"\*{4}[-\s]\*{4}[-\s]\*{4}[-\s](\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result and len(result) == 4:
                return result
        return None
    
    def extract_statement_date(self) -> Optional[str]:
        """
        Extract statement date from ICICI statement.
        
        Common patterns:
        - "Statement Date: DD/MM/YYYY"
        - "Statement as of: DD-MM-YYYY"
        - "Billing Cycle: ... - DD/MM/YYYY"
        
        Returns:
            Optional[str]: Statement date or None
        """
        patterns = [
            r"Statement\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+as\s+of\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Billing\s+(?:Cycle|Period)\s*:?.*?[-–]\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Date\s+of\s+Statement\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+Date\s*:?\s*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date from ICICI statement.
        
        Common patterns:
        - "Payment Due Date: DD/MM/YYYY"
        - "Due Date: DD-MM-YYYY"
        - "Pay by DD/MM/YYYY"
        
        Returns:
            Optional[str]: Payment due date or None
        """
        patterns = [
            r"Payment\s+Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Pay\s+by\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Payment\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Due\s+Date\s*:?\s*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_total_amount_due(self) -> Optional[str]:
        """
        Extract total amount due from ICICI statement.
        
        Common patterns:
        - "Total Amount Due: Rs. 12,345.67"
        - "Total Outstanding: ₹12,345.67"
        - "Amount Due: Rs 12,345.67"
        
        Returns:
            Optional[str]: Total amount due or None
        """
        patterns = [
            r"Total\s+Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Total\s+Outstanding\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"New\s+Balance\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Current\s+Outstanding\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return f"Rs. {result}"
        return None

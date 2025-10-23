"""
Citibank credit card statement parser.

This module implements the parser for Citibank credit card statements.
"""

from typing import Optional
from .base_parser import BaseParser


class CitiParser(BaseParser):
    """Parser for Citibank credit card statements."""
    
    def get_bank_name(self) -> str:
        """Return the bank name."""
        return "Citibank"
    
    def detect_bank(self, text: str) -> bool:
        """
        Detect if the PDF is a Citibank statement.
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            bool: True if Citibank statement
        """
        keywords = ["citibank", "citi bank", "citi card"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)
    
    def extract_cardholder_name(self) -> Optional[str]:
        """
        Extract cardholder name from Citibank statement.
        
        Common patterns in Citibank statements:
        - "Cardholder Name: [NAME]"
        - "Account Holder: [NAME]"
        - "Dear [NAME]"
        
        Returns:
            Optional[str]: Cardholder name or None
        """
        patterns = [
            r"Cardholder\s+Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Account|Card)",
            r"Account\s+Holder\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Account Number)",
            r"Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card Number|Account)",
            r"Dear\s+(?:Mr|Ms|Mrs|Dr)?\.?\s*([A-Z][A-Za-z\s]+?)(?:\n|,)",
            r"(?:Mr|Ms|Mrs|Dr)\.?\s+([A-Z][A-Za-z\s]{5,40})(?:\n|Account Number)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                result = result.replace("Card Number", "").replace("Account", "").strip()
                return result
        return None
    
    def extract_last_4_digits(self) -> Optional[str]:
        """
        Extract last 4 digits of card number from Citibank statement.
        
        Common patterns:
        - "Card ending in 1234"
        - "Account Number: xxxx-xxxx-xxxx-1234"
        - "Card No: **** **** **** 1234"
        
        Returns:
            Optional[str]: Last 4 digits or None
        """
        patterns = [
            r"Card\s+ending\s+in\s+(\d{4})",
            r"(?:Account|Card)\s+Number\s*:?\s*(?:xxxx[-\s]){3}(\d{4})",
            r"Card\s+No\.?\s*:?\s*(?:\*{4}[-\s]){3}(\d{4})",
            r"(?:XXXX[-\s]){3}(\d{4})",
            r"Account\s+ending\s+(?:in\s+)?(\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result and len(result) == 4:
                return result
        return None
    
    def extract_statement_date(self) -> Optional[str]:
        """
        Extract statement date from Citibank statement.
        
        Common patterns:
        - "Statement Date: DD/MM/YYYY"
        - "Closing Date: DD-MM-YYYY"
        - "Statement Period: ... through DD/MM/YYYY"
        
        Returns:
            Optional[str]: Statement date or None
        """
        patterns = [
            r"Statement\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Closing\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+Period\s*:?.*?(?:through|to)\s+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Date\s+of\s+Statement\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+Date\s*:?\s*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
            r"Closing\s+Date\s*:?\s*([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date from Citibank statement.
        
        Common patterns:
        - "Payment Due Date: DD/MM/YYYY"
        - "Due Date: DD-MM-YYYY"
        - "Payment Must Be Received By: DD/MM/YYYY"
        
        Returns:
            Optional[str]: Payment due date or None
        """
        patterns = [
            r"Payment\s+Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Due\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Payment\s+(?:Must\s+Be\s+)?Received\s+By\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Pay\s+by\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Due\s+Date\s*:?\s*([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return result
        return None
    
    def extract_total_amount_due(self) -> Optional[str]:
        """
        Extract total amount due from Citibank statement.
        
        Common patterns:
        - "New Balance: $12,345.67" or "Rs. 12,345.67"
        - "Total Amount Due: ₹12,345.67"
        - "Current Balance: Rs 12,345.67"
        
        Returns:
            Optional[str]: Total amount due or None
        """
        patterns = [
            r"New\s+Balance\s*:?\s*(?:Rs\.?|₹|INR|\$)?\s*([\d,]+\.?\d*)",
            r"Total\s+Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR|\$)?\s*([\d,]+\.?\d*)",
            r"Total\s+Balance\s*:?\s*(?:Rs\.?|₹|INR|\$)?\s*([\d,]+\.?\d*)",
            r"Current\s+Balance\s*:?\s*(?:Rs\.?|₹|INR|\$)?\s*([\d,]+\.?\d*)",
            r"Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR|\$)?\s*([\d,]+\.?\d*)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return f"Rs. {result}"
        return None

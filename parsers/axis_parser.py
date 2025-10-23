"""
Axis Bank credit card statement parser.

This module implements the parser for Axis Bank credit card statements.
"""

from typing import Optional
from .base_parser import BaseParser


class AxisParser(BaseParser):
    """Parser for Axis Bank credit card statements."""
    
    def get_bank_name(self) -> str:
        """Return the bank name."""
        return "Axis Bank"
    
    def detect_bank(self, text: str) -> bool:
        """
        Detect if the PDF is an Axis Bank statement.
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            bool: True if Axis Bank statement
        """
        keywords = ["axis bank", "axis"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)
    
    def extract_cardholder_name(self) -> Optional[str]:
        """
        Extract cardholder name from Axis statement.
        
        Common patterns in Axis statements:
        - "Name of Card Member: [NAME]"
        - "Cardholder: [NAME]"
        - "Dear [NAME]"
        - "Card No: 539494******6869 Name ROHIT RAJESH GURAV"
        
        Returns:
            Optional[str]: Cardholder name or None
        """
        patterns = [
            r"Card No:.*?Name\s+([A-Z][A-Z\s]+?)(?:\n|\d)",  # New pattern for this format
            r"Name\s+of\s+Card\s+Member\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card)",
            r"Cardholder\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card Number)",
            r"Card\s+Member\s+Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card)",
            r"Dear\s+(?:Mr|Ms|Mrs|Dr)?\.?\s*([A-Z][A-Za-z\s]+?)(?:\n|,)",
            r"Name\s*:?\s*([A-Z][A-Za-z\s]+?)(?:\n|Card Number|Address)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                result = result.replace("Card Number", "").replace("Address", "").strip()
                return result
        return None
    
    def extract_last_4_digits(self) -> Optional[str]:
        """
        Extract last 4 digits of card number from Axis statement.
        
        Common patterns:
        - "Card Number: XXXXXXXXXXXX1234"
        - "Card No: xxxx xxxx xxxx 1234"
        - "Card ending 1234"
        - "539494******6869"
        
        Returns:
            Optional[str]: Last 4 digits or None
        """
        patterns = [
            r"Credit Card Number\s+(\d{6})\*+(\d{4})",  # New pattern: 539494******6869
            r"Card No:?\s+(\d{6})\*+(\d{4})",
            r"Card\s+Number\s*:?\s*(?:X{12}|x{12})(\d{4})",
            r"Card\s+No\.?\s*:?\s*(?:xxxx\s+){3}(\d{4})",
            r"Card\s+ending\s+(?:with\s+)?(\d{4})",
            r"(?:X{4}\s+){3}(\d{4})",
            r"\*{12}(\d{4})",
        ]
        
        for pattern in patterns:
            match = self.extract_with_regex(pattern, self.text, group=0)
            if match:
                # Extract just the last 4 digits
                digits = match[-4:] if match[-4:].isdigit() else None
                if digits and len(digits) == 4:
                    return digits
        return None
    
    def extract_statement_date(self) -> Optional[str]:
        """
        Extract statement date from Axis statement.
        
        Common patterns:
        - "Statement Date: DD/MM/YYYY"
        - "Statement Generation Date" in header, date on next line
        - "14/08/2025 - 12/09/2025 03/10/2025 12/09/2025" (last date is statement date)
        
        Returns:
            Optional[str]: Statement date or None
        """
        # Special handling for Axis table format: dates appear as "DD/MM/YYYY - DD/MM/YYYY DD/MM/YYYY DD/MM/YYYY"
        # The last date is the Statement Generation Date
        import re
        match = re.search(r'(\d{2}/\d{2}/\d{4})\s*-\s*(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})', self.text)
        if match:
            return match.group(4)  # 4th date is statement generation date
        
        patterns = [
            r"Statement\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Billing\s+Date\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"Statement\s+Period\s*:?.*?[-–]\s+(\d{1,2}/\d{1,2}/\d{4})",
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
        Extract payment due date from Axis statement.
        
        Common patterns:
        - "Payment Due Date: DD/MM/YYYY"
        - "Payment Due Date" in header, date on next line
        - "14/08/2025 - 12/09/2025 03/10/2025 12/09/2025" (3rd date is payment due date)
        
        Returns:
            Optional[str]: Payment due date or None
        """
        # Special handling for Axis table format: dates appear as "DD/MM/YYYY - DD/MM/YYYY DD/MM/YYYY DD/MM/YYYY"
        # The 3rd date is the Payment Due Date
        import re
        match = re.search(r'(\d{2}/\d{2}/\d{4})\s*-\s*(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})', self.text)
        if match:
            return match.group(3)  # 3rd date is payment due date
        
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
        Extract total amount due from Axis statement.
        
        Common patterns:
        - "Total Amount Due: Rs. 12,345.67"
        - "Total Outstanding: ₹12,345.67"
        - "Payment Due: Rs 12,345.67"
        
        Returns:
            Optional[str]: Total amount due or None
        """
        patterns = [
            r"Total\s+Amount\s+Due\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Payment\s+Due\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Total\s+Outstanding\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Amount\s+Payable\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
            r"Total\s+Balance\s*:?\s*(?:Rs\.?|₹|INR)?\s*([\d,]+\.?\d*)",
        ]
        
        for pattern in patterns:
            result = self.extract_with_regex(pattern, self.text)
            if result:
                return f"Rs. {result}"
        return None

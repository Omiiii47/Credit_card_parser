# Credit Card Statement Parser

A Python application that automatically extracts key information from credit card statements (PDF format) from multiple Indian banks.

## Features

- ✅ Supports 5 major Indian banks:
  - HDFC Bank
  - State Bank of India (SBI)
  - ICICI Bank
  - Axis Bank
  - Citibank

- ✅ Extracts 5 key data points:
  1. **Cardholder Name**
  2. **Last 4 digits of card number**
  3. **Statement/Billing Date**
  4. **Payment Due Date**
  5. **Total Amount Due**

- ✅ Automatic bank detection from PDF content
- ✅ Uses regex patterns tailored for each bank's format
- ✅ Object-oriented design with base parser class
- ✅ Batch processing of multiple PDFs

## Project Structure

```
credit_card_parser/
├── parsers/
│   ├── __init__.py          # Package initialization
│   ├── base_parser.py       # Abstract base class
│   ├── hdfc_parser.py       # HDFC Bank parser
│   ├── sbi_parser.py        # SBI parser
│   ├── icici_parser.py      # ICICI Bank parser
│   ├── axis_parser.py       # Axis Bank parser
│   └── citi_parser.py       # Citibank parser
├── samples/                 # Place your PDF files here
├── main.py                  # Main script
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download this project**

2. **Navigate to the project directory**
   ```cmd
   cd Credit_card_parser
   ```

3. **Install required dependencies**
   ```cmd
   pip install -r requirements.txt
   ```

   This will install:
   - `pdfplumber` - For extracting text from PDF files
   - `python-dateutil` - For date parsing utilities

## Usage

### Quick Start

1. **Add PDF files to the samples folder**
   ```
   Place your credit card statement PDFs in the 'samples' folder
   ```

2. **Run the parser**
   ```cmd
   python main.py
   ```

3. **View the results**
   The script will automatically:
   - Detect the bank from each PDF
   - Extract all 5 data points
   - Display formatted results on screen

### Example Output

```
============================================================
Credit Card Statement Parser
============================================================
Found 2 PDF file(s) in samples folder

Processing: hdfc_statement.pdf
------------------------------------------------------------

============================================================
Bank: HDFC Bank
============================================================
Cardholder Name:      JOHN DOE
Last 4 Digits:        1234
Statement Date:       15/09/2025
Payment Due Date:     05/10/2025
Total Amount Due:     Rs. 25,430.50
============================================================

Processing: sbi_statement.pdf
------------------------------------------------------------

============================================================
Bank: State Bank of India
============================================================
Cardholder Name:      JANE SMITH
Last 4 Digits:        5678
Statement Date:       20/09/2025
Payment Due Date:     10/10/2025
Total Amount Due:     Rs. 15,250.00
============================================================

============================================================
Summary
============================================================
Total PDFs processed: 2
✅ Successful: 2
❌ Failed: 0
============================================================
```

## How It Works

### 1. Bank Detection
The parser automatically identifies the bank by scanning the PDF text for bank-specific keywords:
- "HDFC" or "Housing Development Finance Corporation" → HDFC Bank
- "State Bank of India" or "SBI Card" → SBI
- "ICICI Bank" → ICICI
- "Axis Bank" → Axis
- "Citibank" or "Citi Card" → Citibank

### 2. Data Extraction
Each bank parser uses multiple regex patterns to extract data, trying different patterns to handle format variations:

**Example patterns for cardholder name:**
- `Dear [NAME]`
- `Name: [NAME]`
- `Cardholder: [NAME]`

**Example patterns for card number:**
- `Card Number: XXXX XXXX XXXX 1234`
- `Card ending 1234`
- `xxxx xxxx xxxx 1234`

**Example patterns for dates:**
- `Statement Date: DD/MM/YYYY`
- `Due Date: DD-MM-YYYY`
- `DD MMM YYYY`

**Example patterns for amounts:**
- `Total Amount Due: Rs. 12,345.67`
- `Total Outstanding: ₹12,345.67`
- `Amount Payable: Rs 12,345.67`

### 3. Architecture

The project uses an object-oriented design:

```
BaseParser (Abstract)
├── extract_text_from_pdf()
├── extract_with_regex()
├── parse()
└── print_results()
    ↓ Inherited by
    ├── HDFCParser
    ├── SBIParser
    ├── ICICIParser
    ├── AxisParser
    └── CitiParser
```

Each bank-specific parser implements:
- `get_bank_name()` - Returns bank name
- `detect_bank()` - Checks if PDF belongs to this bank
- `extract_cardholder_name()` - Extracts name
- `extract_last_4_digits()` - Extracts card digits
- `extract_statement_date()` - Extracts billing date
- `extract_payment_due_date()` - Extracts due date
- `extract_total_amount_due()` - Extracts amount

## Customization

### Adding a New Bank

To add support for a new bank:

1. Create a new parser file in `parsers/` (e.g., `kotak_parser.py`)

2. Implement the parser class:
```python
from .base_parser import BaseParser

class KotakParser(BaseParser):
    def get_bank_name(self) -> str:
        return "Kotak Mahindra Bank"
    
    def detect_bank(self, text: str) -> bool:
        return "kotak" in text.lower()
    
    # Implement other required methods...
```

3. Add it to `parsers/__init__.py`:
```python
from .kotak_parser import KotakParser
__all__ = [..., 'KotakParser']
```

4. Add it to `main.py`:
```python
from parsers import (..., KotakParser)
AVAILABLE_PARSERS = [..., KotakParser]
```

### Modifying Regex Patterns

Each parser has multiple regex patterns for flexibility. If extraction fails:

1. Open the relevant parser file (e.g., `hdfc_parser.py`)
2. Locate the extraction method (e.g., `extract_cardholder_name()`)
3. Add or modify the regex patterns in the `patterns` list
4. Test with your PDF

## Troubleshooting

### No data extracted
- **Check PDF format**: Ensure the PDF contains searchable text (not just images)
- **Review patterns**: Some banks may have different statement formats
- **Add debug**: Uncomment `print(self.text)` in the parser to see extracted text

### Bank not detected
- **Verify keywords**: Check if the bank name appears in the PDF
- **Update detection**: Modify the `detect_bank()` method with additional keywords

### Wrong data extracted
- **Adjust regex**: Fine-tune the regex patterns for your specific statement format
- **Check order**: Patterns are tried in order; more specific patterns should come first

## Dependencies

- **pdfplumber** (0.11.0): PDF text extraction library
- **python-dateutil** (2.8.2): Date parsing utilities

## Limitations

- Works only with PDF files containing searchable text
- Scanned/image-only PDFs require OCR (not included)
- Regex patterns may need adjustment for different statement formats
- Currently supports Indian banks only

## Future Enhancements

- [ ] Add OCR support for scanned PDFs
- [ ] Export results to CSV/Excel
- [ ] Web interface for uploading PDFs
- [ ] Support for international banks
- [ ] Transaction-level data extraction
- [ ] Data visualization dashboard

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to:
- Add support for more banks
- Improve regex patterns
- Add new features
- Report issues

## Author

Created as a utility for parsing credit card statements from multiple banks.

---

**Note**: This tool is for personal use only. Always handle financial documents securely and never share sensitive information.

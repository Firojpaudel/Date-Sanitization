# Date Sanitizer Engine for Text-to-Speech (TTS)

This engine is a production-grade finite-state machine designed to detect, interpret, and verbalize dates within text. It is specifically optimized for Text-to-Speech (TTS) pipelines where numeric dates must be converted into natural-sounding speech.

## Project Structure

The project follows a modular architecture to ensure maintainability and separation of concerns:

```
app/
├── __init__.py
├── utils/
│   ├── __init__.py
│   ├── constants/
│   │   ├── __init__.py
│   │   ├── language.py          # Definitions for LanguageEnum and DateStructure
│   │   ├── log_msg.py           # Centralized templates for consistent logging
│   │   └── nepali_date_names.py # COMPREHENSIVE Nepali month/weekday variants
│   ├── numeral/
│   │   ├── __init__.py
│   │   ├── base_number.py       # Abstract interface for number-to-word conversion
│   │   ├── english_number.py    # Implementation for Western numbering systems
│   │   ├── nepali_number.py     # Implementation for South Asian numbering systems
│   │   └── map_num_to_words.py  # Utility for mapping numbers to words
│   └── text/
│       ├── __init__.py
│       └── date_sanitizer.py     # Core detection, parsing, and verbalization logic
```

## Technical Implementation

The engine operates as a 5-state pipeline:

1. **Detection**: Uses complex regular expressions to identify potential date strings in varied formats.
2. **Normalization**: Converts non-ASCII numerals (e.g., Devanagari) to standard ASCII digits.
3. **Structure Classification**: Analyzes the position of components to determine if a date is YMD, DMY, MDY, or a partial representation.
4. **Ambiguity Resolution**: Applies a universal **DMY** default for ambiguous numeric dates (e.g., `01/02/2025` is February 1st).
5. **Verbalization**: Converts components into natural language, with specific support for literal prefix/suffix preservation.

## Key Features

### 1. Literal Verbalization
The engine follows a "verbalize what is written" policy. It captures and preserves exact prefixes and suffixes from the input (e.g., "सन्", "वि.सं.", "विक्रम सम्बत", "Year", "साल").

### 2. Strict Numeric Separators
To prevent Text-to-Speech (TTS) hallucinations (e.g., misinterpreting "Room 4.05" as a date), purely numeric dates are only detected if they use `/` or `-` as separators. Dates using `.` or spaces between digits are intentionally bypassed to act as standard numbers.

### 3. Comprehensive Variant Support
Detection is robust against spelling variations and abbreviations:
- **Months**: Supports variants like **साउन**, **भदौ**, **असोज**, **पुस/पुष**, **जेष्ठ**, etc.
- **Weekdays**: Automatically expands abbreviations (e.g., **Mon.** -> **Monday**, **सोम.** -> **सोमबार**).

### 4. Simplified Nepali Style
Numeric dates in Nepali are verbalized in a literal and natural flow: `{year} साल {month} महिना {day} गते`.

### 5. Context-Aware Language Detection
The engine intelligently determines the output language based on the presence of Devanagari script. If a string is purely ASCII (even in Nepali mode), it remains in English to prevent unintended "translation" of English content.

## Handled Date Formats

### Numeric Formats
- **Standard**: `15/01/2025`, `2025-01-15`.
- **Devanagari**: `१५/०१/२०८१` (Automatically normalized and verbalized).

### Natural & Mixed Formats
- **Full Names**: `January 15, 2025`, `सोमबार माघ १५ २०८१`.
- **Abbreviated**: `Mon, Jan 15`, `सोम माघ १५`.
- **Ordinal**: `March 3rd`, `१५ गते बैशाख`.

## Usage Example

```python
from app.utils.text.date_sanitizer import sanitize_english, sanitize_nepali

# English Natural style
print(sanitize_english("Mon, Jan 15, 2025")) 
# Output: "Monday, January, fifteenth, twenty twenty five"

# Nepali Literal style
print(sanitize_nepali("२०३०/०१/०१ को मिति।"))
# Output: "दुई हजार तीस साल एक महिना एक गते को मिति।"
```

## Testing and Verification

Run the exhaustive production test suite to verify all logic:

```bash
python test_production.py
```

See other outputs here: [results_final_normalized_v11.txt](results_final_normalized_v11.txt)

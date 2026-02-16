"""
Log messages for the date sanitization system.
Centralized message templates for consistency.
"""

# Date Detection Messages
DATE_DETECTION_STARTED = "Starting date detection in text"
DATE_DETECTION_COMPLETED = "Date detection completed. Found {count} date(s)"
NO_DATES_FOUND = "No dates found in text"

# Date Parsing Messages
DATE_PARSING_STARTED = "Parsing detected date: {date_str}"
DATE_PARSING_SUCCESS = "Successfully parsed date with structure: {structure}"
DATE_PARSING_FAILED = "Failed to parse date: {date_str}"

# Date Normalization Messages
DATE_NORMALIZATION_STARTED = "Normalizing date string"
DEVANAGARI_DETECTED = "Devanagari numerals detected in date"
DATE_NORMALIZED = "Date normalized from Devanagari to ASCII"

# Ambiguity Resolution Messages
AMBIGUOUS_DATE_DETECTED = "Ambiguous date structure detected: {date_str}"
APPLYING_LOCALE_DEFAULT = "Applying locale default format: {format} for language: {language}"
FALLING_BACK_SAFE_MODE = "Date too ambiguous, falling back to safe character-by-character reading"

# Verbalization Messages
DATE_VERBALIZATION_STARTED = "Generating spoken form for date"
DATE_VERBALIZATION_COMPLETED = "Date verbalized successfully: {output}"

# Error Messages
INVALID_DATE_FORMAT = "Invalid date format encountered: {date_str}"
UNSUPPORTED_LANGUAGE = "Unsupported language code: {language}"
DATE_COMPONENT_MISSING = "Required date component missing: {component}"
REGEX_MATCH_FAILED = "Regex pattern matching failed for: {pattern}"

# Processing Messages
PROCESSING_SINGLE_DATE = "Processing single date: {date_str}"
PROCESSING_MULTIPLE_DATES = "Processing {count} dates in text"
DATE_REPLACED_IN_TEXT = "Date replaced in text at position {start}-{end}"

# Configuration Messages
SANITIZER_INITIALIZED = "Date sanitizer initialized with language: {language}"
NUMBER_CONVERTER_LOADED = "Number converter loaded for language: {language}"

# Validation Messages
VALIDATING_DATE_COMPONENTS = "Validating date components: day={day}, month={month}, year={year}"
DATE_COMPONENTS_VALID = "Date components validated successfully"
DATE_COMPONENTS_INVALID = "Invalid date components detected"

# Performance Messages
PROCESSING_TIME = "Date sanitization completed in {time_ms}ms"

# Warning Messages
PARTIAL_DATE_WARNING = "Partial date detected (missing year or day)"
TWO_DIGIT_YEAR_WARNING = "Two-digit year detected, ambiguity possible"
AMBIGUOUS_MONTH_DAY = "Ambiguous month/day values (both <= 12)"

# Success Messages
TEXT_SANITIZATION_SUCCESS = "Text sanitization completed successfully"
ALL_DATES_PROCESSED = "All {count} dates processed and verbalized"

# Debug Messages
DEBUG_REGEX_GROUPS = "Regex groups matched: {groups}"
DEBUG_DATE_COMPONENTS = "Parsed components: {components}"
DEBUG_VERBALIZATION_PARTS = "Verbalization parts: {parts}"

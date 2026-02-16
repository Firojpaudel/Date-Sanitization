"""
Date Sanitization Engine for Text-to-Speech (TTS)
Production-ready implementation following application architecture patterns.

5-STATE PROCESSING:
1. DETECTION - Find dates in text
2. NORMALIZATION - Convert Devanagari to ASCII
3. STRUCTURE CLASSIFICATION - Determine date format (YMD, DMY, MDY, etc.)
4. AMBIGUITY HANDLING - Apply locale defaults for ambiguous dates
5. VERBALIZATION - Generate natural spoken form

Note: We do NOT try to determine if a date is BS (Bikram Sambat) or AD (Gregorian).
This is ambiguous and unnecessary. We simply verbalize what's written:
- If text has "बैशाख", we say "बैशाख"
- If text has "January", we say the Nepali word for January
- Years are just verbalized as numbers: "२०८१" → "दुई हजार एकासी"
"""

import re
import logging
from typing import Optional, List, Tuple
from dataclasses import dataclass

from app.utils.constants.language import (
    LanguageEnum,
    DateStructure,
    Calendar,
    SuffixType,
    TokenCategory
)
from app.utils.constants import log_msg, nepali_date_names
from app.utils.numeral.english_number import EnglishNumberToWord
from app.utils.numeral.nepali_number import NepaliNumberToWord
from app.utils.acronyms import english_acronyms, nepali_acronyms


logger = logging.getLogger(__name__)


@dataclass
class DateComponents:
    """Parsed date components"""
    day: Optional[str] = None
    month: Optional[str] = None  # Can be numeric or name
    year: Optional[str] = None
    weekday: Optional[str] = None
    structure: DateStructure = DateStructure.AMBIGUOUS
    calendar: Calendar = Calendar.AD
    suffix: SuffixType = SuffixType.NONE
    separator: str = "/"
    has_ordinal: bool = False
    month_is_name: bool = False
    is_numeric_only: bool = False
    suffix_as_prefix: bool = False
    raw_suffix: Optional[str] = None


class DatePattern:
    """Compiled regex patterns for date detection"""

    # Devanagari digits
    DEVANAGARI_DIGITS = "०१२३४५६७८९"
    DEVANAGARI_MAP = str.maketrans("०१२३४५६७८९।", "0123456789.")

    # Month names
    ENGLISH_MONTHS_FULL = [
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december"
    ]

    ENGLISH_MONTHS_SHORT = [
        "jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "sept", "oct", "nov", "dec"
    ]

    NEPALI_MONTHS = nepali_date_names.NEPALI_MONTHS_PRIMARY
    NEPALI_WEEKDAYS = nepali_date_names.NEPALI_WEEKDAYS_PRIMARY

    # Suffixes
    AD_SUFFIXES = [r"AD", r"ई\.सं\.", r"ईसं"]
    BS_SUFFIXES = [r"BS", r"वि\.सं\.", r"विसं"]

    # Natural Month Lists for Gregorian/BS mapping
    NEPALI_MONTHS_GREGORIAN = nepali_date_names.NEPALI_MONTHS_GREGORIAN

    # Month enum pattern
    MONTH_ENUM = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    NEPALI_MONTH_ENUM = r"(?:" + "|".join(nepali_date_names.NEPALI_MONTH_MAP.keys()) + ")"
    WEEKDAY_ENUM = r"(?:" + "|".join(nepali_date_names.NEPALI_WEEKDAYS_PRIMARY + list(nepali_date_names.NEPALI_WEEKDAY_VARIANTS.keys())) + r"|Sun(?:day)?|Mon(?:day)?|Tue(?:sday)?|Wed(?:nesday)?|Thu(?:rsday)?|Fri(?:day)?|Sat(?:urday)?)"
    ORDINAL = r"(?:[\s]*st|[\s]*nd|[\s]*rd|[\s]*th|[\s]*गते)?"

    SUFFIX_PATTERN = r"(?:AD|BS|ई\.सं\.|ईसं|वि\.सं\.|विसं|सन्|विक्रम सम्बत|बिक्रम सम्बत|विक्रम संवत्|Year|साल)"

    # Unified FSA Regex - captures many permutations in a single pass
    # Groups: Y, M, D, W (Weekday), S (Suffix)
    FSA_PATTERN = re.compile(
        # YYYY/MM/DD or YYYY-MM-DD
        r"(?P<Y1>\d{4})[/\-](?P<M1>\d{1,2})[/\-](?P<D1>\d{1,2})(?!\d)(?P<S1>[\s]*" + SUFFIX_PATTERN + r")?|"
        # DD/MM/YYYY
        r"(?P<D2>\d{1,2})[/\-](?P<M2>\d{1,2})[/\-](?P<Y2>\d{4})(?!\d)(?P<S2>[\s]*" + SUFFIX_PATTERN + r")?|"
        # Month DD, YYYY
        rf"(?P<M3>{MONTH_ENUM}|{NEPALI_MONTH_ENUM})[\s,]+(?P<D3>\d{{1,2}})(?!\d){ORDINAL}(?:[\s,]+(?P<Y3>\d{{4}})(?!\d))?(?P<S3>[\s]*" + SUFFIX_PATTERN + r")?|"
        # Weekday, Month DD, YYYY
        rf"(?P<W4>{WEEKDAY_ENUM})(?:\.?)[\s,]+(?P<M4>{MONTH_ENUM}|{NEPALI_MONTH_ENUM})[\s,]+(?P<D4>\d{{1,2}})(?!\d){ORDINAL}(?:[\s,]+(?P<Y4>\d{{4}})(?!\d))?(?P<S4>[\s]*" + SUFFIX_PATTERN + r")?|"
        # DD Month YYYY
        rf"(?P<D5>\d{{1,2}})(?!\d){ORDINAL}[\s,]+(?P<M5>{MONTH_ENUM}|{NEPALI_MONTH_ENUM})(?:[\s,]+(?P<Y5>\d{{4}})(?!\d))?(?P<S5>[\s]*" + SUFFIX_PATTERN + r")?|"
        # Year Suffix (e.g. 2081 BS)
        r"(?P<Y6>\d{4})(?!\d)(?P<S6>[\s]*" + SUFFIX_PATTERN + r")|"
        # Suffix Year (e.g. BS 2081)
        r"(?P<S7>" + SUFFIX_PATTERN + r")[\s]+(?P<Y7>\d{4})(?!\d)",
        re.IGNORECASE
    )

    @classmethod
    def normalize_devanagari(cls, text: str) -> str:
        """Convert Devanagari digits to ASCII"""
        return text.translate(cls.DEVANAGARI_MAP)

    @classmethod
    def has_devanagari_digits(cls, text: str) -> bool:
        """Check if text contains Devanagari digits"""
        return any(c in cls.DEVANAGARI_DIGITS for c in text)

    @classmethod
    def month_name_to_number(cls, month_name: str) -> Optional[str]:
        """Convert month name to number (01-12)"""
        month_lower = month_name.lower()

        # Check full names
        for i, month in enumerate(cls.ENGLISH_MONTHS_FULL, 1):
            if month_lower == month:
                return str(i).zfill(2)

        # Check short names
        for i, month in enumerate(cls.ENGLISH_MONTHS_SHORT, 1):
            if month_lower == month:
                return str(i).zfill(2)

        # Check Nepali months
        m_num = nepali_date_names.NEPALI_MONTH_MAP.get(month_name)
        if m_num:
            return str(m_num).zfill(2)

        return None

class DateDetector:
    """STATE 1: Detection and extraction of dates from text using FSA logic"""

    @staticmethod
    def find_dates(text: str) -> List[Tuple[str, int, int, dict]]:
        """
        Find all date patterns in text.
        Returns list of (date_string, start_pos, end_pos, match_groups)
        """
        dates = []
        for match in DatePattern.FSA_PATTERN.finditer(text):
            dates.append((match.group(0), match.start(), match.end(), match.groupdict()))
        return dates


class DateParser:
    """STATE 3: Structure classification and parsing via FSA groups"""

    @staticmethod
    def parse(match_groups: dict, language: LanguageEnum) -> Optional[DateComponents]:
        """Parse match groups into components"""
        # Normalize all numeric strings in match_groups first
        d = {}
        for k, v in match_groups.items():
            if v and any(c.isdigit() or c in "०१२३४५६७८९" for c in v):
                norm_v, _ = DateNormalizer.normalize(v, language)
                d[k] = norm_v
            else:
                d[k] = v

        # Determine which branch of the FSA matched
        if d.get("Y1"):  # YYYY-MM-DD
            return DateComponents(
                year=d["Y1"], month=d["M1"].zfill(2), day=d["D1"].zfill(2),
                structure=DateStructure.YMD, suffix=DateParser._parse_suffix(d["S1"]),
                raw_suffix=d.get("S1"),
                is_numeric_only=True
            )
        
        if d.get("D2"):  # XX-YY-ZZZZ
            return DateComponents(
                day=d["D2"].zfill(2), month=d["M2"].zfill(2), year=d["Y2"],
                structure=DateStructure.DMY, suffix=DateParser._parse_suffix(d["S2"]),
                raw_suffix=d.get("S2"),
                is_numeric_only=True
            )

        if d.get("M3"):  # Month DD, YYYY
            return DateComponents(
                month=d["M3"], day=d["D3"].zfill(2), year=d["Y3"],
                structure=DateStructure.MDY, suffix=DateParser._parse_suffix(d["S3"]),
                raw_suffix=d.get("S3"),
                month_is_name=True, is_numeric_only=False
            )
        
        if d.get("W4"):  # Weekday, Month DD, YYYY
            return DateComponents(
                weekday=d["W4"], month=d["M4"], day=d["D4"].zfill(2), year=d["Y4"],
                structure=DateStructure.MDY, suffix=DateParser._parse_suffix(d["S4"]),
                raw_suffix=d.get("S4"),
                month_is_name=True, is_numeric_only=False
            )
            
        if d.get("D5"):  # DD Month YYYY
            return DateComponents(
                day=d["D5"].zfill(2), month=d["M5"], year=d.get("Y5"),
                structure=DateStructure.DMY, suffix=DateParser._parse_suffix(d["S5"]),
                raw_suffix=d.get("S5"),
                month_is_name=True, is_numeric_only=False
            )
            
        if d.get("Y6"):  # Year Suffix (e.g. 2081 BS)
            return DateComponents(
                year=d["Y6"],
                structure=DateStructure.Y, suffix=DateParser._parse_suffix(d["S6"]),
                raw_suffix=d.get("S6"),
                is_numeric_only=True
            )
            
        if d.get("Y7"):  # Suffix Year (e.g. BS 2081)
            return DateComponents(
                year=d["Y7"],
                structure=DateStructure.Y, suffix=DateParser._parse_suffix(d["S7"]),
                raw_suffix=d.get("S7"),
                is_numeric_only=True,
                suffix_as_prefix=True
            )
        return None

    @staticmethod
    def _normalize_nepali_suffix(suffix_str: Optional[str]) -> str:
        if not suffix_str: return ""
        s = suffix_str.strip().lower()
        if any(x in s for x in ["वि.सं.", "विसं", "विक्रम", "बिक्रम", "संवत्"]):
            return "विक्रम संवत्"
        if any(x in s for x in ["ई.सं.", "ईसं", "सन्", "ad"]):
            return "इस्वी संवत्"
        return suffix_str.strip()

    @staticmethod
    def _parse_suffix(suffix_str: str) -> SuffixType:
        if not suffix_str: return SuffixType.NONE
        s = suffix_str.strip().lower()
        if any(x in s for x in ["ad", "ई.सं.", "ईसं", "सन्"]): return SuffixType.AD
        if any(x in s for x in ["bs", "वि.सं.", "विसं", "विक्रम", "बिक्रम", "संवत्"]): return SuffixType.BS
        return SuffixType.NONE

class DateNormalizer:
    """STATE 2: Normalization of detected dates"""

    @staticmethod
    def normalize(date_str: str, language: LanguageEnum) -> Tuple[str, bool]:
        """
        Normalize date string to use ASCII digits.
        Returns (normalized_string, had_devanagari)
        """
        had_devanagari = DatePattern.has_devanagari_digits(date_str)

        if had_devanagari:
            normalized = DatePattern.normalize_devanagari(date_str)
            return normalized, True

        return date_str, False

class StreamStore:
    """Lazy-style container for processed tokens"""
    def __init__(self):
        self.tokens = []

    def add(self, category: TokenCategory, content: str):
        self.tokens.append((category, content))

    def get_full_text(self) -> str:
        return "".join(content for _, content in self.tokens)

class DateVerbalizer:
    """STATE 6: Generate natural spoken form"""

    def __init__(self, language: LanguageEnum):
        self.language = language
        logger.debug(log_msg.NUMBER_CONVERTER_LOADED.format(language=language.full))

        # Import number converters based on language
        if language == LanguageEnum.ENGLISH:
            self.number_converter = EnglishNumberToWord()
        else:  # Nepali, Hindi, and Maithili use same number system
            self.number_converter = NepaliNumberToWord()

        self.WEEKDAY_EXPANSION = {
            LanguageEnum.ENGLISH: {
                "sun": "Sunday", "mon": "Monday", "tue": "Tuesday", "wed": "Wednesday",
                "thu": "Thursday", "fri": "Friday", "sat": "Saturday"
            },
            LanguageEnum.NEPALI: nepali_date_names.NEPALI_WEEKDAY_VARIANTS
        }

    def verbalize(self, components: DateComponents, fallback_text: str = "") -> str:
        """Generate spoken form - chooses between Natural and Explicit styles"""
        logger.debug(log_msg.DATE_VERBALIZATION_STARTED)
        result = ""

        if components.is_numeric_only:
            if self.language == LanguageEnum.ENGLISH:
                result = self._verbalize_explicit_english(components)
            elif self.language == LanguageEnum.NEPALI:
                result = self._verbalize_explicit_nepali(components)
        else:
            if self.language == LanguageEnum.ENGLISH:
                result = self._verbalize_english(components)
            elif self.language == LanguageEnum.NEPALI:
                result = self._verbalize_nepali(components)

        if not result:
            result = self.verbalize_ambiguous_safe(fallback_text)

        # Final safety: if still empty, return original text
        if not result:
            result = fallback_text

        logger.debug(log_msg.DATE_VERBALIZATION_COMPLETED.format(output=result))
        return result

    def _verbalize_english(self, components: DateComponents) -> str:
        """NATURAL STYLE (English): Expanded names, ordinals"""
        # Month Expansion
        month_spoken = components.month
        if components.month_is_name:
            # Expand abbreviations (Jan -> January)
            m_lower = components.month.lower().strip(".")
            for i, (full, short) in enumerate(zip(DatePattern.ENGLISH_MONTHS_FULL, DatePattern.ENGLISH_MONTHS_SHORT)):
                if m_lower == short or m_lower == full:
                    month_spoken = full.capitalize()
                    break
        else:
            month_idx = int(components.month) - 1
            month_spoken = DatePattern.ENGLISH_MONTHS_FULL[month_idx].capitalize()

        weekday_raw = components.weekday.lower().rstrip(",") if components.weekday else ""
        weekday_spoken = self.WEEKDAY_EXPANSION[LanguageEnum.ENGLISH].get(
            weekday_raw.rstrip("."), 
            components.weekday.capitalize() if components.weekday else ""
        )

        day_spoken = self._english_ordinal(int(components.day)) if components.day else ""
        year_spoken = self._english_year(components.year) if components.year else ""

        if components.suffix == SuffixType.AD:
            return english_acronyms.AD_TEMPLATE.format(month=month_spoken, day=day_spoken, year=year_spoken)
        if components.suffix == SuffixType.BS:
            return english_acronyms.BS_TEMPLATE.format(month=month_spoken, day=day_spoken, year=year_spoken)

        # Order based on structure
        if components.structure == DateStructure.DMY:
            main_parts = [day_spoken, month_spoken]
        else:
            main_parts = [month_spoken, day_spoken]

        parts = [weekday_spoken] + main_parts + [year_spoken]
        return ", ".join([p for p in parts if p])

    def _verbalize_explicit_english(self, components: DateComponents) -> str:
        """EXPLICIT STYLE (English): 'twenty twenty five, month..., day...'"""
        if components.structure == DateStructure.Y:
            res = self._english_year(components.year)
            suffix = components.raw_suffix.strip() if components.raw_suffix else ""
            if components.suffix_as_prefix:
                return f"{suffix} {res}".strip()
            else:
                return f"{res} {suffix}".strip()

        parts = []
        if components.year:
            parts.append(self._english_year(components.year))
        if components.month:
            parts.append(f"month {self.number_converter.convert(components.month)}")
        if components.day:
            parts.append(f"day {self.number_converter.convert(components.day)}")
        
        res = ", ".join(parts)
        
        # Suffix expansion and placement
        if components.suffix == SuffixType.BS:
            return f"{english_acronyms.BS_EXPANDED} {res}"
        elif components.suffix == SuffixType.AD:
            return f"{res} AD"
        
        return res

    def _verbalize_nepali(self, components: DateComponents) -> str:
        """NATURAL STYLE (Nepali)"""
        month_spoken = components.month
        if not components.month_is_name:
            if components.calendar == Calendar.BS:
                month_spoken = DatePattern.NEPALI_MONTHS[int(components.month) - 1]
            else:
                month_spoken = DatePattern.NEPALI_MONTHS_GREGORIAN[int(components.month) - 1]

        day_number = self.number_converter.convert(components.day) if components.day else ""
        year_spoken = self.number_converter.convert(components.year) if components.year else ""

        if components.suffix == SuffixType.AD:
            return nepali_acronyms.AD_TEMPLATE.format(year=year_spoken, month=month_spoken, day=day_number)
        if components.suffix == SuffixType.BS:
            return nepali_acronyms.BS_TEMPLATE.format(year=year_spoken, month=month_spoken, day=day_number)

        day_spoken = day_number + " गते" if day_number else ""
        
        weekday_raw = components.weekday.lower().rstrip(",") if components.weekday else ""
        weekday_spoken = self.WEEKDAY_EXPANSION[LanguageEnum.NEPALI].get(
            weekday_raw.rstrip("."), # Handle "सोम."
            components.weekday if components.weekday else ""
        )
        
        # Natural order: Weekday, (Month then Day OR Day then Month), Year
        if components.structure == DateStructure.MDY:
            main_parts = [month_spoken, day_spoken]
        else:
            main_parts = [day_spoken, month_spoken]

        parts = [weekday_spoken] + main_parts + [year_spoken]
        return " ".join([p for p in parts if p])

    def _verbalize_explicit_nepali(self, components: DateComponents) -> str:
        """Simplified Literal EXPLICIT STYLE (Nepali)"""
        year_spoken = self.number_converter.convert(components.year) if components.year else ""
        
        if components.structure == DateStructure.Y:
            suffix = DateParser._normalize_nepali_suffix(components.raw_suffix) if components.raw_suffix else ""
            if components.suffix_as_prefix:
                return f"{suffix} {year_spoken}".strip()
            else:
                return f"{year_spoken} {suffix}".strip() if suffix else year_spoken

        parts = []
        if components.year:
            parts.append(f"{year_spoken} साल")
        if components.month:
            m_val = components.month
            m_spoken = self.number_converter.convert(m_val) if m_val.isdigit() else m_val
            parts.append(f"{m_spoken} महिना")
        if components.day:
            parts.append(f"{self.number_converter.convert(components.day)} गते")
        
        return " ".join(parts)

    def _english_ordinal(self, day: int) -> str:
        """Convert day to ordinal (first, second, third...)"""
        ordinal_map = {
            1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth",
            6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth",
            11: "eleventh", 12: "twelfth", 13: "thirteenth", 14: "fourteenth",
            15: "fifteenth", 16: "sixteenth", 17: "seventeenth", 18: "eighteenth",
            19: "nineteenth", 20: "twentieth", 21: "twenty first", 22: "twenty second",
            23: "twenty third", 24: "twenty fourth", 25: "twenty fifth",
            26: "twenty sixth", 27: "twenty seventh", 28: "twenty eighth",
            29: "twenty ninth", 30: "thirtieth", 31: "thirty first"
        }
        return ordinal_map.get(day, str(day) + "th")

    def _english_year(self, year: str) -> str:
        """
        Convert year to spoken form using standard year pronunciation.
        Examples: 1969 → "nineteen sixty nine", 2025 → "twenty twenty five"
        """
        year_int = int(year)
        if len(year) == 2:
            if year_int < 10: return "oh " + self.number_converter.UNITS[year_int]
            tens, ones = year_int // 10, year_int % 10
            if ones == 0: return self.number_converter.TENS[tens * 10]
            return self.number_converter.TENS[tens * 10] + " " + self.number_converter.UNITS[ones]

        if year_int == 2000: return "two thousand"
        elif 2001 <= year_int <= 2009: return "two thousand " + self.number_converter.UNITS[year_int % 10]
        
        first_two, last_two = year_int // 100, year_int % 100
        # First part
        if first_two < 20: first_part = self.number_converter.UNITS[first_two]
        else:
            ftens, fones = first_two // 10, first_two % 10
            first_part = self.number_converter.TENS[ftens * 10] + ("" if fones == 0 else " " + self.number_converter.UNITS[fones])
        
        # Second part
        if last_two == 0: return first_part + " hundred"
        if last_two < 10: return first_part + " oh " + self.number_converter.UNITS[last_two]
        if last_two < 20: return first_part + " " + self.number_converter.UNITS[last_two]
        ltens, lones = last_two // 10, last_two % 10
        return first_part + " " + self.number_converter.TENS[ltens * 10] + ("" if lones == 0 else " " + self.number_converter.UNITS[lones])

    def verbalize_ambiguous_safe(self, date_str: str) -> str:
        """Fallback: verbalize as individual characters when too ambiguous"""
        logger.warning(log_msg.FALLING_BACK_SAFE_MODE)

        if self.language == LanguageEnum.ENGLISH:
            # "1/2/2025" -> "one slash two slash two thousand twenty five"
            parts = []
            for char in date_str:
                if char.isdigit():
                    parts.append(self.number_converter.convert(char))
                elif char == '/':
                    parts.append("slash")
                elif char == '-':
                    parts.append("dash")
                elif char == '.':
                    parts.append("dot")
                elif char == ' ':
                    parts.append("")
                else:
                    parts.append(char)
            return " ".join(filter(None, parts))
        else:
            # For Nepali/Maithili, verbalize numbers in native script
            parts = []
            for char in date_str:
                if char.isdigit():
                    parts.append(self.number_converter.convert(char))
                elif char in "०१२३४५६७८९":
                    normalized = DatePattern.normalize_devanagari(char)
                    parts.append(self.number_converter.convert(normalized))
                elif char == '/':
                    parts.append("स्ल्याश" if self.language == LanguageEnum.NEPALI else "स्लैश")
                else:
                    parts.append(char)
            return " ".join(filter(None, parts))


class DateSanitizer:
    """Main date sanitization engine - orchestrates FSA streaming"""

    def __init__(self, language: LanguageEnum = LanguageEnum.ENGLISH):
        self.language = language
        self.verbalizer = DateVerbalizer(language)
        logger.info(log_msg.SANITIZER_INITIALIZED.format(language=language.full))

    def stream_sanitize(self, text: str) -> StreamStore:
        """
        Stream-based sanitization: Traverse text once and categorize tokens.
        """
        store = StreamStore()
        last_idx = 0
        
        # Determine context language: if NO Devanagari in entire string, treat as English
        context_lang = self.language
        has_devanagari_globally = any('\u0900' <= char <= '\u097f' for char in text)
        if not has_devanagari_globally and self.language == LanguageEnum.NEPALI:
            context_lang = LanguageEnum.ENGLISH

        # Find all dates using the FSA pattern
        for match in DatePattern.FSA_PATTERN.finditer(text):
            start, end = match.start(), match.end()
            
            # Add preceding text
            if start > last_idx:
                store.add(TokenCategory.TEXT, text[last_idx:start])
            
            # Process and add date using context language
            verbalized = self._process_single_date(match.group(0), match.groupdict(), context_lang)
            store.add(TokenCategory.DATE, verbalized)
            
            last_idx = end
            
        # Add remaining text
        if last_idx < len(text):
            store.add(TokenCategory.TEXT, text[last_idx:])
            
        return store

    def sanitize(self, text: str) -> str:
        """Main entry point: returns full sanitized text"""
        store = self.stream_sanitize(text)
        return store.get_full_text()

    def _process_single_date(self, date_str: str, match_groups: dict, context_lang: Optional[LanguageEnum] = None) -> str:
        """Process a single date match using the FSA components"""
        effective_lang = context_lang or self.language
        
        # STATE 2: NORMALIZATION
        normalized, had_devanagari = DateNormalizer.normalize(date_str, effective_lang)
        
        # We need a re-match on normalized string if it had devanagari to get correct groups
        Groups = match_groups
        if had_devanagari:
            m = DatePattern.FSA_PATTERN.match(normalized)
            if m: Groups = m.groupdict()

        # STATE 3: STRUCTURE CLASSIFICATION
        components = DateParser.parse(Groups, effective_lang)

        if not components:
            v_safe = self.verbalizer if effective_lang == self.language else DateVerbalizer(effective_lang)
            return v_safe.verbalize_ambiguous_safe(date_str)

        # STATE 5: VERBALIZATION
        verbalizer_to_use = self.verbalizer if effective_lang == self.language else DateVerbalizer(effective_lang)
        return verbalizer_to_use.verbalize(components, date_str)

# Convenience functions
def sanitize_text(text: str, language: LanguageEnum) -> str:
    sanitizer = DateSanitizer(language)
    return sanitizer.sanitize(text)

def sanitize_english(text: str) -> str:
    return sanitize_text(text, LanguageEnum.ENGLISH)

def sanitize_nepali(text: str) -> str:
    return sanitize_text(text, LanguageEnum.NEPALI)
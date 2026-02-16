"""
Language constants and enums for the application.
Single source of truth for supported languages.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass(frozen=True)
class LanguageMeta:
    """
    Metadata for a language: full name, alpha2, alpha3.
    Immutable and safe for use in Enums.
    """

    full: str
    alpha2: Optional[str]
    alpha3: Optional[str]


class LanguageEnum(Enum):
    """
    Supported languages with codes.
    Single source of truth for the application.
    """

    NEPALI = LanguageMeta(full="nepali", alpha2="ne", alpha3="nep")
    ENGLISH = LanguageMeta(full="english", alpha2="en", alpha3="eng")
    HINDI = LanguageMeta(full="hindi", alpha2="hi", alpha3="hin")
    MAITHILI = LanguageMeta(full="maithili", alpha2=None, alpha3="mai")

    @property
    def full(self) -> str:
        return self.value.full

    @property
    def alpha2(self) -> Optional[str]:
        return self.value.alpha2

    @property
    def alpha3(self) -> Optional[str]:
        return self.value.alpha3

    @classmethod
    def from_code(cls, code: str) -> "LanguageEnum":
        """
        Get LanguageEnum from alpha2, alpha3, or full name.
        Case-insensitive matching.
        """
        code_lower = code.lower()
        for lang in cls:
            if (
                lang.full == code_lower
                or lang.alpha2 == code_lower
                or lang.alpha3 == code_lower
            ):
                return lang
        raise ValueError(f"Unsupported language code: {code}")


class DateStructure(str, Enum):
    """
    Date structure formats.
    """

    YMD = "ymd"  # ISO-style: 2025-01-15
    DMY = "dmy"  # Day-first: 15/01/2025
    MDY = "mdy"  # Month-first: 01/15/2025
    Y = "y"      # Year only: 2025
    PARTIAL = "partial"  # Missing components
    AMBIGUOUS = "ambiguous"  # Cannot determine structure


class Calendar(str, Enum):
    """
    Calendar systems.
    """
    AD = "AD"
    BS = "BS"


class SuffixType(str, Enum):
    """
    Date suffixes like AD or BS.
    """
    AD = "AD"
    BS = "BS"
    NONE = "none"


class TokenCategory(str, Enum):
    """
    Categories for streaming tokens.
    """
    DATE = "date"
    TEXT = "text"

"""
Test suite for production date sanitizer.
"""

import sys
sys.path.insert(0, '.')
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app.utils.text.date_sanitizer import (
    sanitize_english,
    sanitize_nepali,
    sanitize_text
)
from app.utils.constants.language import LanguageEnum


def print_test(description, input_text, output_text, lang="EN"):
    print(f"\n{'='*80}")
    print(f"TEST: {description}")
    print(f"Language: {lang}")
    print(f"{'-'*80}")
    print(f"Input:  {input_text}")
    print(f"Output: {output_text}")
    print(f"{'='*80}")


def test_english_dates():
    print("\n" + "="*80)
    print("ENGLISH DATE TESTS - EXHAUSTIVE")
    print("="*80)
    
    test_cases = [
        # Numeric Permutations & Separators
        ("Dash Separator", "Dated 2025-01-01."),
        ("Slash DMY (Ambiguous Default)", "Input 15/01/2025."),
        ("ISO Slash", "Input 2025/01/15."),
        
        # Textual & Natural styles
        ("Full Month MDY", "January 15, 2025."),
        ("Short Month MDY", "Jan 15, 2025."),
        ("Full Month DMY", "15 January 2025."),
        ("Short Month DMY", "15 Jan 2025."),
        ("With Ordinals", "January 15th, 2025."),
        ("Weekday Full", "Monday, January 15, 2025."),
        ("Weekday Short (Comma)", "Mon, Jan 15, 2025."),
        ("Weekday Short (Dot)", "Mon. Jan 15, 2025."),
        
        # Suffixes & Prefixes
        ("Trailing AD", "15 January 2025 AD."),
        ("Trailing BS", "01/10/2081 BS."),
        ("Prefix Year Label", "Year 2025."),
        ("Year Only Suffix", "1990 AD."), # nineteenth ninety AD
        ("Year Only Label", "Year 1990."), # Year nineteen ninety
        
        # Multi-date
        ("Multi-mixed", "Event from 01/01/2025 to Feb 1, 2025."),
    ]
    
    for desc, text in test_cases:
        output = sanitize_english(text)
        print_test(desc, text, output, "EN")


def test_nepali_dates():
    print("\n" + "="*80)
    print("NEPALI DATE TESTS - EXHAUSTIVE")
    print("="*80)
    
    test_cases = [
        # Numeric & Separators
        ("Numeric Dash", "मिति २१-१०-२०८१।"),
        ("Numeric Slash", "मिति २१/१०/२०८१।"),
        
        # Textual & Ordering
        ("Month Day Year (Input order)", "सोमबार माघ १५ गते २०८१।"),
        ("Day Month Year (Input order)", "भेट १५ गते बैशाख २०८१ मा।"),
        ("Full Month name (Pusa)", "पुस १० गते २०२५ मा भेट्नेछौं।"),
        ("Full Month name (Pusha)", "पुष १५ को कार्यक्रम।"),
        ("Variant Month (Saun)", "साउन १५ गतेको बिदा।"),
        ("Variant Month (Jestha)", "जेष्ठ १० गते।"),
        ("Variant Month (Asoj)", "असोज २० गते।"),
        ("Weekday Abbreviation (Comma)", "सोम, माघ १५, २०८१।"),
        ("Weekday Abbreviation (Dot)", "सोम. माघ १५, २०८१।"),
        
        # Prefixes & Suffixes
        ("Native Prefix BS", "विक्रम सम्बत २०८१ योजना।"),
        ("Native Prefix BS Alt", "बिक्रम सम्बत २०८१ को मिति।"),
        ("Native Prefix BS Samvat", "विक्रम संवत् २०८१।"),
        ("Native Suffix BS", "२०८१ वि.सं. को योजना।"),
        ("Native Suffix AD", "२०२५ ई.सं. मा।"),
        ("Native Prefix AD", "सन् २०२५ को कार्यक्रम।"),
        
        # English Year Label in Nepali mode (selective translation)
        ("English Year Label", "Year 2025."),
        
        # Numeric Date (Simple format)
        ("Numeric Date Simple", "२०३०/०१/०१ को मिति।"),
    ]
    
    for desc, text in test_cases:
        output = sanitize_nepali(text)
        print_test(desc, text, output, "NE")


def test_language_awareness():
    print("\n" + "="*80)
    print("LANGUAGE AWARENESS TESTS (Selective Translation)")
    print("="*80)
    
    test_cases = [
        ("Pure English String", "The exam is on 3/4/2025."), # Stay English
        ("English with Nepali particle", "The exam is on 3/4/2025 मा।"), # Become Nepali
        ("Pure Nepali String", "परीक्षा १/२/२०२५ मा छ।"), # Standard Nepali
        ("Ambiguous ASCII", "04/05/2025"), # Stay English
        ("Ambiguous with Nepali text", "मिति 04/05/2025 मा।"), # Standard Nepali
    ]
    
    for desc, text in test_cases:
        output = sanitize_nepali(text) # Use Nepali mode to test fallback/override
        print_test(desc, text, output, "NE (Contextual)")


def test_ambiguity_resolution():
    print("\n" + "="*80)
    print("AMBIGUITY RESOLUTION TESTS (Universal DMY)")
    print("="*80)
    
    test_cases = [
        ("Base Ambiguity", "04/05/2025"), # Expected: Day=04, Month=05
        ("Dash Ambiguity", "04-05-2025"),
    ]
    
    for desc, text in test_cases:
        # Verbalization is Year-Month-Day for explicit
        output = sanitize_english(text)
        print_test(desc, text, output, "EN")


def test_edge_cases():
    print("\n" + "="*80)
    print("EDGE CASE TESTS")
    print("="*80)
    
    edge_cases = [
        ("No dates", "This is just regular text."),
        ("Number confusion", "Room 405 has 2025 books."),
        ("Partial date preserved", "See you on March 15."),
        ("Mixed non-date numbers", "On 2025-01-15 we sold 100 units at $12 each."),
    ]
    
    for desc, text in edge_cases:
        output = sanitize_english(text)
        print_test(desc, text, output, "EN")


def run_all_tests():
    """Run all test suites"""
    print("\n" + "="*80)
    print("DATE SANITIZER TEST SUITE - EXHAUSTIVE PRODUCTION")
    print("="*80)
    
    test_english_dates()
    test_nepali_dates()
    test_language_awareness()
    test_ambiguity_resolution()
    test_edge_cases()
    
    print("\n" + "="*80)
    print("✅ ALL TESTS COMPLETED")
    print("="*80)


if __name__ == "__main__":
    run_all_tests()

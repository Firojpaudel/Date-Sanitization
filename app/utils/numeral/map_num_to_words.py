"""
Number to words conversion for multiple languages.
Supports English, Nepali, Hindi, and Maithili.
"""

from typing import Dict, List
from app.utils.constants.language import LanguageEnum


class MapNumToWords:
    """
    Convert numbers to words in multiple languages.
    Supports different numbering systems (Western and South Asian).
    """

    def __init__(self):
        # Nepali/Hindi data (South Asian numbering system)
        self.DATA = {
            'np': {
                'DIGITS': [
                    "शुन्य", "एक", "दुई", "तीन", "चार", "पाँच", "छ", "सात", "आठ", "नौ",
                    "दश", "एघार", "बाह्र", "तेह्र", "चौध", "पन्ध्र", "सोह्र", "सत्र", "अठार",
                    "उन्नाइस", "बिस", "एक्काइस", "बाइस", "तेईस", "चौविस", "पच्चिस", "छब्बिस",
                    "सत्ताइस", "अठ्ठाईस", "उनन्तिस", "तिस", "एकत्तिस", "बत्तिस", "तेत्तिस",
                    "चौँतिस", "पैंतिस", "छत्तिस", "सैँतिस", "अठतिस", "उनन्चालीस", "चालीस",
                    "एकचालीस", "बयालीस", "त्रियालीस", "चवालीस", "पैँतालीस", "छयालीस",
                    "सच्चालीस", "अठचालीस", "उनन्चास", "पचास", "एकाउन्न", "बाउन्न", "त्रिपन्न",
                    "चवन्न", "पचपन्न", "छपन्न", "सन्ताउन्न", "अन्ठाउन्न", "उनन्साठी", "साठी",
                    "एकसट्ठी", "बयसट्ठी", "त्रिसट्ठी", "चौंसट्ठी", "पैंसट्ठी", "छयसट्ठी",
                    "सतसट्ठी", "अठसट्ठी", "उनन्सत्तरी", "सत्तरी", "एकहत्तर", "बहत्तर",
                    "त्रिहत्तर", "चौहत्तर", "पचहत्तर", "छयहत्तर", "सतहत्तर", "अठहत्तर",
                    "उनासी", "असी", "एकासी", "बयासी", "त्रियासी", "चौरासी", "पचासी",
                    "छयासी", "सतासी", "अठासी", "उनान्नब्बे", "नब्बे", "एकान्नब्बे",
                    "बयानब्बे", "त्रियान्नब्बे", "चौरान्नब्बे", "पन्चानब्बे", "छयान्नब्बे",
                    "सन्तान्नब्बे", "अन्ठान्नब्बे", "उनान्सय", "एक सय"
                ],
                'DIGIT_PLACES': ["हजार", "लाख", "करोड", "अर्ब", "खर्ब"]
            }
        }

        # English data (Western numbering system)
        self.EN_DATA = {
            'units': [
                "", "One", "Two", "Three",
                "Four", "Five", "Six", "Seven",
                "Eight", "Nine", "Ten", "Eleven",
                "Twelve", "Thirteen", "Fourteen", "Fifteen",
                "Sixteen", "Seventeen", "Eighteen", "Nineteen"
            ],
            'tens': [
                "", "", "Twenty", "Thirty", "Forty",
                "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"
            ],
            'multiplier': ["", "Thousand", "Million", "Billion"]
        }

    def compute_hundreds_place_word_np(self, digit: int) -> str:
        """Compute Nepali word for hundreds place (0-999)"""
        if len(str(digit)) == 0 or digit == 0:
            return ""
        if len(str(digit)) <= 2:
            return self.DATA['np']['DIGITS'][digit]
        elif len(str(digit)) == 3:
            if digit == 100:
                return self.DATA['np']['DIGITS'][digit]
            elif digit % 100 == 0:
                return self.DATA['np']['DIGITS'][int(str(digit)[0])] + " सय"
            hundreds = self.DATA['np']['DIGITS'][int(str(digit)[0])]
            tens = self.DATA['np']['DIGITS'][int(str(digit)[1] + str(digit)[2])]
            return hundreds + " सय " + tens

    def compute_greater_place_word_np(self, digit: int, place: int) -> str:
        """Compute Nepali word for places greater than hundreds"""
        if digit == 0:
            return ""
        return self.DATA['np']['DIGITS'][digit] + " " + self.DATA['np']['DIGIT_PLACES'][place - 1]

    def compute_word_np(self, digit: int, place: int) -> str:
        """Compute Nepali word for a digit at a specific place"""
        if place == 0:
            return self.compute_hundreds_place_word_np(digit)
        else:
            return self.compute_greater_place_word_np(digit, place)

    def map_to_words_np(self, number: int) -> str:
        """Convert number to Nepali words"""
        parsed_num = abs(int(number))
        if len(str(parsed_num)) > 13 or not isinstance(parsed_num, int):
            return "Invalid"
        if parsed_num <= 100:
            return self.DATA['np']['DIGITS'][parsed_num]
        
        splited = self.split_number(parsed_num)
        splited = [
            self.compute_word_np(digit, len(splited) - place - 1)
            for place, digit in enumerate(splited)
        ]
        return ' '.join([n for n in splited if n])

    def split_number(self, number: int) -> List[int]:
        """Split number into groups (South Asian: 3-2-2-2 pattern)"""
        number_str = str(number)
        if len(number_str) <= 2:
            return [int(number_str)]
        
        collection = []
        # Last 3 digits
        collection.append(int(self.get_last_n_chars(number_str, 3)))
        number_str = self.remove_last_n_chars(number_str, 3)
        
        # Remaining in groups of 2
        while number_str:
            if len(number_str) >= 2:
                chunk = self.get_last_n_chars(number_str, 2)
                number_str = self.remove_last_n_chars(number_str, 2)
                collection.append(int(chunk))
            else:
                collection.append(int(number_str))
                number_str = ""
        
        return collection[::-1]

    def get_last_n_chars(self, string: str, n: int) -> str:
        """Get last n characters from string"""
        return string[-n:]

    def remove_last_n_chars(self, string: str, n: int) -> str:
        """Remove last n characters from string"""
        return string[:-n]

    def convert_to_en_words(self, n: int) -> str:
        """Convert number to English words"""
        n = int(n)
        if n == 0:
            return "Zero"

        res = ""
        group = 0

        # Process number in groups of 1000s
        while int(n) > 0:
            if n % 1000 != 0:
                value = n % 1000
                temp = ""

                # Handle 3 digit number
                if value >= 100:
                    temp = self.EN_DATA['units'][value // 100] + " Hundred "
                    value %= 100

                # Handle 2 digit number
                if value >= 20:
                    temp += self.EN_DATA['tens'][value // 10] + " "
                    value %= 10

                # Handle unit number
                if value > 0:
                    temp += self.EN_DATA['units'][value] + " "

                # Add the multiplier according to the group
                temp += self.EN_DATA['multiplier'][group] + " "

                # Add the result of this group to overall result
                res = temp + res
            
            n //= 1000
            group += 1

        # Remove trailing space
        return res.strip()

    def word_map(self, num: int, lang: LanguageEnum) -> str:
        """
        Convert number to words based on language.
        
        Args:
            num: The number to convert
            lang: Language enum (ENGLISH, NEPALI, HINDI, MAITHILI)
            
        Returns:
            Number as words in the specified language
        """
        # Nepali, Hindi, and Maithili use the same numbering system
        if lang in [LanguageEnum.NEPALI, LanguageEnum.HINDI, LanguageEnum.MAITHILI]:
            return self.map_to_words_np(num)
        elif lang == LanguageEnum.ENGLISH:
            return self.convert_to_en_words(num)
        else:
            raise ValueError(f"Unsupported language: {lang}")

    def word_map_by_code(self, num: int, lang_code: str) -> str:
        """
        Convert number to words using language code string.
        
        Args:
            num: The number to convert
            lang_code: Language code (e.g., 'en', 'ne', 'hi', 'mai')
            
        Returns:
            Number as words in the specified language
        """
        try:
            lang_enum = LanguageEnum.from_code(lang_code)
            return self.word_map(num, lang_enum)
        except ValueError:
            # Fallback for legacy 'hi' code mapping to Nepali
            if lang_code.lower() == 'hi':
                return self.map_to_words_np(num)
            else:
                return self.convert_to_en_words(num)


# Global singleton instance
map_to_words = MapNumToWords()

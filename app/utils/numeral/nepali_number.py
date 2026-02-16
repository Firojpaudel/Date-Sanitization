from app.utils.numeral.base_number import NumberToWordBase


class NepaliNumberToWord(NumberToWordBase):
    UNITS = {
        0: "शून्य", 1: "एक", 2: "दुई", 3: "तीन", 4: "चार",
        5: "पाँच", 6: "छ", 7: "सात", 8: "आठ", 9: "नौ"
    }

    TWO_DIGIT_WORDS = {
        10: "दस", 11: "एघार", 12: "बाह्र", 13: "तेह्र", 14: "चौध",
        15: "पन्ध्र", 16: "सोह्र", 17: "सत्र", 18: "अठार", 19: "उन्नाइस",
        20: "बिस", 21: "एक्काइस", 22: "बाइस", 23: "तेइस", 24: "चौबिस",
        25: "पच्चिस", 26: "छब्बिस", 27: "सत्ताइस", 28: "अट्ठाइस", 29: "उनन्तिस",
        30: "तिस", 31: "एकतिस", 32: "बत्तिस", 33: "तेत्तिस", 34: "चौतिस",
        35: "पैँतिस", 36: "छत्तिस", 37: "सैँतिस", 38: "अठतिस", 39: "उनन्चालिस",
        40: "चालिस", 41: "एकचालिस", 42: "बयालिस", 43: "त्रिचालिस", 44: "चवालिस",
        45: "पैँतालिस", 46: "छयालिस", 47: "सतचालिस", 48: "अठचालिस",
        49: "उनन्चास", 50: "पचास", 51: "एकाउन्न", 52: "बाउन्न", 53: "त्रिपन्न",
        54: "चवन्न", 55: "पचपन्न", 56: "छपन्न", 57: "सन्ताउन्न",
        58: "अन्ठाउन्न", 59: "उनसट्ठी", 60: "साठी", 61: "एकसट्ठी",
        62: "बयसट्ठी", 63: "त्रिसट्ठी", 64: "चौसट्ठी", 65: "पैँसट्ठी",
        66: "छयसट्ठी", 67: "सतसट्ठी", 68: "अठसट्ठी", 69: "उनन्सत्करी",
        70: "सत्तरी", 71: "एकहत्तर", 72: "बहत्तर", 73: "त्रिहत्तर",
        74: "चौहत्तर", 75: "पचहत्तर", 76: "छयहत्तर", 77: "सतहत्तर",
        78: "अठहत्तर", 79: "उनासी", 80: "असी", 81: "एकासी", 82: "बयासी",
        83: "त्रियासी", 84: "चौरासी", 85: "पचासी", 86: "छयासी", 87: "सतासी",
        88: "अठासी", 89: "उनान्नब्बे", 90: "नब्बे", 91: "एकान्नब्बे",
        92: "बयान्नब्बे", 93: "त्रियान्नब्बे", 94: "चौरान्नब्बे",
        95: "पन्चान्नब्बे", 96: "छयान्नब्बे", 97: "सन्तान्नब्बे",
        98: "अन्ठान्नब्बे", 99: "उनान्सय"
    }

    SCALES = ["", "हजार", "लाख", "करोड", "अरब", "खरब", "नील", "पद्म", "सङ्ख", "क्रत्म"]
    HUNDRED = "सय"
    POINT = "दशमलव"

    def three_digit_to_words(self, given_number: int) -> str:
        words = []
        if given_number >= 100:
            words.append(self.UNITS[given_number // 100])
            words.append(self.HUNDRED)
            given_number %= 100
        if given_number > 0:
            words.append(self.UNITS[given_number] if given_number < 10 else self.TWO_DIGIT_WORDS[given_number])
        return " ".join(words)

    def _convert(self, number: str) -> str:
        int_part, dec_part = self._split_number_parts(number)
        
        if not int_part or int_part == "0":
            int_word = self.UNITS[0]
        else:
            # Group Nepali number style: last 3, then 2-2
            groups = []
            temp_int = int_part
            if len(temp_int) > 3:
                groups.append(temp_int[-3:])
                temp_int = temp_int[:-3]
                while temp_int:
                    groups.append(temp_int[-2:])
                    temp_int = temp_int[:-2]
            else:
                groups.append(temp_int)
            groups = groups[::-1]

            words = [
                f"{self.three_digit_to_words(int(group))} {self.SCALES[i]}"
                for i, group in enumerate(reversed(groups))
                if int(group) != 0
            ]
            words = words[::-1]
            int_word = " ".join(words).strip()
            if not int_word:
                int_word = self.UNITS[0]

        if dec_part:
            dec_word = self.POINT + " " + " ".join(
                self.UNITS[int(d)] for d in dec_part)
            return (int_word + " " + dec_word).strip()
        else:
            return int_word

    def _map_unit_text(self, number: int):
        return self.UNITS[number]

    def _map_unit_index(self, value: str) -> list:
        return [self._map_unit_text(int(ch)) for ch in value]

    def _convert_unit(self, integer_part: str, decimal_part: str) -> str:
        integer_converted = " ".join(self._map_unit_index(integer_part))
        decimal_converted = " ".join(self._map_unit_index(decimal_part)) if decimal_part else ""
        if decimal_converted:
            return " ".join([integer_converted, self.POINT, decimal_converted])
        return integer_converted

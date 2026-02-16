from app.utils.numeral.base_number import NumberToWordBase


class EnglishNumberToWord(NumberToWordBase):
    UNITS = {
        0: "zero", 1: "one", 2: "two", 3: "three", 4: "four",
        5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
        10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen",
        14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen",
        18: "eighteen", 19: "nineteen"
    }

    TENS = {
        20: "twenty", 30: "thirty", 40: "forty", 50: "fifty",
        60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"
    }

    SCALES = ["", "thousand", "million", "billion", "trillion", "quintillion",
              "sextillion", "septillion", "octillion", "nonillion", "decillion"]
    HUNDRED = "hundred"
    POINT = "point"

    def three_digit_to_words(self, given_number: int) -> str:
        words = []
        if given_number >= 100:
            words.append(self.UNITS[given_number // 100])
            words.append(self.HUNDRED)
            given_number %= 100
            if given_number > 0:
                words.append("and")
        
        if given_number >= 20:
            words.append(self.TENS[(given_number // 10) * 10])
            if given_number % 10:
                words.append(self.UNITS[given_number % 10])
        elif given_number > 0:
            words.append(self.UNITS[given_number])
        return " ".join(words)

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

    def _convert(self, number: str) -> str:
        int_part, dec_part = self._split_number_parts(number)
        
        if not int_part or int_part == "0":
            int_word = self.UNITS[0]
        else:
            # Group in 3s from right (Western system)
            groups = []
            temp_int = int_part
            while temp_int:
                groups.append(temp_int[-3:])
                temp_int = temp_int[:-3]
            groups = groups[::-1]

            words = [
                f"{self.three_digit_to_words(int(group))} {self.SCALES[len(groups) - i - 1]}"
                for i, group in enumerate(groups)
                if int(group) != 0
            ]
            int_word = " ".join(words).strip()
            if not int_word:
                int_word = self.UNITS[0]

        if dec_part:
            dec_word = self.POINT + " " + " ".join(self.UNITS[int(d)] for d in dec_part)
            return (int_word + " " + dec_word).strip()
        else:
            return int_word

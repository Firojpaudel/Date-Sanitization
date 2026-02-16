from abc import ABC, abstractmethod


class NumberToWordBase(ABC):
    DEVANAGARI_MAP = str.maketrans("०१२३४५६७८९।", "0123456789.")
    DEVANAGARI_ZERO = "०"
    ASCII_ZERO = "0"

    @staticmethod
    def normalize(number_str: str) -> str:
        """Convert Devanagari digits to ASCII format."""
        return number_str.translate(NumberToWordBase.DEVANAGARI_MAP)

    @property
    @abstractmethod
    def UNITS(self):
        pass

    @property
    @abstractmethod
    def HUNDRED(self):
        pass

    @property
    @abstractmethod
    def POINT(self):
        pass

    @property
    @abstractmethod
    def SCALES(self):
        pass

    @abstractmethod
    def three_digit_to_words(self, n: int) -> str:
        pass

    @abstractmethod
    def _convert_unit(self, integer_part: str, decimal_part: str) -> str:
        pass

    def _split_number_parts(self, number: str) -> tuple:
        if '.' in number:
            int_part, dec_part = number.split('.')
            int_part = int_part.lstrip("0")
            if not int_part:
                int_part = "0"
            return int_part, dec_part
        else:
            int_part = number.lstrip("0")
            if not int_part:
                int_part = "0"
            return int_part, ""

    def _convert(self, number: str) -> str:
        int_part, dec_part = self._split_number_parts(number)

        if not int_part or int_part == "0":
            return self.UNITS[0]

        groups = []
        if len(int_part) > 3:
            groups.append(int_part[-3:])
            int_part = int_part[:-3]
            while int_part:
                groups.append(int_part[-2:])
                int_part = int_part[:-2]
        else:
            groups.append(int_part)
        groups = groups[::-1]

        words = [
            f"{self.three_digit_to_words(int(group))} {self.SCALES[i]}"
            for i, group in enumerate(reversed(groups))
            if int(group) != 0
        ][::-1]

        int_word = " ".join(words).strip()

        if dec_part:
            dec_word = self.POINT + " " + " ".join(
                self.UNITS[int(d)] for d in dec_part)
            return (int_word + " " + dec_word).strip()
        else:
            return int_word

    def convert(self, given_number: str) -> str:
        number = NumberToWordBase.normalize(given_number)
        return self._convert(number)

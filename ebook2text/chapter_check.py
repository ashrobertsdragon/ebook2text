import re

NOT_CHAPTER = {
    "about",
    "acknowledgements",
    "afterward",
    "annotation",
    "appendix",
    "assessment",
    "backmatter",
    "bibliography",
    "colophon",
    "conclusion",
    "contents",
    "contributors",
    "copyright",
    "cover",
    "credits",
    "dedication",
    "division",
    "endnotes",
    "epigraph",
    "errata",
    "footnotes",
    "forward",
    "frontmatter",
    "glossary",
    "imprintur",
    "imprint",
    "index",
    "introduction",
    "landmarks",
    "list",
    "notice",
    "page",
    "preamble",
    "preface",
    "prologue",
    "question",
    "rear",
    "revision",
    "sign up",
    "table",
    "toc",
    "volume",
    "warning",
}


def roman_to_int(roman_num: str) -> int:
    """
    Convert a Roman numeral to an integer.

    Arguments:
        roman_num (str): A string representing the Roman numeral.

    Returns:
        int: The integer value of the Roman numeral.

    Raises:
        ValueError if string is not a Roman numeral.
    """
    if not isinstance(roman_num, str):
        raise TypeError("Input must be a string")

    roman: str = roman_num.upper()

    for numeral in ("V", "L", "D"):
        if roman.count(numeral) > 1:
            raise ValueError("Not roman numeral")

    roman_numerals = {
        "I": 1,
        "V": 5,
        "X": 10,
        "L": 50,
        "C": 100,
        "D": 500,
        "M": 1000,
    }

    total: int = 0
    prev_value: int = 0
    consecutive_count: int = 1
    previous_char: str = ""

    for char in reversed(roman):
        if char not in roman_numerals:
            raise ValueError("Not roman numeral")

        consecutive_count = (
            consecutive_count + 1 if char == previous_char else 1
        )
        if consecutive_count > 3:
            raise ValueError("Not roman numeral")

        value = roman_numerals[char]
        if value >= prev_value:
            total += value
        else:
            if previous_char == "":
                raise ValueError("Not roman numeral")
            elif previous_char in ("V", "X") and char != "I":
                raise ValueError("Not roman numeral")
            elif previous_char in ("L", "C") and char != "X":
                raise ValueError("Not roman numeral")
            elif previous_char in ("D", "M") and char != "C":
                raise ValueError("Not roman numeral")
            total -= value
        prev_value = value
        previous_char = char
    if not total:
        raise ValueError("Not roman numeral")
    return total


def word_to_num(number_string: str) -> int:
    """
    Convert a spelled-out number without spaces or hyphens to a string of the
    integer. The function supports numbers from 0 to 99 and is case
    insensitive.
    Args:
        number_string (str): A string representing the spelled-out number.
    Returns:
        int: The integer value of the spelled-out number.
    """
    if not isinstance(number_string, str):
        raise TypeError("Must be a string")
    if not number_string:
        raise ValueError("Must have a value")

    num_words = {
        "zero": 0,
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
        "teen": 10,
        "eleven": 11,
        "twelve": 12,
        "thirteen": 13,
        "twenty": 20,
        "thirty": 30,
        "forty": 40,
        "fifty": 50,
        "sixty": 60,
        "seventy": 70,
        "eighty": 80,
        "ninety": 90,
    }

    num_str_lower: str = number_string.lower()
    cleaned_num_str: str = num_str_lower.replace("-", "").replace(" ", "")
    total: int = 0
    temp_word: str = ""

    for char in reversed(cleaned_num_str):
        temp_word = char + temp_word
        if temp_word in num_words:
            total += num_words[temp_word]
            temp_word = ""

    if temp_word:
        raise ValueError(f"Unknown number word: {temp_word}")
    return total


def is_spelled_out_number(s: str) -> bool:
    """
    Try to convert the word to an integer. If it's not a valid spelled-out
    number, it will raise a ValueError
    """

    try:
        word_to_num(s)
        return True
    except ValueError:
        return False


def is_roman_numeral(word: str) -> bool:
    """
    Try to convert the word to an integer. If it"s not a valid roman numeral,
    it will raise a ValueError
    """

    try:
        roman_to_int(word)
        return True
    except (ValueError, TypeError):
        return False


def is_number(s: str) -> bool:
    """
    Check if a string contains a number value either as digits,
    roman numerals, or spelled-out numbers.
    """

    return s.isdigit() or is_roman_numeral(s) or is_spelled_out_number(s)


_SECTION_KEYWORDS = frozenset(
    {
        "part",
        "lesson",
        "step",
        "stage",
        "phase",
        "act",
        "day",
        "week",
        "rule",
        "tip",
        "secret",
        "law",
        "principle",
        "habit",
        "mistake",
        "exercise",
        "book",
        "unit",
        "module",
        "tool",
        "trick",
        "strategy",
    }
)

_NUMBERED_RE = re.compile(r"^[0-9]{1,3}[.\)]\s+\S")
_ROMAN_NUMBERED_RE = re.compile(r"^[ivxlcm]{1,6}[.\)]\s+\S")
_GLUED_NUMBER_RE = re.compile(r"^[0-9]{1,3}(?=[A-Z])")
_HASHNUM_RE = re.compile(r"^[A-Z].{0,60}#\d+")
_GLUED_ROMAN_RE = re.compile(r"^[IVXLCM]{1,6}(?=[A-Z])")
_SECTION_KEYWORD_RE = re.compile(
    r"^(part|lesson|step|stage|phase|act|day|week|rule|tip|secret|law|"
    r"principle|habit|mistake|exercise|book|unit|module)\b",
    re.IGNORECASE,
)
_SECTION_NUMBER_RE = re.compile(r"^[\s#.:]*([IVXLCM]+|\d{1,3})")


def _is_glued_section_heading(text: str) -> bool:
    """Match keyword-plus-number headings such as "Part IWriting".

    The numeral run must be followed by the end of the line, a
    non-letter, or an uppercase letter; otherwise ordinary words such
    as "Action" would match as "Act" plus a Roman numeral.
    """
    keyword = _SECTION_KEYWORD_RE.match(text)
    if not keyword:
        return False
    number = _SECTION_NUMBER_RE.match(text[keyword.end() :])
    if not number:
        return False
    tail = text[keyword.end() + number.end() :]
    return tail == "" or not tail[0].isalpha() or tail[0].isupper()


_PUNCT = ".:)#,"
_ALLCAPS_RE = re.compile(r"^[A-Z0-9][A-Z0-9\s'&,\-:;!/()]{1,49}$")


def _is_section_heading(lower_s: str) -> bool:
    """
    Match keyword-plus-number headings such as "Part 1" or "Lesson One".
    """
    words = lower_s.split()
    if not words or words[0] not in _SECTION_KEYWORDS:
        return False
    rest = lower_s[len(words[0]) :].lstrip(" \t#.:")
    if not rest:
        return False
    token = rest.split()[0].rstrip(_PUNCT)
    return bool(token) and is_number(token)


def _is_glued_roman_heading(stripped: str) -> bool:
    """Match numerals glued to a heading word, such as "IVTitle".

    A bare capital run glued to more capitals ("CONTENTS") is an
    ordinary shout-case word, not a numeral, so the remainder must
    contain a lowercase letter to count.
    """
    match = _GLUED_ROMAN_RE.match(stripped)
    if not match:
        return False
    return re.search(r"[a-z]", stripped[match.end() :]) is not None


def _is_allcaps_heading(text: str) -> bool:
    """
    Match shout-case headings such as "GUILT" or "THE FIVE MODES".

    Lines containing a NOT_CHAPTER word ("APPENDIX", "CONTENTS") are
    never headings, so front and back matter keeps getting dropped.
    """
    stripped = text.strip()
    if not _ALLCAPS_RE.match(stripped):
        return False
    return not any(
        word.strip("'\",.:;!?()").lower() in NOT_CHAPTER
        for word in stripped.split()
    )


def is_chapter(s: str) -> bool:
    """
    Check if a string contains the word "chapter", a Roman numeral, a
    spelled-out number, a digit, a numbered section ("1. Introduction",
    "Part 1", "Lesson One"), or a shout-case heading ("GUILT").
    Arguments:
        s (str): The string to check.
    Returns bool: True if the string meets the criteria, False otherwise.
    """
    lower_s = s.lower().strip()
    if lower_s.startswith("chapter"):
        return True
    token = lower_s.strip(_PUNCT)
    if (
        len(lower_s.split()) == 1
        and token not in {"c", "d", "m"}
        and is_number(token)
    ):
        return True
    if _NUMBERED_RE.match(lower_s) or _ROMAN_NUMBERED_RE.match(lower_s):
        return True
    stripped = s.strip()
    if (
        _GLUED_NUMBER_RE.match(stripped)
        or _HASHNUM_RE.match(stripped)
        or _is_glued_roman_heading(stripped)
    ):
        return True
    if _is_section_heading(lower_s) or _is_glued_section_heading(stripped):
        return True
    return _is_allcaps_heading(stripped)


def is_not_chapter(paragraph: str, metadata: dict) -> bool:
    """
    Checks if the given text indicates that it is not a chapter.
    """
    title = metadata.get("title", "no title found")
    author = metadata.get("author", "no author found")
    paragraph = paragraph.lower()
    return any(
        paragraph.startswith(title.lower())
        or paragraph.startswith(author.lower())
        or paragraph.startswith(not_chapter_word)
        for not_chapter_word in NOT_CHAPTER
    )

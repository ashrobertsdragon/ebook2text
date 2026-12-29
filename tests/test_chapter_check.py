import pytest

from ebook2text.chapter_check import (
    is_chapter,
    is_not_chapter,
    is_number,
    is_roman_numeral,
    is_spelled_out_number,
    roman_to_int,
    word_to_num,
)


class TestRomanToInt:
    def test_valid_roman_numerals(self):
        assert roman_to_int("I") == 1
        assert roman_to_int("IV") == 4
        assert roman_to_int("IX") == 9
        assert roman_to_int("X") == 10
        assert roman_to_int("XL") == 40
        assert roman_to_int("XC") == 90
        assert roman_to_int("C") == 100
        assert roman_to_int("CD") == 400
        assert roman_to_int("CM") == 900
        assert roman_to_int("M") == 1000
        assert roman_to_int("MCMXCIX") == 1999

    def test_invalid_roman_numerals(self):
        with pytest.raises(ValueError):
            roman_to_int("IIII")
        with pytest.raises(ValueError):
            roman_to_int("VV")
        with pytest.raises(ValueError):
            roman_to_int("VX")
        with pytest.raises(ValueError):
            roman_to_int("IC")
        with pytest.raises(ValueError):
            roman_to_int("IM")
        with pytest.raises(ValueError):
            roman_to_int("A")
        with pytest.raises(ValueError):
            roman_to_int("")

    def test_wrong_type(self):
        with pytest.raises(TypeError):
            roman_to_int(123)


class TestWordToNum:
    def test_valid_numbers(self):
        assert word_to_num("zero") == 0
        assert word_to_num("one") == 1
        assert word_to_num("twenty-one") == 21
        assert word_to_num("Thirty-Five") == 35
        assert word_to_num("ninety-nine") == 99

    def test_invalid_numbers(self):
        with pytest.raises(ValueError):
            word_to_num("onehundred")
        with pytest.raises(ValueError):
            word_to_num("blah")
        with pytest.raises(ValueError):
            word_to_num("")

    def test_wrong_type(self):
        with pytest.raises(TypeError):
            word_to_num(123)


class TestIsSpelledOutNumber:
    def test_valid_spelled_out_numbers(self):
        assert is_spelled_out_number("one")
        assert is_spelled_out_number("twenty-five")

    def test_invalid_spelled_out_numbers(self):
        assert not is_spelled_out_number("onehundred")
        assert not is_spelled_out_number("blah")


class TestIsRomanNumeral:
    def test_valid_roman_numerals(self):
        assert is_roman_numeral("I")
        assert is_roman_numeral("XIV")

    def test_invalid_roman_numerals(self):
        assert not is_roman_numeral("IIII")
        assert not is_roman_numeral("blah")


class TestIsNumber:
    def test_digits(self):
        assert is_number("123")

    def test_roman_numerals(self):
        assert is_number("XIV")

    def test_spelled_out_numbers(self):
        assert is_number("twenty-five")

    def test_invalid_numbers(self):
        assert not is_number("blah")


class TestIsChapter:
    def test_chapter_prefix(self):
        assert is_chapter("Chapter 1")

    def test_roman_numeral(self):
        assert is_chapter("I")

    def test_spelled_out_number(self):
        assert is_chapter("one")

    def test_digit(self):
        assert is_chapter("1")

    def test_invalid_chapter(self):
        assert not is_chapter("Introduction")

    def test_lone_index_letters_are_not_chapters(self):
        assert not is_chapter("C")
        assert not is_chapter("D")
        assert not is_chapter("M")
        assert is_chapter("I")
        assert is_chapter("V")
        assert is_chapter("XIV")


class TestIsChapterSections:
    def test_keyword_plus_number(self):
        assert is_chapter("PART 1: PLANNING FOR SUCCESS")
        assert is_chapter("Part One")
        assert is_chapter("Lesson 3")
        assert is_chapter("Day 12")

    def test_numbered_title(self):
        assert is_chapter("1. Introduction")
        assert is_chapter("IV. The Title")
        assert is_chapter("iii. the turning point")

    def test_glued_number_headings(self):
        assert is_chapter("1Everybody Writes")
        assert is_chapter("10Swap Places")
        assert is_chapter("IVTitle")
        assert is_chapter("Part IWriting Rules")
        assert not is_chapter("3d printing primer")
        assert not is_chapter("Ivy League schools")

    def test_hash_number_headings(self):
        assert is_chapter("Writing Tool #6: Play with Words")
        assert is_chapter("Tool #6")
        assert not is_chapter("the tools are here")

    def test_glued_keyword_needs_real_numeral(self):
        assert is_chapter("Part IWriting Rules")
        assert is_chapter("Act II: The Complication")
        assert not is_chapter("Action/Adventure")
        assert not is_chapter("Active measures")
        assert not is_chapter("Party games for writers")

    def test_keyword_alone_is_not_chapter(self):
        assert not is_chapter("Part")
        assert not is_chapter("Step by step")

    def test_allcaps_heading(self):
        assert is_chapter("GUILT")
        assert is_chapter("THE FIVE MODES")

    def test_allcaps_front_matter_is_not_chapter(self):
        assert not is_chapter("APPENDIX")
        assert not is_chapter("CONTENTS")
        assert not is_chapter("TABLE OF CONTENTS")
        assert not is_chapter("INTRODUCTION")


class TestIsNotChapter:
    def test_title_match(self):
        assert is_not_chapter("My Awesome Book", {"title": "My Awesome Book"})

    def test_author_match(self):
        assert is_not_chapter("John Doe", {"author": "John Doe"})

    def test_not_chapter_word(self):
        assert is_not_chapter("Introduction", {})
        assert is_not_chapter("Appendix A", {})

    def test_no_match(self):
        assert not is_not_chapter("Chapter 1", {})

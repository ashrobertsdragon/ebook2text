import pytest
from bs4 import BeautifulSoup

from ebook2text.epub_conversion import EpubConverter, EpubTextExtractor


@pytest.fixture
def epub_file(test_files_dir):
    return str(test_files_dir / "test_epub.epub")


@pytest.fixture
def epub_file_with_image(test_files_dir):
    return str(test_files_dir / "test_epub_with_image.epub")


@pytest.fixture
def sample_element_with_text():
    html = "<div><p>This is a sample paragraph.</p></div>"
    soup = BeautifulSoup(html, "html.parser")
    return soup.find("p")


@pytest.fixture
def sample_element_with_image():
    html = '<img src="chapter_one.jpg"/>'
    soup = BeautifulSoup(html, "html.parser")
    return soup.find("img")


@pytest.fixture
def epub_text_extractor(fake_ocr_provider):
    return EpubTextExtractor(ocr_provider=fake_ocr_provider)


@pytest.fixture
def epub_converter(epub_file, metadata, epub_text_extractor):
    return EpubConverter(epub_file, metadata, epub_text_extractor)


@pytest.fixture
def epub_converter_with_image(
    epub_file_with_image, metadata, epub_text_extractor
):
    return EpubConverter(epub_file_with_image, metadata, epub_text_extractor)


class TestEpubConverter:
    def test_parse_file_returns_valid_chapters(self, epub_converter):
        chapters = list(epub_converter.parse_file())
        assert len(chapters)
        assert all(isinstance(chapter, str) for chapter in chapters)
        assert all(len(chapter.strip()) > 0 for chapter in chapters)

    def test_process_chapter_text_extracts_content(
        self, epub_converter, epub_file
    ):
        page_4 = list(epub_converter._get_items())[4]
        text = epub_converter._process_chapter_text(page_4)
        assert isinstance(text, str)
        assert text == "First chapter paragraph text."

    def test_return_string_with_separators(self, epub_converter):
        chapters = list(epub_converter.parse_file())
        result_string = epub_converter.return_string(chapters)
        assert isinstance(result_string, str)
        assert (
            result_string.count(epub_converter._chapter_separator)
            == len(chapters) - 1
        )
        assert all(chapter in result_string for chapter in chapters)

    def test_write_text_with_chapter_separators(
        self, epub_converter, tmp_path
    ):
        content = "This is a test chapter."
        file_path = tmp_path / "output.txt"
        file_path.touch()

        epub_converter.write_text(content, file_path)
        with file_path.open("r", encoding="utf-8") as f:
            written_content = f.read()
        expected_content = f"\n***\n{content}"
        assert written_content == expected_content


class TestEpubTextExtractor:
    def test_extract_text_from_regular_element(
        self, epub_text_extractor, sample_element_with_text
    ):
        result = epub_text_extractor.extract_text(sample_element_with_text)
        assert result == "This is a sample paragraph."

    def test_extract_text_from_image_element(
        self,
        epub_converter_with_image,
        epub_text_extractor,
        sample_element_with_image,
    ):
        epub_book = epub_converter_with_image.epub_book
        element = sample_element_with_image
        print(element.get("src"))
        print(element.name)
        for key, value in element.attrs.items():
            print(key, value)
        result = epub_text_extractor.extract_text(
            sample_element_with_image, epub_book
        )
        assert isinstance(result, str)
        assert result == "Chapter One"

    def test_extract_text_from_empty_element(self, epub_text_extractor):
        html = "<div></div>"
        soup = BeautifulSoup(html, "html.parser")
        empty_element = soup.find("div")
        result = epub_text_extractor.extract_text(empty_element)
        assert result == ""

    def test_extract_text_from_whitespace_element(self, epub_text_extractor):
        html = "<p>    </p>"
        soup = BeautifulSoup(html, "html.parser")
        whitespace_element = soup.find("p")
        result = epub_text_extractor.extract_text(whitespace_element)
        assert result == ""

    def test_extract_text_from_element_with_nested_elements(
        self, epub_text_extractor
    ):
        html = "<div><p>This is a <strong>sample</strong> paragraph with <em>nested</em> elements.</p></div>"
        soup = BeautifulSoup(html, "html.parser")
        element = soup.find("p")
        result = epub_text_extractor.extract_text(element)
        assert result == "This is a sample paragraph with nested elements."


def _memory_book(items):
    """Build an in-memory EPUB from (file_name, html) pairs."""
    from ebooklib import epub as _epub

    book = _epub.EpubBook()
    for file_name, content in items:
        book.add_item(
            _epub.EpubHtml(
                title=file_name, file_name=file_name, content=content
            )
        )
    return book


class TestEpubContentRetention:
    def _converter(self, book, epub_text_extractor, metadata):
        converter = EpubConverter.__new__(EpubConverter)
        converter.epub_book = book
        converter.metadata = metadata
        converter.text_extractor = epub_text_extractor
        converter._chapter_separator = "\n***\n"
        converter.max_lines_to_check = 10
        converter._saw_chapter_marker = False
        return converter

    def test_calibre_split_names_are_kept(self, epub_text_extractor, metadata):
        book = _memory_book(
            [
                (
                    "index_split_001.html",
                    "<p>Chapter One</p><p>Split chapter body.</p>",
                )
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Split chapter body."]

    def test_front_matter_stems_are_skipped(
        self, epub_text_extractor, metadata
    ):
        book = _memory_book(
            [
                ("toc.html", "<p>Table of Contents</p>"),
                ("cover.xhtml", "<p>Cover</p>"),
                (
                    "chapter1.html",
                    "<p>Chapter One</p><p>Real content.</p>",
                ),
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Real content."]

    def test_unmarked_non_split_sections_are_dropped(
        self, epub_text_extractor, metadata
    ):
        book = _memory_book(
            [("part1.html", "<p>Some body text, no heading.</p>")]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        assert list(converter.parse_file()) == []

    def test_split_stream_drops_lead_chunks(
        self, epub_text_extractor, metadata
    ):
        book = _memory_book(
            [
                (
                    "index_split_000.html",
                    "<p>Preface words here.</p>",
                ),
                (
                    "index_split_001.html",
                    "<p>Chapter One</p><p>First body.</p>",
                ),
                (
                    "index_split_002.html",
                    "<p>Continuation body.</p>",
                ),
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["First body.", "Continuation body."]

    def test_other_split_prefixes_stream(self, epub_text_extractor, metadata):
        book = _memory_book(
            [
                (
                    "tmpA1B2_split_000.html",
                    "<p>Front stuff here.</p>",
                ),
                (
                    "tmpA1B2_split_001.html",
                    "<p>Chapter One</p><p>Body.</p>",
                ),
                (
                    "tmpA1B2_split_002.html",
                    "<p>More body.</p>",
                ),
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body.", "More body."]

    def test_image_ocr_cannot_trigger_drop(
        self, metadata, fake_ocr_provider_class
    ):
        extractor = EpubTextExtractor(
            ocr_provider=fake_ocr_provider_class(response="contents")
        )
        book = _memory_book(
            [
                (
                    "chapter1.html",
                    '<img src="images/ornament.jpg"/>'
                    "<p>Chapter One</p><p>Body.</p>",
                )
            ]
        )
        from ebooklib import epub as _epub

        book.add_item(
            _epub.EpubItem(
                uid="ornament.jpg",
                file_name="images/ornament.jpg",
                media_type="image/jpeg",
                content=b"\xff\xd8\xfffakejpeg",
            )
        )
        converter = self._converter(book, extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body."]

    def test_text_trigger_still_drops(self, epub_text_extractor, metadata):
        book = _memory_book([("chapter1.html", "<p>see contents page 5</p>")])
        converter = self._converter(book, epub_text_extractor, metadata)
        assert list(converter.parse_file()) == []

    def test_skipped_file_rescued_when_nothing_else_yields(
        self, epub_text_extractor, metadata
    ):
        book = _memory_book(
            [
                ("toc.html", "<p>Contents</p>"),
                (
                    "index.html",
                    "<p>INTERNAL DIALOGUE</p><p>Body.</p>",
                ),
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        assert list(converter.parse_file()) == ["Body."]

    def test_skipped_files_stay_skipped_when_content_yields(
        self, epub_text_extractor, metadata
    ):
        book = _memory_book(
            [
                (
                    "toc.html",
                    "<p>Contents</p><p>Chapter One</p><p>TOC body.</p>",
                ),
                (
                    "chapter1.html",
                    "<p>Chapter Two</p><p>Real.</p>",
                ),
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        assert list(converter.parse_file()) == ["Real."]

    def test_marker_beats_trigger_word(self, epub_text_extractor, metadata):
        book = _memory_book(
            [
                (
                    "part7.html",
                    "<p>Part 7, Mechanics: Odds and Ends about Language</p>"
                    "<p>Body.</p>",
                )
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body."]

    def test_long_body_trigger_ignored(self, epub_text_extractor, metadata):
        long_line = (
            "The reader doesn't turn the page because of a hunger "
            "to applaud, said the wise editor yesterday morning."
        )
        assert len(long_line) > 64
        book = _memory_book(
            [
                (
                    "chapter1.html",
                    f"<p>{long_line}</p><p>Chapter One</p><p>Body.</p>",
                )
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body."]

    def test_glued_heading_kept(self, epub_text_extractor, metadata):
        book = _memory_book(
            [("c01.html", "<p>1Everybody Writes</p><p>Body text here.</p>")]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body text here."]

    def test_marker_after_front_matter_is_found(
        self, epub_text_extractor, metadata
    ):
        filler = "".join(f"<p>Filler line {i}.</p>" for i in range(8))
        book = _memory_book(
            [
                (
                    "index.html",
                    f"{filler}<p>PART I: A New Start</p><p>Body.</p>",
                )
            ]
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Body."]

    def test_marked_chapter_includes_image_ocr_text(
        self, epub_text_extractor, metadata
    ):
        from ebooklib import epub as _epub

        book = _memory_book(
            [
                (
                    "chapter1.html",
                    '<p>Chapter One</p><img src="images/pic.jpg"/>'
                    "<p>After image.</p>",
                )
            ]
        )
        book.add_item(
            _epub.EpubItem(
                uid="pic.jpg",
                file_name="images/pic.jpg",
                media_type="image/jpeg",
                content=b"\xff\xd8\xfffakejpeg",
            )
        )
        converter = self._converter(book, epub_text_extractor, metadata)
        chapters = list(converter.parse_file())
        assert chapters == ["Chapter One\nAfter image."]

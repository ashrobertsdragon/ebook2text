from pathlib import PurePosixPath
from urllib.parse import unquote

from ebook2text._types import EpubBook, Tag
from ebook2text.ai_providers import OCRProvider, get_ocr_provider
from ebook2text.ocr import encode_image_bytes


class EpubTextExtractor:
    """
    Extracts text from EPUB elements, handling image OCR.
    """

    def __init__(self, ocr_provider: OCRProvider | None = None) -> None:
        """Store an optional OCR provider; defaults lazily from env."""
        self._ocr_provider = ocr_provider

    @property
    def ocr_provider(self) -> OCRProvider:
        """Return the injected provider or build the default one."""
        if self._ocr_provider is None:
            self._ocr_provider = get_ocr_provider()
        return self._ocr_provider

    def extract_text(self, element: Tag, book: EpubBook | None = None) -> str:
        """
        Extracts text from an element, using OCR for images.

        Args:
            element: The element from which text needs to be extracted.
            book (EpubBook): The EpubBook object for accessing image data.

        Returns:
            str: The extracted text from the element.
        """
        if element.name != "img":
            return self._extract_text(element)
        if not book:
            raise ValueError("Book is not provided")
        return self._extract_image_text(element, book)

    @staticmethod
    def _find_image(book: EpubBook, src: str):
        """
        Locate an image item by href or id.

        Manifest ids rarely match the relative ``src`` used in the
        document (e.g. ``images/00004.jpg``), so every reasonable
        spelling is tried before giving up.
        """
        base = PurePosixPath(src).name
        for candidate in (src, base):
            if not candidate:
                continue
            for lookup in (
                book.get_item_with_href,
                book.get_item_with_id,
            ):
                try:
                    image = lookup(candidate)
                except Exception:
                    image = None
                if image is not None:
                    return image
        if base:
            for item in book.get_items():
                for attr in ("href", "file_name"):
                    value = getattr(item, attr, "") or ""
                    if value and (
                        value == src or PurePosixPath(value).name == base
                    ):
                        return item
        return None

    def _get_image_file(self, element: Tag, book: EpubBook) -> list:
        """
        Extracts images from the EPUB file.

        Args:
            element: The element containing the image data.

        Returns:
            list: A list of encoded image data.
        """
        if element.name != "img":
            raise ValueError("Element is not an image")
        src = unquote(str(element.get("src") or "").split("#")[0])
        image = self._find_image(book, src) if src else None
        if image is None:
            raise ValueError(f"Image item not found for src: {src}")
        return [encode_image_bytes(image.get_content())]

    def _extract_image_text(self, element: Tag, book: EpubBook) -> str:
        """
        Extracts text from an image element.

        Args:
            element (Tag): The element containing the image data.
            book (EpubBook): The EpubBook object for accessing image data.

        Returns:
            str: The extracted text from the image.
        """
        base64_images: list = self._get_image_file(element, book)
        return self.ocr_provider.perform_ocr(base64_images)

    def _extract_text(self, element: Tag) -> str:
        return element.get_text().strip()

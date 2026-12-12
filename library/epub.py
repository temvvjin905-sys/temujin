"""EPUB файлаас мэдээлэл, бүлгийг уншина."""

import hashlib
import logging
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import nh3

MAX_ENTRY_BYTES = 5 * 1024 * 1024
XHTML = "{http://www.w3.org/1999/xhtml}"
NS = {
    "c": "urn:oasis:names:tc:opendocument:xmlns:container",
    "opf": "http://www.idpf.org/2007/opf",
    "dc": "http://purl.org/dc/elements/1.1/",
}
HEADINGS = ("h1", "h2", "h3", "h4", "h5", "h6")

log = logging.getLogger(__name__)


@dataclass
class Chapter:
    title: str
    path: str


@dataclass
class Book:
    id: str
    file: Path
    title: str
    author: str
    language: str
    chapters: list[Chapter] = field(default_factory=list)

    def chapter_html(self, index: int) -> str:
        with zipfile.ZipFile(self.file) as archive:
            return clean_html(_read(archive, self.chapters[index].path))


def _read(archive: zipfile.ZipFile, name: str) -> bytes:
    if archive.getinfo(name).file_size > MAX_ENTRY_BYTES:
        raise ValueError(f"EPUB доторх файл хэт том байна: {name}")
    return archive.read(name)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def clean_html(raw: bytes) -> str:
    """Номын бүлгийг аюулгүй HTML болгоно. Зургийг тайлбар бичвэрээр нь солино."""
    try:
        root = ET.fromstring(raw)
        body = root.find(f"{XHTML}body")
        if body is None:
            body = root
        for element in body.iter():
            element.tag = _local(element.tag)
            if element.tag == "img":
                alt = element.get("alt", "").strip() or "тайлбаргүй"
                element.tag = "span"
                element.attrib.clear()
                element.text = f"[Зураг: {alt}]"
        inner = (body.text or "") + "".join(
            ET.tostring(child, encoding="unicode", method="html") for child in body
        )
    except ET.ParseError:
        inner = raw.decode("utf-8", errors="replace")
    tags = nh3.ALLOWED_TAGS - {"img"}
    # Зөвхөн бүтэн вэб хаяг руу заасан холбоосыг үлдээнэ.
    return nh3.clean(
        inner,
        tags=tags,
        clean_content_tags={"script", "style", "title"},
        url_schemes={"http", "https", "mailto"},
        url_relative="deny",
    )


def _chapter_title(raw: bytes, number: int) -> str:
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return f"Бүлэг {number}"
    for wanted in ("h1", "h2", "title"):
        for element in root.iter():
            if _local(element.tag) == wanted:
                text = " ".join("".join(element.itertext()).split())
                if text:
                    return text
    return f"Бүлэг {number}"


def load_book(path: Path) -> Book:
    with zipfile.ZipFile(path) as archive:
        container = ET.fromstring(_read(archive, "META-INF/container.xml"))
        opf_path = container.find(".//c:rootfile", NS).get("full-path")
        opf = ET.fromstring(_read(archive, opf_path))
        base = posixpath.dirname(opf_path)
        items = {
            item.get("id"): item.get("href")
            for item in opf.findall("opf:manifest/opf:item", NS)
        }

        def meta(name: str, default: str) -> str:
            return (opf.findtext(f".//dc:{name}", "", NS) or "").strip() or default

        book = Book(
            id=hashlib.sha256(path.name.encode()).hexdigest()[:12],
            file=path,
            title=meta("title", path.stem),
            author=meta("creator", "Зохиогч тодорхойгүй"),
            language=meta("language", "mn"),
        )
        for ref in opf.findall("opf:spine/opf:itemref", NS):
            if ref.get("linear") == "no":
                continue
            href = unquote(items[ref.get("idref")])
            name = posixpath.normpath(posixpath.join(base, href))
            title = _chapter_title(_read(archive, name), len(book.chapters) + 1)
            book.chapters.append(Chapter(title=title, path=name))
    return book


def load_library(directory: Path) -> dict[str, Book]:
    books = []
    for path in Path(directory).glob("*.epub"):
        try:
            books.append(load_book(path))
        except Exception:  # Нэг гэмтсэн ном бүх сайтыг унагаах ёсгүй.
            log.exception("Номыг уншиж чадсангүй: %s", path.name)
    books.sort(key=lambda book: book.title.casefold())
    return {book.id: book for book in books}

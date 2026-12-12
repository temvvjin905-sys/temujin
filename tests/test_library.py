import pytest

from app import create_app
from library.epub import clean_html, load_library
from make_sample_books import make_all


@pytest.fixture
def books_dir(tmp_path):
    make_all(tmp_path)
    return tmp_path


@pytest.fixture
def client(books_dir):
    return create_app(books_dir).test_client()


def book_id(books_dir, title):
    return next(b.id for b in load_library(books_dir).values() if b.title == title)


def test_loads_metadata_and_chapters(books_dir):
    book = next(b for b in load_library(books_dir).values() if b.title == "Дөрвөн улирал")
    assert book.author == "Жишээ бичигч"
    assert [c.title for c in book.chapters] == ["Хавар", "Зун", "Намар", "Өвөл"]


def test_broken_file_is_skipped(books_dir):
    (books_dir / "broken.epub").write_bytes(b"not a zip")
    assert len(load_library(books_dir)) == 2


def test_search_ignores_case(client):
    page = client.get("/?q=ДӨРВӨН").get_data(as_text=True)
    assert "Дөрвөн улирал" in page
    assert "Номын санг ашиглах нь" not in page


def test_read_chapter(client, books_dir):
    url = f"/books/{book_id(books_dir, 'Дөрвөн улирал')}/chapters/2"
    page = client.get(url).get_data(as_text=True)
    assert "тал ногоорно" in page
    assert page.count("<h1") == 1
    assert 'rel="prev"' in page and 'rel="next"' in page


def test_download(client, books_dir):
    response = client.get(f"/books/{book_id(books_dir, 'Дөрвөн улирал')}/download")
    assert response.mimetype == "application/epub+zip"
    assert response.data[:2] == b"PK"


def test_unknown_pages_return_404(client, books_dir):
    known = book_id(books_dir, "Дөрвөн улирал")
    for url in ("/books/nope", f"/books/{known}/chapters/0", f"/books/{known}/chapters/99"):
        assert client.get(url).status_code == 404


def test_unsafe_content_is_removed():
    html = clean_html(
        b'<html xmlns="http://www.w3.org/1999/xhtml"><body>'
        b'<p onclick="x()">a</p><script>alert(1)</script>'
        b'<a href="javascript:x()">b</a><a href="next.xhtml">c</a>'
        b'<img src="x.png" alt="map"/></body></html>'
    )
    assert "onclick" not in html and "alert" not in html
    assert "javascript:" not in html and "next.xhtml" not in html
    assert "[Зураг: map]" in html and "<img" not in html

"""MNFB цахим номын сангийн эхний хувилбар."""

import os
from pathlib import Path

from flask import Flask, abort, render_template, request, send_file
from markupsafe import Markup

from library.epub import load_library

DEFAULT_BOOKS = Path(__file__).parent / "books"


def create_app(books_dir: Path | str | None = None) -> Flask:
    app = Flask(__name__)
    books = load_library(Path(books_dir or os.environ.get("BOOKS_DIR", DEFAULT_BOOKS)))

    def get_book(book_id: str):
        return books.get(book_id) or abort(404)

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()
        needle = query.casefold()
        found = [
            book for book in books.values()
            if needle in book.title.casefold() or needle in book.author.casefold()
        ]
        return render_template("index.html", books=found, query=query)

    @app.get("/books/<book_id>")
    def book_page(book_id):
        return render_template("book.html", book=get_book(book_id))

    @app.get("/books/<book_id>/chapters/<int:number>")
    def chapter_page(book_id, number):
        book = get_book(book_id)
        if not 1 <= number <= len(book.chapters):
            abort(404)
        content = book.chapter_html(number - 1)
        return render_template(
            "chapter.html",
            book=book,
            number=number,
            chapter=book.chapters[number - 1],
            content=Markup(content),  # clean_html-ээр цэвэрлэсэн
            has_heading="<h1" in content,
        )

    @app.get("/books/<book_id>/download")
    def download(book_id):
        book = get_book(book_id)
        return send_file(
            book.file.resolve(),
            mimetype="application/epub+zip",
            as_attachment=True,
            download_name=book.file.name,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=8000)

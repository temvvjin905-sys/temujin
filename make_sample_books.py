"""Туршилтын жижиг EPUB номуудыг books/ хавтсанд үүсгэнэ."""

import zipfile
from html import escape
from pathlib import Path

SAMPLES = {
    "surgalt.epub": ("Номын санг ашиглах нь", "Туршилтын зохиогч", [
        ("Танилцуулга", ["Энэ бол номын санг турших зориулалттай жишээ ном."]),
        ("Ном хайх", ["Нүүр хуудасны хайлтын талбарт номын нэр эсвэл зохиогчийг бичнэ."]),
        ("Ном унших", ["Гарчгаас бүлгээ сонгоно.", "Бүлгийн төгсгөлөөс дараагийн бүлэг рүү шилжинэ."]),
    ]),
    "uliral.epub": ("Дөрвөн улирал", "Жишээ бичигч", [
        ("Хавар", ["Цас хайлж, өдөр уртасна."]),
        ("Зун", ["Бороо орж, тал ногоорно."]),
        ("Намар", ["Навч шарлаж, салхи сэрүүснэ."]),
        ("Өвөл", ["Гол мөрөн хөлдөж, цас дарна."]),
    ]),
}

CONTAINER = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""


def page(title: str, body: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="mn" xml:lang="mn">
<head><title>{escape(title)}</title></head>
<body>{body}</body>
</html>"""


def write_epub(path: Path, title: str, author: str, chapters) -> None:
    names = [f"chapter{n}.xhtml" for n in range(1, len(chapters) + 1)]
    manifest = "".join(
        f'<item id="c{n}" href="{name}" media-type="application/xhtml+xml"/>'
        for n, name in enumerate(names, 1)
    )
    spine = "".join(f'<itemref idref="c{n}"/>' for n in range(1, len(names) + 1))
    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="uid">sample-{path.stem}</dc:identifier>
    <dc:title>{escape(title)}</dc:title>
    <dc:creator>{escape(author)}</dc:creator>
    <dc:language>mn</dc:language>
    <meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    {manifest}
  </manifest>
  <spine>{spine}</spine>
</package>"""
    links = "".join(
        f'<li><a href="{name}">{escape(heading)}</a></li>'
        for name, (heading, _) in zip(names, chapters)
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        archive.writestr("META-INF/container.xml", CONTAINER)
        archive.writestr("OEBPS/content.opf", opf)
        archive.writestr(
            "OEBPS/nav.xhtml",
            page("Гарчиг", f'<nav epub:type="toc"><h1>Гарчиг</h1><ol>{links}</ol></nav>'),
        )
        for name, (heading, paragraphs) in zip(names, chapters):
            body = f"<h1>{escape(heading)}</h1>" + "".join(
                f"<p>{escape(text)}</p>" for text in paragraphs
            )
            archive.writestr(f"OEBPS/{name}", page(heading, body))


def make_all(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for filename, (title, author, chapters) in SAMPLES.items():
        write_epub(directory / filename, title, author, chapters)


if __name__ == "__main__":
    make_all(Path(__file__).parent / "books")
    print(f"{len(SAMPLES)} туршилтын ном books/ хавтсанд үүслээ.")

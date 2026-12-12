# MNFB цахим номын сан

Монголын Хараагүйчүүдийн Үндэсний Холбооны (mnfb.mn) вэб сайтад зориулсан, хараагүй болон сул хараатай уншигчдад хүртээмжтэй цахим номын сан.

**Төлөв:** эхний туршилтын хувилбар. Нэвтрэх хэсэг хараахан хийгдээгүй тул жинхэнэ ном байршуулж, нийтэд нээж ажиллуулж болохгүй.

## Ажиллуулах
Python 3.10 эсвэл түүнээс шинэ хувилбар хэрэгтэй.

```
pip install -r requirements-dev.txt
python make_sample_books.py
python app.py
```

Дараа нь хөтчөөс http://127.0.0.1:8000 хаягийг нээнэ. Тест ажиллуулах: `python -m pytest`

## Одоо байгаа боломж
- Номын жагсаалт, нэр болон зохиогчоор хайх
- Гарчиг, бүлэг бүрээр унших, EPUB татах
- Дэлгэц уншигчид зориулсан бүтэц, гарны удирдлага, бараан горим

## Дараагийн алхам
- Гишүүний нэвтрэлт, CSV-ээс гишүүд оруулах
- NVDA, TalkBack зэрэг дэлгэц уншигчаар хэрэглэгчтэй туршиж үзэх

## Зорилго
- EPUB форматтай номыг туслах технологитой уншдаг болгох
- WCAG 2.1 AA хүртээмжийн шаардлагыг хангах
- Зөвхөн холбооноос бүртгэсэн гишүүд нэвтрэх

## Анхааруулга
Гишүүдийн мэдээлэл, нууц үг, API түлхүүрийг энэ repo-д хэзээ ч оруулахгүй.

---

# MNFB Digital Library

An accessible digital library for blind and low-vision readers, for the website of the Mongolian National Federation of the Blind (mnfb.mn).

**Status:** early prototype. Member login is not built yet, so it is not ready for real books or public deployment. See the run instructions above (`pip install -r requirements-dev.txt`, `python make_sample_books.py`, `python app.py`).

Goals: EPUB books usable with assistive technology, WCAG 2.1 AA accessibility, and access for members registered by the federation.

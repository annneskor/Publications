from bs4 import BeautifulSoup
from .models import Article, Author, ArticleAuthor


def to_bool(tag):
    if not tag:
        return False
    return tag.get_text(strip=True).lower() == "yes"


def parse_xml(file_obj):
    """
    file_obj: файл или поток (например, request.FILES['xml_file'])
    Возвращает число обработанных <item>
    """
    soup = BeautifulSoup(file_obj.read(), "xml")
    count = 0

    for item in soup.find_all("item"):
        ext_id = item.get("id")
        if not ext_id:
            continue

        title_ru = item.find("title", {"lang": "RU"})
        title_en = item.find("title", {"lang": "EN"})
        title = (title_ru.get_text(strip=True) if title_ru else None) or (
            title_en.get_text(strip=True) if title_en else ""
        )

        year_tag = item.find("yearpubl")
        year = int(year_tag.get_text(strip=True)) if year_tag else 0

        link_tag = item.find("linkurl")
        edn_tag = item.find("edn")
        genre_tag = item.find("genre")
        type_tag = item.find("type")

        abstract_ru_tag = item.find("abstract", {"lang": "RU"})
        abstract_en_tag = item.find("abstract", {"lang": "EN"})

        article, created = Article.objects.update_or_create(
            external_id=ext_id,
            defaults={
                "title": title,
                "year": year,
                "source": None,
                "affiliation": None,
                "link": link_tag.get_text(strip=True) if link_tag else None,
                "rinc": to_bool(item.find("risc")),
                "core_rinc": to_bool(item.find("corerisc")),
                "vak": to_bool(item.find("vak")),
                "rsci": to_bool(item.find("rsci")),
                "wos": to_bool(item.find("wos")),
                "scopus": to_bool(item.find("scopus")),
                "abstract_ru": (
                    abstract_ru_tag.get_text(strip=True) if abstract_ru_tag else None
                ),
                "abstract_en": (
                    abstract_en_tag.get_text(strip=True) if abstract_en_tag else None
                ),
                "keywords": None,
                "edn": edn_tag.get_text(strip=True) if edn_tag else None,
                "issn": None,
                "genre": genre_tag.get_text(strip=True) if genre_tag else None,
                "doc_type": type_tag.get_text(strip=True) if type_tag else None,
            },
        )

        for a in item.find_all("author"):
            lastname = a.find("lastname")
            initials = a.find("initials")
            authorid = a.find("authorid")
            num = a.get("num")

            if not lastname:
                continue

            lastname_val = lastname.get_text(strip=True)
            initials_val = initials.get_text(strip=True) if initials else ""
            id_elibrary = (
                int(authorid.get_text(strip=True))
                if authorid and authorid.get_text(strip=True).isdigit()
                else None
            )

            if id_elibrary:
                author, _ = Author.objects.update_or_create(
                    id_elibrary=id_elibrary,
                    defaults={
                        "lastname": lastname_val,
                        "initials": initials_val,
                    },
                )
            else:
                author, _ = Author.objects.get_or_create(
                    id_elibrary=None,
                    lastname=lastname_val,
                    initials=initials_val,
                )

            if num and num.isdigit():
                ArticleAuthor.objects.update_or_create(
                    article=article,
                    author=author,
                    defaults={"order": int(num)},
                )

        count += 1

    return count

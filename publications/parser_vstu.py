from bs4 import BeautifulSoup
from .models import Faculty, Department, Employee
import requests
import time


def parse_vstu():
    link = "https://cchgeu.ru/education/inst/"
    response = requests.get(link)
    soup = BeautifulSoup(response.text, "html.parser")

    faculties_count = 0
    departments_count = 0

    for block in soup.select("div.faculty-wrap"):
        fac_a = block.select_one("h5.faculty-link a")
        if not fac_a:
            continue

        fac_href = fac_a.get("href") or ""
        fac_name = fac_a.get_text(strip=True)

        if not fac_name or not fac_href.startswith("/education/inst/"):
            continue

        faculty, _ = Faculty.objects.update_or_create(
            name=fac_name,
        )
        faculties_count += 1

        dep_links = block.select("div.cafedras-wrap h6 a")

        if not dep_links:
            # подразделение без кафедр — создаём «кафедру» с именем подразделения
            Department.objects.update_or_create(
                name=fac_name,
                defaults={"faculty": faculty},
            )
            departments_count += 1
            continue

        for dep_a in dep_links:
            dep_href = dep_a.get("href") or ""
            dep_name = dep_a.get_text(strip=True)

            if not dep_name or not dep_href.startswith("/education/cafedras/"):
                continue

            Department.objects.update_or_create(
                name=dep_name,
                defaults={"faculty": faculty},
            )
            departments_count += 1

    return faculties_count, departments_count


def parse_employees():
    base_link = "https://cchgeu.ru/university/employees/"
    try:
        response = requests.get(base_link, timeout=15)
    except requests.exceptions.RequestException:
        print("Не удалось загрузить базовую страницу")
        return 0

    soup = BeautifulSoup(response.text, "html.parser")

    info_tag = soup.find("div", class_="bx-pagination-container row")
    last_page = 1
    if info_tag:
        nums = [int(s) for s in info_tag.stripped_strings if s.isdigit()]
        if nums:
            last_page = nums[-1]

    count = 0

    for page in range(1, last_page + 1):
        link = f"{base_link}?PAGEN_1={page}"

        try:
            response = requests.get(link, timeout=15)
        except requests.exceptions.RequestException:
            print(f"Страница {page} не загрузилась, пропускаем")
            time.sleep(10)
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        for tr in soup.find_all("tr", id=True):
            if not tr.get("id", "").startswith("bx_"):
                continue

            employee_id = tr["id"].split("_")[-1]

            fio_tag = tr.find("span", attrs={"itemprop": "fio"})
            if not fio_tag:
                continue
            fio = fio_tag.get_text(strip=True)

            parts = fio.split()
            lastname = parts[0] if len(parts) > 0 else ""
            firstname = parts[1] if len(parts) > 1 else ""
            patronymic = parts[2] if len(parts) > 2 else ""

            detail_link = f"https://cchgeu.ru/university/employees/{employee_id}/"

            try:
                detail_response = requests.get(detail_link, timeout=15)
            except requests.exceptions.RequestException:
                print(f"Сотрудник {employee_id} не загрузился, пропускаем")
                time.sleep(1)
                continue

            detail_soup = BeautifulSoup(detail_response.text, "html.parser")

            employee_detail = detail_soup.find("div", class_="employee-detail-head")
            if not employee_detail:
                time.sleep(1)
                continue

            department_name = None
            for a in employee_detail.find_all("a"):
                href = a.get("href") or ""
                if href.startswith("/education/cafedras/"):
                    department_name = a.get_text(strip=True)
                    break

            if not department_name:
                time.sleep(1)
                continue

            department = Department.objects.filter(name=department_name).first()
            if not department:
                time.sleep(1)
                continue

            Employee.objects.update_or_create(
                lastname=lastname,
                firstname=firstname,
                patronymic=patronymic,
                defaults={
                    "department": department,
                },
            )

            time.sleep(1)
            count += 1

        time.sleep(10)  

    return count

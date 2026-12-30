from django.shortcuts import render
from .models import Article, ArticleAuthor, Department, Faculty, Employee
from django.db.models import Q


def article_list(request):

    year = request.GET.get("year", "").strip()
    department_id = request.GET.get("department", "").strip()

    articles = Article.objects.all().order_by("-year", "title")

    if year.isdigit():
        articles = articles.filter(year=int(year))

    if department_id.isdigit():
        articles = articles.filter(
            articleauthor__author__employee__department_id=int(department_id)
        ).distinct()

    article_ids = list(articles.values_list("id", flat=True))
    authors_map = {}

    for aa in (
        ArticleAuthor.objects.filter(article_id__in=article_ids)
        .select_related("author")
        .order_by("order")
    ):
        authors_map.setdefault(aa.article_id, []).append(aa.author)

    articles_data = []
    for a in articles:
        articles_data.append(
            {
                "article": a,
                "authors": authors_map.get(a.id, []),
            }
        )

    context = {
        "articles_data": articles_data,
        "year": year,
        "department_id": department_id,
        "departments": Department.objects.all().order_by("name"),
        "count": len(articles_data),
    }
    return render(request, "articles.html", context)


def learn_list(request):
    articles = Article.objects.all().order_by("-year", "title")
    year = request.GET.get("year", "").strip()
    department_id = request.GET.get("department", "").strip()
    faculty_id = request.GET.get("faculty", "").strip() # Фильтр по факультету
    employee_id = request.GET.get("employee", "").strip()
    external_id = request.GET.get("external_id", "").strip()
    
    if external_id.isdigit():
        articles = articles.filter(external_id=int(external_id))

    if year.isdigit():
        articles = articles.filter(year=int(year))

    if department_id.isdigit():
        articles = articles.filter(
            articleauthor__author__employee__department_id=int(department_id)
        ).distinct()  # без дубликатов

    if faculty_id.isdigit():
        articles=articles.filter(
            articleauthor__author__employee__department__faculty_id=int(faculty_id)
        ).distinct()

    if employee_id.isdigit():
        articles = articles.filter(
            articleauthor__author__employee_id=int(employee_id)
        ).distinct()

    

    q = Q()
    if request.GET.get("rinc"):
        q |= Q(rinc=True)
    if request.GET.get("vak"):
        q |= Q(vak=True)
    if request.GET.get("wos"):
        q |= Q(wos=True)
    if request.GET.get("scopus"):
        q |= Q(scopus=True)
    if request.GET.get("core_rinc"):
        q |= Q(core_rinc=True)
    if request.GET.get("rsci"):
        q |= Q(rsci=True)

    if q:
        articles = articles.filter(q).distinct() # Статья выведется в случае хотя бы 1 отмеченного флага

   



    return render(
        request,
        "learn.html",
        {
            "articles": articles,
            "year": year,
            "department_id": department_id,
            "departments": Department.objects.all().order_by("name"),
            "faculty_id": faculty_id,
            "faculties": Faculty.objects.all().order_by("name"),
            "employees": Employee.objects.all().order_by("lastname"),
            "employee_id": employee_id,
            "external_id": external_id
        },
    )


# request - это объект HTTP запроса от пользователя, метод, заголовки, данные формы
# со всеми параметрами, фильтрами
# выбираем все записи из таблицы статьи и сортируем, если года одинаковые то по возрастанию алфавита
# рендерить - переводить сырые цифровые данные в готовый интерфейс (сборка кода и визуала)
# в шаблоне (HTML) список статей будет доступен как articles
# "articles" - имя переменной в шаблоне articles - полученное значение

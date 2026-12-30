from django.db import models

# Create your models here.


class Article(models.Model):
    external_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=500)
    year = models.IntegerField()
    source = models.CharField(max_length=255, null=True, blank=True)
    affiliation = models.CharField(max_length=255, null=True, blank=True)
    link = models.TextField(null=True, blank=True)
    rinc = models.BooleanField(default=False)
    core_rinc = models.BooleanField(default=False)
    vak = models.BooleanField(default=False)
    rsci = models.BooleanField(default=False)
    wos = models.BooleanField(default=False)
    scopus = models.BooleanField(default=False)
    abstract_ru = models.TextField(null=True, blank=True)
    abstract_en = models.TextField(null=True, blank=True)
    keywords = models.CharField(max_length=100, null=True, blank=True)
    edn = models.CharField(max_length=20, null=True, blank=True)
    issn = models.CharField(max_length=20, null=True, blank=True)
    genre = models.CharField(max_length=30, null=True, blank=True)
    doc_type = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        db_table = "Статьи"

    def get_departments(self):
        names = set()
        for aa in self.articleauthor_set.all():
            emp = aa.author.employee
            if emp and emp.department:
                names.add(emp.department.name)
        return ", ".join(names) if names else ""

    def get_faculties(self):
        names = set()
        for aa in self.articleauthor_set.all():
            emp = aa.author.employee
            if emp and emp.department and emp.department.faculty:
                names.add(emp.department.faculty.name)
        return ", ".join(names) if names else ""


class Faculty(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = "Факультеты"


class Department(models.Model):
    name = models.CharField(max_length=100)
    faculty = models.ForeignKey(
        Faculty, null=True, blank=True, on_delete=models.SET_NULL
    )

    class Meta:
        db_table = "Кафедры"


class Employee(models.Model):
    lastname = models.CharField(max_length=50)
    firstname = models.CharField(max_length=50)
    patronymic = models.CharField(max_length=50)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    class Meta:
        db_table = "Сотрудники"


class Author(models.Model):
    id_elibrary = models.IntegerField(null=True, blank=True, unique=True)
    lastname = models.CharField(max_length=100)
    initials = models.CharField(max_length=20)

    employee = models.OneToOneField(
        Employee, null=True, blank=True, on_delete=models.SET_NULL
    )

    class Meta:
        db_table = "Авторы"


class ArticleAuthor(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    order = models.IntegerField()

    class Meta:
        db_table = "Авторы_Статьи"
        constraints = [
            models.UniqueConstraint(
                fields=["article", "author"], name="unique_article_author"
            )
        ]

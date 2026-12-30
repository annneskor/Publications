from django.contrib import admin, messages
from django import forms
from django.shortcuts import render, redirect
from django.urls import path

from .models import Article, Author, ArticleAuthor
from .parser import parse_xml


class UploadXMLForm(forms.Form):
    xml_file = forms.FileField(label="XML-файл")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "external_id",
        "title",
        "year",
        "rinc",
        "core_rinc",
        "vak",
        "wos",
        "scopus",
    )
    list_filter = ("year", "rinc", "core_rinc", "vak", "wos", "scopus")
    search_fields = ("external_id", "title", "edn")
    ordering = ("-year", "title")

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "upload-xml/",
                self.admin_site.admin_view(self.upload_xml),
                name="publications_upload_xml",
            ),
        ]
        return custom + urls

    def upload_xml(self, request):
        if request.method == "POST":
            form = UploadXMLForm(request.POST, request.FILES)
            if form.is_valid():
                file = request.FILES["xml_file"]
                try:
                    count = parse_xml(file)
                    messages.success(
                        request,
                        f"Файл «{file.name}» обработан. Записей: {count}.",
                    )
                except Exception as e:
                    messages.error(
                        request,
                        f"Ошибка при обработке «{file.name}»: {e}",
                    )
                return redirect("admin:publications_article_changelist")
        else:
            form = UploadXMLForm()

        context = {
            **self.admin_site.each_context(request),
            "title": "Загрузка XML",
            "form": form,
        }
        return render(request, "upload_xml.html", context)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["upload_xml_url"] = "/admin/publications/upload_xml/"
        return super().changelist_view(request, extra_context=extra_context)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("id_elibrary", "lastname", "initials")
    search_fields = ("lastname", "initials", "id_elibrary")
    ordering = ("lastname", "initials")


@admin.register(ArticleAuthor)
class ArticleAuthorAdmin(admin.ModelAdmin):
    list_display = ("article", "author", "order")
    list_filter = ("article",)
    search_fields = ("article__title", "author__lastname")

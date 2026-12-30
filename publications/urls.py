from django.urls import path
from . import views

urlpatterns = [
    path("articles/", views.article_list, name="article_list"),
    path("learn/", views.learn_list, name="learn_list"),
]
# адрес, функция из views, имя маршрута

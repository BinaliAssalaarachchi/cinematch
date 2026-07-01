from django.urls import path
from . import views

urlpatterns = [
    path('recommend/', views.recommend, name='recommend'),
    path('movies/', views.movies_list, name='movies_list'),
]
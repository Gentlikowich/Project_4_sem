from django.urls import path
from . import views

app_name = 'words'

urlpatterns = [
    path('', views.index, name='index'),
    path('words/', views.word_list, name='word-list-page'),
    path('popular/', views.popular_words_page, name='popular-words-page'),
    path('random/', views.random_word, name='random-word-page'),
]
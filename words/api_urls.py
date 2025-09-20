from django.urls import path
from . import views

urlpatterns = [
    path('words/', views.WordListView.as_view(), name='word-list'),
    path('words/<str:word_text>/', views.word_detail, name='word-detail'),
    path('search/', views.search_word, name='search-word'),
    path('random/', views.random_word, name='random-word'),
    path('popular/', views.popular_words, name='popular-words'),
    path('history/', views.search_history, name='search-history'),
]
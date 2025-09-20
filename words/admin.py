from django.contrib import admin
from .models import Word, Synonym, Antonym, SearchHistory

@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    list_display = ('text', 'search_count', 'created_at', 'updated_at')
    list_filter = ('created_at', 'search_count')
    search_fields = ('text', 'definition')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Synonym)
class SynonymAdmin(admin.ModelAdmin):
    list_display = ('word', 'synonym_text')
    list_filter = ('word',)
    search_fields = ('word__text', 'synonym_text')

@admin.register(Antonym)
class AntonymAdmin(admin.ModelAdmin):
    list_display = ('word', 'antonym_text')
    list_filter = ('word',)
    search_fields = ('word__text', 'antonym_text')

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('word_searched', 'found', 'timestamp', 'ip_address')
    list_filter = ('found', 'timestamp')
    search_fields = ('word_searched',)
    readonly_fields = ('timestamp',)

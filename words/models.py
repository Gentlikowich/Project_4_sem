from django.db import models
from django.utils import timezone

class Word(models.Model):
    text = models.CharField(max_length=100, unique=True)
    definition = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    search_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-search_count', 'text']

    def __str__(self):
        return self.text

    def increment_search_count(self):
        self.search_count += 1
        self.save(update_fields=['search_count'])

class Synonym(models.Model):
    word = models.ForeignKey(Word, on_delete=models.CASCADE, related_name='synonyms')
    synonym_text = models.CharField(max_length=100)
    
    class Meta:
        unique_together = ('word', 'synonym_text')

    def __str__(self):
        return f"{self.word.text} -> {self.synonym_text}"

class Antonym(models.Model):
    word = models.ForeignKey(Word, on_delete=models.CASCADE, related_name='antonyms')
    antonym_text = models.CharField(max_length=100)
    
    class Meta:
        unique_together = ('word', 'antonym_text')

    def __str__(self):
        return f"{self.word.text} <-> {self.antonym_text}"

class SearchHistory(models.Model):
    word_searched = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    found = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']
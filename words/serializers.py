from rest_framework import serializers
from .models import Word, Synonym, Antonym

class SynonymSerializer(serializers.ModelSerializer):
    class Meta:
        model = Synonym
        fields = ['synonym_text']

class AntonymSerializer(serializers.ModelSerializer):
    class Meta:
        model = Antonym
        fields = ['antonym_text']

class WordSerializer(serializers.ModelSerializer):
    synonyms = SynonymSerializer(many=True, read_only=True)
    antonyms = AntonymSerializer(many=True, read_only=True)
    synonym_list = serializers.SerializerMethodField()
    antonym_list = serializers.SerializerMethodField()

    class Meta:
        model = Word
        fields = ['id', 'text', 'definition', 'search_count', 'created_at', 
                 'synonyms', 'antonyms', 'synonym_list', 'antonym_list']

    def get_synonym_list(self, obj):
        return [syn.synonym_text for syn in obj.synonyms.all()]

    def get_antonym_list(self, obj):
        return [ant.antonym_text for ant in obj.antonyms.all()]
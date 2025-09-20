import requests
import random
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Word, Synonym, Antonym, SearchHistory
from .serializers import WordSerializer
import json

def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def index(request):
    """Main page"""
    recent_words = Word.objects.all()[:10]
    return render(request, 'words/index.html', {'recent_words': recent_words})

class WordListView(generics.ListAPIView):
    """API endpoint to list all words"""
    queryset = Word.objects.all()
    serializer_class = WordSerializer

@api_view(['GET'])
def word_detail(request, word_text):
    """API endpoint to get word details"""
    try:
        word = Word.objects.get(text__iexact=word_text)
        word.increment_search_count()
        
        # Log search
        SearchHistory.objects.create(
            word_searched=word_text,
            ip_address=get_client_ip(request),
            found=True
        )
        
        serializer = WordSerializer(word)
        return Response(serializer.data)
    except Word.DoesNotExist:
        # Log failed search
        SearchHistory.objects.create(
            word_searched=word_text,
            ip_address=get_client_ip(request),
            found=False
        )
        return Response({'error': 'Word not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
def search_word(request):
    """Search for a word and fetch data from external API if needed"""
    word_text = request.data.get('word', '').lower().strip()
    
    if not word_text:
        return Response({'error': 'Word is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if word exists in database
    try:
        word = Word.objects.get(text__iexact=word_text)
        word.increment_search_count()
        
        SearchHistory.objects.create(
            word_searched=word_text,
            ip_address=get_client_ip(request),
            found=True
        )
        
        serializer = WordSerializer(word)
        return Response(serializer.data)
    
    except Word.DoesNotExist:
        
        try:
            response = requests.get(
                f'https://api.dictionaryapi.dev/api/v2/entries/en/{word_text}',
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()[0]
                
                # Create word with definition
                definition = ""
                if 'meanings' in data and data['meanings']:
                    definitions = []
                    for meaning in data['meanings'][:2]:  # Take first 2 meanings
                        if 'definitions' in meaning and meaning['definitions']:
                            definitions.append(meaning['definitions'][0]['definition'])
                    definition = '; '.join(definitions)
                
                word = Word.objects.create(
                    text=word_text,
                    definition=definition,
                    search_count=1
                )
                
                # Add some sample synonyms and antonyms (in real app, you'd use a thesaurus API)
                sample_data = get_sample_synonyms_antonyms(word_text)
                for syn in sample_data['synonyms']:
                    Synonym.objects.create(word=word, synonym_text=syn)
                for ant in sample_data['antonyms']:
                    Antonym.objects.create(word=word, antonym_text=ant)
                
                SearchHistory.objects.create(
                    word_searched=word_text,
                    ip_address=get_client_ip(request),
                    found=True
                )
                
                serializer = WordSerializer(word)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            pass
        
        
        word = Word.objects.create(
            text=word_text,
            definition="Definition not available",
            search_count=1
        )
        
        SearchHistory.objects.create(
            word_searched=word_text,
            ip_address=get_client_ip(request),
            found=True
        )
        
        serializer = WordSerializer(word)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

def get_sample_synonyms_antonyms(word):
    """Sample data generator for synonyms/antonyms"""
    sample_data = {
        'happy': {
            'synonyms': ['joyful', 'cheerful', 'glad', 'pleased', 'delighted'],
            'antonyms': ['sad', 'unhappy', 'miserable', 'depressed', 'sorrowful']
        },
        'big': {
            'synonyms': ['large', 'huge', 'enormous', 'massive', 'giant'],
            'antonyms': ['small', 'tiny', 'little', 'miniature', 'petite']
        },
        'fast': {
            'synonyms': ['quick', 'rapid', 'swift', 'speedy', 'hasty'],
            'antonyms': ['slow', 'sluggish', 'gradual', 'leisurely', 'delayed']
        },
        'good': {
            'synonyms': ['excellent', 'great', 'wonderful', 'fantastic', 'superb'],
            'antonyms': ['bad', 'awful', 'terrible', 'horrible', 'poor']
        },
        'hot': {
            'synonyms': ['warm', 'heated', 'burning', 'scorching', 'blazing'],
            'antonyms': ['cold', 'cool', 'freezing', 'chilly', 'icy']
        }
    }
    
    return sample_data.get(word, {'synonyms': [], 'antonyms': []})

@api_view(['GET'])
def random_word(request):
    words = list(Word.objects.all())
    word = random.choice(words) if words else None
    return render(request, 'words/random_word.html', {'word': word})
def random_word_page(request):
    words = list(Word.objects.all())
    word = random.choice(words) if words else None
    return render(request, 'words/random_word.html', {'word': word})

@api_view(['GET'])
def popular_words(request):
    words = Word.objects.all()
    popular = list(filter(lambda w: w.search_count > 5, words))
    word_texts = list(map(lambda w: w.text, popular))
    return render(request, 'words/popular_words.html', {'words': popular, 'word_texts': word_texts})
def popular_words_page(request):
    words = Word.objects.all()
    popular = list(filter(lambda w: w.search_count > 5, words))
    return render(request, 'words/popular_words.html', {'words': popular})

@api_view(['GET'])
def search_history(request):
    """Get search history"""
    history = SearchHistory.objects.all()[:20]
    data = [{
        'word': h.word_searched,
        'timestamp': h.timestamp,
        'found': h.found
    } for h in history]
    return Response(data)

def word_list(request):
    words = Word.objects.all()
    return render(request, 'words/word_list.html', {'words': words})

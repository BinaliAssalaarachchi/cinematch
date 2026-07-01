from django.http import JsonResponse
from .recommender_engine import get_recommendations, get_all_movies
import requests
import os

TMDB_API_KEY = 'd614055c3acecdb9465cdeeccdfc9258'
TMDB_BASE_URL = 'https://api.themoviedb.org/3'
TMDB_IMAGE_BASE = 'https://image.tmdb.org/t/p/w500'

def get_movie_poster(title, year=None):
    try:
        query = title.split('(')[0].strip()
        query = query.split('a.k.a')[0].strip()
        query = query.replace('The ', '').strip()
        params = {
            'api_key': TMDB_API_KEY,
            'query': query,
        }
        if year:
            params['year'] = year
            
        response = requests.get(
            f'{TMDB_BASE_URL}/search/movie',
            params=params
        )
        data = response.json()
        
        if data['results']:
            poster_path = data['results'][0].get('poster_path')
            rating = data['results'][0].get('vote_average', 0)
            overview = data['results'][0].get('overview', '')
            if poster_path:
                return {
                    'poster': f'{TMDB_IMAGE_BASE}{poster_path}',
                    'rating': round(rating, 1),
                    'overview': overview
                }
    except Exception:
        pass
    return {
        'poster': None,
        'rating': 0,
        'overview': ''
    }

def recommend(request):
    if request.method == 'GET':
        movie_title = request.GET.get('title', '')
        
        if not movie_title:
            return JsonResponse(
                {'error': 'Please provide a movie title.'},
                status=400
            )
        
        num = int(request.GET.get('num', 10))
        results = get_recommendations(movie_title, num)
        
        if 'error' in results:
            return JsonResponse(results)
        
        for movie in results['recommendations']:
            title = movie['title']
            year = None
            if '(' in title and ')' in title:
                try:
                    year = int(title[title.rfind('(')+1:title.rfind(')')])
                except:
                    pass
            tmdb_data = get_movie_poster(title, year)
            movie['poster'] = tmdb_data['poster']
            movie['rating'] = tmdb_data['rating']
            movie['overview'] = tmdb_data['overview']
        
        return JsonResponse(results)

def movies_list(request):
    if request.method == 'GET':
        movies = get_all_movies()
        return JsonResponse({'movies': movies})

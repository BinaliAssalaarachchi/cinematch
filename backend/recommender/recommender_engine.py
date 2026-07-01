import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

def load_data():
    movies = pd.read_csv(os.path.join(DATA_DIR, 'movies.csv'))
    ratings = pd.read_csv(os.path.join(DATA_DIR, 'ratings.csv'))
    return movies, ratings

def build_content_model(movies):
    movies = movies.copy()
    movies['genres_clean'] = movies['genres'].str.replace('|', ' ', regex=False)
    
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(movies['genres_clean'])
    
    similarity = cosine_similarity(tfidf_matrix, tfidf_matrix)
    return movies, similarity

def get_average_ratings(ratings):
    avg_ratings = ratings.groupby('movieId')['rating'].agg(['mean', 'count'])
    avg_ratings.columns = ['avg_rating', 'rating_count']
    return avg_ratings

def get_recommendations(movie_title, num_recommendations=10):
    movies, ratings = load_data()
    avg_ratings = get_average_ratings(ratings)
    movies = movies.merge(avg_ratings, on='movieId', how='left')
    movies['avg_rating'] = movies['avg_rating'].fillna(0)
    movies['rating_count'] = movies['rating_count'].fillna(0)

    matched_movies = movies[
        movies['title'].str.contains(movie_title, case=False, na=False)
    ]

    if matched_movies.empty:
        return {'error': f'Movie "{movie_title}" not found. Try another title.'}

    movie_idx = matched_movies.index[0]
    movie_name = matched_movies.iloc[0]['title']
    movie_genres = matched_movies.iloc[0]['genres']

    movies_content, similarity = build_content_model(movies)

    sim_scores = list(enumerate(similarity[movie_idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = [s for s in sim_scores if s[0] != movie_idx]

    recommended = []
    seen_titles = set()

    for idx, score in sim_scores:
        if len(recommended) >= num_recommendations:
            break

        row = movies.iloc[idx]
        title = row['title']

        if title in seen_titles:
            continue
        seen_titles.add(title)

        if row['rating_count'] < 10:
            continue

        recommended.append({
            'id': int(row['movieId']),
            'title': title,
            'genres': row['genres'].replace('|', ', '),
            'similarity_score': round(float(score), 2),
            'avg_rating': round(float(row['avg_rating']), 1),
            'rating_count': int(row['rating_count'])
        })

    return {
        'searched_movie': movie_name,
        'searched_genres': movie_genres.replace('|', ', '),
        'recommendations': recommended
    }

def get_all_movies():
    movies, _ = load_data()
    return movies[['movieId', 'title', 'genres']].to_dict('records')
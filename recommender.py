import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from sqlalchemy import func
import models

def get_recommendations(db: Session, user_id: int, num_recommendations: int = 5):
    # Fetch all ratings
    ratings_query = db.query(models.Rating).all()
    if not ratings_query:
        return []

    # Create a DataFrame
    df = pd.DataFrame([
        {"user_id": r.user_id, "movie_id": r.movie_id, "rating": r.rating}
        for r in ratings_query
    ])

    # Create user-item matrix
    user_item_matrix = df.groupby(['user_id', 'movie_id'])['rating'].mean().unstack(fill_value=0)

    # Helper function for popular movies fallback
    def get_popular_movies():
        popular_movies = db.query(
            models.Rating.movie_id, 
            func.avg(models.Rating.rating).label('average')
        ).group_by(models.Rating.movie_id).order_by(func.avg(models.Rating.rating).desc()).limit(num_recommendations).all()
        top_ids = [m.movie_id for m in popular_movies]
        return db.query(models.Movie).filter(models.Movie.id.in_(top_ids)).all()

    if user_id not in user_item_matrix.index:
        return get_popular_movies()

    # Calculate cosine similarity between users
    user_similarity = cosine_similarity(user_item_matrix)
    user_similarity_df = pd.DataFrame(user_similarity, index=user_item_matrix.index, columns=user_item_matrix.index)

    # Get similar users
    similar_users = user_similarity_df[user_id].sort_values(ascending=False)[1:]

    # Get movies the user hasn't rated yet
    user_rated_movies = user_item_matrix.loc[user_id]
    unrated_movies = user_rated_movies[user_rated_movies == 0].index

    # Calculate weighted ratings for unrated movies
    recommendations = {}
    for movie_id in unrated_movies:
        weighted_sum = 0
        similarity_sum = 0
        for other_user_id, similarity in similar_users.items():
            if similarity <= 0: continue
            other_user_rating = user_item_matrix.loc[other_user_id, movie_id]
            if other_user_rating > 0:
                weighted_sum += similarity * other_user_rating
                similarity_sum += similarity
        
        if similarity_sum > 0:
            recommendations[movie_id] = weighted_sum / similarity_sum

    # Sort and return top recommendations
    sorted_recommendations = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
    top_movie_ids = [movie_id for movie_id, score in sorted_recommendations[:num_recommendations]]

    if not top_movie_ids:
        return get_popular_movies()

    # Fetch movie details
    recommended_movies = db.query(models.Movie).filter(models.Movie.id.in_(top_movie_ids)).all()
    
    # Sort recommended_movies to match the order of top_movie_ids
    movie_dict = {movie.id: movie for movie in recommended_movies}
    return [movie_dict[mid] for mid in top_movie_ids if mid in movie_dict]

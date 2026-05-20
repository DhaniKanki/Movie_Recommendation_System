from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models

def seed_data():
    db = SessionLocal()
    
    # Check if movies already exist
    if db.query(models.Movie).first():
        print("Data already exists. Clearing ratings and users to re-seed...")
        db.query(models.Rating).delete()
        db.query(models.User).delete()
        db.query(models.Movie).delete()
        db.commit()

    # Add some movies
    movies = [
        models.Movie(title="The Shawshank Redemption", genres="Drama"),
        models.Movie(title="The Godfather", genres="Crime, Drama"),
        models.Movie(title="The Dark Knight", genres="Action, Crime, Drama"),
        models.Movie(title="Pulp Fiction", genres="Crime, Drama"),
        models.Movie(title="The Lord of the Rings: The Return of the King", genres="Action, Adventure, Drama"),
        models.Movie(title="Forrest Gump", genres="Drama, Romance"),
        models.Movie(title="Inception", genres="Action, Adventure, Sci-Fi"),
        models.Movie(title="The Matrix", genres="Action, Sci-Fi"),
        models.Movie(title="Goodfellas", genres="Biography, Crime, Drama"),
        models.Movie(title="The Silence of the Lambs", genres="Crime, Drama, Horror"),
        models.Movie(title="Star Wars: Episode IV - A New Hope", genres="Action, Adventure, Fantasy"),
        models.Movie(title="Interstellar", genres="Adventure, Drama, Sci-Fi"),
        models.Movie(title="Parasite", genres="Comedy, Drama, Thriller"),
        models.Movie(title="The Lion King", genres="Animation, Adventure, Drama"),
        models.Movie(title="Gladiator", genres="Action, Adventure, Drama"),
    ]
    
    db.add_all(movies)
    db.commit()

    # Add some users
    users = [
        models.User(username="alice"),
        models.User(username="bob"),
        models.User(username="charlie"),
    ]
    db.add_all(users)
    db.commit()

    # Add some ratings
    # Alice likes Drama and Sci-Fi
    ratings = [
        models.Rating(user_id=1, movie_id=1, rating=5.0),  # Shawshank (Drama)
        models.Rating(user_id=1, movie_id=7, rating=5.0),  # Inception (Action, Sci-Fi)
        models.Rating(user_id=1, movie_id=8, rating=4.5),  # Matrix (Action, Sci-Fi)
        models.Rating(user_id=1, movie_id=2, rating=4.0),  # Godfather (Crime, Drama) - OVERLAP with Bob
        
        # Bob likes Crime and Action
        models.Rating(user_id=2, movie_id=2, rating=5.0),  # Godfather (Crime, Drama)
        models.Rating(user_id=2, movie_id=3, rating=4.0),  # Dark Knight (Action, Crime)
        models.Rating(user_id=2, movie_id=9, rating=5.0),  # Goodfellas (Crime, Drama)
        models.Rating(user_id=2, movie_id=7, rating=4.5),  # Inception (Action, Sci-Fi) - OVERLAP with Alice
        
        # Charlie likes Adventure and Animation
        models.Rating(user_id=3, movie_id=5, rating=5.0),  # LOTR (Adventure)
        models.Rating(user_id=3, movie_id=14, rating=5.0), # Lion King (Animation)
        models.Rating(user_id=3, movie_id=15, rating=4.0), # Gladiator (Action)
        models.Rating(user_id=3, movie_id=7, rating=4.0),  # Inception (Action, Sci-Fi) - OVERLAP with Alice/Bob
    ]
    db.add_all(ratings)
    db.commit()
    
    print("Seeding complete.")
    db.close()

if __name__ == "__main__":
    seed_data()

from pydantic import BaseModel
from typing import List, Optional

class RatingBase(BaseModel):
    movie_id: int
    rating: float

class RatingCreate(RatingBase):
    pass

class Rating(RatingBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class MovieBase(BaseModel):
    title: str
    genres: str

class Movie(MovieBase):
    id: int

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    ratings: List[Rating] = []

    class Config:
        from_attributes = True

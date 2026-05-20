from fastapi import FastAPI, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import models, schemas, database, recommender
from database import get_db

app = FastAPI()

# Mount static files if directory exists
import os
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Session = Depends(get_db)):
    movies = db.query(models.Movie).all()
    users = db.query(models.User).all()
    return templates.TemplateResponse("index.html", {"request": request, "movies": movies, "users": users})

@app.post("/rate")
def rate_movie(
    user_id: int = Form(...),
    movie_id: int = Form(...),
    rating: float = Form(...),
    db: Session = Depends(get_db)
):
    # Check if user exists
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check if movie exists
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # Check if rating already exists
    db_rating = db.query(models.Rating).filter(
        models.Rating.user_id == user_id,
        models.Rating.movie_id == movie_id
    ).first()

    if db_rating:
        db_rating.rating = rating
    else:
        db_rating = models.Rating(user_id=user_id, movie_id=movie_id, rating=rating)
        db.add(db_rating)
    
    db.commit()
    return RedirectResponse(url=f"/recommendations/{user_id}", status_code=303)

@app.get("/recommendations/{user_id}", response_class=HTMLResponse)
def get_recommendations(request: Request, user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return templates.TemplateResponse("404.html", {"request": request, "detail": "User not found"}, status_code=404)
    
    recommendations = recommender.get_recommendations(db, user_id)
    return templates.TemplateResponse("recommendations.html", {
        "request": request, 
        "user": user, 
        "recommendations": recommendations
    })

@app.post("/users")
def create_user(username: str = Form(...), db: Session = Depends(get_db)):
    user = models.User(username=username)
    db.add(user)
    db.commit()
    db.refresh(user)
    return RedirectResponse(url="/", status_code=303)

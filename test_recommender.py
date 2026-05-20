from database import SessionLocal
import recommender
import models

def test_rec():
    db = SessionLocal()
    try:
        # Test for Alice (user_id=1)
        print("Testing recommendations for Alice...")
        recs = recommender.get_recommendations(db, 1)
        for r in recs:
            print(f"- {r.title} ({r.genres})")
            
        # Test for non-existent user
        print("\nTesting recommendations for non-existent user...")
        recs = recommender.get_recommendations(db, 999)
        print(f"Count: {len(recs)}")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_rec()

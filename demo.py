"""
Demo script showing the movie recommender in action
"""
from movie_recommender import MovieRecommender

def run_demo():
    print("="*80)
    print("🎬 MOVIE RECOMMENDATION SYSTEM - DEMO 🎬")
    print("="*80)
    
    # Initialize recommender
    recommender = MovieRecommender()
    
    # Demo movies to try
    demo_movies = ['Avatar', 'The Dark Knight', 'Inception']
    
    print("\n📽️  Running demo with popular movies...\n")
    
    for movie in demo_movies:
        print("\n" + "="*80)
        print(f"Getting recommendations for: {movie}")
        print("="*80)
        recommender.get_recommendations(movie, n_recommendations=5)
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    run_demo()

"""
Quick demo of the TMDB recommender
"""
from tmdb_recommender import TMDBRecommender

def run_demo():
    print("="*80)
    print("🎬 TMDB MOVIE RECOMMENDER - QUICK DEMO 🎬")
    print("="*80)
    
    # Initialize recommender
    recommender = TMDBRecommender()
    
    # Demo with a popular movie
    print("\n" + "="*80)
    print("Demo: Getting recommendations for 'Inception'")
    print("="*80)
    
    recommender.get_recommendations('Inception', n_recommendations=5)
    
    print("\n\n" + "="*80)
    print("Demo complete! Run 'python tmdb_recommender.py' for interactive mode.")
    print("="*80)

if __name__ == "__main__":
    run_demo()

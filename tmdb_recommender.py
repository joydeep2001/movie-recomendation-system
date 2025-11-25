import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import warnings
warnings.filterwarnings('ignore')


class TMDBRecommender:
    def __init__(self, dataset_file='TMDB_movie_dataset_v11.csv', min_votes=50):
        """Initialize the movie recommender system"""
        print("Loading TMDB dataset...")
        print("(This may take a moment - 1.3M+ movies!)")
        
        # Load only necessary columns to save memory
        columns = ['title', 'genres', 'keywords', 'overview', 'vote_average', 
                   'vote_count', 'release_date', 'popularity']
        
        self.movies = pd.read_csv(dataset_file, usecols=columns)
        
        # Filter out movies with low votes for better recommendations
        # Use higher threshold to reduce dataset size
        self.movies = self.movies[self.movies['vote_count'] >= min_votes].copy()
        
        # Further filter to top movies by popularity to keep dataset manageable
        if len(self.movies) > 20000:
            print(f"Dataset too large ({len(self.movies):,} movies), filtering to top 20,000 by popularity...")
            self.movies = self.movies.nlargest(20000, 'popularity')
        
        print(f"Loaded {len(self.movies):,} movies")
        
        self.prepare_data()
        self.build_tfidf_matrix()
        
    def prepare_data(self):
        """Prepare and clean the data"""
        print("Preparing data...")
        
        # Fill missing values
        self.movies['genres'] = self.movies['genres'].fillna('')
        self.movies['keywords'] = self.movies['keywords'].fillna('')
        self.movies['overview'] = self.movies['overview'].fillna('')
        
        # Create combined features
        # Weight genres and keywords more by repeating them
        self.movies['combined_features'] = (
            self.movies['genres'] + ' ' + 
            self.movies['genres'] + ' ' +  # Repeat genres for more weight
            self.movies['keywords'] + ' ' + 
            self.movies['overview']
        )
        
        # Clean title for searching
        self.movies['title_clean'] = self.movies['title'].str.lower().str.strip()
        
        # Reset index for easier lookup
        self.movies.reset_index(drop=True, inplace=True)
        
    def build_tfidf_matrix(self):
        """Build TF-IDF matrix (compute similarities on-demand to save memory)"""
        print("Building TF-IDF matrix...")
        
        # Create TF-IDF matrix
        self.tfidf = TfidfVectorizer(
            stop_words='english',
            max_features=3000,
            ngram_range=(1, 2)  # Use both single words and pairs
        )
        
        self.tfidf_matrix = self.tfidf.fit_transform(self.movies['combined_features'])
        
        print("✓ Recommendation system ready!")
        
    def get_recommendations(self, movie_title, n_recommendations=10):
        """Get movie recommendations based on a movie title"""
        # Clean input title
        movie_title_clean = movie_title.lower().strip()
        
        # Find the movie - try exact match first
        exact_matches = self.movies[self.movies['title_clean'] == movie_title_clean]
        
        if len(exact_matches) > 0:
            matches = exact_matches
        else:
            # Try partial match
            matches = self.movies[self.movies['title_clean'].str.contains(movie_title_clean, na=False, regex=False)]
        
        if len(matches) == 0:
            print(f"\n❌ Movie '{movie_title}' not found.")
            print("\n💡 Try searching for popular movies like:")
            popular = self.movies.nlargest(10, 'popularity')['title'].tolist()
            for i, title in enumerate(popular, 1):
                print(f"  {i}. {title}")
            return None
        
        # If multiple matches, show them and use the most popular one
        if len(matches) > 1:
            print(f"\n📽️  Found {len(matches)} matches. Using the most popular one:")
            matches = matches.nlargest(1, 'popularity')
        
        # Get the movie
        movie_idx = matches.index[0]
        movie_data = self.movies.loc[movie_idx]
        
        # Display selected movie info
        print(f"\n🎬 Selected: {movie_data['title']}")
        print(f"   Genres: {movie_data['genres']}")
        print(f"   Rating: {movie_data['vote_average']}/10 ({movie_data['vote_count']:,} votes)")
        print(f"   Release: {movie_data['release_date']}")
        
        # Compute similarities on-demand (only for this movie)
        print("\n⏳ Computing similarities...")
        movie_vector = self.tfidf_matrix[movie_idx]
        similarity_scores = cosine_similarity(movie_vector, self.tfidf_matrix).flatten()
        
        # Get top similar movies (excluding the movie itself)
        similar_indices = similarity_scores.argsort()[::-1][1:n_recommendations+1]
        similarity_scores = [(idx, similarity_scores[idx]) for idx in similar_indices]
        
        # Get movie indices
        movie_indices = [i[0] for i in similarity_scores]
        
        # Get recommendations
        recommendations = self.movies.iloc[movie_indices].copy()
        recommendations['similarity'] = [score[1] for score in similarity_scores]
        
        # Display recommendations
        print("\n" + "="*80)
        print(f"🎯 Top {n_recommendations} Similar Movies:")
        print("="*80 + "\n")
        
        for idx, (_, row) in enumerate(recommendations.iterrows(), 1):
            print(f"{idx}. {row['title']}")
            print(f"   Genres: {row['genres']}")
            print(f"   Rating: {row['vote_average']}/10 ({row['vote_count']:,} votes)")
            print(f"   Release: {row['release_date']}")
            print(f"   Similarity: {row['similarity']:.1%}")
            
            # Show a snippet of the overview
            overview = row['overview']
            if len(overview) > 100:
                overview = overview[:100] + "..."
            print(f"   Plot: {overview}")
            print("-"*80)
        
        return recommendations[['title', 'genres', 'vote_average', 'release_date', 'similarity']]


def main():
    """Main function to run the recommender"""
    print("="*80)
    print("🎬 TMDB MOVIE RECOMMENDATION SYSTEM 🎬")
    print("="*80)
    
    # Initialize recommender
    recommender = TMDBRecommender()
    
    # Interactive loop
    while True:
        print("\n" + "="*80)
        movie_title = input("\n🔍 Enter a movie title (or 'quit' to exit): ").strip()
        
        if movie_title.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thanks for using the Movie Recommender! 🎬")
            break
        
        if not movie_title:
            print("Please enter a valid movie title.")
            continue
        
        # Get recommendations
        recommender.get_recommendations(movie_title, n_recommendations=10)


if __name__ == "__main__":
    main()

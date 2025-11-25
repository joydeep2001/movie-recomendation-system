import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
import warnings
warnings.filterwarnings('ignore')


class MovieRecommender:
    def __init__(self, movies_file='tmdb_5000_credits.csv', credits_file='tmdb_5000_credits.csv'):
        """Initialize the movie recommender system"""
        print("Loading datasets...")
        self.movies = pd.read_csv(movies_file)
        self.credits = pd.read_csv(credits_file)
        
        # Merge datasets
        self.movies = self.movies.merge(self.credits, left_on='id', right_on='movie_id', how='left')
        
        print(f"Loaded {len(self.movies)} movies")
        self.prepare_data()
        self.build_similarity_matrix()
        
    def parse_json_column(self, column):
        """Parse JSON strings in columns"""
        def extract_names(x):
            try:
                data = json.loads(x)
                return ' '.join([item['name'] for item in data[:3]])  # Top 3 items
            except:
                return ''
        return column.apply(extract_names)
    
    def prepare_data(self):
        """Prepare and clean the data"""
        print("Preparing data...")
        
        # Parse JSON columns
        self.movies['genres'] = self.parse_json_column(self.movies['genres'])
        self.movies['keywords'] = self.parse_json_column(self.movies['keywords'])
        
        # Parse cast (get top 3 actors)
        def get_cast(x):
            try:
                data = json.loads(x)
                return ' '.join([item['name'] for item in data[:3]])
            except:
                return ''
        self.movies['cast'] = self.movies['cast'].apply(get_cast)
        
        # Parse director from crew
        def get_director(x):
            try:
                data = json.loads(x)
                for person in data:
                    if person['job'] == 'Director':
                        return person['name']
                return ''
            except:
                return ''
        self.movies['director'] = self.movies['crew'].apply(get_director)
        
        # Create a combined feature column
        self.movies['combined_features'] = (
            self.movies['genres'].fillna('') + ' ' +
            self.movies['keywords'].fillna('') + ' ' +
            self.movies['cast'].fillna('') + ' ' +
            self.movies['director'].fillna('') + ' ' +
            self.movies['overview'].fillna('')
        )
        
        # Clean the title column
        self.movies['title_clean'] = self.movies['title_x'].str.lower().str.strip()
        
    def build_similarity_matrix(self):
        """Build the cosine similarity matrix"""
        print("Building similarity matrix...")
        
        # Create TF-IDF matrix
        tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
        print(self.movies['combined_features'])
        tfidf_matrix = tfidf.fit_transform(self.movies['combined_features'])
        
        # Calculate cosine similarity
        self.similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)
        
        print("Recommendation system ready!")
        
    def get_recommendations(self, movie_title, n_recommendations=10):
        """Get movie recommendations based on a movie title"""
        # Clean input title
        movie_title = movie_title.lower().strip()
        
        # Find the movie
        matches = self.movies[self.movies['title_clean'].str.contains(movie_title, na=False)]
        
        if len(matches) == 0:
            return f"Movie '{movie_title}' not found. Try another title."
        
        # Get the first match
        movie_idx = matches.index[0]
        movie_name = self.movies.loc[movie_idx, 'title_x']
        
        # Get similarity scores
        similarity_scores = list(enumerate(self.similarity_matrix[movie_idx]))
        
        # Sort by similarity (excluding the movie itself)
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)[1:n_recommendations+1]
        
        # Get movie indices
        movie_indices = [i[0] for i in similarity_scores]
        
        # Return recommendations
        recommendations = self.movies.iloc[movie_indices][['title_x', 'genres', 'vote_average', 'release_date']]
        recommendations.columns = ['Title', 'Genres', 'Rating', 'Release Date']
        
        print(f"\n🎬 Because you liked '{movie_name}', you might also enjoy:\n")
        print("="*80)
        
        for idx, (i, row) in enumerate(recommendations.iterrows(), 1):
            print(f"{idx}. {row['Title']}")
            print(f"   Genres: {row['Genres']}")
            print(f"   Rating: {row['Rating']}/10")
            print(f"   Release: {row['Release Date']}")
            print("-"*80)
        
        return recommendations


def main():
    """Main function to run the recommender"""
    print("="*80)
    print("🎬 MOVIE RECOMMENDATION SYSTEM 🎬")
    print("="*80)
    
    # Initialize recommender
    recommender = MovieRecommender()
    
    # Interactive loop
    while True:
        print("\n" + "="*80)
        movie_title = input("\nEnter a movie title (or 'quit' to exit): ").strip()
        
        if movie_title.lower() in ['quit', 'exit', 'q']:
            print("\nThanks for using the Movie Recommender! 🎬")
            break
        
        if not movie_title:
            print("Please enter a valid movie title.")
            continue
        
        # Get recommendations
        recommender.get_recommendations(movie_title, n_recommendations=10)


if __name__ == "__main__":
    main()

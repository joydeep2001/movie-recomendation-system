import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
import warnings
warnings.filterwarnings('ignore')


class SimpleMovieRecommender:
    def __init__(self, credits_file='tmdb_5000_credits.csv'):
        """Initialize recommender with just the credits file"""
        print("Loading credits dataset...")
        self.movies = pd.read_csv(credits_file)
        print(f"Loaded {len(self.movies)} movies")
        self.prepare_data()
        self.build_similarity_matrix()
        
    def parse_cast(self, cast_str):
        """Extract actor names from cast JSON"""
        try:
            cast_list = json.loads(cast_str)
            # Get top 5 actors
            actors = [actor['name'] for actor in cast_list[:5]]
            return ' '.join(actors)
        except:
            return ''
    
    def parse_crew(self, crew_str):
        """Extract director and key crew from JSON"""
        try:
            crew_list = json.loads(crew_str)
            # Get director
            director = ''
            producers = []
            
            for person in crew_list:
                if person['job'] == 'Director':
                    director = person['name']
                elif person['job'] in ['Producer', 'Screenplay', 'Writer']:
                    producers.append(person['name'])
            
            crew_text = director + ' ' + ' '.join(producers[:3])
            return crew_text
        except:
            return ''
    
    def prepare_data(self):
        """Prepare and clean the data"""
        print("Preparing data...")
        
        # Parse cast and crew
        self.movies['cast_text'] = self.movies['cast'].apply(self.parse_cast)
        self.movies['crew_text'] = self.movies['crew'].apply(self.parse_crew)
        
        # Combine features
        self.movies['combined_features'] = (
            self.movies['cast_text'] + ' ' + 
            self.movies['crew_text']
        )
        
        # Clean title
        self.movies['title_clean'] = self.movies['title'].str.lower().str.strip()
        
    def build_similarity_matrix(self):
        """Build the cosine similarity matrix"""
        print("Building similarity matrix...")
        
        # Create TF-IDF matrix
        tfidf = TfidfVectorizer(stop_words='english', max_features=3000)
        tfidf_matrix = tfidf.fit_transform(self.movies['combined_features'])
        
        # Calculate cosine similarity
        self.similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)
        
        print("Recommendation system ready!")
        
    def get_recommendations(self, movie_title, n_recommendations=10):
        """Get movie recommendations based on cast and crew similarity"""
        # Clean input
        movie_title = movie_title.lower().strip()
        
        # Find the movie
        matches = self.movies[self.movies['title_clean'].str.contains(movie_title, na=False)]
        
        if len(matches) == 0:
            print(f"\n❌ Movie '{movie_title}' not found.")
            print("\nTry one of these popular movies:")
            popular = self.movies.head(20)['title'].tolist()
            for i, title in enumerate(popular[:10], 1):
                print(f"  {i}. {title}")
            return None
        
        # Get the first match
        movie_idx = matches.index[0]
        movie_name = self.movies.loc[movie_idx, 'title']
        
        # Get cast info for display
        cast_info = self.movies.loc[movie_idx, 'cast_text']
        crew_info = self.movies.loc[movie_idx, 'crew_text']
        
        # Get similarity scores
        similarity_scores = list(enumerate(self.similarity_matrix[movie_idx]))
        
        # Sort by similarity
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)[1:n_recommendations+1]
        
        # Get movie indices
        movie_indices = [i[0] for i in similarity_scores]
        
        # Display results
        print(f"\n🎬 Because you liked '{movie_name}'")
        print(f"   Cast: {cast_info[:80]}...")
        print(f"   Crew: {crew_info[:80]}...")
        print("\n" + "="*80)
        print("You might also enjoy these movies with similar cast/crew:")
        print("="*80 + "\n")
        
        recommendations = []
        for idx, movie_id in enumerate(movie_indices, 1):
            title = self.movies.iloc[movie_id]['title']
            cast = self.movies.iloc[movie_id]['cast_text']
            crew = self.movies.iloc[movie_id]['crew_text']
            similarity = similarity_scores[idx-1][1]
            
            print(f"{idx}. {title}")
            print(f"   Cast: {cast[:70]}...")
            print(f"   Crew: {crew[:70]}...")
            print(f"   Similarity: {similarity:.2%}")
            print("-"*80)
            
            recommendations.append({
                'title': title,
                'cast': cast,
                'crew': crew,
                'similarity': similarity
            })
        
        return recommendations


def main():
    """Main function"""
    print("="*80)
    print("🎬 SIMPLE MOVIE RECOMMENDATION SYSTEM 🎬")
    print("(Based on Cast & Crew Similarity)")
    print("="*80)
    
    # Initialize recommender
    recommender = SimpleMovieRecommender()
    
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

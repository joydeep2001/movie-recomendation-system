import gradio as gr
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from tmdb_recommender import TMDBRecommender


class WebMovieRecommender:
    def __init__(self):
        """Initialize the recommender"""
        print("Loading recommendation system...")
        self.recommender = TMDBRecommender()
        print("Ready!")
        
    def get_recommendations(self, movie_title, num_recommendations=10):
        """Get recommendations and format as HTML"""
        if not movie_title or not movie_title.strip():
            return "<div style='color: #ff6b6b; padding: 20px;'>⚠️ Please enter a movie title!</div>"
        
        try:
            # Clean input
            movie_title_clean = movie_title.lower().strip()
            
            # Find the movie
            exact_matches = self.recommender.movies[
                self.recommender.movies['title_clean'] == movie_title_clean
            ]
            
            if len(exact_matches) > 0:
                matches = exact_matches
            else:
                matches = self.recommender.movies[
                    self.recommender.movies['title_clean'].str.contains(
                        movie_title_clean, na=False, regex=False
                    )
                ]
            
            if len(matches) == 0:
                popular = self.recommender.movies.nlargest(10, 'popularity')['title'].tolist()
                html = f"""
                <div style='background: #2d3748; padding: 20px; border-radius: 10px; color: white;'>
                    <h2 style='color: #fc8181;'>❌ Movie '{movie_title}' not found</h2>
                    <h3 style='color: #fbd38d;'>💡 Try one of these popular movies:</h3>
                    <ul style='font-size: 16px;'>
                """
                for title in popular:
                    html += f"<li>{title}</li>"
                html += "</ul></div>"
                return html
            
            # Get the most popular match
            if len(matches) > 1:
                matches = matches.nlargest(1, 'popularity')
            
            movie_idx = matches.index[0]
            movie_data = self.recommender.movies.loc[movie_idx]
            
            # Compute similarities
            movie_vector = self.recommender.tfidf_matrix[movie_idx]
            similarity_scores = cosine_similarity(movie_vector, self.recommender.tfidf_matrix).flatten()
            
            # Get top similar movies
            similar_indices = similarity_scores.argsort()[::-1][1:num_recommendations+1]
            
            # Build HTML output
            html = f"""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 25px; border-radius: 15px; margin-bottom: 20px; color: white;'>
                <h2 style='margin: 0; font-size: 28px;'>🎬 {movie_data['title']}</h2>
                <p style='margin: 10px 0 5px 0; font-size: 16px;'>
                    <strong>Genres:</strong> {movie_data['genres']}
                </p>
                <p style='margin: 5px 0; font-size: 16px;'>
                    <strong>Rating:</strong> ⭐ {movie_data['vote_average']}/10 
                    ({movie_data['vote_count']:,} votes)
                </p>
                <p style='margin: 5px 0; font-size: 16px;'>
                    <strong>Release:</strong> {movie_data['release_date']}
                </p>
            </div>
            
            <h2 style='color: #667eea; margin: 30px 0 20px 0;'>
                🎯 Top {num_recommendations} Similar Movies
            </h2>
            """
            
            for i, idx in enumerate(similar_indices, 1):
                rec_data = self.recommender.movies.iloc[idx]
                similarity = similarity_scores[idx]
                
                # Color based on similarity
                if similarity > 0.4:
                    color = '#48bb78'  # Green
                elif similarity > 0.3:
                    color = '#ed8936'  # Orange
                else:
                    color = '#fc8181'  # Red
                
                overview = rec_data['overview']
                if len(overview) > 200:
                    overview = overview[:200] + "..."
                
                html += f"""
                <div style='background: #2d3748; padding: 20px; border-radius: 10px; 
                            margin-bottom: 15px; border-left: 5px solid {color};'>
                    <h3 style='margin: 0 0 10px 0; color: #fbd38d; font-size: 20px;'>
                        {i}. {rec_data['title']}
                    </h3>
                    <p style='margin: 5px 0; color: #e2e8f0;'>
                        <strong>Genres:</strong> {rec_data['genres']}
                    </p>
                    <p style='margin: 5px 0; color: #e2e8f0;'>
                        <strong>Rating:</strong> ⭐ {rec_data['vote_average']}/10 
                        ({rec_data['vote_count']:,} votes)
                    </p>
                    <p style='margin: 5px 0; color: #e2e8f0;'>
                        <strong>Release:</strong> {rec_data['release_date']}
                    </p>
                    <p style='margin: 5px 0; color: #e2e8f0;'>
                        <strong>Similarity:</strong> 
                        <span style='color: {color}; font-weight: bold;'>{similarity:.1%}</span>
                    </p>
                    <p style='margin: 10px 0 0 0; color: #cbd5e0; font-style: italic;'>
                        {overview}
                    </p>
                </div>
                """
            
            return html
            
        except Exception as e:
            return f"""
            <div style='background: #fc8181; padding: 20px; border-radius: 10px; color: white;'>
                <h2>❌ Error</h2>
                <p>{str(e)}</p>
            </div>
            """


def create_interface():
    """Create the Gradio interface"""
    print("Initializing web interface...")
    recommender = WebMovieRecommender()
    
    # Create interface
    with gr.Blocks(title="Movie Recommender") as demo:
        gr.Markdown(
            """
            # 🎬 Movie Recommendation System
            ### Find movies similar to your favorites!
            
            Enter a movie title below and discover similar movies based on genres, keywords, and plot.
            """
        )
        
        with gr.Row():
            with gr.Column(scale=3):
                movie_input = gr.Textbox(
                    label="Movie Title",
                    placeholder="e.g., Inception, Avatar, The Dark Knight...",
                    lines=1
                )
            with gr.Column(scale=1):
                num_recs = gr.Slider(
                    minimum=5,
                    maximum=20,
                    value=10,
                    step=1,
                    label="Number of Recommendations"
                )
        
        search_btn = gr.Button("🔍 Get Recommendations", variant="primary", size="lg")
        
        output = gr.HTML(label="Results")
        
        # Examples
        gr.Examples(
            examples=[
                ["Inception", 10],
                ["The Dark Knight", 10],
                ["Avatar", 10],
                ["Interstellar", 10],
                ["The Matrix", 10],
            ],
            inputs=[movie_input, num_recs],
        )
        
        # Connect button
        search_btn.click(
            fn=recommender.get_recommendations,
            inputs=[movie_input, num_recs],
            outputs=output
        )
        
        # Also trigger on Enter key
        movie_input.submit(
            fn=recommender.get_recommendations,
            inputs=[movie_input, num_recs],
            outputs=output
        )
    
    return demo


if __name__ == "__main__":
    demo = create_interface()
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)

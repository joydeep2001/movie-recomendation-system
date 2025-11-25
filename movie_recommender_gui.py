import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from tmdb_recommender import TMDBRecommender


class MovieRecommenderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Movie Recommendation System")
        self.root.geometry("900x700")
        self.root.configure(bg='#1a1a2e')
        
        # Initialize recommender in background
        self.recommender = None
        self.loading = True
        
        self.setup_ui()
        self.load_recommender()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg='#16213e', pady=15)
        title_frame.pack(fill='x')
        
        title_label = tk.Label(
            title_frame,
            text="🎬 Movie Recommendation System",
            font=('Arial', 24, 'bold'),
            bg='#16213e',
            fg='#e94560'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Find movies similar to your favorites",
            font=('Arial', 12),
            bg='#16213e',
            fg='#a8dadc'
        )
        subtitle_label.pack()
        
        # Search Frame
        search_frame = tk.Frame(self.root, bg='#1a1a2e', pady=20)
        search_frame.pack(fill='x', padx=20)
        
        search_label = tk.Label(
            search_frame,
            text="Enter Movie Title:",
            font=('Arial', 12, 'bold'),
            bg='#1a1a2e',
            fg='#f1f1f1'
        )
        search_label.pack(anchor='w')
        
        # Search input frame
        input_frame = tk.Frame(search_frame, bg='#1a1a2e')
        input_frame.pack(fill='x', pady=10)
        
        self.search_entry = tk.Entry(
            input_frame,
            font=('Arial', 14),
            bg='#0f3460',
            fg='#f1f1f1',
            insertbackground='#f1f1f1',
            relief='flat',
            bd=5
        )
        self.search_entry.pack(side='left', fill='x', expand=True, ipady=8)
        self.search_entry.bind('<Return>', lambda e: self.get_recommendations())
        
        self.search_button = tk.Button(
            input_frame,
            text="🔍 Search",
            font=('Arial', 12, 'bold'),
            bg='#e94560',
            fg='#f1f1f1',
            activebackground='#c23b52',
            activeforeground='#f1f1f1',
            relief='flat',
            cursor='hand2',
            command=self.get_recommendations,
            padx=20
        )
        self.search_button.pack(side='left', padx=(10, 0))
        
        # Number of recommendations
        options_frame = tk.Frame(search_frame, bg='#1a1a2e')
        options_frame.pack(fill='x', pady=5)
        
        tk.Label(
            options_frame,
            text="Number of recommendations:",
            font=('Arial', 10),
            bg='#1a1a2e',
            fg='#a8dadc'
        ).pack(side='left')
        
        self.num_recommendations = tk.Spinbox(
            options_frame,
            from_=5,
            to=20,
            font=('Arial', 10),
            bg='#0f3460',
            fg='#f1f1f1',
            buttonbackground='#16213e',
            relief='flat',
            width=5
        )
        self.num_recommendations.delete(0, 'end')
        self.num_recommendations.insert(0, '10')
        self.num_recommendations.pack(side='left', padx=10)
        
        # Status label
        self.status_label = tk.Label(
            search_frame,
            text="Loading recommendation system...",
            font=('Arial', 10, 'italic'),
            bg='#1a1a2e',
            fg='#ffd700'
        )
        self.status_label.pack(pady=5)
        
        # Results Frame
        results_frame = tk.Frame(self.root, bg='#1a1a2e')
        results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Results text area with scrollbar
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            font=('Courier', 10),
            bg='#0f3460',
            fg='#f1f1f1',
            relief='flat',
            wrap='word',
            padx=15,
            pady=15
        )
        self.results_text.pack(fill='both', expand=True)
        
        # Configure text tags for styling
        self.results_text.tag_config('title', font=('Arial', 12, 'bold'), foreground='#e94560')
        self.results_text.tag_config('header', font=('Arial', 11, 'bold'), foreground='#ffd700')
        self.results_text.tag_config('info', font=('Arial', 10), foreground='#a8dadc')
        self.results_text.tag_config('separator', foreground='#16213e')
        
        # Initial message
        self.show_welcome_message()
        
    def show_welcome_message(self):
        """Show welcome message"""
        welcome = """
        🎬 Welcome to the Movie Recommendation System! 🎬
        
        How to use:
        1. Enter a movie title in the search box above
        2. Click 'Search' or press Enter
        3. Get personalized movie recommendations!
        
        Try searching for:
        • Inception
        • The Dark Knight
        • Avatar
        • Interstellar
        • The Matrix
        
        The system analyzes genres, keywords, and plot to find similar movies.
        """
        self.results_text.insert('1.0', welcome)
        self.results_text.config(state='disabled')
        
    def load_recommender(self):
        """Load the recommender system in background"""
        def load():
            try:
                self.recommender = TMDBRecommender()
                self.loading = False
                self.root.after(0, self.on_load_complete)
            except Exception as e:
                self.root.after(0, lambda: self.on_load_error(str(e)))
        
        thread = threading.Thread(target=load, daemon=True)
        thread.start()
        
    def on_load_complete(self):
        """Called when recommender is loaded"""
        self.status_label.config(
            text="✓ Ready! Enter a movie title to get recommendations.",
            fg='#00ff00'
        )
        self.search_button.config(state='normal')
        self.search_entry.config(state='normal')
        
    def on_load_error(self, error):
        """Called when loading fails"""
        self.status_label.config(
            text=f"✗ Error loading system: {error}",
            fg='#ff0000'
        )
        messagebox.showerror("Error", f"Failed to load recommendation system:\n{error}")
        
    def get_recommendations(self):
        """Get and display recommendations"""
        if self.loading:
            messagebox.showwarning("Please Wait", "Recommendation system is still loading...")
            return
        
        movie_title = self.search_entry.get().strip()
        
        if not movie_title:
            messagebox.showwarning("Input Required", "Please enter a movie title!")
            return
        
        # Disable button during search
        self.search_button.config(state='disabled', text="Searching...")
        self.status_label.config(text="🔍 Searching for recommendations...", fg='#ffd700')
        
        # Run search in background
        def search():
            try:
                n_recs = int(self.num_recommendations.get())
                result = self.get_recommendations_text(movie_title, n_recs)
                self.root.after(0, lambda: self.display_results(result))
            except Exception as e:
                self.root.after(0, lambda: self.display_error(str(e)))
        
        thread = threading.Thread(target=search, daemon=True)
        thread.start()
        
    def get_recommendations_text(self, movie_title, n_recommendations):
        """Get recommendations and format as text"""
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
            return {
                'error': True,
                'message': f"Movie '{movie_title}' not found.",
                'suggestions': popular
            }
        
        # Get the most popular match
        if len(matches) > 1:
            matches = matches.nlargest(1, 'popularity')
        
        movie_idx = matches.index[0]
        movie_data = self.recommender.movies.loc[movie_idx]
        
        # Compute similarities
        from sklearn.metrics.pairwise import cosine_similarity
        movie_vector = self.recommender.tfidf_matrix[movie_idx]
        similarity_scores = cosine_similarity(movie_vector, self.recommender.tfidf_matrix).flatten()
        
        # Get top similar movies
        similar_indices = similarity_scores.argsort()[::-1][1:n_recommendations+1]
        
        recommendations = []
        for idx in similar_indices:
            rec_data = self.recommender.movies.iloc[idx]
            recommendations.append({
                'title': rec_data['title'],
                'genres': rec_data['genres'],
                'rating': rec_data['vote_average'],
                'votes': rec_data['vote_count'],
                'release': rec_data['release_date'],
                'overview': rec_data['overview'],
                'similarity': similarity_scores[idx]
            })
        
        return {
            'error': False,
            'selected_movie': {
                'title': movie_data['title'],
                'genres': movie_data['genres'],
                'rating': movie_data['vote_average'],
                'votes': movie_data['vote_count'],
                'release': movie_data['release_date']
            },
            'recommendations': recommendations
        }
        
    def display_results(self, result):
        """Display recommendations in the text area"""
        self.results_text.config(state='normal')
        self.results_text.delete('1.0', 'end')
        
        if result['error']:
            self.results_text.insert('end', f"❌ {result['message']}\n\n", 'title')
            self.results_text.insert('end', "💡 Try one of these popular movies:\n\n", 'header')
            for i, title in enumerate(result['suggestions'], 1):
                self.results_text.insert('end', f"  {i}. {title}\n", 'info')
        else:
            # Display selected movie
            movie = result['selected_movie']
            self.results_text.insert('end', f"🎬 Selected Movie\n", 'title')
            self.results_text.insert('end', "="*80 + "\n", 'separator')
            self.results_text.insert('end', f"{movie['title']}\n", 'header')
            self.results_text.insert('end', f"Genres: {movie['genres']}\n", 'info')
            self.results_text.insert('end', f"Rating: {movie['rating']}/10 ({movie['votes']:,} votes)\n", 'info')
            self.results_text.insert('end', f"Release: {movie['release']}\n\n", 'info')
            
            # Display recommendations
            self.results_text.insert('end', f"🎯 Recommended Movies\n", 'title')
            self.results_text.insert('end', "="*80 + "\n\n", 'separator')
            
            for i, rec in enumerate(result['recommendations'], 1):
                self.results_text.insert('end', f"{i}. {rec['title']}\n", 'header')
                self.results_text.insert('end', f"   Genres: {rec['genres']}\n", 'info')
                self.results_text.insert('end', f"   Rating: {rec['rating']}/10 ({rec['votes']:,} votes)\n", 'info')
                self.results_text.insert('end', f"   Release: {rec['release']}\n", 'info')
                self.results_text.insert('end', f"   Similarity: {rec['similarity']:.1%}\n", 'info')
                
                overview = rec['overview']
                if len(overview) > 150:
                    overview = overview[:150] + "..."
                self.results_text.insert('end', f"   Plot: {overview}\n", 'info')
                self.results_text.insert('end', "\n" + "-"*80 + "\n\n", 'separator')
        
        self.results_text.config(state='disabled')
        self.results_text.see('1.0')
        
        # Re-enable button
        self.search_button.config(state='normal', text="🔍 Search")
        self.status_label.config(text="✓ Search complete!", fg='#00ff00')
        
    def display_error(self, error):
        """Display error message"""
        self.results_text.config(state='normal')
        self.results_text.delete('1.0', 'end')
        self.results_text.insert('end', f"❌ Error: {error}\n", 'title')
        self.results_text.config(state='disabled')
        
        self.search_button.config(state='normal', text="🔍 Search")
        self.status_label.config(text="✗ Error occurred", fg='#ff0000')
        messagebox.showerror("Error", f"An error occurred:\n{error}")


def main():
    root = tk.Tk()
    app = MovieRecommenderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

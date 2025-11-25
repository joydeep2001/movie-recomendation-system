# 🎬 Movie Recommendation System

A content-based movie recommendation system using the TMDB 5000 Movies Dataset.

## Features

- Content-based filtering using movie metadata
- Cosine similarity for finding similar movies
- Interactive command-line interface
- Recommendations based on genres, cast, director, keywords, and plot

## How It Works

The system uses:
1. **TF-IDF Vectorization**: Converts movie features into numerical vectors
2. **Cosine Similarity**: Measures similarity between movies
3. **Content-Based Filtering**: Recommends movies with similar characteristics

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Download the movies dataset:
```bash
python download_dataset.py
```

## Usage

Run the recommender:
```bash
python movie_recommender.py
```

Enter a movie title when prompted, and get 10 similar movie recommendations!

### Example

```
Enter a movie title: Avatar

🎬 Because you liked 'Avatar', you might also enjoy:

1. Guardians of the Galaxy
   Genres: Action Adventure Science Fiction
   Rating: 7.9/10
   Release: 2014-07-30
```

## Dataset

- **TMDB 5000 Movies Dataset**
- Contains ~5000 movies with metadata
- Includes: titles, genres, cast, crew, keywords, ratings, and more

## Tech Stack

- Python 3.x
- Pandas: Data manipulation
- Scikit-Learn: TF-IDF and cosine similarity
- NumPy: Numerical operations

## Project Structure

```
.
├── movie_recommender.py    # Main recommendation system
├── download_dataset.py     # Dataset downloader
├── requirements.txt        # Python dependencies
├── tmdb_5000_credits.csv  # Credits dataset
└── tmdb_5000_movies.csv   # Movies dataset (downloaded)
```

## Learning Outcomes

- Data preprocessing and cleaning
- Working with JSON data in CSV files
- TF-IDF vectorization
- Cosine similarity calculations
- Building recommendation systems

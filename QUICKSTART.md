# Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Download the Movies Dataset

You already have `tmdb_5000_credits.csv`. Now download the movies file:

```bash
python download_dataset.py
```

## Step 3: Run the Recommender

### Option A: Interactive Mode
```bash
python movie_recommender.py
```

Then enter movie titles when prompted!

### Option B: Demo Mode
```bash
python demo.py
```

See pre-configured examples with popular movies.

## Example Movies to Try

- Avatar
- The Dark Knight
- Inception
- Interstellar
- The Matrix
- Toy Story
- Iron Man
- Jurassic Park
- The Avengers
- Star Wars

## How It Works

1. **Input**: You enter a movie title
2. **Processing**: The system finds similar movies using:
   - Genres
   - Cast members
   - Director
   - Keywords
   - Plot overview
3. **Output**: Get 10 similar movie recommendations with ratings!

## Troubleshooting

**Movie not found?**
- Try partial titles (e.g., "dark knight" instead of "The Dark Knight")
- Check spelling
- The dataset has ~5000 movies, so very recent films might not be included

**Import errors?**
- Make sure you installed requirements: `pip install -r requirements.txt`

**Missing dataset?**
- Run: `python download_dataset.py`

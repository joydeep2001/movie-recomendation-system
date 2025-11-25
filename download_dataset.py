"""
Helper script to download the TMDB movies dataset
"""
import urllib.request
import os

def download_file(url, filename):
    """Download a file from URL"""
    print(f"Downloading {filename}...")
    try:
        urllib.request.urlretrieve(url, filename)
        print(f"✓ {filename} downloaded successfully!")
        return True
    except Exception as e:
        print(f"✗ Error downloading {filename}: {e}")
        return False

def main():
    # TMDB dataset URLs - try multiple sources
    movies_urls = [
        "https://query.data.world/s/ufg3i4r5qqwzqokyoku4nku6kxjvjz",
        "https://raw.githubusercontent.com/rashida048/Datasets/master/tmdb_5000_movies.csv",
    ]
    
    print("="*60)
    print("TMDB Dataset Downloader")
    print("="*60)
    
    # Check if credits file exists
    if os.path.exists('tmdb_5000_credits.csv'):
        print("✓ Credits file already exists")
    else:
        print("✗ Credits file not found")
    
    # Download movies file if not exists
    if os.path.exists('tmdb_5000_movies.csv'):
        print("✓ Movies file already exists")
    else:
        success = False
        for url in movies_urls:
            print(f"\nTrying source {movies_urls.index(url) + 1}...")
            if download_file(url, 'tmdb_5000_movies.csv'):
                success = True
                break
        
        if not success:
            print("\n✗ Could not download from any source.")
            print("\nManual download instructions:")
            print("1. Go to: https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata")
            print("2. Download 'tmdb_5000_movies.csv'")
            print("3. Place it in this directory")
    
    print("\n" + "="*60)
    print("Setup complete! Run: python movie_recommender.py")
    print("="*60)

if __name__ == "__main__":
    main()

"""
Video Game Cover Image Fetcher
==============================
Fetches game cover images using multiple sources.
Falls back gracefully if images cannot be found.

Usage: python fetch_covers.py
"""

import os
import sys
import time
import re
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

# ============================================================================
# CONFIGURATION
# ============================================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'vgsales.csv')
COVERS_DIR = os.path.join(BASE_DIR, 'static', 'images', 'covers')

# Fallback to root if data folder doesn't have the file
if not os.path.exists(DATA_FILE):
    DATA_FILE = os.path.join(BASE_DIR, 'vgsales.csv')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# ============================================================================
# IMAGE SOURCES - Multiple fallbacks
# ============================================================================

# Wikipedia API
WIKI_API = "https://en.wikipedia.org/w/api.php"


def create_safe_filename(game_name):
    """Create a safe filename from game name."""
    safe_name = re.sub(r'[<>:"/\\|?*]', '', game_name)
    safe_name = safe_name.replace(' ', '_')
    safe_name = safe_name[:100]
    return f"{safe_name}.jpg"


def get_wikipedia_image(game_name):
    """Try to get game cover from Wikipedia."""
    try:
        # Search for the game page
        search_params = {
            'action': 'query',
            'list': 'search',
            'srsearch': f"{game_name} video game",
            'srlimit': 3,
            'format': 'json'
        }
        
        resp = requests.get(WIKI_API, params=search_params, headers=HEADERS, timeout=8)
        data = resp.json()
        
        if 'query' not in data or not data['query']['search']:
            return None
        
        # Get the first result's page title
        page_title = data['query']['search'][0]['title']
        
        # Get the page image
        image_params = {
            'action': 'query',
            'titles': page_title,
            'prop': 'pageimages',
            'pithumbsize': 400,
            'format': 'json'
        }
        
        resp = requests.get(WIKI_API, params=image_params, headers=HEADERS, timeout=8)
        data = resp.json()
        
        pages = data.get('query', {}).get('pages', {})
        for page_data in pages.values():
            if 'thumbnail' in page_data:
                return page_data['thumbnail']['source']
        
    except Exception as e:
        pass
    
    return None


def download_image(url, filepath):
    """Download image from URL."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10, stream=True)
        if resp.status_code == 200 and len(resp.content) > 1000:
            with open(filepath, 'wb') as f:
                f.write(resp.content)
            return True
    except:
        pass
    return False


def fetch_single_game(game_name, platform):
    """Fetch cover for a single game."""
    filename = create_safe_filename(game_name)
    filepath = os.path.join(COVERS_DIR, filename)
    
    # Skip if already exists
    if os.path.exists(filepath):
        return game_name, "exists"
    
    # Try Wikipedia
    image_url = get_wikipedia_image(game_name)
    if image_url and download_image(image_url, filepath):
        return game_name, "downloaded"
    
    # Try with platform name
    image_url = get_wikipedia_image(f"{game_name} {platform}")
    if image_url and download_image(image_url, filepath):
        return game_name, "downloaded"
    
    return game_name, "failed"


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("=" * 60)
    print("🎮 VIDEO GAME COVER IMAGE FETCHER")
    print("=" * 60)
    print("Downloading game covers from Wikipedia...\n")
    
    # Create directory
    os.makedirs(COVERS_DIR, exist_ok=True)
    
    # Load dataset
    if not os.path.exists(DATA_FILE):
        print(f"❌ Dataset not found: {DATA_FILE}")
        return
    
    df = pd.read_csv(DATA_FILE)
    print(f"📊 Loaded {len(df)} games\n")
    
    # Get top 50 games (to keep it fast)
    top_games = df.nlargest(50, 'Global_Sales')[['Name', 'Platform']].drop_duplicates(subset='Name')
    
    print(f"🎯 Fetching covers for top {len(top_games)} games...\n")
    
    downloaded = 0
    existing = 0
    failed = 0
    
    for idx, row in top_games.iterrows():
        game_name = row['Name']
        platform = row['Platform']
        
        print(f"  [{downloaded + existing + failed + 1:2d}] {game_name[:45]:<45}", end=" ", flush=True)
        
        name, status = fetch_single_game(game_name, platform)
        
        if status == "downloaded":
            print("✅ Downloaded")
            downloaded += 1
        elif status == "exists":
            print("⏭️  Already exists")
            existing += 1
        else:
            print("❌ Not found")
            failed += 1
        
        # Small delay to be nice to Wikipedia
        time.sleep(0.3)
    
    print("\n" + "=" * 60)
    print(f"📈 RESULTS:")
    print(f"   ✅ Downloaded: {downloaded}")
    print(f"   ⏭️  Already had: {existing}")
    print(f"   ❌ Not found: {failed} (will show placeholder)")
    print("=" * 60)
    print("\n✨ Done! Restart Flask to see covers: python app.py")


if __name__ == "__main__":
    main()

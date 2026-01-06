"""
Video Game Cover Image Fetcher (Wikipedia)
===========================================
Fetches game cover images from Wikipedia - NO API KEY REQUIRED!
This script downloads box art images for all games in the dataset.

Usage: python fetch_covers_wikipedia.py
"""

import os
import sys
import time
import re
import requests
import urllib.parse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

# ============================================================================
# CONFIGURATION
# ============================================================================

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'vgsales.csv')
COVERS_DIR = os.path.join(BASE_DIR, 'static', 'images', 'covers')

# If data file not in data folder, try root
if not os.path.exists(DATA_FILE):
    DATA_FILE = os.path.join(BASE_DIR, 'vgsales.csv')

# Wikipedia API endpoint
WIKI_API = "https://en.wikipedia.org/w/api.php"

# Request headers
HEADERS = {
    'User-Agent': 'VideoGameSalesAnalysis/1.0 (Educational Project)'
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def normalize_game_name(name):
    """Clean game name for better search results."""
    # Remove special characters but keep important ones
    name = re.sub(r'[^\w\s\-\':&]', '', name)
    # Common replacements
    replacements = {
        ' III': ' 3',
        ' II': ' 2',
        ' IV': ' 4',
        ' V ': ' 5 ',
        ' VI': ' 6',
        'Pokemon': 'Pokémon',
        'Zelda': 'The Legend of Zelda',
    }
    for old, new in replacements.items():
        if old in name:
            name = name.replace(old, new)
    return name.strip()


def create_safe_filename(game_name):
    """Create a safe filename from game name."""
    # Remove/replace problematic characters
    safe_name = re.sub(r'[<>:"/\\|?*]', '', game_name)
    safe_name = safe_name.replace(' ', '_')
    safe_name = safe_name[:100]  # Limit length
    return f"{safe_name}.jpg"


def search_wikipedia_page(game_name, platform=None):
    """Search Wikipedia for a game page."""
    # Try with "(video game)" suffix first for disambiguation
    search_queries = [
        f"{game_name} (video game)",
        f"{game_name} ({platform} video game)" if platform else None,
        f"{game_name} game",
        game_name
    ]
    
    for query in search_queries:
        if query is None:
            continue
            
        params = {
            'action': 'query',
            'list': 'search',
            'srsearch': query,
            'srnamespace': 0,
            'srlimit': 5,
            'format': 'json'
        }
        
        try:
            response = requests.get(WIKI_API, params=params, headers=HEADERS, timeout=10)
            data = response.json()
            
            if 'query' in data and 'search' in data['query']:
                for result in data['query']['search']:
                    title = result['title'].lower()
                    # Check if it's likely a video game page
                    if any(keyword in title for keyword in [game_name.lower().split()[0], 'video game', 'game']):
                        return result['title']
        except Exception as e:
            continue
    
    return None


def get_page_image(page_title):
    """Get the main image (box art) from a Wikipedia page."""
    params = {
        'action': 'query',
        'titles': page_title,
        'prop': 'pageimages',
        'pithumbsize': 400,  # Get 400px thumbnail
        'format': 'json'
    }
    
    try:
        response = requests.get(WIKI_API, params=params, headers=HEADERS, timeout=10)
        data = response.json()
        
        pages = data.get('query', {}).get('pages', {})
        for page_id, page_data in pages.items():
            if 'thumbnail' in page_data:
                return page_data['thumbnail']['source']
    except Exception as e:
        pass
    
    return None


def download_image(url, filepath):
    """Download an image from URL to filepath."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15, stream=True)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return True
    except Exception as e:
        pass
    return False


def fetch_cover_for_game(game_name, platform=None):
    """Fetch cover image for a single game."""
    # Search for Wikipedia page
    page_title = search_wikipedia_page(game_name, platform)
    if not page_title:
        return None
    
    # Get image URL from page
    image_url = get_page_image(page_title)
    if not image_url:
        return None
    
    # Create filename and download
    filename = create_safe_filename(game_name)
    filepath = os.path.join(COVERS_DIR, filename)
    
    if download_image(image_url, filepath):
        return filename
    
    return None


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("=" * 60)
    print("🎮 VIDEO GAME COVER IMAGE FETCHER (Wikipedia)")
    print("=" * 60)
    print("This script fetches game covers from Wikipedia.")
    print("No API key required!\n")
    
    # Create covers directory if it doesn't exist
    os.makedirs(COVERS_DIR, exist_ok=True)
    print(f"📁 Covers directory: {COVERS_DIR}\n")
    
    # Load dataset
    if not os.path.exists(DATA_FILE):
        print(f"❌ ERROR: Dataset not found at {DATA_FILE}")
        return
    
    df = pd.read_csv(DATA_FILE)
    print(f"📊 Loaded {len(df)} games from dataset\n")
    
    # Get unique games (limit to top games for efficiency)
    # Taking top 100 games by sales to keep it manageable
    top_games = df.nlargest(100, 'Global_Sales')[['Name', 'Platform']].drop_duplicates(subset='Name')
    
    print(f"🎯 Fetching covers for top {len(top_games)} games...\n")
    print("-" * 60)
    
    success_count = 0
    failed_games = []
    
    for idx, row in top_games.iterrows():
        game_name = row['Name']
        platform = row['Platform']
        
        # Check if cover already exists
        filename = create_safe_filename(game_name)
        filepath = os.path.join(COVERS_DIR, filename)
        
        if os.path.exists(filepath):
            print(f"⏭️  [{success_count + 1}] {game_name[:40]:<40} - Already exists")
            success_count += 1
            continue
        
        # Fetch cover
        print(f"🔍 [{idx + 1}] {game_name[:40]:<40}", end=" - ", flush=True)
        
        result = fetch_cover_for_game(game_name, platform)
        
        if result:
            print(f"✅ Downloaded")
            success_count += 1
        else:
            print(f"❌ Not found")
            failed_games.append(game_name)
        
        # Rate limiting - be nice to Wikipedia
        time.sleep(0.5)
    
    print("-" * 60)
    print(f"\n📈 RESULTS:")
    print(f"   ✅ Successfully downloaded: {success_count}/{len(top_games)}")
    print(f"   ❌ Failed: {len(failed_games)}")
    
    if failed_games:
        print(f"\n📋 Games without covers (will use placeholder):")
        for game in failed_games[:10]:
            print(f"   - {game}")
        if len(failed_games) > 10:
            print(f"   ... and {len(failed_games) - 10} more")
    
    print("\n✨ Done! Restart your Flask app to see the covers.")


if __name__ == "__main__":
    main()

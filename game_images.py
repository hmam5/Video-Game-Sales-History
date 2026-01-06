"""
Game Cover Image Fetcher
========================
Fetches official game cover images from RAWG API and caches them locally.
This module handles:
- API requests to RAWG video game database
- Local image caching for performance
- Fallback images for missing covers
"""

import os
import re
import time
import urllib.request
import urllib.parse
import json
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

# RAWG API Key - Get your free key at https://rawg.io/apidocs
# For demo/testing, we'll use a placeholder. Replace with your actual key.
RAWG_API_KEY = "YOUR_API_KEY_HERE"  # Replace with your actual API key

# Paths
COVERS_DIR = Path("static/images/covers")
FALLBACK_IMAGE = "images/covers/no_image.svg"

# API Settings
API_BASE_URL = "https://api.rawg.io/api/games"
REQUEST_DELAY = 0.5  # Seconds between API calls to avoid rate limiting

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def sanitize_filename(name):
    """
    Convert game name to a safe filename.
    Example: "Grand Theft Auto V" -> "grand_theft_auto_v"
    """
    # Remove special characters and convert to lowercase
    name = name.lower()
    name = re.sub(r'[^a-z0-9\s]', '', name)
    name = re.sub(r'\s+', '_', name.strip())
    return name[:50]  # Limit length


def get_local_path(game_name):
    """Get the local file path for a game's cover image."""
    filename = sanitize_filename(game_name) + ".jpg"
    return COVERS_DIR / filename


def get_static_path(game_name):
    """Get the path relative to static folder for use in templates."""
    filename = sanitize_filename(game_name) + ".jpg"
    return f"images/covers/{filename}"


def ensure_covers_directory():
    """Create the covers directory if it doesn't exist."""
    COVERS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# API FUNCTIONS
# ============================================================================

def search_game_rawg(game_name):
    """
    Search for a game on RAWG API and return the cover image URL.
    
    Args:
        game_name: Name of the game to search for
        
    Returns:
        Image URL string or None if not found
    """
    if RAWG_API_KEY == "YOUR_API_KEY_HERE":
        # No API key configured, skip API calls
        return None
    
    try:
        # Clean up game name for search
        search_name = game_name
        # Remove platform suffixes that might confuse search
        for suffix in ['/Pokemon', 'Pokemon ', ' (2015)', ' (2019)']:
            search_name = search_name.replace(suffix, '')
        
        # URL encode the search query
        encoded_name = urllib.parse.quote(search_name)
        url = f"{API_BASE_URL}?key={RAWG_API_KEY}&search={encoded_name}&page_size=1"
        
        # Make API request
        request = urllib.request.Request(
            url,
            headers={'User-Agent': 'VideoGameSalesAnalysis/1.0'}
        )
        
        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode())
            
            if data.get('results') and len(data['results']) > 0:
                game = data['results'][0]
                # Get background image (higher quality) or regular image
                image_url = game.get('background_image')
                if image_url:
                    return image_url
                    
    except Exception as e:
        print(f"API error for '{game_name}': {e}")
    
    return None


def download_image(url, save_path):
    """
    Download an image from URL and save it locally.
    
    Args:
        url: Image URL to download
        save_path: Local path to save the image
        
    Returns:
        True if successful, False otherwise
    """
    try:
        request = urllib.request.Request(
            url,
            headers={'User-Agent': 'VideoGameSalesAnalysis/1.0'}
        )
        
        with urllib.request.urlopen(request, timeout=15) as response:
            image_data = response.read()
            
            with open(save_path, 'wb') as f:
                f.write(image_data)
            
            return True
            
    except Exception as e:
        print(f"Download error for {url}: {e}")
        return False


# ============================================================================
# MAIN COVER FETCHING FUNCTION
# ============================================================================

def get_game_cover(game_name, use_api=True):
    """
    Get the cover image path for a game.
    
    Logic:
    1. Check if image already exists locally (cache hit)
    2. If not, fetch from API and download
    3. Return local path or fallback image
    
    Args:
        game_name: Name of the game
        use_api: Whether to fetch from API if not cached
        
    Returns:
        Path to image relative to static folder
    """
    ensure_covers_directory()
    
    local_path = get_local_path(game_name)
    static_path = get_static_path(game_name)
    
    # Check cache first
    if local_path.exists():
        return static_path
    
    # Try to fetch from API if enabled
    if use_api and RAWG_API_KEY != "YOUR_API_KEY_HERE":
        image_url = search_game_rawg(game_name)
        
        if image_url:
            if download_image(image_url, local_path):
                # Add delay to respect API rate limits
                time.sleep(REQUEST_DELAY)
                return static_path
    
    # Return fallback image
    return FALLBACK_IMAGE


def prefetch_covers(game_names, limit=50):
    """
    Pre-fetch covers for a list of games.
    
    Args:
        game_names: List of game names to fetch covers for
        limit: Maximum number of covers to fetch
        
    Returns:
        Dictionary mapping game names to image paths
    """
    ensure_covers_directory()
    covers = {}
    fetched = 0
    
    print(f"Pre-fetching covers for up to {limit} games...")
    
    for name in game_names:
        if fetched >= limit:
            # Use fallback for remaining games
            covers[name] = FALLBACK_IMAGE
        else:
            cover_path = get_game_cover(name, use_api=True)
            covers[name] = cover_path
            
            if cover_path != FALLBACK_IMAGE:
                fetched += 1
                print(f"  ✓ Fetched cover for: {name[:40]}")
    
    print(f"Done! Fetched {fetched} covers.")
    return covers


# ============================================================================
# BATCH PROCESSING (for initial setup)
# ============================================================================

def cache_covers_for_dataframe(df, limit=100):
    """
    Add cover image paths to a DataFrame.
    
    Args:
        df: Pandas DataFrame with 'Name' column
        limit: Maximum number of API calls to make
        
    Returns:
        DataFrame with new 'cover_image' column
    """
    ensure_covers_directory()
    
    def get_cover_with_limit(name, index):
        # Only use API for first 'limit' games
        use_api = index < limit
        return get_game_cover(name, use_api=use_api)
    
    # Add cover_image column
    df = df.copy()
    df['cover_image'] = [
        get_cover_with_limit(name, idx) 
        for idx, name in enumerate(df['Name'])
    ]
    
    return df


# ============================================================================
# UTILITY: Generate placeholder images with genre colors
# ============================================================================

GENRE_COLORS = {
    'Action': '#e74c3c',
    'Sports': '#27ae60',
    'Shooter': '#8e44ad',
    'Role-Playing': '#2980b9',
    'Platform': '#f39c12',
    'Racing': '#1abc9c',
    'Fighting': '#c0392b',
    'Simulation': '#16a085',
    'Puzzle': '#9b59b6',
    'Misc': '#7f8c8d',
    'Strategy': '#34495e',
    'Adventure': '#d35400'
}


def get_genre_placeholder(genre):
    """Get a colored placeholder based on genre."""
    # For now, return the standard fallback
    # Could be extended to generate colored placeholders
    return FALLBACK_IMAGE


# ============================================================================
# TEST FUNCTION
# ============================================================================

if __name__ == "__main__":
    # Test the module
    print("Testing game cover fetcher...")
    print(f"Covers directory: {COVERS_DIR.absolute()}")
    
    ensure_covers_directory()
    
    test_games = [
        "Grand Theft Auto V",
        "Wii Sports",
        "Super Mario Bros.",
        "Call of Duty: Modern Warfare"
    ]
    
    for game in test_games:
        cover = get_game_cover(game, use_api=False)
        print(f"{game}: {cover}")

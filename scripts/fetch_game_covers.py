"""
Game Cover Fetcher Script
==========================
This script fetches official game cover images from the RAWG API
and saves them locally for use in the Flask web application.

HOW TO USE:
1. Get a free API key from https://rawg.io/apidocs
2. Replace YOUR_RAWG_API_KEY with your actual key
3. Run this script ONCE: python fetch_game_covers.py
4. Covers will be saved to static/images/covers/

This script is designed to run INDEPENDENTLY from Flask.
Flask only reads the downloaded images - it never calls the API.
"""

import os
import sys
import requests
import pandas as pd
import re
import time

# ============================================================================
# CONFIGURATION - EDIT THESE VALUES
# ============================================================================

# Get your free API key from: https://rawg.io/apidocs
API_KEY = "YOUR_RAWG_API_KEY"  # <-- REPLACE THIS WITH YOUR ACTUAL KEY

# RAWG API endpoint
API_URL = "https://api.rawg.io/api/games"

# File paths (relative to this script's location)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

CSV_PATH = os.path.join(PROJECT_DIR, "data", "vgsales.csv")
OUTPUT_CSV_PATH = os.path.join(PROJECT_DIR, "data", "vgsales_with_images.csv")
COVER_DIR = os.path.join(PROJECT_DIR, "static", "images", "covers")

# Limits - Adjust based on your needs
MAX_GAMES = 100      # Maximum number of covers to fetch (API rate limiting)
REQUEST_DELAY = 1.0  # Seconds between API calls (respect rate limits)

# ============================================================================
# STEP 3: ENSURE COVER FOLDER EXISTS
# ============================================================================

def setup_directories():
    """Create necessary directories if they don't exist."""
    os.makedirs(COVER_DIR, exist_ok=True)
    print(f"✓ Cover directory ready: {COVER_DIR}")


# ============================================================================
# STEP 4: NORMALIZE GAME NAMES (CRITICAL FOR API SEARCH)
# ============================================================================

def normalize_name(name):
    """
    Clean up game name for API search.
    
    Examples:
        "Grand Theft Auto V (2013)" → "grand theft auto v"
        "Pokemon Red/Pokemon Blue" → "pokemon red pokemon blue"
        "Call of Duty: Modern Warfare" → "call of duty modern warfare"
    """
    # Convert to lowercase
    name = name.lower()
    
    # Remove content in parentheses (year, edition info)
    name = re.sub(r"\(.*?\)", "", name)
    
    # Remove special characters, keep letters, numbers, spaces
    name = re.sub(r"[^a-z0-9 ]", " ", name)
    
    # Collapse multiple spaces into one
    name = re.sub(r"\s+", " ", name).strip()
    
    return name


# ============================================================================
# STEP 5: BUILD SAFE FILENAME
# ============================================================================

def make_filename(name):
    """
    Convert normalized name to a safe filename.
    
    Example:
        "grand theft auto v" → "grand_theft_auto_v.jpg"
    """
    # Replace spaces with underscores
    filename = name.replace(" ", "_")
    
    # Limit length to avoid filesystem issues
    filename = filename[:50]
    
    return filename + ".jpg"


def get_static_path(name):
    """Get the path relative to static folder for use in templates."""
    filename = make_filename(normalize_name(name))
    return f"images/covers/{filename}"


# ============================================================================
# STEP 6: SEARCH THE API BY GAME NAME
# ============================================================================

def search_game_cover(game_name):
    """
    Search RAWG API for a game and return the cover image URL.
    
    Args:
        game_name: Normalized game name to search for
        
    Returns:
        Image URL string or None if not found
    """
    if API_KEY == "YOUR_RAWG_API_KEY":
        print("⚠️  ERROR: Please set your RAWG API key in the script!")
        print("   Get a free key at: https://rawg.io/apidocs")
        sys.exit(1)
    
    params = {
        "key": API_KEY,
        "search": game_name,
        "page_size": 1  # We only need the first (best) match
    }
    
    try:
        response = requests.get(API_URL, params=params, timeout=10)
        
        if response.status_code != 200:
            print(f"   API Error: Status {response.status_code}")
            return None
        
        data = response.json()
        
        if data.get("results") and len(data["results"]) > 0:
            # Get the background_image (high quality cover)
            image_url = data["results"][0].get("background_image")
            return image_url
        
        return None
        
    except requests.exceptions.RequestException as e:
        print(f"   Request Error: {e}")
        return None


# ============================================================================
# STEP 7: DOWNLOAD AND SAVE THE IMAGE
# ============================================================================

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
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        with open(save_path, "wb") as f:
            f.write(response.content)
        
        return True
        
    except Exception as e:
        print(f"   Download Error: {e}")
        return False


# ============================================================================
# STEP 8: MAIN LOOP - THE ENGINE
# ============================================================================

def fetch_covers():
    """
    Main function to fetch covers for all games in the CSV.
    """
    print("\n" + "=" * 60)
    print("🎮 GAME COVER FETCHER")
    print("=" * 60)
    
    # Setup
    setup_directories()
    
    # Check if API key is set
    if API_KEY == "YOUR_RAWG_API_KEY":
        print("\n⚠️  ERROR: Please set your RAWG API key!")
        print("   1. Open this file: scripts/fetch_game_covers.py")
        print("   2. Replace 'YOUR_RAWG_API_KEY' with your actual key")
        print("   3. Get a free key at: https://rawg.io/apidocs")
        return
    
    # Load dataset
    print(f"\n📂 Loading dataset: {CSV_PATH}")
    
    if not os.path.exists(CSV_PATH):
        print(f"❌ Error: Dataset not found at {CSV_PATH}")
        return
    
    df = pd.read_csv(CSV_PATH)
    print(f"   Found {len(df)} games in dataset")
    
    # Track statistics
    fetched = 0
    skipped = 0
    failed = 0
    
    print(f"\n🔍 Fetching covers (max {MAX_GAMES} games)...\n")
    
    for i, row in df.iterrows():
        # Check if we've reached the limit
        if fetched >= MAX_GAMES:
            print(f"\n✓ Reached limit of {MAX_GAMES} covers")
            break
        
        game_name = row["Name"]
        clean_name = normalize_name(game_name)
        filename = make_filename(clean_name)
        save_path = os.path.join(COVER_DIR, filename)
        
        # Skip if image already exists (cache hit)
        if os.path.exists(save_path):
            skipped += 1
            continue
        
        # Display progress
        print(f"[{fetched + 1}/{MAX_GAMES}] {game_name[:50]}...")
        
        # Search for cover
        image_url = search_game_cover(clean_name)
        
        if image_url:
            # Download and save
            success = download_image(image_url, save_path)
            
            if success:
                fetched += 1
                print(f"   ✔ Saved: {filename}")
            else:
                failed += 1
                print(f"   ✖ Download failed")
        else:
            failed += 1
            print(f"   ✖ No image found")
        
        # IMPORTANT: Delay between requests to respect API rate limits
        time.sleep(REQUEST_DELAY)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    print(f"   ✓ Fetched: {fetched} new covers")
    print(f"   ⏭ Skipped: {skipped} (already cached)")
    print(f"   ✖ Failed:  {failed}")
    print(f"   📁 Covers saved to: {COVER_DIR}")
    
    # Step 9: Update CSV with image paths
    update_csv_with_image_paths(df)


# ============================================================================
# STEP 9: SAVE IMAGE PATHS TO CSV (OPTIONAL BUT RECOMMENDED)
# ============================================================================

def update_csv_with_image_paths(df):
    """
    Add cover_image column to CSV with paths to local images.
    This makes Flask integration super simple.
    """
    print(f"\n📝 Updating CSV with image paths...")
    
    def get_cover_path(name):
        """Return the static path for a game's cover, or fallback."""
        filename = make_filename(normalize_name(name))
        local_path = os.path.join(COVER_DIR, filename)
        
        if os.path.exists(local_path):
            return f"images/covers/{filename}"
        else:
            return "images/covers/no_image.svg"
    
    # Add the cover_image column
    df["cover_image"] = df["Name"].apply(get_cover_path)
    
    # Save to new CSV file
    df.to_csv(OUTPUT_CSV_PATH, index=False)
    
    print(f"   ✓ Saved: {OUTPUT_CSV_PATH}")
    print(f"   Now update app.py to load 'data/vgsales_with_images.csv'")


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def check_api_key():
    """Quick test to verify API key is valid."""
    print("\n🔑 Testing API key...")
    
    if API_KEY == "YOUR_RAWG_API_KEY":
        print("   ❌ API key not set!")
        return False
    
    params = {"key": API_KEY, "search": "minecraft", "page_size": 1}
    
    try:
        response = requests.get(API_URL, params=params, timeout=10)
        
        if response.status_code == 200:
            print("   ✓ API key is valid!")
            return True
        elif response.status_code == 401:
            print("   ❌ API key is invalid!")
            return False
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        return False


def list_cached_covers():
    """List all currently cached cover images."""
    if not os.path.exists(COVER_DIR):
        print("No covers directory found.")
        return
    
    covers = [f for f in os.listdir(COVER_DIR) if f.endswith(('.jpg', '.png'))]
    print(f"\n📁 Cached covers: {len(covers)}")
    
    for cover in covers[:20]:
        print(f"   • {cover}")
    
    if len(covers) > 20:
        print(f"   ... and {len(covers) - 20} more")


# ============================================================================
# SCRIPT ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🎮 VIDEO GAME COVER FETCHER")
    print("=" * 60)
    print("\nThis script downloads official game cover images from RAWG API")
    print("and saves them locally for use in your Flask application.")
    print("\nOptions:")
    print("  1. fetch  - Fetch covers for games (default)")
    print("  2. test   - Test API key")
    print("  3. list   - List cached covers")
    
    # Parse command line argument
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
    else:
        command = "fetch"
    
    if command == "test":
        check_api_key()
    elif command == "list":
        list_cached_covers()
    else:
        fetch_covers()
    
    print("\n✅ Done!")

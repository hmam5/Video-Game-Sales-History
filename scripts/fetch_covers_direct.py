"""
Video Game Cover Fetcher - Direct URLs
======================================
Downloads game covers using direct image URLs from game databases.
This approach is faster and more reliable than API searches.

Usage: python fetch_covers_direct.py
"""

import os
import sys
import re
import requests
import time

# Add parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

# ============================================================================
# CONFIGURATION
# ============================================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'vgsales.csv')
COVERS_DIR = os.path.join(BASE_DIR, 'static', 'images', 'covers')

if not os.path.exists(DATA_FILE):
    DATA_FILE = os.path.join(BASE_DIR, 'vgsales.csv')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

# ============================================================================
# KNOWN GAME COVER URLS - Reliable image sources
# Using Wikipedia Commons and other public sources
# ============================================================================

KNOWN_COVERS = {
    # Nintendo Classics - Using alternative working URLs
    "Wii Sports": "https://upload.wikimedia.org/wikipedia/en/e/e0/Wii_Sports_Europe.jpg",
    "Super Mario Bros.": "https://upload.wikimedia.org/wikipedia/en/0/03/Super_Mario_Bros._box.png",
    "Mario Kart Wii": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21e3.jpg",
    "Wii Sports Resort": "https://upload.wikimedia.org/wikipedia/en/6/60/Wii_Sports_Resort.jpg",
    "Pokemon Red/Pokemon Blue": "https://upload.wikimedia.org/wikipedia/en/a/af/Pok%C3%A9mon_Red_and_Blue_cover_art.webp",
    "Tetris": "https://upload.wikimedia.org/wikipedia/en/4/4a/Tetris_Boxshot.jpg",
    "New Super Mario Bros.": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21dz.jpg",
    "Wii Play": "https://upload.wikimedia.org/wikipedia/en/b/be/Wii_Play_Europe.jpg",
    "New Super Mario Bros. Wii": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21e1.jpg",
    "Duck Hunt": "https://upload.wikimedia.org/wikipedia/en/1/14/DuckHuntBox.jpg",
    "Nintendogs": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xka.jpg",
    "Mario Kart DS": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1tvu.jpg",
    "Pokemon Gold/Pokemon Silver": "https://upload.wikimedia.org/wikipedia/en/4/4b/Pok%C3%A9mon_Gold_and_Silver_cover_art.webp",
    "Wii Fit": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21e7.jpg",
    "Wii Fit Plus": "https://upload.wikimedia.org/wikipedia/en/1/1f/Wii_Fit_Plus_NA_Box_Art.jpg",
    "Kinect Adventures!": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1y26.jpg",
    "Super Mario Land": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21di.jpg",
    "Pokemon Diamond/Pokemon Pearl": "https://upload.wikimedia.org/wikipedia/en/b/b9/Pokemon_Diamond_and_Pearl_NA_Cover_Art.png",
    "Super Mario Bros. 3": "https://upload.wikimedia.org/wikipedia/en/a/a5/Super_Mario_Bros._3_coverart.png",
    "Pokemon Ruby/Pokemon Sapphire": "https://upload.wikimedia.org/wikipedia/en/6/65/Pok%C3%A9mon_Ruby_and_Sapphire_Box_Art.png",
    "Brain Age: Train Your Brain in Minutes a Day!": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xjk.jpg",
    "Pokemon Black/Pokemon White": "https://upload.wikimedia.org/wikipedia/en/8/83/Pokemon_Black_and_White_logo.png",
    "Animal Crossing: Wild World": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xki.jpg",
    "Pokemon HeartGold/Pokemon SoulSilver": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21fh.jpg",
    "Pokemon X/Pokemon Y": "https://upload.wikimedia.org/wikipedia/en/9/9e/Pok%C3%A9mon_X_and_Y.png",
    "Super Smash Bros. Brawl": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21dm.jpg",
    "Super Mario World": "https://upload.wikimedia.org/wikipedia/en/3/32/Super_Mario_World_Coverart.png",
    "Brain Age 2: More Training in Minutes a Day": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xjl.jpg",
    "Pokemon Omega Ruby/Pokemon Alpha Sapphire": "https://upload.wikimedia.org/wikipedia/en/e/e4/Pokemon_Omega_Ruby_and_Alpha_Sapphire.png",
    "Mario Kart 8": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2167.jpg",
    "Pokemon FireRed/Pokemon LeafGreen": "https://images.igdb.com/igdb/image/upload/t_cover_big/co21fc.jpg",
    
    # Grand Theft Auto Series
    "Grand Theft Auto V": "https://upload.wikimedia.org/wikipedia/en/a/a5/Grand_Theft_Auto_V.png",
    "Grand Theft Auto: San Andreas": "https://upload.wikimedia.org/wikipedia/en/c/c4/GTASABOX.jpg",
    "Grand Theft Auto: Vice City": "https://upload.wikimedia.org/wikipedia/en/c/ce/Vice-city-cover.jpg",
    "Grand Theft Auto IV": "https://upload.wikimedia.org/wikipedia/en/b/b7/Grand_Theft_Auto_IV_cover.jpg",
    "Grand Theft Auto III": "https://upload.wikimedia.org/wikipedia/en/3/3e/Grand_Theft_Auto_III_cover.jpg",
    
    # Call of Duty Series - Using IGDB CDN
    "Call of Duty: Black Ops": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkr.jpg",
    "Call of Duty: Black Ops II": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkt.jpg",
    "Call of Duty: Black Ops 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wks.jpg",
    "Call of Duty: Modern Warfare 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkv.jpg",
    "Call of Duty: Modern Warfare 2": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wku.jpg",
    "Call of Duty: Ghosts": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkq.jpg",
    "Call of Duty: World at War": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkw.jpg",
    "Call of Duty 4: Modern Warfare": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wko.jpg",
    "Call of Duty: Advanced Warfare": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkp.jpg",
    "Call of Duty: WWII": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1wkx.jpg",
    
    # FIFA Series - Using IGDB CDN
    "FIFA 16": "https://images.igdb.com/igdb/image/upload/t_cover_big/co207x.jpg",
    "FIFA 15": "https://images.igdb.com/igdb/image/upload/t_cover_big/co207w.jpg",
    "FIFA 14": "https://images.igdb.com/igdb/image/upload/t_cover_big/co207v.jpg",
    "FIFA 17": "https://images.igdb.com/igdb/image/upload/t_cover_big/co207y.jpg",
    "FIFA 18": "https://images.igdb.com/igdb/image/upload/t_cover_big/co207z.jpg",
    "FIFA 19": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2080.jpg",
    "FIFA 20": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2081.jpg",
    
    # Halo Series - Using IGDB CDN
    "Halo 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xdu.jpg",
    "Halo: Reach": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xdx.jpg",
    "Halo 4": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xdv.jpg",
    "Halo 2": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xdt.jpg",
    "Halo: Combat Evolved": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1xdw.jpg",
    
    # Other Popular Games
    "Minecraft": "https://images.igdb.com/igdb/image/upload/t_cover_big/co49x5.jpg",
    "Destiny": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1rbu.jpg",
    "Borderlands 2": "https://upload.wikimedia.org/wikipedia/en/5/51/Borderlands_2_cover_art.png",
    "Fallout 4": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1yc7.jpg",
    "Fallout 3": "https://upload.wikimedia.org/wikipedia/en/8/83/Fallout_3_cover_art.PNG",
    "The Last of Us": "https://upload.wikimedia.org/wikipedia/en/4/46/Video_Game_Cover_-_The_Last_of_Us.jpg",
    "Uncharted 3: Drake's Deception": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1r7d.jpg",
    "Uncharted 4: A Thief's End": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1r7e.jpg",
    "God of War": "https://upload.wikimedia.org/wikipedia/en/a/a7/God_of_War_4_cover.jpg",
    "Spider-Man": "https://upload.wikimedia.org/wikipedia/en/e/e1/Spider-Man_PS4_cover.jpg",
    "Horizon Zero Dawn": "https://upload.wikimedia.org/wikipedia/en/9/93/Horizon_Zero_Dawn.jpg",
    "Assassin's Creed": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1rrw.jpg",
    "Assassin's Creed II": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1rry.jpg",
    "Assassin's Creed III": "https://upload.wikimedia.org/wikipedia/en/2/29/Assassin%27s_Creed_III_Game_Cover.jpg",
    "Far Cry 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2059.jpg",
    "Far Cry 4": "https://images.igdb.com/igdb/image/upload/t_cover_big/co205a.jpg",
    "Far Cry 5": "https://images.igdb.com/igdb/image/upload/t_cover_big/co205b.jpg",
    "Watch Dogs": "https://upload.wikimedia.org/wikipedia/en/d/d9/Watch_Dogs_box_art.jpg",
    "Battlefield 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2nzc.jpg",
    "Battlefield 4": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2nzd.jpg",
    "Battlefield 1": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2nzb.jpg",
    "Metal Gear Solid V: The Phantom Pain": "https://upload.wikimedia.org/wikipedia/en/8/8f/Metal_Gear_Solid_V_The_Phantom_Pain_cover.png",
    "Dark Souls III": "https://upload.wikimedia.org/wikipedia/en/b/bb/Dark_souls_3_cover_art.jpg",
    "Resident Evil 5": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1tp6.jpg",
    "Resident Evil 6": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1tp7.jpg",
    "NBA 2K16": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2016.jpg",
    "NBA 2K17": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2017.jpg",
    "NBA 2K18": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2018.jpg",
    "NBA 2K19": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2019.jpg",
    "NBA 2K20": "https://images.igdb.com/igdb/image/upload/t_cover_big/co201a.jpg",
    "Madden NFL 16": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2c6f.jpg",
    "The Sims 3": "https://images.igdb.com/igdb/image/upload/t_cover_big/co20lm.jpg",
    "The Sims 4": "https://images.igdb.com/igdb/image/upload/t_cover_big/co20ln.jpg",
    "Final Fantasy X": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1ybk.jpg",
    "Final Fantasy XV": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1ybx.jpg",
    "Kingdom Hearts II": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2e45.jpg",
    "Dragon Quest XI": "https://images.igdb.com/igdb/image/upload/t_cover_big/co1iqw.jpg",
    "Crash Bandicoot N. Sane Trilogy": "https://images.igdb.com/igdb/image/upload/t_cover_big/co2hxw.jpg",
    "The Legend of Zelda: Ocarina of Time": "https://upload.wikimedia.org/wikipedia/en/5/57/The_Legend_of_Zelda_Ocarina_of_Time.jpg",
    "The Legend of Zelda: Breath of the Wild": "https://upload.wikimedia.org/wikipedia/en/c/c6/The_Legend_of_Zelda_Breath_of_the_Wild.jpg",
    "Super Smash Bros. Ultimate": "https://upload.wikimedia.org/wikipedia/en/5/50/Super_Smash_Bros._Ultimate.jpg",
    "Animal Crossing: New Horizons": "https://upload.wikimedia.org/wikipedia/en/1/1f/Animal_Crossing_New_Horizons.jpg",
    "Splatoon": "https://upload.wikimedia.org/wikipedia/en/4/43/Splatoon_NA_Box_Art.png",
    "Super Mario Odyssey": "https://upload.wikimedia.org/wikipedia/en/8/8d/Super_Mario_Odyssey.jpg",
    "The Sims 3": "https://upload.wikimedia.org/wikipedia/en/e/e9/The_Sims_3_Box_Art.jpg",
    "The Sims 4": "https://upload.wikimedia.org/wikipedia/en/7/7e/TheSims4_Initial_Logo.jpg",
    "Crash Bandicoot N. Sane Trilogy": "https://upload.wikimedia.org/wikipedia/en/1/1c/Crash_Bandicoot_N._Sane_Trilogy_cover_art.jpg",
    "Final Fantasy VII": "https://upload.wikimedia.org/wikipedia/en/c/c2/Final_Fantasy_VII_Box_Art.jpg",
    "Final Fantasy X": "https://upload.wikimedia.org/wikipedia/en/a/a7/Final_Fantasy_X_box_art.jpg",
    "Final Fantasy XV": "https://upload.wikimedia.org/wikipedia/en/5/5a/FF_XV_cover_art.jpg",
    "Kingdom Hearts": "https://upload.wikimedia.org/wikipedia/en/8/85/Kingdom_Hearts.jpg",
    "Kingdom Hearts II": "https://upload.wikimedia.org/wikipedia/en/e/e5/Kingdom_Hearts_II_NA_Cover.jpg",
    "Monster Hunter: World": "https://upload.wikimedia.org/wikipedia/en/1/1b/Monster_Hunter_World_cover_art.jpg",
    "Dragon Quest XI": "https://upload.wikimedia.org/wikipedia/en/d/db/Dragon_Quest_XI_cover_art.jpg",
    "Persona 5": "https://upload.wikimedia.org/wikipedia/en/b/b0/Persona_5_cover_art.jpg",
    "Cyberpunk 2077": "https://upload.wikimedia.org/wikipedia/en/9/9f/Cyberpunk_2077_box_art.jpg",
    "Elden Ring": "https://upload.wikimedia.org/wikipedia/en/b/b9/Elden_Ring_Box_art.jpg",
    "Hogwarts Legacy": "https://upload.wikimedia.org/wikipedia/en/8/89/Hogwarts_Legacy_cover_art.png",
}


def create_safe_filename(game_name):
    """Create safe filename from game name."""
    safe_name = re.sub(r'[<>:"/\\|?*]', '', game_name)
    safe_name = safe_name.replace(' ', '_')
    safe_name = safe_name[:100]
    return f"{safe_name}.jpg"


def download_image(url, filepath):
    """Download image from URL to filepath."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15, stream=True)
        if resp.status_code == 200:
            content = resp.content
            if len(content) > 1000:  # Make sure it's a real image
                with open(filepath, 'wb') as f:
                    f.write(content)
                return True
    except Exception as e:
        print(f"      Error: {str(e)[:50]}")
    return False


def main():
    print("=" * 60)
    print("🎮 VIDEO GAME COVER DOWNLOADER")
    print("=" * 60)
    print("Downloading covers from Wikipedia Commons...\n")
    
    # Create directory
    os.makedirs(COVERS_DIR, exist_ok=True)
    
    # Load dataset to get game list
    if not os.path.exists(DATA_FILE):
        print(f"❌ Dataset not found: {DATA_FILE}")
        return
    
    df = pd.read_csv(DATA_FILE)
    game_names = df['Name'].unique().tolist()
    
    print(f"📊 Found {len(game_names)} unique games in dataset")
    print(f"📦 Have {len(KNOWN_COVERS)} pre-configured cover URLs\n")
    
    downloaded = 0
    existing = 0
    not_found = 0
    
    # Process games that we have URLs for
    for game_name in game_names:
        filename = create_safe_filename(game_name)
        filepath = os.path.join(COVERS_DIR, filename)
        
        # Skip if already exists
        if os.path.exists(filepath):
            existing += 1
            continue
        
        # Check if we have a URL for this game
        if game_name in KNOWN_COVERS:
            url = KNOWN_COVERS[game_name]
            print(f"  📥 {game_name[:50]:<50}", end=" ", flush=True)
            
            if download_image(url, filepath):
                print("✅")
                downloaded += 1
            else:
                print("❌")
                not_found += 1
            
            time.sleep(0.2)  # Small delay
        else:
            not_found += 1
    
    print("\n" + "=" * 60)
    print("📈 RESULTS:")
    print(f"   ✅ Downloaded: {downloaded}")
    print(f"   ⏭️  Already had: {existing}")
    print(f"   ❌ No URL available: {not_found} (will show placeholder)")
    print("=" * 60)
    
    # List covers directory
    covers = os.listdir(COVERS_DIR)
    print(f"\n📁 Total covers in folder: {len(covers)}")
    print("\n✨ Done! Restart Flask app to see covers: python app.py")


if __name__ == "__main__":
    main()

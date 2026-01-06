"""
Video Game Sales - Flask Web Application
=========================================
A local web interface to explore video game sales data interactively.
This connects to the same CSV dataset used by the analysis script.

ARCHITECTURE:
- Flask only reads local images (NO API calls)
- Cover images are fetched separately by scripts/fetch_game_covers.py
- This ensures fast startup and clean separation of concerns
"""

from flask import Flask, render_template, request
import pandas as pd
import os

# ============================================================================
# INITIALIZE FLASK APP
# ============================================================================
app = Flask(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================
# Path to dataset (use vgsales_with_images.csv if available, otherwise original)
DATA_DIR = "data"
IMAGES_CSV = os.path.join(DATA_DIR, "vgsales_with_images.csv")
ORIGINAL_CSV = os.path.join(DATA_DIR, "vgsales.csv")
FALLBACK_CSV = "vgsales.csv"  # Fallback for backwards compatibility

# Fallback cover image
FALLBACK_COVER = "images/covers/no_image.svg"

# ============================================================================
# LOAD AND PREPARE DATASET
# ============================================================================
# Try to load the CSV with image paths first, then fall back to original
if os.path.exists(IMAGES_CSV):
    print(f"📂 Loading dataset with images: {IMAGES_CSV}")
    df = pd.read_csv(IMAGES_CSV)
elif os.path.exists(ORIGINAL_CSV):
    print(f"📂 Loading dataset: {ORIGINAL_CSV}")
    df = pd.read_csv(ORIGINAL_CSV)
else:
    print(f"📂 Loading dataset: {FALLBACK_CSV}")
    df = pd.read_csv(FALLBACK_CSV)

# Clean data (same logic as analysis script)
df = df.dropna(subset=["Year", "Global_Sales"])
df["Year"] = df["Year"].astype(int)

# Add unique game ID for URL routing
df["game_id"] = df.index

# Add icon filename based on genre (for visual display)
df["icon"] = df["Genre"].str.lower().str.replace("-", "").str.replace(" ", "") + ".png"

# ============================================================================
# GAME COVER IMAGES (Simple file-based lookup - NO API calls)
# ============================================================================
def get_cover_path(game_name):
    """
    Get cover image path for a game.
    Uses cached images if available, or fallback SVG.
    
    Flask NEVER calls the API - it only reads local files.
    Covers should be pre-fetched using scripts/fetch_covers_direct.py
    """
    import re
    
    # Create filename matching the cover fetcher format
    safe_name = re.sub(r'[<>:"/\\|?*]', '', game_name)
    safe_name = safe_name.replace(' ', '_')
    safe_name = safe_name[:100]
    filename = f"{safe_name}.jpg"
    
    # Check if image exists locally in static/images/covers
    local_path = os.path.join("static", "images", "covers", filename)
    
    if os.path.exists(local_path):
        return f"images/covers/{filename}"
    else:
        return FALLBACK_COVER

# Add cover_image column if not already present
if "cover_image" not in df.columns:
    df["cover_image"] = df["Name"].apply(get_cover_path)
else:
    # Validate existing paths and use fallback for missing
    def validate_cover_path(row):
        path = row.get("cover_image", "")
        if path and os.path.exists(os.path.join("static", path)):
            return path
        return get_cover_path(row["Name"])
    
    df["cover_image"] = df.apply(validate_cover_path, axis=1)

# ============================================================================
# PRE-COMPUTE INSIGHTS (for display on homepage)
# ============================================================================
# Top platform by sales
top_platform = df.groupby("Platform")["Global_Sales"].sum().idxmax()
top_platform_sales = df.groupby("Platform")["Global_Sales"].sum().max()

# Top genre by game count
top_genre = df["Genre"].value_counts().idxmax()
top_genre_count = df["Genre"].value_counts().max()

# Total statistics
total_games = len(df)
total_sales = df["Global_Sales"].sum()

# Top publisher
top_publisher = df.groupby("Publisher")["Global_Sales"].sum().idxmax()

# Get unique values for filters
platforms = sorted(df["Platform"].unique())
genres = sorted(df["Genre"].unique())
years = sorted(df["Year"].unique())
publishers = sorted(df["Publisher"].unique())

# ============================================================================
# ROUTES
# ============================================================================

@app.route("/")
def index():
    """Home page - Display game list with filters"""
    
    # Get filter parameters from URL
    platform_filter = request.args.get("platform", "")
    genre_filter = request.args.get("genre", "")
    year_filter = request.args.get("year", "")
    search_query = request.args.get("search", "")
    
    # Apply filters
    filtered_df = df.copy()
    
    if platform_filter:
        filtered_df = filtered_df[filtered_df["Platform"] == platform_filter]
    
    if genre_filter:
        filtered_df = filtered_df[filtered_df["Genre"] == genre_filter]
    
    if year_filter:
        filtered_df = filtered_df[filtered_df["Year"] == int(year_filter)]
    
    if search_query:
        filtered_df = filtered_df[filtered_df["Name"].str.contains(search_query, case=False, na=False)]
    
    # Sort by Global Sales (descending) and get top 100
    filtered_df = filtered_df.sort_values("Global_Sales", ascending=False).head(100)
    
    # Convert to list of dictionaries for template
    games = filtered_df.to_dict(orient="records")
    
    return render_template(
        "index.html",
        games=games,
        platforms=platforms,
        genres=genres,
        years=years,
        top_platform=top_platform,
        top_platform_sales=round(top_platform_sales, 2),
        top_genre=top_genre,
        top_genre_count=top_genre_count,
        top_publisher=top_publisher,
        total_games=total_games,
        total_sales=round(total_sales, 2),
        current_platform=platform_filter,
        current_genre=genre_filter,
        current_year=year_filter,
        current_search=search_query,
        result_count=len(games)
    )


@app.route("/game/<int:game_id>")
def game_detail(game_id):
    """Game details page - Show full information for a single game"""
    
    # Find the game by ID
    game_row = df.loc[df["game_id"] == game_id]
    
    if game_row.empty:
        return "Game not found", 404
    
    # Convert to dictionary
    game = game_row.iloc[0].to_dict()
    
    # Calculate additional insights for this game
    game["sales_rank"] = int(game.get("Rank", 0))
    game["total_regional"] = round(
        game["NA_Sales"] + game["EU_Sales"] + game["JP_Sales"] + game["Other_Sales"], 2
    )
    
    # Find similar games (same genre)
    similar_games = df[
        (df["Genre"] == game["Genre"]) & 
        (df["game_id"] != game_id)
    ].head(6).to_dict(orient="records")
    
    # Find games by same publisher
    same_publisher = df[
        (df["Publisher"] == game["Publisher"]) & 
        (df["game_id"] != game_id)
    ].head(6).to_dict(orient="records")
    
    return render_template(
        "game.html",
        game=game,
        similar_games=similar_games,
        same_publisher=same_publisher
    )


@app.route("/stats")
def stats():
    """Statistics page - Show analysis insights"""
    
    # Platform stats
    platform_stats = df.groupby("Platform")["Global_Sales"].sum().sort_values(ascending=False).head(10)
    
    # Genre stats
    genre_stats = df.groupby("Genre")["Global_Sales"].sum().sort_values(ascending=False)
    
    # Publisher stats
    publisher_stats = df.groupby("Publisher").agg({
        "Global_Sales": "sum",
        "Name": "count"
    }).rename(columns={"Name": "Games"}).sort_values("Global_Sales", ascending=False).head(10)
    
    # Year stats
    year_stats = df.groupby("Year")["Global_Sales"].sum()
    
    # Regional breakdown
    regional_sales = {
        "NA": round(df["NA_Sales"].sum(), 2),
        "EU": round(df["EU_Sales"].sum(), 2),
        "JP": round(df["JP_Sales"].sum(), 2),
        "Other": round(df["Other_Sales"].sum(), 2)
    }
    
    return render_template(
        "stats.html",
        platform_stats=platform_stats.to_dict(),
        genre_stats=genre_stats.to_dict(),
        publisher_stats=publisher_stats.to_dict(orient="index"),
        year_stats=year_stats.to_dict(),
        regional_sales=regional_sales,
        total_games=total_games,
        total_sales=round(total_sales, 2),
        avg_sales=round(df["Global_Sales"].mean(), 2),
        median_sales=round(df["Global_Sales"].median(), 2)
    )


# ============================================================================
# RUN THE APP
# ============================================================================
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🎮 VIDEO GAME SALES - WEB DASHBOARD")
    print("=" * 60)
    print(f"\n📊 Loaded {total_games} games from dataset")
    print(f"💰 Total Global Sales: {total_sales:.2f}M units")
    print(f"\n🌐 Starting local web server...")
    print("\n👉 Open your browser and go to:")
    print("   http://127.0.0.1:5000")
    print("\n⏹️  Press CTRL+C to stop the server")
    print("=" * 60 + "\n")
    
    app.run(debug=True, port=5000)

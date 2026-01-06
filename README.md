# 🎮 Video Game Sales Analysis Project

A comprehensive data analysis and interactive web dashboard for exploring historical video game sales data.

## 📌 Project Overview

This project combines **data science** and **web development** to analyze video game sales trends across platforms, genres, publishers, and regions. It features:

- **Python Analysis Script** - Statistical analysis with pandas, matplotlib, and numpy
- **Flask Web Dashboard** - Interactive local website to explore the data
- **Game Cover System** - Official game cover images fetched from RAWG API

## 📁 Project Structure

```
Video-Game-Sales-History/
├── app.py                      ← Flask web app
├── video_game_sales.py         ← Analysis script
├── data/
│   └── vgsales.csv             ← Dataset
├── scripts/
│   └── fetch_covers_direct.py  ← Cover fetcher
├── static/
│   ├── style.css
│   └── images/
│       ├── covers/             ← 90 game covers
│       └── plots/              ← 4 visualizations
├── templates/
│   ├── index.html
│   ├── game.html
│   └── stats.html
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Analysis Script

```bash
python video_game_sales.py
```

This generates statistical insights and visualization plots.

### 3. Run the Web Dashboard

```bash
python app.py
```

Open your browser to: **http://127.0.0.1:5000**

## 🖼️ Adding Game Cover Images (Optional)

To display official game cover images instead of placeholder icons:

### Step 1: Get a Free API Key

1. Go to [RAWG.io](https://rawg.io/apidocs)
2. Sign up for a free account
3. Copy your API key

### Step 2: Configure the Fetcher Script

Open `scripts/fetch_game_covers.py` and replace:

```python
API_KEY = "YOUR_RAWG_API_KEY"
```

with your actual API key.

### Step 3: Run the Fetcher

```bash
cd scripts
python fetch_game_covers.py
```

This will:
- Download cover images for up to 100 games
- Save them to `static/images/covers/`
- Update the CSV with image paths

### Step 4: Restart the Dashboard

```bash
python app.py
```

Now the dashboard will display real game covers!

## 📊 Analysis Features

### Data Analysis Script (`video_game_sales.py`)

- **Platform Dominance** - Which platforms sell the most games
- **Genre Evolution** - How genre popularity changed over decades
- **Regional Comparison** - NA vs Japan gaming preferences
- **Publisher Performance** - Top publishers by sales and game count
- **Statistical Analysis** - Mean, median, standard deviation, correlation

### Visualizations Generated

1. `plot1_global_sales_timeline.png` - Sales over time (line chart)
2. `plot2_genre_evolution_stacked.png` - Genre by decade (stacked bar)
3. `plot3_market_share_pie.png` - Nintendo/Sony/Microsoft share (pie)
4. `plot4_top_platforms.png` - Top 10 platforms (bar chart)

## 🌐 Web Dashboard Features

### Home Page (`/`)
- Game cards with cover images
- Filters: Platform, Genre, Year, Search
- Quick stats overview

### Game Details (`/game/<id>`)
- Full game information
- Regional sales breakdown
- Similar games suggestions
- Games by same publisher

### Statistics (`/stats`)
- Platform rankings
- Genre analysis
- Publisher performance table
- Regional sales breakdown
- Key insights

## 🛠️ Technical Details

### Technologies Used

| Component | Technology |
|-----------|------------|
| Data Analysis | Python, Pandas, NumPy, Matplotlib |
| Web Framework | Flask |
| Frontend | HTML5, CSS3 |
| Cover Images | RAWG API |
| Dataset | Kaggle VGSales |

### Key Design Decisions

1. **Separation of Concerns**
   - Analysis script runs independently
   - Flask only reads local data (no API calls)
   - Cover fetching is a separate one-time script

2. **Caching Strategy**
   - Cover images downloaded once and cached locally
   - Dashboard works offline after initial fetch

3. **Fallback System**
   - SVG placeholder for missing covers
   - Genre-based emoji badges as visual alternative

## 📝 What to Tell Your Teacher

> "This project demonstrates a complete data science workflow. The analysis script processes the dataset and extracts statistical insights using pandas and matplotlib. The Flask application provides an interactive web interface to explore the same data visually. I also integrated a public video game database API to fetch official cover art, which is cached locally for performance."

## 📄 Dataset Source

- **Kaggle VGSales Dataset**: Historical video game sales data
- Contains: Game names, platforms, genres, publishers, regional sales

## 👤 Author

Video Game Sales Analysis Project  
Course: Data Science / Programming  
Date: January 2026

---

## 🔧 Troubleshooting

### Dashboard won't start
- Ensure Flask is installed: `pip install flask`
- Check you're in the project directory

### No game covers showing
- Run `python scripts/fetch_game_covers.py` first
- Ensure you have an internet connection
- Check your RAWG API key is valid

### Analysis script errors
- Install dependencies: `pip install pandas matplotlib numpy`
- Ensure `vgsales.csv` is in the `data/` folder

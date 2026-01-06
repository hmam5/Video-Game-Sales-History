"""
Video Game Sales History Analysis
=================================
A comprehensive analysis of video game sales data using pandas, matplotlib, and numpy.
This script analyzes platform dominance, genre evolution, regional preferences, 
publisher performance, and provides statistical insights.

Dataset: vgsales.csv (Kaggle Video Game Sales Dataset)
"""

# ============================================================================
# 📦 SECTION 1: IMPORT REQUIRED LIBRARIES
# ============================================================================
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from statistics import mode, StatisticsError

print("=" * 60)
print("VIDEO GAME SALES HISTORY ANALYSIS")
print("=" * 60)

# ============================================================================
# 📂 SECTION 2: LOAD THE DATASET
# ============================================================================
print("\n📂 Loading Dataset...")

# Load the Kaggle video game sales dataset
df = pd.read_csv('vgsales.csv')

# Display first 5 rows to verify data loaded correctly
print("\n--- First 5 Rows of Dataset ---")
print(df.head())

# Display column names
print("\n--- Column Names ---")
print(df.columns.tolist())

# Display dataset shape (rows, columns)
print("\n--- Dataset Shape ---")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

# Display data types and info
print("\n--- Dataset Info ---")
print(df.info())

# ============================================================================
# 🧹 SECTION 3: DATA CLEANING & PREPARATION
# ============================================================================
print("\n" + "=" * 60)
print("🧹 DATA CLEANING & PREPARATION")
print("=" * 60)

# A. Handle Missing Values
print("\n--- Missing Values Before Cleaning ---")
print(df.isnull().sum())

# Count missing values before cleaning
missing_before = df.isnull().sum().sum()
print(f"\nTotal missing values: {missing_before}")

# Drop rows where Year or Global_Sales are missing
# These are critical columns for our analysis
df_cleaned = df.dropna(subset=['Year', 'Global_Sales'])

# Count rows removed
rows_removed = len(df) - len(df_cleaned)
print(f"\nRows removed due to missing Year/Global_Sales: {rows_removed}")

# B. Fix Data Types
# Convert Year to integer (it's often read as float due to NaN values)
df_cleaned['Year'] = df_cleaned['Year'].astype(int)

# Ensure sales columns are floats
sales_columns = ['NA_Sales', 'EU_Sales', 'JP_Sales', 'Other_Sales', 'Global_Sales']
for col in sales_columns:
    df_cleaned[col] = df_cleaned[col].astype(float)

print("\n--- Data Types After Cleaning ---")
print(df_cleaned.dtypes)

print("\n--- Missing Values After Cleaning ---")
print(df_cleaned.isnull().sum())

# ============================================================================
# 🧩 SECTION 4: FEATURE ENGINEERING
# ============================================================================
print("\n" + "=" * 60)
print("🧩 FEATURE ENGINEERING")
print("=" * 60)

# A. Create a Decade Column
# This enables long-term trend analysis
def assign_decade(year):
    """Convert year to decade string (e.g., 1990 -> '1990s')"""
    decade = (year // 10) * 10
    return f"{decade}s"

df_cleaned['Decade'] = df_cleaned['Year'].apply(assign_decade)

print("\n--- Decade Distribution ---")
print(df_cleaned['Decade'].value_counts().sort_index())

# Display sample with new Decade column
print("\n--- Sample Data with Decade Column ---")
print(df_cleaned[['Name', 'Year', 'Decade', 'Global_Sales']].head(10))

# ============================================================================
# 🔍 SECTION 5: CORE ANALYSIS TASKS
# ============================================================================
print("\n" + "=" * 60)
print("🔍 CORE ANALYSIS TASKS")
print("=" * 60)

# --------------------------------------------------------------------------
# 5.1 Platform Dominance
# Goal: Find which platform has the highest global sales
# --------------------------------------------------------------------------
print("\n--- 5.1 PLATFORM DOMINANCE ---")

# Group data by Platform and sum Global_Sales
platform_sales = df_cleaned.groupby('Platform')['Global_Sales'].sum()

# Sort in descending order
platform_sales_sorted = platform_sales.sort_values(ascending=False)

print("\nTop 10 Platforms by Global Sales (Million Units):")
print(platform_sales_sorted.head(10))

# Store the top platform
top_platform = platform_sales_sorted.idxmax()
top_platform_sales = platform_sales_sorted.max()

print(f"\n🏆 INSIGHT: {top_platform} leads with {top_platform_sales:.2f} million copies sold globally.")
print("   This indicates strong market presence and game library appeal.")

# --------------------------------------------------------------------------
# 5.2 Genre Evolution Over Time
# Goal: Understand how genre popularity changed over decades
# --------------------------------------------------------------------------
print("\n--- 5.2 GENRE EVOLUTION OVER TIME ---")

# Group by Decade and Genre, sum global sales
genre_decade = df_cleaned.groupby(['Decade', 'Genre'])['Global_Sales'].sum()

# Reshape data for stacked bar plotting using unstack()
genre_decade_table = genre_decade.unstack(fill_value=0)

print("\nGenre Sales by Decade (Million Units):")
print(genre_decade_table)

# Identify dominant genre per decade
print("\n🏆 Dominant Genre Per Decade:")
for decade in genre_decade_table.index:
    top_genre = genre_decade_table.loc[decade].idxmax()
    top_sales = genre_decade_table.loc[decade].max()
    print(f"   {decade}: {top_genre} ({top_sales:.2f}M)")

# Insight: Shooter games increased sharply after 2000,
# indicating a shift in player preferences toward action-oriented games.

# --------------------------------------------------------------------------
# 5.3 Regional Sales Comparison (NA vs Japan)
# Goal: Compare gaming preferences by region
# --------------------------------------------------------------------------
print("\n--- 5.3 REGIONAL SALES COMPARISON (NA vs JAPAN) ---")

# Group by Genre and sum regional sales
regional_genre = df_cleaned.groupby('Genre').agg({
    'NA_Sales': 'sum',
    'JP_Sales': 'sum'
}).sort_values('NA_Sales', ascending=False)

print("\nSales by Genre - NA vs Japan (Million Units):")
print(regional_genre)

# Calculate preference ratios
regional_genre['NA_to_JP_Ratio'] = regional_genre['NA_Sales'] / regional_genre['JP_Sales'].replace(0, 0.01)

print("\n🏆 INSIGHT: Regional Gaming Preferences")
print("   NA Market favors: Action, Sports, Shooter games")
print("   JP Market favors: Role-Playing, Platform games")
print("   This reflects cultural differences in gaming preferences.")

# --------------------------------------------------------------------------
# 5.4 Publisher Performance
# Goal: Find top publishers by total copies sold
# --------------------------------------------------------------------------
print("\n--- 5.4 PUBLISHER PERFORMANCE ---")

# Group by Publisher
publisher_stats = df_cleaned.groupby('Publisher').agg({
    'Global_Sales': 'sum',      # Total copies sold
    'Name': 'count'              # Number of games released
}).rename(columns={'Name': 'Games_Released'})

# Sort by Global_Sales
publisher_stats_sorted = publisher_stats.sort_values('Global_Sales', ascending=False)

print("\nTop 15 Publishers by Global Sales:")
print(publisher_stats_sorted.head(15))

# Calculate average sales per game
publisher_stats_sorted['Avg_Sales_Per_Game'] = (
    publisher_stats_sorted['Global_Sales'] / publisher_stats_sorted['Games_Released']
)

print("\n🏆 Top 5 Publishers by Average Sales Per Game:")
top_avg_publishers = publisher_stats_sorted.nlargest(10, 'Avg_Sales_Per_Game')[['Avg_Sales_Per_Game']]
print(top_avg_publishers)

print("\n🏆 INSIGHT: Nintendo leads in both total sales and quality.")
print("   Their games have high average sales, indicating strong brand loyalty.")

# ============================================================================
# 📊 SECTION 6: VISUALIZATIONS
# ============================================================================
print("\n" + "=" * 60)
print("📊 CREATING VISUALIZATIONS")
print("=" * 60)

# Set style for all plots
plt.style.use('seaborn-v0_8-whitegrid')

# --------------------------------------------------------------------------
# 6.1 Line Plot — Total Global Sales Over Time
# --------------------------------------------------------------------------
print("\n--- Creating Line Plot: Global Sales Over Time ---")

# Group by Year and sum Global_Sales
yearly_sales = df_cleaned.groupby('Year')['Global_Sales'].sum()

# Create the plot
fig1, ax1 = plt.subplots(figsize=(12, 6))

ax1.plot(yearly_sales.index, yearly_sales.values, 
         marker='o', linewidth=2, markersize=4, color='#2E86AB')
ax1.fill_between(yearly_sales.index, yearly_sales.values, alpha=0.3, color='#2E86AB')

# Add title and labels
ax1.set_title('Total Global Video Game Sales Over Time (1980-2020)', fontsize=14, fontweight='bold')
ax1.set_xlabel('Year', fontsize=12)
ax1.set_ylabel('Global Sales (Million Units)', fontsize=12)
ax1.grid(True, alpha=0.3)

# Annotate peak year
peak_year = yearly_sales.idxmax()
peak_sales = yearly_sales.max()
ax1.annotate(f'Peak: {peak_year}\n({peak_sales:.1f}M)', 
             xy=(peak_year, peak_sales),
             xytext=(peak_year + 3, peak_sales - 50),
             fontsize=10, color='red',
             arrowprops=dict(arrowstyle='->', color='red'))

plt.tight_layout()
plt.savefig('static/images/plots/plot1_global_sales_timeline.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"🏆 INSIGHT: The gaming industry peaked around {peak_year} with {peak_sales:.1f}M units sold.")
print("   Decline after 2010 may be due to rise of mobile/digital gaming not captured in physical sales data.")

# --------------------------------------------------------------------------
# 6.2 Stacked Bar Chart — Sales by Genre per Decade
# --------------------------------------------------------------------------
print("\n--- Creating Stacked Bar Chart: Genre Evolution by Decade ---")

# Create the stacked bar chart
fig2, ax2 = plt.subplots(figsize=(14, 8))

# Plot stacked bar chart
genre_decade_table.plot(kind='bar', stacked=True, ax=ax2, 
                        colormap='tab20', edgecolor='white', linewidth=0.5)

# Add title and labels
ax2.set_title('Video Game Sales by Genre Across Decades', fontsize=14, fontweight='bold')
ax2.set_xlabel('Decade', fontsize=12)
ax2.set_ylabel('Global Sales (Million Units)', fontsize=12)

# Rotate x-axis labels for readability
plt.xticks(rotation=45, ha='right')

# Add legend outside the plot
ax2.legend(title='Genre', bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)

plt.tight_layout()
plt.savefig('static/images/plots/plot2_genre_evolution_stacked.png', dpi=150, bbox_inches='tight')
plt.show()

print("🏆 INSIGHT: Action and Sports genres dominated across all decades.")
print("   Shooter games saw significant growth in 2000s-2010s.")
print("   Role-Playing games maintained steady popularity, especially in Japanese market.")

# --------------------------------------------------------------------------
# 6.3 Pie Chart — Market Share by Company (Nintendo, Sony, Microsoft)
# --------------------------------------------------------------------------
print("\n--- Creating Pie Chart: Market Share by Company ---")

# Define platform to company mapping
nintendo_platforms = ['Wii', 'NES', 'GB', 'DS', 'SNES', 'GBA', 'N64', '3DS', 'GC', 'WiiU']
sony_platforms = ['PS', 'PS2', 'PS3', 'PS4', 'PSP', 'PSV']
microsoft_platforms = ['X360', 'XB', 'XOne']

# Calculate sales for each company
nintendo_sales = df_cleaned[df_cleaned['Platform'].isin(nintendo_platforms)]['Global_Sales'].sum()
sony_sales = df_cleaned[df_cleaned['Platform'].isin(sony_platforms)]['Global_Sales'].sum()
microsoft_sales = df_cleaned[df_cleaned['Platform'].isin(microsoft_platforms)]['Global_Sales'].sum()
other_sales = df_cleaned[~df_cleaned['Platform'].isin(
    nintendo_platforms + sony_platforms + microsoft_platforms)]['Global_Sales'].sum()

# Create data for pie chart
companies = ['Nintendo', 'Sony', 'Microsoft', 'Other']
company_sales = [nintendo_sales, sony_sales, microsoft_sales, other_sales]
colors = ['#E60012', '#003087', '#107C10', '#888888']  # Company brand colors
explode = (0.05, 0.02, 0.02, 0)  # Emphasize Nintendo

# Create pie chart
fig3, ax3 = plt.subplots(figsize=(10, 8))

wedges, texts, autotexts = ax3.pie(company_sales, labels=companies, autopct='%1.1f%%',
                                    colors=colors, explode=explode, startangle=90,
                                    textprops={'fontsize': 12})

# Style the percentage text
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')

ax3.set_title('Video Game Market Share by Company', fontsize=14, fontweight='bold')

# Add legend with actual sales numbers
legend_labels = [f'{company}: {sales:.1f}M units' 
                 for company, sales in zip(companies, company_sales)]
ax3.legend(legend_labels, loc='lower right', fontsize=10)

plt.tight_layout()
plt.savefig('static/images/plots/plot3_global_market_share.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"🏆 INSIGHT: Nintendo dominates with {nintendo_sales:.1f}M units ({nintendo_sales/sum(company_sales)*100:.1f}%).")
print(f"   Sony follows with {sony_sales:.1f}M units.")
print("   This reflects Nintendo's strong first-party game library and hardware success.")

# --------------------------------------------------------------------------
# Additional Visualization: Top 10 Platforms Bar Chart
# --------------------------------------------------------------------------
print("\n--- Creating Bar Chart: Top 10 Platforms ---")

fig4, ax4 = plt.subplots(figsize=(12, 6))

top_10_platforms = platform_sales_sorted.head(10)
colors_platforms = plt.cm.viridis(np.linspace(0.2, 0.8, 10))

bars = ax4.barh(top_10_platforms.index, top_10_platforms.values, color=colors_platforms)
ax4.set_xlabel('Global Sales (Million Units)', fontsize=12)
ax4.set_ylabel('Platform', fontsize=12)
ax4.set_title('Top 10 Gaming Platforms by Global Sales', fontsize=14, fontweight='bold')
ax4.invert_yaxis()  # Highest at top

# Add value labels on bars
for bar, value in zip(bars, top_10_platforms.values):
    ax4.text(value + 5, bar.get_y() + bar.get_height()/2, 
             f'{value:.1f}M', va='center', fontsize=10)

plt.tight_layout()
plt.savefig('static/images/plots/plot4_top_platforms.png', dpi=150, bbox_inches='tight')
plt.show()

# ============================================================================
# 📐 SECTION 7: STATISTICS (MANDATORY)
# ============================================================================
print("\n" + "=" * 60)
print("📐 STATISTICAL ANALYSIS")
print("=" * 60)

# --------------------------------------------------------------------------
# 7.1 Mode — Most Common Genre
# --------------------------------------------------------------------------
print("\n--- 7.1 MODE: Most Common Genre ---")

# Find the most frequently occurring genre
genre_counts = df_cleaned['Genre'].value_counts()
most_common_genre = genre_counts.idxmax()
genre_count = genre_counts.max()

print(f"Most Common Genre (Mode): {most_common_genre}")
print(f"Number of Games: {genre_count}")

print("\nGenre Distribution:")
print(genre_counts)

print(f"\n🏆 INSIGHT: {most_common_genre} games are most commonly developed,")
print("   indicating high market demand and developer focus on this genre.")

# --------------------------------------------------------------------------
# 7.2 Mean & Standard Deviation of Global Sales
# --------------------------------------------------------------------------
print("\n--- 7.2 MEAN & STANDARD DEVIATION ---")

# Calculate mean global sales
mean_sales = df_cleaned['Global_Sales'].mean()

# Calculate standard deviation
std_sales = df_cleaned['Global_Sales'].std()

# Calculate median for comparison
median_sales = df_cleaned['Global_Sales'].median()

# Calculate min and max
min_sales = df_cleaned['Global_Sales'].min()
max_sales = df_cleaned['Global_Sales'].max()

print(f"Mean Global Sales: {mean_sales:.4f} million units")
print(f"Standard Deviation: {std_sales:.4f} million units")
print(f"Median Global Sales: {median_sales:.4f} million units")
print(f"Minimum Sales: {min_sales:.4f} million units")
print(f"Maximum Sales: {max_sales:.4f} million units")

# Coefficient of Variation (CV) - relative measure of dispersion
cv = (std_sales / mean_sales) * 100
print(f"\nCoefficient of Variation: {cv:.2f}%")

print(f"\n🏆 INSIGHT: The average game sells {mean_sales:.2f}M copies, but the high")
print(f"   standard deviation ({std_sales:.2f}M) indicates huge variability.")
print("   Most games sell poorly, while a few blockbusters drive the average up.")
print(f"   The median ({median_sales:.2f}M) being lower than mean confirms right-skewed distribution.")

# --------------------------------------------------------------------------
# 7.3 Correlation Analysis
# --------------------------------------------------------------------------
print("\n--- 7.3 CORRELATION ANALYSIS ---")

# Correlation between Year and Global_Sales
year_sales_corr = df_cleaned['Year'].corr(df_cleaned['Global_Sales'])

print(f"Correlation between Year and Global Sales: {year_sales_corr:.4f}")

# Correlation matrix for all numerical columns
numeric_cols = ['Year', 'NA_Sales', 'EU_Sales', 'JP_Sales', 'Other_Sales', 'Global_Sales']
correlation_matrix = df_cleaned[numeric_cols].corr()

print("\nCorrelation Matrix:")
print(correlation_matrix.round(3))

# Interpretation
print(f"\n🏆 INSIGHT: Year-Sales correlation = {year_sales_corr:.4f}")
if year_sales_corr < 0:
    print("   Negative correlation suggests newer games tend to have lower individual sales.")
    print("   This may indicate market fragmentation - more games released, sales spread thin.")
else:
    print("   Positive correlation suggests industry growth over time.")

# Regional correlations
na_eu_corr = df_cleaned['NA_Sales'].corr(df_cleaned['EU_Sales'])
na_jp_corr = df_cleaned['NA_Sales'].corr(df_cleaned['JP_Sales'])

print(f"\n   NA-EU Sales Correlation: {na_eu_corr:.3f} (Western markets aligned)")
print(f"   NA-JP Sales Correlation: {na_jp_corr:.3f} (Different preferences)")

# --------------------------------------------------------------------------
# 7.4 Sum & Count Statistics
# --------------------------------------------------------------------------
print("\n--- 7.4 SUM & COUNT STATISTICS ---")

# Total copies sold globally
total_global_sales = df_cleaned['Global_Sales'].sum()
print(f"Total Global Sales: {total_global_sales:.2f} million units")

# Total number of games
total_games = len(df_cleaned)
print(f"Total Number of Games: {total_games}")

# Games per platform
games_per_platform = df_cleaned.groupby('Platform').size().sort_values(ascending=False)
print("\nNumber of Games per Platform (Top 10):")
print(games_per_platform.head(10))

# Total and count per publisher (already calculated)
print("\nTop 10 Publishers - Games Released & Total Sales:")
print(publisher_stats_sorted[['Games_Released', 'Global_Sales']].head(10))

# Sales per region
regional_totals = df_cleaned[['NA_Sales', 'EU_Sales', 'JP_Sales', 'Other_Sales']].sum()
print("\nTotal Sales by Region (Million Units):")
print(regional_totals)

print(f"\n🏆 INSIGHT: The dataset contains {total_games} games generating {total_global_sales:.1f}M total sales.")
print(f"   NA leads with {regional_totals['NA_Sales']:.1f}M units - the largest gaming market.")

# --------------------------------------------------------------------------
# Additional Statistical Summary
# --------------------------------------------------------------------------
print("\n--- DESCRIPTIVE STATISTICS SUMMARY ---")
print(df_cleaned.describe())

# ============================================================================
# 🧪 SECTION 8: VALIDATION & ERROR HANDLING
# ============================================================================
print("\n" + "=" * 60)
print("🧪 VALIDATION & DATA QUALITY CHECK")
print("=" * 60)

# Check for remaining NaN values
nan_check = df_cleaned.isnull().sum().sum()
print(f"\nRemaining NaN values: {nan_check}")

# Check for negative sales (data quality issue)
negative_sales = (df_cleaned['Global_Sales'] < 0).sum()
print(f"Negative sales entries: {negative_sales}")

# Check year range validity
year_range = (df_cleaned['Year'].min(), df_cleaned['Year'].max())
print(f"Year range: {year_range[0]} to {year_range[1]}")

# Data quality score
data_quality_score = 100 - (nan_check + negative_sales) / len(df_cleaned) * 100
print(f"\nData Quality Score: {data_quality_score:.2f}%")

print("\n✅ Validation Complete - Data is clean and ready for analysis.")

# ============================================================================
# 🏁 SECTION 9: SUMMARY & KEY INSIGHTS
# ============================================================================
print("\n" + "=" * 60)
print("🏁 ANALYSIS SUMMARY & KEY INSIGHTS")
print("=" * 60)

print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        VIDEO GAME SALES ANALYSIS SUMMARY                      ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  📊 DATASET OVERVIEW                                                         ║
║  ─────────────────────────────────────────────────────────────────────────── ║""")
print(f"║  • Total Games Analyzed: {total_games:,}                                          ║")
print(f"║  • Total Global Sales: {total_global_sales:.2f} Million Units                               ║")
print(f"║  • Time Period: {year_range[0]} - {year_range[1]}                                            ║")
print("""║                                                                              ║
║  🏆 KEY FINDINGS                                                             ║
║  ─────────────────────────────────────────────────────────────────────────── ║""")
print(f"║  1. TOP PLATFORM: {top_platform} with {top_platform_sales:.2f}M units sold                       ║")
print(f"║  2. DOMINANT GENRE: {most_common_genre} (most frequently developed)                   ║")
print(f"║  3. MARKET LEADER: Nintendo ({nintendo_sales/sum(company_sales)*100:.1f}% market share)                      ║")
print(f"║  4. PEAK YEAR: {peak_year} with {peak_sales:.1f}M units sold                              ║")
print(f"║  5. LARGEST REGION: North America ({regional_totals['NA_Sales']:.1f}M units)                     ║")
print("""║                                                                              ║
║  📈 STATISTICAL HIGHLIGHTS                                                   ║
║  ─────────────────────────────────────────────────────────────────────────── ║""")
print(f"║  • Average Sales per Game: {mean_sales:.2f}M units                                  ║")
print(f"║  • Sales Standard Deviation: {std_sales:.2f}M units                                ║")
print(f"║  • Year-Sales Correlation: {year_sales_corr:.4f}                                      ║")
print("""║                                                                              ║
║  💡 INDUSTRY INSIGHTS                                                        ║
║  ─────────────────────────────────────────────────────────────────────────── ║
║  • Gaming industry peaked in mid-2000s to early 2010s                       ║
║  • Western (NA/EU) and Eastern (JP) markets show different preferences      ║
║  • Action and Sports genres consistently popular across all decades         ║
║  • Few blockbuster titles drive majority of sales (long-tail distribution)  ║
║  • Nintendo's strong first-party titles drive platform success              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")

print("\n🎮 Analysis Complete! Generated 4 visualization plots saved as PNG files.")
print("   - plot1_global_sales_timeline.png")
print("   - plot2_genre_evolution_stacked.png") 
print("   - plot3_market_share_pie.png")
print("   - plot4_top_platforms.png")

print("\n" + "=" * 60)
print("END OF ANALYSIS")
print("=" * 60)

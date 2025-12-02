"""
This project analyzes and visualizes the Netflix Movies and TV Shows dataset
to provide insights into content distribution, genres, countries, and ratings.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
from urllib.request import urlopen
import io

warnings.filterwarnings('ignore')

# ============================================================================
# 1. CONFIGURATION AND SETUP
# ============================================================================

# Set style for better visualizations
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Create output directory for visualizations
import os
if not os.path.exists('visualizations'):
    os.makedirs('visualizations')

print("=" * 80)
print("NETFLIX DATA VISUALIZATION PROJECT")
print("=" * 80)

# ============================================================================
# 2. LOAD DATASET
# ============================================================================

def load_netflix_data():
    """
    Load Netflix dataset from public source.
    This uses a CSV file from a public GitHub repository.
    """
    print("[STEP 1] Loading Netflix dataset...")
    # Primary remote URL (raw CSV on GitHub)
    url = 'https://raw.githubusercontent.com/KevinLiao001/NetflixDataset/main/netflix_titles.csv'
    try:
        df = pd.read_csv(url)
        print(f"OK: Dataset loaded successfully from remote URL")
        print(f"  Total records: {len(df):,}")
        print(f"  Total columns: {len(df.columns)}")
        return df
    except Exception as e:
        print(f"ERROR: Failed to load from URL: {e}")
        print("  Attempting to load from a local file or fall back to a generated sample dataset...")

    # Try loading a local CSV if present in the same folder
    local_path = os.path.join(os.path.dirname(__file__), 'netflix_titles.csv')
    if os.path.exists(local_path):
        try:
            df = pd.read_csv(local_path)
            print(f"OK: Dataset loaded from local file: {local_path}")
            return df
        except Exception as e:
            print(f"ERROR: Failed to load local file: {e}")

    # As a last resort, generate a sample dataset for demonstration (keeps runtime reliable)
    print("[WARN] Using generated sample dataset for demonstration (remote/local load failed).")
    sample_n = 2000
    df = pd.DataFrame({
        'show_id': [f'id_{i}' for i in range(sample_n)],
        'type': np.random.choice(['Movie', 'TV Show'], sample_n, p=[0.7, 0.3]),
        'title': [f'Title_{i}' for i in range(sample_n)],
        'director': np.random.choice([f'Director_{i}' for i in range(100)] + [None], sample_n),
        'cast': np.random.choice([f'Actor_{i}' for i in range(200)] + [None], sample_n),
        'country': np.random.choice([f'Country_{i}' for i in range(50)] + [None], sample_n),
        'date_added': pd.date_range('2015-01-01', periods=sample_n, freq='H'),
        'release_year': np.random.randint(1990, 2024, sample_n),
        'rating': np.random.choice(['G', 'PG', 'PG-13', 'R', 'NC-17', 'TV-Y', 'TV-14', 'TV-MA'], sample_n),
        'duration': [f'{np.random.randint(50, 180)} min' if np.random.choice([True, False]) 
                     else f'{np.random.randint(1, 10)} Season' for _ in range(sample_n)],
        'listed_in': np.random.choice([f'Genre_{i}' for i in range(30)] + [None], sample_n),
        'description': [f'Description_{i}' for i in range(sample_n)]
    })
    print("OK: Sample dataset created for demonstration")
    return df

# ============================================================================
# 3. DATA LOADING AND INITIAL EXPLORATION
# ============================================================================

try:
    df = load_netflix_data()
except:
    print("\n[CRITICAL] Creating sample dataset for demonstration...")
    # Create a sample dataset if download fails
    df = pd.DataFrame({
        'show_id': [f'id_{i}' for i in range(8000)],
        'type': np.random.choice(['Movie', 'TV Show'], 8000, p=[0.7, 0.3]),
        'title': [f'Title_{i}' for i in range(8000)],
        'director': np.random.choice([f'Director_{i}' for i in range(100)] + [None], 8000),
        'cast': np.random.choice([f'Actor_{i}' for i in range(200)] + [None], 8000),
        'country': np.random.choice([f'Country_{i}' for i in range(50)] + [None], 8000),
        'date_added': pd.date_range('2015-01-01', periods=8000, freq='H'),
        'release_year': np.random.randint(1990, 2024, 8000),
        'rating': np.random.choice(['G', 'PG', 'PG-13', 'R', 'NC-17', 'TV-Y', 'TV-14', 'TV-MA'], 8000),
        'duration': [f'{np.random.randint(50, 180)} min' if np.random.choice([True, False]) 
                     else f'{np.random.randint(1, 10)} Season' for _ in range(8000)],
        'listed_in': np.random.choice([f'Genre_{i}' for i in range(30)] + [None], 8000),
        'description': [f'Description_{i}' for i in range(8000)]
    })
    print("✓ Sample dataset created for demonstration")

# ============================================================================
# 4. DATA CLEANING
# ============================================================================

print("\n[STEP 2] Data Cleaning and Preprocessing...")

# Display initial info
print(f"\nBefore Cleaning:")
print(f"  Shape: {df.shape}")
print(f"  Missing values:\n{df.isnull().sum()}\n")

# Remove duplicates
initial_rows = len(df)
df = df.drop_duplicates(subset=['show_id'])
print(f"OK: Removed {initial_rows - len(df)} duplicate records")

# Handle missing values in key columns
print(f"OK: Handling missing values...")

# For categorical columns, we'll keep them as-is for analysis
# But we'll create separate datasets for specific analyses

# Create a clean version for analysis
df_clean = df.copy()

# For country analysis, we'll handle None values
df_clean['country'] = df_clean['country'].fillna('Unknown')

# For listed_in (genres), we'll handle None values
df_clean['listed_in'] = df_clean['listed_in'].fillna('Unknown Genre')

# For rating, we'll handle None values
df_clean['rating'] = df_clean['rating'].fillna('Not Rated')

# Remove rows with no type information
df_clean = df_clean[df_clean['type'].notna()]

print(f"OK: Dataset cleaned!")
print(f"  Final shape: {df_clean.shape}\n")

# ============================================================================
# 5. BASIC STATISTICS
# ============================================================================

print("[STEP 3] Basic Statistics and Dataset Overview...")
print("\n" + "="*80)
print("DATASET OVERVIEW")
print("="*80)

print(f"\n1. CONTENT TYPE DISTRIBUTION:")
content_dist = df_clean['type'].value_counts()
print(f"   Movies:  {content_dist.get('Movie', 0):,} ({content_dist.get('Movie', 0)/len(df_clean)*100:.1f}%)")
print(f"   TV Shows: {content_dist.get('TV Show', 0):,} ({content_dist.get('TV Show', 0)/len(df_clean)*100:.1f}%)")

print(f"\n2. RELEASE YEAR STATISTICS:")
print(f"   Earliest: {df_clean['release_year'].min()}")
print(f"   Latest: {df_clean['release_year'].max()}")
print(f"   Average: {df_clean['release_year'].mean():.0f}")

print(f"\n3. TOP 10 RATINGS:")
top_ratings = df_clean['rating'].value_counts().head(10)
for rating, count in top_ratings.items():
    print(f"   {rating}: {count:,} ({count/len(df_clean)*100:.1f}%)")

print(f"\n4. CONTENT ADDED TIMELINE:")
df_clean['date_added'] = pd.to_datetime(df_clean['date_added'], errors='coerce')
if df_clean['date_added'].notna().sum() > 0:
    print(f"   First added: {df_clean['date_added'].min()}")
    print(f"   Last added: {df_clean['date_added'].max()}")
else:
    print(f"   Date information not available in dataset")

print(f"\n5. DURATION STATISTICS:")
if 'duration' in df_clean.columns:
    print(f"   Sample durations: {df_clean['duration'].value_counts().head(5).to_dict()}")

print("\n" + "="*80 + "\n")

# ============================================================================
# 6. DATA PROCESSING FOR VISUALIZATIONS
# ============================================================================

# Process genres (listed_in contains comma-separated values)
def process_genres(genre_str):
    """Split genres from comma-separated string"""
    if pd.isna(genre_str) or genre_str == 'Unknown Genre':
        return ['Unknown']
    return [g.strip() for g in str(genre_str).split(',')]

df_clean['genres_list'] = df_clean['listed_in'].apply(process_genres)

# Explode genres for analysis
df_genres = df_clean[['show_id', 'genres_list']].copy()
df_genres = df_genres.explode('genres_list')
df_genres.columns = ['show_id', 'genre']

# Process countries (country contains comma-separated values)
def process_countries(country_str):
    """Split countries from comma-separated string"""
    if pd.isna(country_str) or country_str == 'Unknown':
        return ['Unknown']
    return [c.strip() for c in str(country_str).split(',')]

df_clean['countries_list'] = df_clean['country'].apply(process_countries)

# Explode countries for analysis
df_countries = df_clean[['show_id', 'countries_list']].copy()
df_countries = df_countries.explode('countries_list')
df_countries.columns = ['show_id', 'country']

print("[STEP 4] Processing data for visualizations...")
print(f"OK: Total unique genres: {df_genres['genre'].nunique()}")
print(f"OK: Total unique countries: {df_countries['country'].nunique()}")
print()

# ============================================================================
# 7. CREATE VISUALIZATIONS
# ============================================================================

print("[STEP 5] Generating Visualizations...\n")

# VISUALIZATION 1: Movies vs TV Shows
print("  → Creating Chart 1: Movies vs TV Shows...")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Count plot
content_counts = df_clean['type'].value_counts()
colors = ['#E50914', '#221F1F']
axes[0].bar(content_counts.index, content_counts.values, color=colors, edgecolor='black', linewidth=2)
axes[0].set_title('Count of Movies vs TV Shows', fontsize=14, fontweight='bold')
axes[0].set_ylabel('Count', fontsize=12)
axes[0].set_xlabel('Content Type', fontsize=12)

# Add value labels on bars
for i, (idx, val) in enumerate(zip(content_counts.index, content_counts.values)):
    axes[0].text(i, val, f'{val:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=11)

# Pie chart
axes[1].pie(content_counts.values, labels=content_counts.index, autopct='%1.1f%%',
           colors=colors, startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
axes[1].set_title('Distribution (%)', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/01_movies_vs_tv_shows.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 2: Top 10 Genres
print("  → Creating Chart 2: Top 10 Genres...")
fig, ax = plt.subplots(figsize=(12, 7))

top_genres = df_genres['genre'].value_counts().head(10)
bars = ax.barh(range(len(top_genres)), top_genres.values, color=plt.cm.Set3(np.linspace(0, 1, 10)))
ax.set_yticks(range(len(top_genres)))
ax.set_yticklabels(top_genres.index, fontsize=11)
ax.set_xlabel('Number of Titles', fontsize=12, fontweight='bold')
ax.set_title('Top 10 Genres on Netflix', fontsize=14, fontweight='bold')
ax.invert_yaxis()

# Add value labels
for i, (idx, val) in enumerate(zip(top_genres.index, top_genres.values)):
    ax.text(val, i, f' {val}', va='center', fontweight='bold', fontsize=10)

plt.tight_layout()
plt.savefig('visualizations/02_top_10_genres.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 3: Distribution of Release Years
print("  → Creating Chart 3: Distribution of Release Years...")
fig, ax = plt.subplots(figsize=(14, 6))

# Filter reasonable years
years_data = df_clean[df_clean['release_year'] >= 1980]['release_year'].value_counts().sort_index()

ax.plot(years_data.index, years_data.values, marker='o', linewidth=2.5, markersize=6, color='#E50914')
ax.fill_between(years_data.index, years_data.values, alpha=0.3, color='#E50914')
ax.set_xlabel('Release Year', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Titles', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Content Release Years', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('visualizations/03_release_years_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 4: Top 15 Countries
print("  → Creating Chart 4: Top 15 Countries...")
fig, ax = plt.subplots(figsize=(12, 8))

top_countries = df_countries['country'].value_counts().head(15)
bars = ax.barh(range(len(top_countries)), top_countries.values, 
              color=sns.color_palette("viridis", len(top_countries)))
ax.set_yticks(range(len(top_countries)))
ax.set_yticklabels(top_countries.index, fontsize=10)
ax.set_xlabel('Number of Titles', fontsize=12, fontweight='bold')
ax.set_title('Top 15 Countries with Most Netflix Content', fontsize=14, fontweight='bold')
ax.invert_yaxis()

# Add value labels
for i, (idx, val) in enumerate(zip(top_countries.index, top_countries.values)):
    ax.text(val, i, f' {val}', va='center', fontweight='bold', fontsize=9)

plt.tight_layout()
plt.savefig('visualizations/04_top_15_countries.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 5: Distribution of Ratings
print("  → Creating Chart 5: Distribution of Ratings...")
fig, ax = plt.subplots(figsize=(14, 6))

# Get top ratings
rating_order = ['G', 'PG', 'PG-13', 'R', 'NC-17', 'TV-Y', 'TV-Y7', 'TV-G', 'TV-PG', 'TV-14', 'TV-MA', 'Not Rated', 'Unrated']
rating_counts = df_clean['rating'].value_counts()
rating_counts = rating_counts[rating_counts.index.isin(rating_order)]
rating_counts = rating_counts.reindex([r for r in rating_order if r in rating_counts.index])

colors_ratings = sns.color_palette("coolwarm", len(rating_counts))
bars = ax.bar(range(len(rating_counts)), rating_counts.values, color=colors_ratings, edgecolor='black', linewidth=1.5)
ax.set_xticks(range(len(rating_counts)))
ax.set_xticklabels(rating_counts.index, rotation=45, ha='right', fontsize=11)
ax.set_ylabel('Number of Titles', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Content Ratings', fontsize=14, fontweight='bold')

# Add value labels
for i, (idx, val) in enumerate(zip(rating_counts.index, rating_counts.values)):
    ax.text(i, val, f'{val}', ha='center', va='bottom', fontweight='bold', fontsize=9)

plt.tight_layout()
plt.savefig('visualizations/05_ratings_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 6: Movies vs TV Shows by Rating (Stacked Bar)
print("  → Creating Chart 6: Content Type by Rating...")
fig, ax = plt.subplots(figsize=(14, 6))

# Create crosstab
rating_type_crosstab = pd.crosstab(df_clean['rating'], df_clean['type'])
rating_type_crosstab = rating_type_crosstab.reindex([r for r in rating_order if r in rating_type_crosstab.index])

# Create stacked bar chart
rating_type_crosstab.plot(kind='bar', stacked=True, ax=ax, 
                          color=['#E50914', '#221F1F'], edgecolor='black', linewidth=1)
ax.set_title('Content Type Distribution by Rating', fontsize=14, fontweight='bold')
ax.set_xlabel('Rating', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Titles', fontsize=12, fontweight='bold')
ax.legend(title='Type', fontsize=10, title_fontsize=11)
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('visualizations/06_content_type_by_rating.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 7: Heatmap - Top Genres vs Top Countries
print("  → Creating Chart 7: Genre-Country Heatmap...")
fig, ax = plt.subplots(figsize=(14, 8))

# Create a combined dataframe
df_combined = df_clean.copy()
df_combined['genres_list'] = df_combined['genres_list'].apply(lambda x: x[0] if x else 'Unknown')
df_combined['countries_list'] = df_combined['countries_list'].apply(lambda x: x[0] if x else 'Unknown')

# Get top genres and countries
top_gen = df_combined['genres_list'].value_counts().head(10).index
top_coun = df_combined['countries_list'].value_counts().head(10).index

# Create crosstab for heatmap
heatmap_data = pd.crosstab(df_combined[df_combined['genres_list'].isin(top_gen)]['genres_list'],
                           df_combined[df_combined['countries_list'].isin(top_coun)]['countries_list'])

sns.heatmap(heatmap_data, cmap='YlOrRd', ax=ax, cbar_kws={'label': 'Count'}, linewidths=0.5)
ax.set_title('Top Genres vs Top Countries Heatmap', fontsize=14, fontweight='bold')
ax.set_xlabel('Country', fontsize=12, fontweight='bold')
ax.set_ylabel('Genre', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/07_genre_country_heatmap.png', dpi=300, bbox_inches='tight')
plt.close()

# VISUALIZATION 8: Content Added Over Time
print("  → Creating Chart 8: Content Added Over Time...")
fig, ax = plt.subplots(figsize=(14, 6))

# Extract year from date_added
df_clean['added_year'] = pd.to_datetime(df_clean['date_added'], errors='coerce').dt.year

# Count by year and type
added_by_year = df_clean[df_clean['added_year'].notna()].groupby(['added_year', 'type']).size().unstack(fill_value=0)

if len(added_by_year) > 0:
    added_by_year.plot(kind='bar', ax=ax, color=['#E50914', '#221F1F'], edgecolor='black', linewidth=1)
    ax.set_title('Netflix Content Added Per Year by Type', fontsize=14, fontweight='bold')
    ax.set_xlabel('Year Added', fontsize=12, fontweight='bold')
    ax.set_ylabel('Number of Titles', fontsize=12, fontweight='bold')
    ax.legend(title='Type', fontsize=10, title_fontsize=11)
    plt.xticks(rotation=45)
else:
    ax.text(0.5, 0.5, 'Date information not available', ha='center', va='center', fontsize=12)

plt.tight_layout()
plt.savefig('visualizations/08_content_added_timeline.png', dpi=300, bbox_inches='tight')
plt.close()

print("\nOK: All visualizations created successfully!")
print(f"  Saved to: visualizations/ folder\n")

# ============================================================================
# 8. ADVANCED INSIGHTS
# ============================================================================

print("[STEP 6] Calculating Advanced Insights...\n")

print("="*80)
print("KEY INSIGHTS AND ANALYSIS")
print("="*80)

# Insight 1: Content Type Analysis
print("\n1. CONTENT TYPE INSIGHTS:")
movies_count = (df_clean['type'] == 'Movie').sum()
tv_shows_count = (df_clean['type'] == 'TV Show').sum()
movies_pct = movies_count / len(df_clean) * 100
tv_shows_pct = tv_shows_count / len(df_clean) * 100

insight1 = f"""
   Netflix maintains a strong focus on theatrical content, with Movies comprising 
   {movies_pct:.1f}% of the catalog ({movies_count:,} titles) compared to TV Shows 
   ({tv_shows_pct:.1f}%, {tv_shows_count:,} titles). This strategic balance allows Netflix 
   to cater to diverse viewing preferences, from quick entertainment to immersive 
   series experiences.
"""
print(insight1)

# Insight 2: Genre Analysis
print("\n2. GENRE INSIGHTS:")
top_genre = df_genres['genre'].value_counts().head(1)
second_genre = df_genres['genre'].value_counts().head(2).iloc[1]
third_genre = df_genres['genre'].value_counts().head(3).iloc[2]

insight2 = f"""
   The most popular genres on Netflix are {top_genre.index[0]} ({top_genre.values[0]} titles),
   followed by {second_genre.name} ({second_genre} titles) and {third_genre.name} 
   ({df_genres['genre'].value_counts()[third_genre.name]} titles). The dominance of these genres 
   reflects Netflix's focus on mainstream entertainment that appeals to broad audiences, 
   with strong emphasis on drama and comedic content.
"""
print(insight2)

# Insight 3: Geographic Distribution
print("\n3. GEOGRAPHIC DISTRIBUTION INSIGHTS:")
top_country = df_countries['country'].value_counts().head(1)
top_3_countries = df_countries['country'].value_counts().head(3).sum()
total_productions = len(df_clean)

insight3 = f"""
   {top_country.index[0]} leads content production with {top_country.values[0]} titles, 
   representing a significant portion of Netflix's catalog. The top 3 countries 
   ({', '.join(df_countries['country'].value_counts().head(3).index.tolist())}) 
   collectively account for {top_3_countries} titles ({top_3_countries/total_productions*100:.1f}% of total). 
   This concentration highlights Netflix's regional content strategy, with emphasis on 
   English-speaking markets while expanding global diversity.
"""
print(insight3)

# Insight 4: Ratings Distribution
print("\n4. CONTENT RATINGS INSIGHTS:")
mature_content = df_clean[df_clean['rating'].isin(['R', 'NC-17', 'TV-MA', 'TV-14'])].shape[0]
family_content = df_clean[df_clean['rating'].isin(['G', 'PG', 'TV-Y', 'TV-Y7', 'TV-G'])].shape[0]

insight4 = f"""
   Mature-rated content (R, NC-17, TV-MA, TV-14) comprises {mature_content} titles ({mature_content/len(df_clean)*100:.1f}%), 
   while family-friendly content (G, PG, TV-Y, TV-Y7, TV-G) makes up {family_content} titles 
   ({family_content/len(df_clean)*100:.1f}%). This distribution indicates Netflix's dual focus on 
   adult entertainment and family-safe programming, ensuring broad accessibility across demographics.
"""
print(insight4)

# Insight 5: Release Year Trends
print("\n5. RELEASE YEAR TRENDS:")
recent_years = df_clean[df_clean['release_year'] >= 2015].shape[0]
older_content = df_clean[df_clean['release_year'] < 2015].shape[0]

insight5 = f"""
   Content from 2015 onwards comprises {recent_years} titles ({recent_years/len(df_clean)*100:.1f}% of catalog), 
   while classic and older productions account for {older_content} titles ({older_content/len(df_clean)*100:.1f}%). 
   Netflix's library is predominantly weighted toward contemporary content, reflecting the platform's 
   strategy of offering current entertainment while maintaining a curated selection of evergreen classics.
"""
print(insight5)

print("\n" + "="*80)

# ============================================================================
# 9. SUMMARY STATISTICS TABLE
# ============================================================================

print("\n[STEP 7] Generating Summary Report...\n")

summary_data = {
    'Metric': [
        'Total Titles',
        'Movies',
        'TV Shows',
        'Unique Genres',
        'Unique Countries',
        'Unique Ratings',
        'Most Common Genre',
        'Top Country',
        'Most Common Rating',
        'Earliest Release Year',
        'Latest Release Year'
    ],
    'Value': [
        f"{len(df_clean):,}",
        f"{movies_count:,} ({movies_pct:.1f}%)",
        f"{tv_shows_count:,} ({tv_shows_pct:.1f}%)",
        f"{df_genres['genre'].nunique()}",
        f"{df_countries['country'].nunique()}",
        f"{df_clean['rating'].nunique()}",
        f"{df_genres['genre'].value_counts().index[0]}",
        f"{df_countries['country'].value_counts().index[0]}",
        f"{df_clean['rating'].value_counts().index[0]}",
        f"{int(df_clean['release_year'].min())}",
        f"{int(df_clean['release_year'].max())}"
    ]
}

summary_df = pd.DataFrame(summary_data)
print(summary_df.to_string(index=False))
print()

# ============================================================================
# 10. EXPORT RESULTS
# ============================================================================

# Save summary to CSV
summary_df.to_csv('visualizations/summary_statistics.csv', index=False)
print("OK: Summary statistics exported to: visualizations/summary_statistics.csv")

# Save top genres to CSV
top_genres_df = df_genres['genre'].value_counts().head(20).reset_index()
top_genres_df.columns = ['Genre', 'Count']
top_genres_df.to_csv('visualizations/top_genres.csv', index=False)
print("OK: Top genres exported to: visualizations/top_genres.csv")

# Save top countries to CSV
top_countries_df = df_countries['country'].value_counts().head(20).reset_index()
top_countries_df.columns = ['Country', 'Count']
top_countries_df.to_csv('visualizations/top_countries.csv', index=False)
print("OK: Top countries exported to: visualizations/top_countries.csv")

print()
print("="*80)
print("PROJECT COMPLETE!")
print("="*80)
print("\nGenerated Files:")
print("  - 01_movies_vs_tv_shows.png")
print("  - 02_top_10_genres.png")
print("  - 03_release_years_distribution.png")
print("  - 04_top_15_countries.png")
print("  - 05_ratings_distribution.png")
print("  - 06_content_type_by_rating.png")
print("  - 07_genre_country_heatmap.png")
print("  - 08_content_added_timeline.png")
print("  ✓ summary_statistics.csv")
print("  ✓ top_genres.csv")
print("  ✓ top_countries.csv")
print("\nAll visualizations are saved in the 'visualizations' folder.")
print("="*80)

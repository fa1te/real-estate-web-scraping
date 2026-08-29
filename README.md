# Real Estate Web Scraping & Analysis (Prague)

## Overview
This is a data analytics portfolio project that scrapes rental apartment listings in Prague from `sreality.cz`, cleans the data, and performs exploratory data analysis (EDA) to uncover market insights.

**Note on Data:** This project represents a single snapshot in time. The scraping gathers current data available on the given day and is not intended to be a continuous time-series tracker.

## How It Works

### 1. Data Collection (`code/main.py`)
The scraper uses `requests` and `BeautifulSoup` to parse server-side rendered HTML from the target website. It collects:
- Apartment URL (acting as a unique ID)
- Title (which contains layout and area information)
- Address (which contains the district)
- Price

*Note: CSS classes on the site are generated hashes (like `css-mjaqjc`), so the scraper relies on more stable structural anchors such as `href` values containing `/detail/`.*

### 2. Data Cleaning
The scraped data goes through a cleaning pipeline that extracts structured features:
- **Price (`price_czk`)**: Non-numeric characters are removed; parsed with `pd.to_numeric(..., errors='coerce')` so a listing with a non-numeric price (e.g. "Dohodou" — negotiable) doesn't crash the whole run.
- **Area (`area_m2`)**: Extracted from the title, same defensive parsing.
- **Layout (`layout`)**: Extracted using regex (e.g., "2+kk"). Specifically targets the exact phrase `bytu pokoje` for single rooms, rather than a looser match, to avoid misclassifying ordinary multi-room apartments described as "N pokojů".
- **District (`district`)**: Extracted from the address string. Addresses without a specific district are labeled `Praha (unspecified)` rather than dropped.

**Methodology Decisions:**
1. **Comparable Layouts**: Rooms (`pokoj`) and massive apartments (`6+`) are explicitly excluded from price per square meter comparisons, as they heavily skew the metrics and are not directly comparable to standard apartments.
2. **Reliable Medians**: When comparing districts, only districts with at least 3 listings (`count >= 3`) are included to ensure statistical reliability.
3. **Value Score**: A metric defined as `price_per_m2 / district_median` is used to identify undervalued listings compared to their local neighborhood baseline.

## Findings & Visualizations

### Most Expensive Districts
Districts were ranked by their median price per m² (only districts with 3 or more listings are included):

| District | Median Kč/m²/month | Listings |
|---|---|---|
| Staré Město (Old Town) | 712 | 6 |
| Karlín | 632 | 7 |
| Vinohrady | 613 | 24 |
| Holešovice | 545 | 9 |
| Nové Město | 537 | 15 |

The cheapest districts — Stodůlky, Řepy, Břevnov — all fall in the 290–355 Kč/m² range, consistent with being residential/outer districts further from the center.

![Top Districts](assets/top_districts_price.png)

### Pricing by Layout
A comparison of the price per m² across different apartment layouts. Smaller apartments (like `1+kk`) tend to have the *highest* price per m² of any layout — higher even than larger 2- and 3-room flats. This makes sense once fixed costs are factored in: a kitchen and bathroom take up roughly the same space in a tiny studio as in a much larger apartment, so the "usable" area per m² is lower, pushing the per-m² price up.

![Layout Pricing](assets/layout_pricing_boxplot.png)

### Price vs. Area
The relationship between total apartment area and rental price shows a clear positive trend, with the spread widening for larger apartments — size alone predicts price well for small flats, less so for larger ones, where location and finish quality likely matter more.

![Price vs Area](assets/price_vs_area_scatter.png)

### Underpriced Listings
Using the `value_score` metric, several listings stood out as priced 35–40% below their district's typical rate — genuine candidates in Karlín, Vysočany, and Žižkov.

## Known Limitations and Anomalies
- **Time Snapshot**: Data represents a single scraping session, not a historical trend.
- **Excluded Districts**: Some very small or highly specific districts (with 1-2 listings) were excluded from district comparisons.
- **Data Anomalies**: There is a known anomaly in the dataset — an apartment in Vinohrady spanning 219 m² with a surprisingly low price (43,004 CZK). It was left in the dataset but flagged in analysis as requiring manual verification rather than being treated as a legitimate "deal".

## How to Run the Project

1. Clone the repository.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the scraper (this will generate `data/rentals.csv` and `data/rentals_clean.csv`):
   ```bash
   python code/main.py
   ```
5. Explore the data analysis:
   Open `notebooks/analysis.ipynb` in Jupyter Notebook, VS Code, or your preferred IDE to view the full EDA process.

## Stack

Python, requests, BeautifulSoup, pandas, matplotlib, seaborn
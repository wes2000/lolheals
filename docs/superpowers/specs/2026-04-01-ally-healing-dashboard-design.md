# LoL Ally Healing Dashboard — Design Spec

## Overview

A static data analysis site that ranks League of Legends champions by average **ally healing** (`totalHealsOnTeammates`) per game. Data is sourced from Kaggle match datasets and Lolalytics scraping, pre-computed into JSON files, and rendered as a single-page dashboard with a bar chart and sortable table.

**Key distinction:** We track only `totalHealsOnTeammates` (healing done to allies), never `totalHeal` (which includes self-healing). These are separate stats and must not be conflated.

## Data Sources

### Kaggle Match Datasets
- Downloadable CSV datasets containing match-level participant stats from NA ranked games.
- Fields used: `totalHealsOnTeammates`, champion ID, patch version, rank tier.
- Provides historical depth across older patches.

### Lolalytics Scraping
- Undocumented API endpoints on Lolalytics that return aggregate champion stats.
- Provides current-patch and recent-patch data across hundreds of thousands of matches.
- Fragile — endpoints may change without notice.

### Data Dragon CDN (Static Assets Only)
- Champion icons and metadata (names, IDs) from Riot's free public CDN.
- No API key required.

## Data Pipeline

Three Python scripts that produce static JSON files.

### `scripts/fetch_kaggle.py`
- Reads Kaggle match CSV files from a local directory.
- Extracts `totalHealsOnTeammates` per participant (ignores `totalHeal`).
- Groups by champion, patch version, and rank tier.
- Computes: mean ally healing per game, game count (sample size).
- Outputs JSON files to `data/kaggle/` keyed by patch.

### `scripts/fetch_lolalytics.py`
- Hits Lolalytics champion stats API endpoints.
- Extracts ally healing aggregate stats per champion, per rank tier, per patch.
- Outputs JSON files to `data/lolalytics/` keyed by patch.

### `scripts/merge_data.py`
- Merges Kaggle and Lolalytics data, tagging each record with its source.
- **Merge priority:** When both sources cover the same champion/patch/rank, prefer the source with the larger `gamesAnalyzed` sample size. Tag with that source.
- Validates data: positive numbers, rejects `avgAllyHealing` values above 50,000 (sanity ceiling).
- Outputs final JSON files to `data/merged/` that the frontend consumes.
- Generates `data/merged/index.json` — a manifest listing available patches and rank tiers.

### Merged JSON Format

Per patch/rank combination (e.g. `14.10_all.json`):

```json
{
  "patch": "14.10",
  "rank": "all",
  "lastUpdated": "2026-04-01T12:00:00Z",
  "champions": [
    {
      "name": "Soraka",
      "championId": 16,
      "avgAllyHealing": 12450,
      "gamesAnalyzed": 34200,
      "source": "lolalytics"
    }
  ]
}
```

### `data/merged/index.json`

```json
{
  "patches": ["14.10", "14.9", "14.8"],
  "ranks": ["all", "iron", "bronze", "silver", "gold", "platinum", "emerald", "diamond", "master", "grandmaster", "challenger"],
  "defaultPatch": "14.10",
  "defaultRank": "all"
}
```

## Frontend Architecture

### Tech Stack
- Vanilla HTML, CSS, JavaScript (no framework).
- Chart.js for the bar chart.
- CSS custom properties for all theme values.
- Styling per CLAUDE.md: dark navy backgrounds, gold borders, teal accents, frosted glass panels, sharp animations (150-250ms).

### File Structure

```
index.html
css/style.css          — all styling, CSS custom properties for theme
js/app.js              — data loading, filter logic, table rendering
js/chart.js            — Chart.js bar chart setup and updates
data/merged/           — JSON files the frontend reads
data/kaggle/           — intermediate Kaggle JSON
data/lolalytics/       — intermediate Lolalytics JSON
scripts/               — Python data pipeline
```

### Page Layout

Single page with three sections:

**Header**
- Site title.
- Two dropdown filters: Patch version, Rank tier.
- Populated from `index.json` on load.

**Bar Chart**
- Horizontal bar chart (Chart.js).
- Shows top 20 champions by average ally healing per game.
- Bars colored with teal accent (`#0AC8B9`), gold highlights on hover.
- Champion icons next to each bar (from Data Dragon CDN). Note: requires custom Chart.js plugin or absolute-positioned `<img>` elements — not built-in to Chart.js labels. **Deferred to v2** — v1 uses text labels only.
- Y-axis: champion names. X-axis: average ally healing.

**Ranking Table**
- Full sortable table of all champions.
- Columns: Rank (#), Champion (icon + name), Avg Ally Healing, Games Analyzed, Data Source.
- Default sort: highest ally healing first.
- Click column headers to re-sort (ascending/descending toggle).
- Zebra striping with hover highlights.
- Numbers formatted with commas, tabular/monospace figures.

### Data Flow

1. **Page load:** Fetch `data/merged/index.json`, default to latest patch + "all ranks".
2. **Load data:** Fetch the corresponding JSON file (e.g. `14.10_all.json`).
3. **Render:** Populate bar chart (top 20) and full table simultaneously.
4. **Filter change:** Fetch new JSON file, show skeleton loading states, re-render chart and table.
5. **Table sort:** Client-side only, data already in memory. Arrow icon on active sort column.

## Error Handling

### Low Sample Size
- Champions with fewer than 50 games analyzed: show the row but dim it with a "low sample size" indicator.

### Missing Data
- If a patch/rank combo JSON doesn't exist, show inline message: "Data unavailable for this patch/rank combination."
- Existing JSON files are never overwritten on scraping failure — the site always has last-known-good data.

### Scraping Failures
- `fetch_lolalytics.py` logs errors and skips on failure. Existing files remain untouched.

### Asset Failures
- Champion icons fall back to a generic placeholder if Data Dragon CDN fails.

### Data Validation
- Merge script rejects values that are negative or unreasonably large.
- `gamesAnalyzed` shown per champion so users can judge reliability.
- `lastUpdated` timestamp displayed in the page footer.

## Accessibility

Per CLAUDE.md requirements:
- Minimum 4.5:1 contrast ratio for all text (gold on dark navy meets this).
- All interactive elements (dropdowns, sortable column headers) must have visible focus states with gold/teal outline.
- Color is never the only way to convey information — low sample size uses both dimmed color AND a text label/icon.
- Table is navigable via keyboard (Tab through headers, Enter to sort).

## Scope Boundaries (v1)

**In scope:**
- Single-page champion ranking by ally healing.
- Kaggle + Lolalytics data sources.
- Patch and rank tier filters.
- Horizontal bar chart + sortable table.
- LoL-themed dark UI per CLAUDE.md.

**Out of scope:**
- User accounts or login.
- Per-player match lookup.
- Real-time data (refresh by re-running scripts).
- Champion detail pages.
- Stats other than ally healing.
- Riot API crawler.
- Backend server.

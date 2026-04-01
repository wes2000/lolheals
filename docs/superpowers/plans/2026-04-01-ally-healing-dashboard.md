# LoL Ally Healing Dashboard — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a static single-page dashboard that ranks League of Legends champions by average ally healing per game, sourced from Kaggle datasets and Lolalytics scraping.

**Architecture:** Python data pipeline scripts produce static JSON files. Vanilla HTML/CSS/JS frontend consumes the JSON and renders a horizontal bar chart (Chart.js) + sortable ranking table. No backend server — everything is pre-computed static files.

**Tech Stack:** Python 3 (pandas, requests), vanilla HTML/CSS/JS, Chart.js (CDN), Data Dragon CDN for champion icons.

**Spec:** `docs/superpowers/specs/2026-04-01-ally-healing-dashboard-design.md`

---

## File Structure

```
index.html                          — single page app entry point
css/style.css                       — all styling, CSS custom properties for LoL theme
js/app.js                           — data loading, filter logic, table rendering, orchestration
js/chart.js                         — Chart.js horizontal bar chart setup and updates
scripts/fetch_kaggle.py             — ingests Kaggle CSV, outputs per-patch JSON to data/kaggle/
scripts/fetch_lolalytics.py         — scrapes Lolalytics API, outputs per-patch JSON to data/lolalytics/
scripts/merge_data.py               — merges both sources, validates, outputs to data/merged/
scripts/requirements.txt            — Python dependencies (pandas, requests)
tests/test_fetch_kaggle.py          — tests for Kaggle ingestion logic
tests/test_merge_data.py            — tests for merge + validation logic
data/merged/                        — final JSON consumed by frontend
data/merged/index.json              — manifest of available patches/ranks
data/kaggle/                        — intermediate Kaggle JSON output
data/lolalytics/                    — intermediate Lolalytics JSON output
data/sample/                        — mock JSON for frontend development
```

---

## Task 1: Project Setup

**Files:**
- Create: `scripts/requirements.txt`
- Create: `.gitignore`
- Create: `data/sample/index.json`
- Create: `data/sample/15.1_all.json`

- [ ] **Step 1: Initialize git repo**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing"
git init
```

- [ ] **Step 2: Create .gitignore**

```gitignore
__pycache__/
*.pyc
.venv/
venv/
data/kaggle/*.csv
node_modules/
.DS_Store
Thumbs.db
```

Note: We ignore raw Kaggle CSVs (large files) but commit the processed JSON outputs.

- [ ] **Step 3: Create Python requirements**

Create `scripts/requirements.txt`:

```
pandas>=2.0
requests>=2.28
pytest>=7.0
```

- [ ] **Step 4: Create sample data for frontend development**

Create `data/sample/index.json` — mock manifest so the frontend can be built before the real pipeline:

```json
{
  "patches": ["15.1", "14.24", "14.23"],
  "ranks": ["all", "iron", "bronze", "silver", "gold", "platinum", "emerald", "diamond", "master", "grandmaster", "challenger"],
  "defaultPatch": "15.1",
  "defaultRank": "all"
}
```

Create `data/sample/15.1_all.json` — mock champion data with realistic ally healing values:

```json
{
  "patch": "15.1",
  "rank": "all",
  "lastUpdated": "2026-04-01T12:00:00Z",
  "champions": [
    { "name": "Soraka", "championId": 16, "avgAllyHealing": 12450, "gamesAnalyzed": 34200, "source": "sample" },
    { "name": "Yuumi", "championId": 350, "avgAllyHealing": 11200, "gamesAnalyzed": 28100, "source": "sample" },
    { "name": "Sona", "championId": 37, "avgAllyHealing": 9800, "gamesAnalyzed": 22500, "source": "sample" },
    { "name": "Nami", "championId": 267, "avgAllyHealing": 7600, "gamesAnalyzed": 31000, "source": "sample" },
    { "name": "Seraphine", "championId": 147, "avgAllyHealing": 7200, "gamesAnalyzed": 19800, "source": "sample" },
    { "name": "Lulu", "championId": 117, "avgAllyHealing": 6100, "gamesAnalyzed": 25600, "source": "sample" },
    { "name": "Janna", "championId": 40, "avgAllyHealing": 5800, "gamesAnalyzed": 20100, "source": "sample" },
    { "name": "Karma", "championId": 43, "avgAllyHealing": 4500, "gamesAnalyzed": 18900, "source": "sample" },
    { "name": "Renata Glasc", "championId": 888, "avgAllyHealing": 4200, "gamesAnalyzed": 15200, "source": "sample" },
    { "name": "Taric", "championId": 44, "avgAllyHealing": 3900, "gamesAnalyzed": 8700, "source": "sample" },
    { "name": "Nidalee", "championId": 76, "avgAllyHealing": 3400, "gamesAnalyzed": 12300, "source": "sample" },
    { "name": "Bard", "championId": 432, "avgAllyHealing": 3100, "gamesAnalyzed": 16400, "source": "sample" },
    { "name": "Rakan", "championId": 497, "avgAllyHealing": 2800, "gamesAnalyzed": 21000, "source": "sample" },
    { "name": "Alistar", "championId": 12, "avgAllyHealing": 2400, "gamesAnalyzed": 14500, "source": "sample" },
    { "name": "Ivern", "championId": 427, "avgAllyHealing": 2200, "gamesAnalyzed": 6200, "source": "sample" },
    { "name": "Maokai", "championId": 57, "avgAllyHealing": 1800, "gamesAnalyzed": 17800, "source": "sample" },
    { "name": "Thresh", "championId": 412, "avgAllyHealing": 1500, "gamesAnalyzed": 29000, "source": "sample" },
    { "name": "Nautilus", "championId": 111, "avgAllyHealing": 1200, "gamesAnalyzed": 23400, "source": "sample" },
    { "name": "Blitzcrank", "championId": 53, "avgAllyHealing": 900, "gamesAnalyzed": 19500, "source": "sample" },
    { "name": "Leona", "championId": 89, "avgAllyHealing": 750, "gamesAnalyzed": 26100, "source": "sample" },
    { "name": "Pyke", "championId": 555, "avgAllyHealing": 500, "gamesAnalyzed": 18200, "source": "sample" },
    { "name": "Zyra", "championId": 143, "avgAllyHealing": 350, "gamesAnalyzed": 11200, "source": "sample" },
    { "name": "Brand", "championId": 63, "avgAllyHealing": 200, "gamesAnalyzed": 15600, "source": "sample" },
    { "name": "Xerath", "championId": 101, "avgAllyHealing": 150, "gamesAnalyzed": 9800, "source": "sample" },
    { "name": "Lux", "championId": 99, "avgAllyHealing": 120, "gamesAnalyzed": 24000, "source": "sample" },
    { "name": "Zed", "championId": 238, "avgAllyHealing": 30, "gamesAnalyzed": 42, "source": "sample" }
  ]
}
```

Note: Zed has only 42 games — this tests the low sample size indicator (< 50 games).

- [ ] **Step 5: Create directory structure**

```bash
mkdir -p data/merged data/kaggle data/lolalytics data/sample scripts tests css js
```

- [ ] **Step 6: Commit**

```bash
git add .gitignore scripts/requirements.txt data/sample/
git commit -m "chore: project setup with sample data and dependencies"
```

---

## Task 2: HTML Structure

**Files:**
- Create: `index.html`

- [ ] **Step 1: Create index.html**

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>LoL Ally Healing Stats</title>
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="header-content">
      <h1 class="site-title">Ally Healing Stats</h1>
      <p class="site-subtitle">Champion healing rankings across League of Legends</p>
    </div>
    <div class="filters">
      <div class="filter-group">
        <label for="patch-select">Patch</label>
        <select id="patch-select"></select>
      </div>
      <div class="filter-group">
        <label for="rank-select">Rank</label>
        <select id="rank-select"></select>
      </div>
    </div>
  </header>

  <main>
    <section class="chart-panel" aria-label="Top 20 champions by ally healing">
      <h2 class="panel-title">Top 20 — Ally Healing Per Game</h2>
      <div class="chart-container">
        <div class="chart-skeleton" id="chart-skeleton"></div>
        <canvas id="healing-chart" aria-label="Horizontal bar chart of champion ally healing"></canvas>
      </div>
    </section>

    <section class="table-panel" aria-label="Full champion healing rankings">
      <h2 class="panel-title">All Champions</h2>
      <div class="table-container">
        <div class="table-skeleton" id="table-skeleton"></div>
        <table id="ranking-table">
          <thead>
            <tr>
              <th>#</th>
              <th data-sort="name" class="sortable" tabindex="0" role="button">Champion</th>
              <th data-sort="avgAllyHealing" class="sortable active desc" tabindex="0" role="button" aria-sort="descending">Avg Ally Healing</th>
              <th data-sort="gamesAnalyzed" class="sortable" tabindex="0" role="button">Games Analyzed</th>
              <th data-sort="source" class="sortable" tabindex="0" role="button">Source</th>
            </tr>
          </thead>
          <tbody id="ranking-body"></tbody>
        </table>
      </div>
      <div id="error-message" class="error-message" hidden></div>
    </section>
  </main>

  <footer class="site-footer">
    <p>Data last updated: <span id="last-updated">—</span></p>
    <p>Ally healing = <code>totalHealsOnTeammates</code> (excludes self-healing)</p>
  </footer>

  <script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
  <script src="js/chart.js"></script>
  <script src="js/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: Verify HTML renders**

```bash
# Open in browser to verify structure loads without errors
# Check browser console for no JS errors (scripts don't exist yet, that's expected)
```

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: add HTML structure with header, chart, table, and footer"
```

---

## Task 3: CSS Theming

**Files:**
- Create: `css/style.css`

- [ ] **Step 1: Create style.css with CSS custom properties and full layout**

```css
/* === CSS Custom Properties === */
:root {
  /* LoL color palette */
  --gold-primary: #C89B3C;
  --gold-light: #F0E6D2;
  --gold-dim: #A09B8C;
  --bg-darkest: #010A13;
  --bg-dark: #0A1428;
  --bg-panel: #1E2328;
  --accent-teal: #0AC8B9;
  --accent-teal-dim: rgba(10, 200, 185, 0.3);
  --danger-red: #E84057;
  --healing-green: #1FAD5F;
  --border-gold: rgba(200, 155, 60, 0.3);
  --border-gold-strong: rgba(200, 155, 60, 0.6);
  --glass-bg: rgba(30, 35, 40, 0.85);

  /* Typography */
  --font-heading: 'Inter', 'Segoe UI', system-ui, sans-serif;
  --font-body: 'Inter', 'Segoe UI', system-ui, sans-serif;
  --font-data: 'Consolas', 'Monaco', 'Courier New', monospace;

  /* Spacing */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 32px;
  --space-2xl: 48px;

  /* Animation */
  --transition-fast: 150ms ease;
  --transition-normal: 200ms ease;
}

/* === Reset & Base === */
*,
*::before,
*::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: var(--font-body);
  background-color: var(--bg-darkest);
  color: var(--gold-dim);
  line-height: 1.5;
  min-height: 100vh;
}

/* === Header === */
.site-header {
  background: var(--bg-dark);
  border-bottom: 1px solid var(--border-gold);
  padding: var(--space-lg) var(--space-xl);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-md);
}

.site-title {
  font-family: var(--font-heading);
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--gold-light);
  letter-spacing: 0.02em;
}

.site-subtitle {
  font-size: 0.875rem;
  color: var(--gold-dim);
  margin-top: var(--space-xs);
}

.filters {
  display: flex;
  gap: var(--space-md);
  align-items: center;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.filter-group label {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--gold-dim);
}

.filter-group select {
  font-family: var(--font-body);
  font-size: 0.875rem;
  padding: var(--space-sm) var(--space-md);
  background: var(--bg-panel);
  color: var(--gold-light);
  border: 1px solid var(--border-gold);
  cursor: pointer;
  transition: border-color var(--transition-fast);
  min-width: 140px;
}

.filter-group select:hover {
  border-color: var(--border-gold-strong);
}

.filter-group select:focus {
  outline: 2px solid var(--accent-teal);
  outline-offset: 2px;
}

/* === Main Content === */
main {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--space-xl);
  display: flex;
  flex-direction: column;
  gap: var(--space-xl);
}

/* === Panels === */
.chart-panel,
.table-panel {
  background: var(--glass-bg);
  border: 1px solid var(--border-gold);
  padding: var(--space-lg);
}

.panel-title {
  font-family: var(--font-heading);
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--gold-light);
  margin-bottom: var(--space-md);
  padding-bottom: var(--space-sm);
  border-bottom: 1px solid var(--border-gold);
}

/* === Chart === */
.chart-container {
  position: relative;
  width: 100%;
  min-height: 500px;
}

#healing-chart {
  width: 100% !important;
}

/* === Table === */
.table-container {
  position: relative;
  overflow-x: auto;
}

#ranking-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

#ranking-table thead th {
  font-family: var(--font-heading);
  font-weight: 600;
  color: var(--gold-light);
  text-align: left;
  padding: var(--space-sm) var(--space-md);
  border-bottom: 2px solid var(--border-gold-strong);
  white-space: nowrap;
  user-select: none;
}

#ranking-table thead th.sortable {
  cursor: pointer;
  transition: color var(--transition-fast);
}

#ranking-table thead th.sortable:hover {
  color: var(--accent-teal);
}

#ranking-table thead th.sortable:focus {
  outline: 2px solid var(--accent-teal);
  outline-offset: -2px;
}

#ranking-table thead th.sortable::after {
  content: '';
  display: inline-block;
  margin-left: var(--space-sm);
  width: 0;
  height: 0;
  vertical-align: middle;
  opacity: 0.3;
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-top: 5px solid currentColor;
}

#ranking-table thead th.sortable.active::after {
  opacity: 1;
  color: var(--accent-teal);
}

#ranking-table thead th.sortable.active.asc::after {
  border-top: none;
  border-bottom: 5px solid currentColor;
}

#ranking-table tbody tr {
  border-bottom: 1px solid rgba(200, 155, 60, 0.1);
  transition: background-color var(--transition-fast);
}

#ranking-table tbody tr:nth-child(even) {
  background-color: rgba(10, 20, 40, 0.3);
}

#ranking-table tbody tr:hover {
  background-color: rgba(10, 200, 185, 0.08);
}

#ranking-table tbody td {
  padding: var(--space-sm) var(--space-md);
  vertical-align: middle;
}

/* Champion cell with icon */
.champion-cell {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.champion-icon {
  width: 28px;
  height: 28px;
  border: 1px solid var(--border-gold);
}

.champion-icon-placeholder {
  width: 28px;
  height: 28px;
  background: var(--bg-panel);
  border: 1px solid var(--border-gold);
}

/* Numeric columns */
.col-number {
  font-family: var(--font-data);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.col-rank {
  font-family: var(--font-data);
  text-align: center;
  color: var(--gold-dim);
  width: 50px;
}

.col-source {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--gold-dim);
}

/* Low sample size indicator */
.low-sample {
  opacity: 0.5;
}

.low-sample-badge {
  font-size: 0.625rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--danger-red);
  margin-left: var(--space-sm);
}

/* === Skeleton Loading === */
.chart-skeleton,
.table-skeleton {
  display: none;
}

.chart-skeleton.loading,
.table-skeleton.loading {
  display: block;
}

.chart-skeleton.loading {
  height: 500px;
  background: linear-gradient(90deg, var(--bg-panel) 25%, rgba(200, 155, 60, 0.05) 50%, var(--bg-panel) 75%);
  background-size: 200% 100%;
  animation: skeleton-shimmer 1.5s infinite;
}

.table-skeleton.loading {
  height: 300px;
  background: linear-gradient(90deg, var(--bg-panel) 25%, rgba(200, 155, 60, 0.05) 50%, var(--bg-panel) 75%);
  background-size: 200% 100%;
  animation: skeleton-shimmer 1.5s infinite;
}

@keyframes skeleton-shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* === Error Message === */
.error-message {
  padding: var(--space-md);
  background: rgba(232, 64, 87, 0.1);
  border: 1px solid var(--danger-red);
  color: var(--danger-red);
  text-align: center;
  margin-top: var(--space-md);
}

/* === Footer === */
.site-footer {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--space-lg) var(--space-xl);
  text-align: center;
  font-size: 0.75rem;
  color: var(--gold-dim);
  opacity: 0.7;
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.site-footer code {
  font-family: var(--font-data);
  color: var(--accent-teal);
}

/* === Responsive === */
@media (max-width: 768px) {
  .site-header {
    flex-direction: column;
    align-items: flex-start;
  }

  main {
    padding: var(--space-md);
  }

  .chart-container {
    min-height: 400px;
  }

  #ranking-table {
    font-size: 0.8125rem;
  }
}
```

- [ ] **Step 2: Open index.html in browser, verify the LoL dark theme renders correctly**

Check: dark navy background, gold text, panels with gold borders, dropdowns styled correctly.

- [ ] **Step 3: Commit**

```bash
git add css/style.css
git commit -m "feat: add LoL-themed CSS with custom properties and full layout"
```

---

## Task 4: Chart Module

**Files:**
- Create: `js/chart.js`

- [ ] **Step 1: Create js/chart.js**

This module exports functions the app can call. It owns the Chart.js instance.

```javascript
// js/chart.js — Chart.js horizontal bar chart for ally healing
// Note: Champion icons on Y-axis labels deferred to v2 (requires custom Chart.js plugin).
// v1 uses text-only labels.

let chartInstance = null;

function createHealingChart(canvasId, champions) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const top20 = [...champions]
    .sort((a, b) => b.avgAllyHealing - a.avgAllyHealing)
    .slice(0, 20);

  const labels = top20.map(c => c.name);
  const data = top20.map(c => c.avgAllyHealing);

  if (chartInstance) {
    chartInstance.destroy();
  }

  chartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Avg Ally Healing',
        data: data,
        backgroundColor: 'rgba(10, 200, 185, 0.7)',
        borderColor: '#0AC8B9',
        borderWidth: 1,
        hoverBackgroundColor: 'rgba(200, 155, 60, 0.8)',
        hoverBorderColor: '#C89B3C',
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      animation: {
        duration: 200,
        easing: 'easeOutQuart'
      },
      layout: {
        padding: { left: 10, right: 20 }
      },
      scales: {
        x: {
          beginAtZero: true,
          grid: {
            color: 'rgba(200, 155, 60, 0.1)',
          },
          ticks: {
            color: '#A09B8C',
            font: { family: "'Consolas', 'Monaco', monospace" },
            callback: function(value) {
              return value.toLocaleString();
            }
          },
          title: {
            display: true,
            text: 'Average Ally Healing Per Game',
            color: '#A09B8C',
            font: { size: 12 }
          }
        },
        y: {
          grid: { display: false },
          ticks: {
            color: '#F0E6D2',
            font: {
              family: "'Inter', 'Segoe UI', sans-serif",
              size: 12
            }
          }
        }
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(10, 20, 40, 0.95)',
          titleColor: '#F0E6D2',
          bodyColor: '#A09B8C',
          borderColor: 'rgba(200, 155, 60, 0.5)',
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: function(context) {
              return `Ally Healing: ${context.raw.toLocaleString()}`;
            }
          }
        }
      }
    }
  });
}

function updateHealingChart(champions) {
  if (!chartInstance) return;

  const top20 = [...champions]
    .sort((a, b) => b.avgAllyHealing - a.avgAllyHealing)
    .slice(0, 20);

  chartInstance.data.labels = top20.map(c => c.name);
  chartInstance.data.datasets[0].data = top20.map(c => c.avgAllyHealing);
  chartInstance.update('active');
}

function destroyHealingChart() {
  if (chartInstance) {
    chartInstance.destroy();
    chartInstance = null;
  }
}
```

- [ ] **Step 2: Verify chart renders with sample data by opening index.html**

Temporarily add to end of `js/chart.js` for testing:

```javascript
// Temp test — remove after verifying
document.addEventListener('DOMContentLoaded', () => {
  fetch('data/sample/15.1_all.json')
    .then(r => r.json())
    .then(d => createHealingChart('healing-chart', d.champions))
    .catch(e => console.error('Chart test:', e));
});
```

Serve locally and verify the horizontal bar chart appears with teal bars and gold hovers.

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m http.server 8080
```

- [ ] **Step 3: Remove temp test code from chart.js**

Remove the `document.addEventListener('DOMContentLoaded'...` block added above.

- [ ] **Step 4: Commit**

```bash
git add js/chart.js
git commit -m "feat: add Chart.js horizontal bar chart module"
```

---

## Task 5: App Module — Data Loading, Filters, and Table

**Files:**
- Create: `js/app.js`

- [ ] **Step 1: Create js/app.js**

```javascript
// js/app.js — data loading, filter logic, table rendering

// Configuration — change DATA_DIR to 'data/merged' once pipeline is ready
const DATA_DIR = 'data/sample';

let DDRAGON_VERSION = '14.10.1'; // updated dynamically on load
const LOW_SAMPLE_THRESHOLD = 50;

// Data Dragon uses non-obvious names for some champions
const CHAMPION_ICON_OVERRIDES = {
  "Wukong": "MonkeyKing",
  "Bel'Veth": "Belveth",
  "Cho'Gath": "Chogath",
  "K'Sante": "KSante",
  "Kai'Sa": "Kaisa",
  "Kha'Zix": "Khazix",
  "LeBlanc": "Leblanc",
  "Rek'Sai": "RekSai",
  "Vel'Koz": "Velkoz",
  "Renata Glasc": "Renata",
};

let currentData = null;
let currentSort = { key: 'avgAllyHealing', desc: true };

// === Data Loading ===

async function fetchJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Failed to fetch ${url}: ${response.status}`);
  return response.json();
}

async function loadIndex() {
  const index = await fetchJSON(`${DATA_DIR}/index.json`);
  populateFilters(index);
  return index;
}

async function loadPatchData(patch, rank) {
  const filename = `${patch}_${rank}.json`;
  return fetchJSON(`${DATA_DIR}/${filename}`);
}

// === Filters ===

function populateFilters(index) {
  const patchSelect = document.getElementById('patch-select');
  const rankSelect = document.getElementById('rank-select');

  patchSelect.innerHTML = '';
  index.patches.forEach(patch => {
    const opt = document.createElement('option');
    opt.value = patch;
    opt.textContent = `Patch ${patch}`;
    if (patch === index.defaultPatch) opt.selected = true;
    patchSelect.appendChild(opt);
  });

  rankSelect.innerHTML = '';
  index.ranks.forEach(rank => {
    const opt = document.createElement('option');
    opt.value = rank;
    opt.textContent = rank === 'all' ? 'All Ranks' : rank.charAt(0).toUpperCase() + rank.slice(1);
    if (rank === index.defaultRank) opt.selected = true;
    rankSelect.appendChild(opt);
  });

}

async function onFilterChange() {
  const patch = document.getElementById('patch-select').value;
  const rank = document.getElementById('rank-select').value;
  await loadAndRender(patch, rank);
}

// === Table Rendering ===

function getChampionIconUrl(championName) {
  const override = CHAMPION_ICON_OVERRIDES[championName];
  const formatted = override || championName.replace(/[^a-zA-Z]/g, '');
  return `https://ddragon.leagueoflegends.com/cdn/${DDRAGON_VERSION}/img/champion/${formatted}.png`;
}

function formatNumber(n) {
  return n.toLocaleString();
}

function sortChampions(champions, key, desc) {
  return [...champions].sort((a, b) => {
    let aVal = a[key];
    let bVal = b[key];
    if (typeof aVal === 'string') {
      aVal = aVal.toLowerCase();
      bVal = bVal.toLowerCase();
    }
    if (aVal < bVal) return desc ? 1 : -1;
    if (aVal > bVal) return desc ? -1 : 1;
    return 0;
  });
}

function renderTable(champions) {
  const tbody = document.getElementById('ranking-body');
  const sorted = sortChampions(champions, currentSort.key, currentSort.desc);

  tbody.innerHTML = sorted.map((champ, i) => {
    const isLowSample = champ.gamesAnalyzed < LOW_SAMPLE_THRESHOLD;
    const rowClass = isLowSample ? 'low-sample' : '';
    const badge = isLowSample ? '<span class="low-sample-badge">Low sample</span>' : '';

    return `<tr class="${rowClass}">
      <td class="col-rank">${i + 1}</td>
      <td>
        <div class="champion-cell">
          <img class="champion-icon"
               src="${getChampionIconUrl(champ.name)}"
               alt="${champ.name}"
               onerror="this.classList.add('champion-icon-placeholder'); this.src='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';"
               loading="lazy">
          <span>${champ.name}</span>
          ${badge}
        </div>
      </td>
      <td class="col-number">${formatNumber(champ.avgAllyHealing)}</td>
      <td class="col-number">${formatNumber(champ.gamesAnalyzed)}</td>
      <td class="col-source">${champ.source}</td>
    </tr>`;
  }).join('');
}

// === Table Sorting ===

function initSortHeaders() {
  const headers = document.querySelectorAll('#ranking-table thead th.sortable');
  headers.forEach(th => {
    function handleSort() {
      const key = th.dataset.sort;
      if (key === currentSort.key) {
        currentSort.desc = !currentSort.desc;
      } else {
        currentSort.key = key;
        currentSort.desc = key === 'name' || key === 'source' ? false : true;
      }

      // Update header classes
      headers.forEach(h => {
        h.classList.remove('active', 'asc', 'desc');
        h.removeAttribute('aria-sort');
      });
      th.classList.add('active', currentSort.desc ? 'desc' : 'asc');
      th.setAttribute('aria-sort', currentSort.desc ? 'descending' : 'ascending');

      if (currentData) renderTable(currentData.champions);
    }

    th.addEventListener('click', handleSort);
    th.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        handleSort();
      }
    });
  });
}

// === Skeleton Loading States ===

function showLoading() {
  document.getElementById('chart-skeleton').classList.add('loading');
  document.getElementById('table-skeleton').classList.add('loading');
  document.getElementById('healing-chart').style.display = 'none';
  document.getElementById('ranking-table').style.display = 'none';
  document.getElementById('error-message').hidden = true;
}

function hideLoading() {
  document.getElementById('chart-skeleton').classList.remove('loading');
  document.getElementById('table-skeleton').classList.remove('loading');
  document.getElementById('healing-chart').style.display = '';
  document.getElementById('ranking-table').style.display = '';
}

function showError(message) {
  const el = document.getElementById('error-message');
  el.textContent = message;
  el.hidden = false;
  document.getElementById('chart-skeleton').classList.remove('loading');
  document.getElementById('table-skeleton').classList.remove('loading');
}

// === Main Load & Render ===

async function loadAndRender(patch, rank) {
  showLoading();
  try {
    const data = await loadPatchData(patch, rank);
    currentData = data;
    hideLoading();
    createHealingChart('healing-chart', data.champions);
    renderTable(data.champions);
    document.getElementById('last-updated').textContent = data.lastUpdated
      ? new Date(data.lastUpdated).toLocaleDateString()
      : '—';
  } catch (err) {
    hideLoading();
    showError('Data unavailable for this patch/rank combination.');
    console.error('Load error:', err);
  }
}

// === Init ===

function initFilterListeners() {
  document.getElementById('patch-select').addEventListener('change', onFilterChange);
  document.getElementById('rank-select').addEventListener('change', onFilterChange);
}

document.addEventListener('DOMContentLoaded', async () => {
  initSortHeaders();
  initFilterListeners();
  try {
    const index = await loadIndex();
    await loadAndRender(index.defaultPatch, index.defaultRank);
  } catch (err) {
    showError('Failed to load data index. Please try again later.');
    console.error('Init error:', err);
  }
});
```

- [ ] **Step 2: Serve locally and verify full frontend works with sample data**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m http.server 8080
```

Verify:
- Filters populate with patch/rank options
- Bar chart shows top 20 with teal bars
- Table shows all champions sorted by healing desc
- Clicking column headers re-sorts
- Zed row appears dimmed with "Low sample" badge
- Footer shows last updated date
- Skeleton shimmer appears briefly on load

- [ ] **Step 3: Commit**

```bash
git add js/app.js
git commit -m "feat: add app module with data loading, filters, sorting, and table rendering"
```

---

## Task 6: Kaggle Data Pipeline

**Files:**
- Create: `scripts/fetch_kaggle.py`
- Create: `tests/test_fetch_kaggle.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_fetch_kaggle.py`:

```python
import json
import os
import tempfile
import pandas as pd
import pytest

# Add scripts to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from fetch_kaggle import process_kaggle_csv


def make_csv(tmp_path, rows):
    """Create a temp CSV with match participant data."""
    df = pd.DataFrame(rows)
    csv_path = tmp_path / "matches.csv"
    df.to_csv(csv_path, index=False)
    return csv_path


class TestProcessKaggleCsv:
    def test_groups_by_champion_and_computes_average(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 10000, "totalHeal": 15000, "gameVersion": "14.10", "tier": "GOLD"},
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 14000, "totalHeal": 20000, "gameVersion": "14.10", "tier": "GOLD"},
            {"championId": 37, "championName": "Sona", "totalHealsOnTeammates": 8000, "totalHeal": 12000, "gameVersion": "14.10", "tier": "GOLD"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))

        # Should have one patch
        assert "14.10" in result
        gold_data = result["14.10"]["gold"]

        # Soraka average = (10000 + 14000) / 2 = 12000
        soraka = next(c for c in gold_data if c["name"] == "Soraka")
        assert soraka["avgAllyHealing"] == 12000
        assert soraka["gamesAnalyzed"] == 2

        # Sona average = 8000
        sona = next(c for c in gold_data if c["name"] == "Sona")
        assert sona["avgAllyHealing"] == 8000
        assert sona["gamesAnalyzed"] == 1

    def test_ignores_total_heal_uses_only_heals_on_teammates(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 5000, "totalHeal": 99999, "gameVersion": "14.10", "tier": "GOLD"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        soraka = result["14.10"]["gold"][0]
        assert soraka["avgAllyHealing"] == 5000  # NOT 99999

    def test_creates_all_rank_aggregate(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 10000, "totalHeal": 15000, "gameVersion": "14.10", "tier": "GOLD"},
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 12000, "totalHeal": 18000, "gameVersion": "14.10", "tier": "DIAMOND"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        all_data = result["14.10"]["all"]
        soraka = next(c for c in all_data if c["name"] == "Soraka")
        assert soraka["avgAllyHealing"] == 11000  # (10000 + 12000) / 2
        assert soraka["gamesAnalyzed"] == 2

    def test_extracts_major_minor_patch(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 5000, "totalHeal": 8000, "gameVersion": "14.10.612.3456", "tier": "GOLD"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        assert "14.10" in result  # Not "14.10.612.3456"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m pytest tests/test_fetch_kaggle.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'fetch_kaggle'`

- [ ] **Step 3: Write the implementation**

Create `scripts/fetch_kaggle.py`:

```python
"""Ingest Kaggle match CSVs and produce per-patch ally healing JSON."""

import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd


def extract_patch(game_version):
    """Extract major.minor patch from full game version string."""
    parts = str(game_version).split('.')
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[1]}"
    return str(game_version)


def process_kaggle_csv(csv_path):
    """
    Process a Kaggle match CSV and return nested dict:
    { patch: { rank: [ {name, championId, avgAllyHealing, gamesAnalyzed, source} ] } }
    """
    df = pd.read_csv(csv_path)

    # Only use totalHealsOnTeammates — never totalHeal
    required = ['championId', 'championName', 'totalHealsOnTeammates', 'gameVersion', 'tier']
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    df = df[required].copy()
    df['patch'] = df['gameVersion'].apply(extract_patch)
    df['tier'] = df['tier'].str.lower()

    result = {}

    for patch, patch_df in df.groupby('patch'):
        result[patch] = {}

        # Per-rank aggregation
        for tier, tier_df in patch_df.groupby('tier'):
            result[patch][tier] = _aggregate(tier_df)

        # "all" ranks aggregate
        result[patch]['all'] = _aggregate(patch_df)

    return result


def _aggregate(df):
    """Aggregate a dataframe into champion stats list."""
    grouped = df.groupby(['championId', 'championName']).agg(
        avgAllyHealing=('totalHealsOnTeammates', 'mean'),
        gamesAnalyzed=('totalHealsOnTeammates', 'count')
    ).reset_index()

    grouped['avgAllyHealing'] = grouped['avgAllyHealing'].round().astype(int)

    champions = []
    for _, row in grouped.iterrows():
        champions.append({
            'name': row['championName'],
            'championId': int(row['championId']),
            'avgAllyHealing': int(row['avgAllyHealing']),
            'gamesAnalyzed': int(row['gamesAnalyzed']),
            'source': 'kaggle'
        })

    return sorted(champions, key=lambda c: c['avgAllyHealing'], reverse=True)


def write_kaggle_json(result, output_dir):
    """Write processed data to JSON files in output_dir."""
    os.makedirs(output_dir, exist_ok=True)

    for patch, ranks in result.items():
        for rank, champions in ranks.items():
            data = {
                'patch': patch,
                'rank': rank,
                'lastUpdated': datetime.now(timezone.utc).isoformat(),
                'champions': champions
            }
            filename = f"{patch}_{rank}.json"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python fetch_kaggle.py <csv_path> [output_dir]")
        sys.exit(1)

    csv_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'data/kaggle'

    print(f"Processing {csv_path}...")
    result = process_kaggle_csv(csv_path)

    total_patches = len(result)
    total_champs = sum(
        len(champs) for ranks in result.values() for champs in ranks.values()
    )
    print(f"Found {total_patches} patches, {total_champs} champion/rank entries")

    write_kaggle_json(result, output_dir)
    print(f"JSON files written to {output_dir}/")
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m pytest tests/test_fetch_kaggle.py -v
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/fetch_kaggle.py tests/test_fetch_kaggle.py
git commit -m "feat: add Kaggle CSV ingestion script with tests"
```

---

## Task 7: Lolalytics Scraping Pipeline

**Files:**
- Create: `scripts/fetch_lolalytics.py`

**RESEARCH REQUIRED:** This script scrapes Lolalytics' undocumented API. The exact endpoints, response shapes, and field names for ally healing data **must be verified by manual inspection** in browser DevTools before this task can be completed. The code below is a scaffold — Step 1 is the critical research step. The script cannot be run successfully until the implementer fills in the actual API details discovered during research. Do not skip Step 1.

- [ ] **Step 1: Research Lolalytics API endpoints**

Open `https://lolalytics.com/lol/tierlist/` in a browser, open DevTools Network tab, and look for XHR requests to `ax.lolalytics.com` or similar domains. Identify:
- The base URL pattern for champion tier list data
- Which query parameters control patch, rank, and region
- Where `totalHealsOnTeammates` or equivalent healing stat appears in the response

Document the findings as comments in the script.

- [ ] **Step 2: Create scripts/fetch_lolalytics.py**

```python
"""Scrape Lolalytics for aggregate ally healing stats per champion."""

import json
import os
import sys
import time
from datetime import datetime, timezone

import requests

# Lolalytics undocumented API — discovered via browser DevTools.
# This WILL break if they change their API. Check network traffic on
# https://lolalytics.com/lol/tierlist/ to find updated endpoints.
#
# Known endpoint pattern (as of research date):
# https://ax.lolalytics.com/mega/?ep=champion&p=d&v=1&patch={patch}&c={championKey}&tier={tier}&queue=420&region=na
#
# The tier list endpoint returns all champions at once:
# https://ax.lolalytics.com/mega/?ep=champion&p=d&v=1&patch={patch}&tier={tier}&queue=420&region=na
#
# UPDATE: Exact endpoints and response shapes must be verified by the
# implementer at build time. The structure below is a best-effort scaffold.

BASE_URL = "https://ax.lolalytics.com/mega/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Referer": "https://lolalytics.com/",
}

RANKS = ["all", "iron", "bronze", "silver", "gold", "platinum", "emerald",
         "diamond", "master", "grandmaster", "challenger"]

# Map our rank names to Lolalytics tier parameter values.
# Verify these mappings via browser DevTools.
RANK_TO_TIER = {
    "all": "all",
    "iron": "iron",
    "bronze": "bronze",
    "silver": "silver",
    "gold": "gold",
    "platinum": "platinum",
    "emerald": "emerald",
    "diamond": "diamond",
    "master": "master",
    "grandmaster": "grandmaster",
    "challenger": "challenger",
}

# Data Dragon champion list — used to map champion keys to names
DDRAGON_CHAMPS_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion.json"


def get_champion_map(ddragon_version="14.10.1"):
    """Fetch champion key -> name mapping from Data Dragon."""
    url = DDRAGON_CHAMPS_URL.format(version=ddragon_version)
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()["data"]
    # Build key (string) -> {name, id} mapping
    champ_map = {}
    for champ_name, info in data.items():
        champ_map[info["key"]] = {
            "name": info["name"],
            "championId": int(info["key"]),
        }
    return champ_map


def fetch_tier_data(patch, tier):
    """
    Fetch champion stats for a given patch and tier from Lolalytics.

    Returns raw JSON response or None on failure.
    NOTE: The exact params and response shape MUST be verified by
    inspecting Lolalytics network traffic. This is a best-effort scaffold.
    """
    params = {
        "ep": "champion",
        "p": "d",
        "v": "1",
        "patch": patch,
        "tier": RANK_TO_TIER.get(tier, "all"),
        "queue": "420",  # Ranked Solo/Duo
        "region": "na",
    }
    try:
        resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        print(f"  WARNING: Failed to fetch {patch}/{tier}: {e}")
        return None


def extract_healing_stats(raw_data, champion_map):
    """
    Extract ally healing stats from Lolalytics response.

    NOTE: The field names below are best guesses. The implementer MUST
    inspect the actual API response to find where ally healing data lives.
    Possible field names: 'healally', 'healonteammates', 'teamheal', etc.

    Returns list of champion stat dicts or empty list if parsing fails.
    """
    champions = []

    try:
        # The response structure varies — inspect actual response.
        # Common pattern: data keyed by champion ID/key with stat arrays.
        # This is a SCAFFOLD — adapt to actual response shape.
        champ_data = raw_data  # Adjust based on actual response nesting

        if not isinstance(champ_data, dict):
            print("  WARNING: Unexpected response format")
            return []

        for champ_key, stats in champ_data.items():
            if champ_key in champion_map:
                info = champion_map[champ_key]

                # TODO: Replace with actual field access once response
                # structure is confirmed via browser DevTools.
                # Look for fields related to healing on teammates.
                ally_healing = None
                games = None

                # Try known possible field patterns:
                if isinstance(stats, dict):
                    # Direct field access patterns to try:
                    for heal_key in ['healally', 'healonteammates', 'teamheal', 'ally_healing']:
                        if heal_key in stats:
                            ally_healing = stats[heal_key]
                            break
                    for games_key in ['n', 'games', 'count', 'picks']:
                        if games_key in stats:
                            games = stats[games_key]
                            break

                if ally_healing is not None and games is not None and games > 0:
                    champions.append({
                        'name': info['name'],
                        'championId': info['championId'],
                        'avgAllyHealing': round(ally_healing),
                        'gamesAnalyzed': int(games),
                        'source': 'lolalytics',
                    })

    except (KeyError, TypeError, ValueError) as e:
        print(f"  WARNING: Error extracting healing stats: {e}")

    return sorted(champions, key=lambda c: c['avgAllyHealing'], reverse=True)


def fetch_lolalytics(patches, output_dir, ddragon_version="14.10.1"):
    """
    Fetch ally healing stats for all patches and ranks.
    Writes JSON files to output_dir. Skips on failure (does not overwrite).
    """
    os.makedirs(output_dir, exist_ok=True)
    champion_map = get_champion_map(ddragon_version)
    print(f"Loaded {len(champion_map)} champions from Data Dragon")

    for patch in patches:
        print(f"\nPatch {patch}:")
        for rank in RANKS:
            print(f"  Fetching {rank}...", end=" ")
            raw = fetch_tier_data(patch, rank)
            if raw is None:
                print("SKIPPED")
                continue

            champions = extract_healing_stats(raw, champion_map)
            if not champions:
                print("NO DATA")
                continue

            data = {
                'patch': patch,
                'rank': rank,
                'lastUpdated': datetime.now(timezone.utc).isoformat(),
                'champions': champions,
            }
            filename = f"{patch}_{rank}.json"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"OK ({len(champions)} champions)")

            # Be polite — don't hammer their API
            time.sleep(1)


if __name__ == '__main__':
    patches = sys.argv[1:] if len(sys.argv) > 1 else ["14.10"]
    output_dir = "data/lolalytics"
    print(f"Fetching Lolalytics data for patches: {patches}")
    fetch_lolalytics(patches, output_dir)
    print("\nDone.")
```

- [ ] **Step 3: Test the script manually against live Lolalytics**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python scripts/fetch_lolalytics.py 14.10
```

Inspect the output. If the API response format doesn't match the scaffold, update `extract_healing_stats()` to match the actual response. This is expected — the scaffold is a starting point.

- [ ] **Step 4: Commit**

```bash
git add scripts/fetch_lolalytics.py
git commit -m "feat: add Lolalytics scraping script (scaffold — needs endpoint verification)"
```

---

## Task 8: Merge Script

**Files:**
- Create: `scripts/merge_data.py`
- Create: `tests/test_merge_data.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_merge_data.py`:

```python
import json
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from merge_data import merge_champion_lists, validate_champion


class TestValidateChampion:
    def test_accepts_valid_champion(self):
        champ = {"name": "Soraka", "championId": 16, "avgAllyHealing": 12000, "gamesAnalyzed": 5000, "source": "kaggle"}
        assert validate_champion(champ) is True

    def test_rejects_negative_healing(self):
        champ = {"name": "Soraka", "championId": 16, "avgAllyHealing": -100, "gamesAnalyzed": 5000, "source": "kaggle"}
        assert validate_champion(champ) is False

    def test_rejects_healing_above_ceiling(self):
        champ = {"name": "Soraka", "championId": 16, "avgAllyHealing": 60000, "gamesAnalyzed": 5000, "source": "kaggle"}
        assert validate_champion(champ) is False

    def test_rejects_zero_games(self):
        champ = {"name": "Soraka", "championId": 16, "avgAllyHealing": 5000, "gamesAnalyzed": 0, "source": "kaggle"}
        assert validate_champion(champ) is False


class TestMergeChampionLists:
    def test_prefers_larger_sample_size(self):
        kaggle = [
            {"name": "Soraka", "championId": 16, "avgAllyHealing": 11000, "gamesAnalyzed": 500, "source": "kaggle"},
        ]
        lolalytics = [
            {"name": "Soraka", "championId": 16, "avgAllyHealing": 12000, "gamesAnalyzed": 30000, "source": "lolalytics"},
        ]
        merged = merge_champion_lists(kaggle, lolalytics)
        soraka = next(c for c in merged if c["name"] == "Soraka")
        assert soraka["source"] == "lolalytics"
        assert soraka["gamesAnalyzed"] == 30000

    def test_includes_champions_unique_to_one_source(self):
        kaggle = [
            {"name": "Soraka", "championId": 16, "avgAllyHealing": 11000, "gamesAnalyzed": 500, "source": "kaggle"},
        ]
        lolalytics = [
            {"name": "Sona", "championId": 37, "avgAllyHealing": 9000, "gamesAnalyzed": 2000, "source": "lolalytics"},
        ]
        merged = merge_champion_lists(kaggle, lolalytics)
        names = {c["name"] for c in merged}
        assert names == {"Soraka", "Sona"}

    def test_filters_invalid_entries(self):
        kaggle = [
            {"name": "Soraka", "championId": 16, "avgAllyHealing": -5, "gamesAnalyzed": 500, "source": "kaggle"},
        ]
        lolalytics = [
            {"name": "Sona", "championId": 37, "avgAllyHealing": 9000, "gamesAnalyzed": 2000, "source": "lolalytics"},
        ]
        merged = merge_champion_lists(kaggle, lolalytics)
        names = {c["name"] for c in merged}
        assert "Soraka" not in names
        assert "Sona" in names
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m pytest tests/test_merge_data.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Write the implementation**

Create `scripts/merge_data.py`:

```python
"""Merge Kaggle and Lolalytics data into final JSON for the frontend."""

import json
import os
import sys
from datetime import datetime, timezone

HEALING_CEILING = 50000


def validate_champion(champ):
    """Validate a single champion entry. Returns True if valid."""
    healing = champ.get('avgAllyHealing', -1)
    games = champ.get('gamesAnalyzed', 0)
    return 0 <= healing <= HEALING_CEILING and games > 0


def merge_champion_lists(kaggle_list, lolalytics_list):
    """
    Merge two champion lists. When both contain the same champion,
    prefer the source with more gamesAnalyzed.
    Filters out invalid entries.
    """
    # Index by championId
    merged = {}

    for champ in kaggle_list:
        if validate_champion(champ):
            merged[champ['championId']] = champ

    for champ in lolalytics_list:
        if not validate_champion(champ):
            continue
        cid = champ['championId']
        if cid not in merged or champ['gamesAnalyzed'] > merged[cid]['gamesAnalyzed']:
            merged[cid] = champ

    return sorted(merged.values(), key=lambda c: c['avgAllyHealing'], reverse=True)


def load_json_dir(directory):
    """Load all JSON files from a directory, keyed by filename (without .json)."""
    files = {}
    if not os.path.exists(directory):
        return files
    for fname in os.listdir(directory):
        if fname.endswith('.json'):
            key = fname[:-5]  # strip .json
            with open(os.path.join(directory, fname)) as f:
                files[key] = json.load(f)
    return files


def merge_data(kaggle_dir, lolalytics_dir, output_dir):
    """Merge all data from both sources and write to output_dir."""
    os.makedirs(output_dir, exist_ok=True)

    kaggle_files = load_json_dir(kaggle_dir)
    lola_files = load_json_dir(lolalytics_dir)

    # Collect all patch_rank keys
    all_keys = set(kaggle_files.keys()) | set(lola_files.keys())

    patches = set()
    ranks = set()
    now = datetime.now(timezone.utc).isoformat()

    for key in sorted(all_keys):
        kaggle_data = kaggle_files.get(key, {})
        lola_data = lola_files.get(key, {})

        kaggle_champs = kaggle_data.get('champions', [])
        lola_champs = lola_data.get('champions', [])

        merged_champs = merge_champion_lists(kaggle_champs, lola_champs)

        if not merged_champs:
            continue

        # Extract patch and rank from key (e.g. "14.10_gold")
        parts = key.rsplit('_', 1)
        if len(parts) != 2:
            continue
        patch, rank = parts

        patches.add(patch)
        ranks.add(rank)

        output = {
            'patch': patch,
            'rank': rank,
            'lastUpdated': now,
            'champions': merged_champs,
        }

        filepath = os.path.join(output_dir, f"{key}.json")
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2)

    # Write index.json
    sorted_patches = sorted(patches, key=lambda p: [int(x) for x in p.split('.')], reverse=True)
    rank_order = ["all", "iron", "bronze", "silver", "gold", "platinum",
                  "emerald", "diamond", "master", "grandmaster", "challenger"]
    sorted_ranks = [r for r in rank_order if r in ranks]

    index = {
        'patches': sorted_patches,
        'ranks': sorted_ranks,
        'defaultPatch': sorted_patches[0] if sorted_patches else "",
        'defaultRank': 'all' if 'all' in ranks else (sorted_ranks[0] if sorted_ranks else ""),
    }
    with open(os.path.join(output_dir, 'index.json'), 'w') as f:
        json.dump(index, f, indent=2)

    print(f"Merged {len(all_keys)} file(s) -> {output_dir}/")
    print(f"Patches: {sorted_patches}")
    print(f"Ranks: {sorted_ranks}")


if __name__ == '__main__':
    kaggle_dir = sys.argv[1] if len(sys.argv) > 1 else 'data/kaggle'
    lola_dir = sys.argv[2] if len(sys.argv) > 2 else 'data/lolalytics'
    output_dir = sys.argv[3] if len(sys.argv) > 3 else 'data/merged'
    merge_data(kaggle_dir, lola_dir, output_dir)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m pytest tests/test_merge_data.py -v
```

Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/merge_data.py tests/test_merge_data.py
git commit -m "feat: add merge script with validation and sample-size priority"
```

---

## Task 9: Integration — Wire Frontend to Merged Data

**Files:**
- Modify: `js/app.js` (line 4 — change DATA_DIR)

- [ ] **Step 1: Run the full pipeline with sample/test data to produce merged JSON**

First, copy sample data into the merged directory to simulate pipeline output:

```bash
cp data/sample/*.json data/merged/
```

- [ ] **Step 2: Update DATA_DIR in app.js**

Change line 4 of `js/app.js`:

```javascript
// Old:
const DATA_DIR = 'data/sample';
// New:
const DATA_DIR = 'data/merged';
```

- [ ] **Step 3: Serve and verify the full site works end-to-end**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m http.server 8080
```

Verify:
- Page loads and shows data from `data/merged/`
- Filters work (even though only one patch/rank combo exists for now)
- Chart renders correctly
- Table sorts correctly
- Low sample size badge appears on Zed
- Last updated date shows in footer
- Switching to a missing patch/rank combo shows error message

- [ ] **Step 4: Commit**

```bash
git add js/app.js data/merged/
git commit -m "feat: wire frontend to merged data directory"
```

---

## Task 10: Data Dragon Version Auto-Detection

**Files:**
- Modify: `js/app.js`

Note: `DDRAGON_VERSION` is declared as `let` in `js/app.js` only. `js/chart.js` does not have its own copy — it has no icon handling (champion icons are in the table, not the chart labels in v1).

- [ ] **Step 1: Add version fetching to app.js**

Add this function to `js/app.js` after the `DDRAGON_VERSION` declaration:

```javascript
async function fetchLatestDDragonVersion() {
  try {
    const resp = await fetch('https://ddragon.leagueoflegends.com/api/versions.json');
    const versions = await resp.json();
    if (versions && versions.length > 0) {
      DDRAGON_VERSION = versions[0];
    }
  } catch (e) {
    console.warn('Could not fetch DDragon version, using fallback:', e);
  }
}
```

Update the `DOMContentLoaded` handler to call this before loading data:

```javascript
document.addEventListener('DOMContentLoaded', async () => {
  initSortHeaders();
  initFilterListeners();
  await fetchLatestDDragonVersion();
  try {
    const index = await loadIndex();
    await loadAndRender(index.defaultPatch, index.defaultRank);
  } catch (err) {
    showError('Failed to load data index. Please try again later.');
    console.error('Init error:', err);
  }
});
```

- [ ] **Step 2: Verify champion icons load correctly with auto-detected version**

Serve and check that champion icons appear (not broken images).

- [ ] **Step 3: Commit**

```bash
git add js/app.js
git commit -m "feat: auto-detect latest Data Dragon version for champion icons"
```

---

## Task 11: Run All Tests and Final Verification

- [ ] **Step 1: Run all Python tests**

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m pytest tests/ -v
```

Expected: all tests pass.

- [ ] **Step 2: Manual browser verification checklist**

Serve and verify each of these:

```bash
cd "c:/Users/whann/Desktop/Games/lol healing" && python -m http.server 8080
```

- [ ] Dark navy background, gold text, teal accents — matches LoL aesthetic
- [ ] Header shows title and two filter dropdowns
- [ ] Bar chart renders top 20 champions with teal bars
- [ ] Hovering a bar turns it gold
- [ ] Table shows all champions sorted by healing (descending)
- [ ] Clicking "Champion" header sorts alphabetically
- [ ] Clicking "Avg Ally Healing" header toggles asc/desc
- [ ] Arrow icon shows on active sort column
- [ ] Zed row is dimmed with "Low sample" badge
- [ ] Numbers use comma formatting (e.g. 12,450)
- [ ] Footer shows last updated date and the `totalHealsOnTeammates` note
- [ ] Selecting an unavailable patch/rank shows error message
- [ ] Champion icons load from Data Dragon
- [ ] Tab key navigates between filter dropdowns and sortable headers
- [ ] Focus states visible (teal outline) on interactive elements

- [ ] **Step 3: Final commit if any fixes were needed**

```bash
git add -A
git commit -m "fix: address issues found during final verification"
```

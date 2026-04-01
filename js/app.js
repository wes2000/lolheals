// js/app.js — data loading, filter logic, table rendering

// Configuration — change DATA_DIR to 'data/merged' once pipeline is ready
const DATA_DIR = 'data/merged';

let DDRAGON_VERSION = '14.10.1'; // updated dynamically on load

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
  await fetchLatestDDragonVersion();
  try {
    const index = await loadIndex();
    await loadAndRender(index.defaultPatch, index.defaultRank);
  } catch (err) {
    showError('Failed to load data index. Please try again later.');
    console.error('Init error:', err);
  }
});

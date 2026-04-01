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

DDRAGON_CHAMPS_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion.json"


def get_champion_map(ddragon_version="14.10.1"):
    """Fetch champion key -> name mapping from Data Dragon."""
    url = DDRAGON_CHAMPS_URL.format(version=ddragon_version)
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()["data"]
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
        "queue": "420",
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
        champ_data = raw_data

        if not isinstance(champ_data, dict):
            print("  WARNING: Unexpected response format")
            return []

        for champ_key, stats in champ_data.items():
            if champ_key in champion_map:
                info = champion_map[champ_key]

                ally_healing = None
                games = None

                if isinstance(stats, dict):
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

            time.sleep(1)


if __name__ == '__main__':
    patches = sys.argv[1:] if len(sys.argv) > 1 else ["14.10"]
    output_dir = "data/lolalytics"
    print(f"Fetching Lolalytics data for patches: {patches}")
    fetch_lolalytics(patches, output_dir)
    print("\nDone.")

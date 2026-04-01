"""Ingest Kaggle match CSVs and produce per-patch ally healing JSON."""

import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd


def extract_patch(game_version):
    """Extract major.minor patch from full game version string."""
    # Read CSV may parse "14.10" as float 14.1 — read raw string from CSV instead.
    # This function receives already-stringified values; the caller must ensure
    # the column is read as str (dtype=str). See process_kaggle_csv for that.
    parts = str(game_version).split('.')
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[1]}"
    return str(game_version)


def normalize_tier(elo_value):
    """Convert elo values like 'GOLD_IV' or 'GOLD' to just 'gold'."""
    s = str(elo_value).upper()
    # Strip division suffix (e.g. _IV, _I, _II, _III)
    for suffix in ['_IV', '_III', '_II', '_I']:
        if s.endswith(suffix):
            s = s[:-len(suffix)]
            break
    return s.lower()


# Column name mappings for different dataset formats
COLUMN_ALIASES = {
    'championId': ['championId', 'champion_id'],
    'championName': ['championName', 'champion_name'],
    'totalHealsOnTeammates': ['totalHealsOnTeammates', 'total_heals_on_teammates'],
    'gameVersion': ['gameVersion', 'game_version'],
    'tier': ['tier', 'elo', 'rank'],
}


def resolve_columns(df):
    """Map dataset columns to our expected names, handling different naming conventions."""
    rename_map = {}
    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in df.columns and alias != target:
                rename_map[alias] = target
                break
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


def process_kaggle_csv(csv_path):
    """
    Process a Kaggle match CSV and return nested dict:
    { patch: { rank: [ {name, championId, avgAllyHealing, gamesAnalyzed, source} ] } }
    """
    df = pd.read_csv(csv_path, dtype={'gameVersion': str, 'elo': str, 'tier': str})

    df = resolve_columns(df)

    required = ['championId', 'championName', 'totalHealsOnTeammates', 'gameVersion', 'tier']
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    df = df[required].copy()
    df['patch'] = df['gameVersion'].apply(extract_patch)
    df['tier'] = df['tier'].apply(normalize_tier)

    result = {}

    for patch, patch_df in df.groupby('patch'):
        result[patch] = {}

        for tier, tier_df in patch_df.groupby('tier'):
            result[patch][tier] = _aggregate(tier_df)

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

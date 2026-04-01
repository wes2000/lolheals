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
            key = fname[:-5]
            with open(os.path.join(directory, fname)) as f:
                files[key] = json.load(f)
    return files


def merge_data(kaggle_dir, lolalytics_dir, output_dir):
    """Merge all data from both sources and write to output_dir."""
    os.makedirs(output_dir, exist_ok=True)

    kaggle_files = load_json_dir(kaggle_dir)
    lola_files = load_json_dir(lolalytics_dir)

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

"""Stream tryascentgg/lol-matches-15.2 from HuggingFace and extract healing data.

This dataset is ~207GB raw but we stream it and only extract the fields we need,
so memory usage stays low. Outputs a CSV compatible with fetch_kaggle.py.
"""

import csv
import json
import os
import sys
import time

def stream_and_extract(output_path, max_matches=None):
    """Stream the dataset and extract participant healing data to CSV."""
    from datasets import load_dataset

    print("Loading dataset stream...")
    ds = load_dataset('tryascentgg/lol-matches-15.2', streaming=True, split='train')

    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

    fieldnames = ['championId', 'championName', 'totalHealsOnTeammates', 'totalHeal',
                  'gameVersion', 'elo']

    match_count = 0
    row_count = 0
    start = time.time()

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for item in ds:
            match_data = item.get('match', {})
            if isinstance(match_data, str):
                match_data = json.loads(match_data)

            tier = item.get('tier', 'UNKNOWN')
            division = item.get('division', '')

            info = match_data.get('info', {})
            game_version = info.get('gameVersion', '')
            participants = info.get('participants', [])

            for p in participants:
                writer.writerow({
                    'championId': p.get('championId', 0),
                    'championName': p.get('championName', ''),
                    'totalHealsOnTeammates': p.get('totalHealsOnTeammates', 0),
                    'totalHeal': p.get('totalHeal', 0),
                    'gameVersion': game_version,
                    'elo': f"{tier}_{division}" if division else tier,
                })
                row_count += 1

            match_count += 1
            if match_count % 1000 == 0:
                elapsed = time.time() - start
                rate = match_count / elapsed
                print(f"  {match_count:,} matches processed ({row_count:,} rows) "
                      f"[{rate:.0f} matches/sec]")

            if max_matches and match_count >= max_matches:
                print(f"Reached max_matches limit ({max_matches})")
                break

    elapsed = time.time() - start
    print(f"\nDone! {match_count:,} matches -> {row_count:,} participant rows")
    print(f"Time: {elapsed:.0f}s, Rate: {match_count/elapsed:.0f} matches/sec")
    print(f"Output: {output_path}")


if __name__ == '__main__':
    output = sys.argv[1] if len(sys.argv) > 1 else 'data/kaggle/tryascentgg_15.2.csv'
    max_m = int(sys.argv[2]) if len(sys.argv) > 2 else None
    stream_and_extract(output, max_m)

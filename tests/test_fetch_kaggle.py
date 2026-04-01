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

        assert "14.10" in result
        gold_data = result["14.10"]["gold"]

        soraka = next(c for c in gold_data if c["name"] == "Soraka")
        assert soraka["avgAllyHealing"] == 12000
        assert soraka["gamesAnalyzed"] == 2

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
        assert soraka["avgAllyHealing"] == 5000

    def test_creates_all_rank_aggregate(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 10000, "totalHeal": 15000, "gameVersion": "14.10", "tier": "GOLD"},
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 12000, "totalHeal": 18000, "gameVersion": "14.10", "tier": "DIAMOND"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        all_data = result["14.10"]["all"]
        soraka = next(c for c in all_data if c["name"] == "Soraka")
        assert soraka["avgAllyHealing"] == 11000
        assert soraka["gamesAnalyzed"] == 2

    def test_extracts_major_minor_patch(self, tmp_path):
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 5000, "totalHeal": 8000, "gameVersion": "14.10.612.3456", "tier": "GOLD"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        assert "14.10" in result

    def test_handles_elo_column_instead_of_tier(self, tmp_path):
        """HuggingFace datasets use 'elo' with values like 'GOLD_IV'."""
        rows = [
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 10000, "totalHeal": 15000, "gameVersion": "14.7.571.9528", "elo": "GOLD_IV"},
            {"championId": 16, "championName": "Soraka", "totalHealsOnTeammates": 12000, "totalHeal": 18000, "gameVersion": "14.7.571.9528", "elo": "GOLD_I"},
        ]
        csv_path = make_csv(tmp_path, rows)
        result = process_kaggle_csv(str(csv_path))
        assert "14.7" in result
        # Both GOLD_IV and GOLD_I should map to "gold"
        gold_data = result["14.7"]["gold"]
        soraka = next(c for c in gold_data if c["name"] == "Soraka")
        assert soraka["avgAllyHealing"] == 11000
        assert soraka["gamesAnalyzed"] == 2

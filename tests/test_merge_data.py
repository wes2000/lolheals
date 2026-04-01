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

"""Load and save local Tic-Tac-Toe outcome counts as a small JSON file."""

import json
import os
from pathlib import Path


STAT_KEYS = ("human_wins", "ai_wins", "draws", "games_played")


def default_statistics():
    """Return zeroed outcome counts."""
    return {key: 0 for key in STAT_KEYS}


def statistics_path():
    """Return the default file path (or a test/deployment override)."""
    configured_path = os.environ.get("TIC_TAC_TOE_STATS_FILE")
    return Path(configured_path) if configured_path else Path(__file__).with_name("stats.json")


def load_statistics(path=None):
    """Load valid statistics, safely falling back for missing or bad JSON."""
    file_path = Path(path) if path is not None else statistics_path()
    try:
        with file_path.open("r", encoding="utf-8") as statistics_file:
            data = json.load(statistics_file)
        if not isinstance(data, dict):
            return default_statistics()
        counts = {key: data[key] for key in STAT_KEYS}
        if any(type(value) is not int or value < 0 for value in counts.values()):
            return default_statistics()
        outcome_total = counts["human_wins"] + counts["ai_wins"] + counts["draws"]
        if counts["games_played"] != outcome_total:
            return default_statistics()
        return counts
    except (OSError, ValueError, KeyError, TypeError):
        return default_statistics()


def save_statistics(statistics, path=None):
    """Atomically persist only the four aggregate game statistics."""
    file_path = Path(path) if path is not None else statistics_path()
    clean_statistics = {key: statistics[key] for key in STAT_KEYS}
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = file_path.with_suffix(file_path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8") as statistics_file:
        json.dump(clean_statistics, statistics_file, indent=2)
        statistics_file.write("\n")
    temporary_path.replace(file_path)

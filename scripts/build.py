"""Convert a compressed Lichess dataset into player and rating-update CSV files."""

import argparse
import csv
import io
from pathlib import Path

import zstandard

def games(path):
    """Reads the .zst in streaming and returns a dict per game."""
    with open(path, "rb") as f:
        text = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f),encoding="utf-8")
        h = {}
        for line in text:
            if line.startswith("[Event ") and h:
                yield h
                h = {}
            if line.startswith("["):
                key, _, rest = line[1:].partition(" ")
                h[key] = rest.strip().strip("]").strip('"')
        if h:
            yield h

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset",
        nargs="?",
        type=Path,
        default=Path("data/input/lichess_dataset.zst"),
        help="input .zst dataset (default: data/input/lichess_dataset.zst)",
    )
    parser.add_argument(
        "players_csv",
        nargs="?",
        type=Path,
        default=Path("data/output/players.csv"),
        help="players CSV output (default: data/output/players.csv)",
    )
    parser.add_argument(
        "updates_csv",
        nargs="?",
        type=Path,
        default=Path("data/output/updates.csv"),
        help="updates CSV output (default: data/output/updates.csv)",
    )
    args = parser.parse_args()

    args.players_csv.parent.mkdir(parents=True, exist_ok=True)
    args.updates_csv.parent.mkdir(parents=True, exist_ok=True)

    # Sort games by chronology order
    rows = sorted(games(args.dataset), key=lambda g: (g.get("UTCDate", ""), g.get("UTCTime", "")))

    start = {}      # player -> first read elo (starting elo)
    updates = []    # (date, hour, player, diff)
    for game in rows:
        for who in ("White", "Black"):
            name, elo, diff = game.get(who), game.get(who + "Elo", ""), game.get(who + "RatingDiff", "")
            if not name or not elo.isdigit() or not diff.lstrip("+-").isdigit():
                continue                      # skip game without valid elo or diff elo
            start.setdefault(name, int(elo))
            updates.append((game["UTCDate"], game["UTCTime"], name, int(diff)))

    # Write results to csv files
    with open(args.players_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["name", "rating"]); w.writerows(start.items())
    with open(args.updates_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "time", "name", "diff"]); w.writerows(updates)

    # Print summary
    print(f"{len(rows)} games, {len(start)} distincts players, {len(updates)} updates")

if __name__ == "__main__":
    main()
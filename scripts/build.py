"""Convert a compressed Lichess dataset into player and rating-update CSV files."""

from pathlib import Path
import argparse
import csv
import io
import zstandard
from . import utils

def games(path):
    """Reads the .zst in streaming and returns a dict per game."""
    with open(path, "rb") as f:
        text = io.TextIOWrapper(
            zstandard.ZstdDecompressor().stream_reader(f),
            encoding="utf-8",
        )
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
        default=utils.INPUT_DIR / "lichess_dataset.zst",
        help=f"input .zst dataset (default: {utils.INPUT_DIR / 'lichess_dataset.zst'})",
    )
    parser.add_argument(
        "players_csv",
        nargs="?",
        type=Path,
        default=utils.OUTPUT_DIR / "players.csv",
        help=f"players CSV output (default: {utils.OUTPUT_DIR / 'players.csv'})",
    )
    parser.add_argument(
        "updates_csv",
        nargs="?",
        type=Path,
        default=utils.OUTPUT_DIR / "updates.csv",
        help=f"updates CSV output (default: {utils.OUTPUT_DIR / 'updates.csv'})",
    )
    parser.add_argument(
        "--max-games",
        type=int,
        default=None,
        help="stop after reading this many games (default: read the whole file)",
    )
    args = parser.parse_args()

    args.players_csv.parent.mkdir(parents=True, exist_ok=True)
    args.updates_csv.parent.mkdir(parents=True, exist_ok=True)

    start = {}  # player -> first Elo read
    game_count = 0
    update_count = 0

    with open(args.updates_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "time", "name", "diff"])

        for game in games(args.dataset):
            if args.max_games is not None and game_count >= args.max_games:
                break
            game_count += 1
            for who in ("White", "Black"):
                name = game.get(who)
                elo = game.get(who + "Elo", "")
                diff = game.get(who + "RatingDiff", "")
                if not name or not elo.isdigit() or not diff.lstrip("+-").isdigit():
                    continue

                start.setdefault(name, int(elo))
                writer.writerow(
                    (
                        game.get("UTCDate", ""),
                        game.get("UTCTime", ""),
                        name,
                        int(diff),
                    )
                )
                update_count += 1

    with open(args.players_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "rating"])
        writer.writerows(start.items())

    print(
        f"{game_count} games, {len(start)} distinct players, "
        f"{update_count} updates"
    )

if __name__ == "__main__":
    main()
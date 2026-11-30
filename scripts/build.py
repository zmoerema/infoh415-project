import csv, io, sys, zstandard

"""
This script reads the .zst lichess dataset and extract the data to CSV files
"""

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
    if len(sys.argv) != 4:
        print("Usage: python3 build.py <lichess_dataset.zst> <players_csv> <updates_csv>")
    
    src, players_csv, updates_csv = sys.argv[1:4]

    # Sort games by chronology order
    rows = sorted(games(src), key=lambda g: (g.get("UTCDate", ""), g.get("UTCTime", "")))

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
    with open(players_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["name", "rating"]); w.writerows(start.items())
    with open(updates_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "time", "name", "diff"]); w.writerows(updates)

    # Print summary
    print(f"{len(rows)} games, {len(start)} distincts players, {len(updates)} updates")

if __name__ == "__main__":
    main()
import csv
import statistics
import time
import singlestoredb as s2

CONFIG = {
    "user": "root",
    "password": "docker",
    "host": "localhost",
    "port": 3306,
}

NB_OBJECTS = [1_000, 10_000, 100_000, 1_000_000]  # 1K, 10K, 100K, and 1M

NB_RUNS_COLD = 1
NB_RUNS_WARM = 5
NB_RUNS_TOTAL = NB_RUNS_COLD + NB_RUNS_WARM


def benchmark(prepare, operation, objects_by_tier):
    averages = {}

    for nb_object in NB_OBJECTS:
        subset = objects_by_tier[nb_object]
        if not subset:
            continue

        times = []
        for nb_run in range(NB_RUNS_TOTAL):
            prepare(nb_object)
            op_start = time.perf_counter()
            operation(subset)
            op_time = time.perf_counter() - op_start

            if nb_run >= NB_RUNS_COLD:
                times.append(op_time)

        # Average latency per operation in milliseconds
        averages[nb_object] = statistics.mean(times) * 1000 / len(subset)

    return averages


def batch_insert(cur, players):
    cur.executemany(
        "INSERT INTO players (name, rating) VALUES (%s, %s)",
        players,
    )


def single_insert(cur, players):
    for player in players:
        cur.execute(
            "INSERT INTO players (name, rating) VALUES (%s, %s)",
            player,
        )


def batch_updates(cur, updates):
    cur.executemany(
        """
        INSERT INTO players (name, rating)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE rating = rating + VALUES(rating)
        """,
        updates,
    )


def single_update(cur, updates):
    for name, diff in updates:
        cur.execute(
            "UPDATE players SET rating = rating + %s WHERE name = %s",
            (diff, name),
        )


def empty_table(cur):
    cur.execute("TRUNCATE TABLE players")


def reset_table(cur, players):
    empty_table(cur)
    batch_insert(cur, players)


def init_db(cur):
    cur.execute("CREATE DATABASE IF NOT EXISTS leaderboard;")
    cur.execute("USE leaderboard;")

    cur.execute(
        """
        CREATE ROWSTORE TABLE IF NOT EXISTS players (
            name VARCHAR(255) PRIMARY KEY,
            rating INT NOT NULL,
            KEY idx_rating (rating) USING SKIPLIST
        );
        """
    )


def load_players(csv_filename):
    with open(csv_filename, newline="") as f:
        return [(row["name"], int(row["rating"])) for row in csv.DictReader(f)]


def load_updates(csv_filename):
    with open(csv_filename, newline="") as f:
        return [(row["name"], int(row["diff"])) for row in csv.DictReader(f)]


def build_tiers(players, updates):
    players_by_tier = {}
    updates_by_tier = {}

    for nb_object in NB_OBJECTS:
        tier_players = players[:nb_object]
        active_names = {name for name, _ in tier_players}

        tier_updates = []
        for name, diff in updates:
            if name in active_names:
                tier_updates.append((name, diff))
                if len(tier_updates) == nb_object:
                    break

        players_by_tier[nb_object] = tier_players
        updates_by_tier[nb_object] = tier_updates

    return players_by_tier, updates_by_tier


def main():
    players = load_players("data/output/players.csv")
    updates = load_updates("data/output/updates.csv")
    players_by_tier, updates_by_tier = build_tiers(players, updates)

    with s2.connect(**CONFIG) as conn:
        with conn.cursor() as cur:
            init_db(cur)

            # Batch insert
            res_batch_players = benchmark(
                lambda nb: empty_table(cur),
                lambda subset: batch_insert(cur, subset),
                players_by_tier,
            )
            print("Batch insert players (ms/op):", res_batch_players)

            # Single insert
            res_single_players = benchmark(
                lambda nb: empty_table(cur),
                lambda subset: single_insert(cur, subset),
                players_by_tier,
            )
            print("Single insert players (ms/op):", res_single_players)

            # Batch update
            res_batch_updates = benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: batch_updates(cur, subset),
                updates_by_tier,
            )
            print("Batch update players (ms/op):", res_batch_updates)

            # Single update
            res_single_updates = benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: single_update(cur, subset),
                updates_by_tier,
            )
            print("Single update players (ms/op):", res_single_updates)


if __name__ == "__main__":
    main()
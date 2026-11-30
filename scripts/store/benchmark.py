import singlestoredb as s2
from .. import utils
from .. import plots

CONFIG = {
    "user": "root",
    "password": "docker",
    "host": "localhost",
    "port": 3306,
}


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


def batch_update(cur, updates):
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
            KEY idx_rating (rating)
        );
        """
    )


def main():
    players = utils.load_players(utils.OUTPUT_DIR / "players.csv")
    updates = utils.load_updates(utils.OUTPUT_DIR / "updates.csv")
    players_by_tier, updates_by_tier = utils.build_tiers(players, updates)

    with s2.connect(**CONFIG) as conn:
        with conn.cursor() as cur:
            init_db(cur)

            # Batch insert
            res_batch_insert = utils.benchmark(
                lambda nb: empty_table(cur),
                lambda subset: batch_insert(cur, subset),
                players_by_tier,
            )
            plots.save_times(utils.STORE_RESULTS_DIR / "batch_insert.csv", res_batch_insert)
            print("Batch insert players (ms/op):", res_batch_insert)

            # Single insert
            res_single_insert = utils.benchmark(
                lambda nb: empty_table(cur),
                lambda subset: single_insert(cur, subset),
                players_by_tier,
            )
            plots.save_times(utils.STORE_RESULTS_DIR / "single_insert.csv", res_single_insert)
            print("Single insert players (ms/op):", res_single_insert)

            # Batch update
            res_batch_update = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: batch_update(cur, subset),
                updates_by_tier,
            )
            plots.save_times(utils.STORE_RESULTS_DIR / "batch_update.csv", res_batch_update)
            print("Batch update players (ms/op):", res_batch_update)

            # Single update
            res_single_update = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: single_update(cur, subset),
                updates_by_tier,
            )
            plots.save_times(utils.STORE_RESULTS_DIR / "single_update.csv", res_single_update)
            print("Single update players (ms/op):", res_single_update)


if __name__ == "__main__":
    main()
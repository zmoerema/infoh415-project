import psycopg2
import random

from .. import utils
from .. import plots
from psycopg2.extras import execute_values

CONFIG = {
    "user": "docker",
    "password": "docker",
    "host": "localhost",
    "port": 5432,
    "database": "leaderboard",
}


def batch_insert(cur, players):
    cur.execute("BEGIN")
    execute_values(
        cur,
        "INSERT INTO players (name, rating) VALUES %s",
        players,
        page_size=10_000,
    )
    cur.execute("COMMIT")


def single_insert(cur, players):
    for player in players:
        cur.execute(
            "INSERT INTO players (name, rating) VALUES (%s, %s)",
            player,
        )


def batch_update(cur, updates):
    cur.execute("BEGIN")
    execute_values(
        cur,
        """
        UPDATE players SET rating = players.rating + v.diff
        FROM (
            SELECT name, SUM(diff)::int AS diff
            FROM (VALUES %s) AS t(name, diff)
            GROUP BY name
        ) AS v
        WHERE players.name = v.name
        """,
        updates,
        page_size=10_000,
    )
    cur.execute("COMMIT")


def single_update(cur, updates):
    for name, diff in updates:
        cur.execute(
            "UPDATE players SET rating = rating + %s WHERE name = %s",
            (diff, name),
        )


def fetch_rank(cur, name):
    cur.execute(
        """
        SELECT COUNT(*) + 1 AS rank
        FROM players
        WHERE rating > (SELECT rating FROM players WHERE name = %s)
        """,
        (name,),
    )
    return cur.fetchone()[0]


def fetch_score(cur, name):
    cur.execute(
        "SELECT rating FROM players WHERE name = %s",
        (name,),
    )
    return cur.fetchone()[0]


def fetch_range(cur, start_elo, end_elo):
    cur.execute(
        "SELECT name, rating FROM players WHERE rating BETWEEN %s AND %s",
        (start_elo, end_elo),
    )
    return cur.fetchall()


def fetch_top_n(cur, n):
    cur.execute(
        "SELECT name, rating FROM players ORDER BY rating DESC LIMIT %s",
        (n,),
    )
    return cur.fetchall()


def empty_table(cur):
    cur.execute("TRUNCATE TABLE players")


def reset_table(cur, players):
    empty_table(cur)
    batch_insert(cur, players)


def init_db(cur):
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            name VARCHAR(255) PRIMARY KEY,
            rating INT NOT NULL
        );
        """
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_rating ON players (rating);")


def main():
    players = utils.load_players(utils.OUTPUT_DIR / "players.csv")
    updates = utils.load_updates(utils.OUTPUT_DIR / "updates.csv")
    players_by_tier, updates_by_tier = utils.build_tiers(players, updates)

    with psycopg2.connect(**CONFIG) as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SET synchronous_commit = off")
            init_db(cur)

            # Batch insert
            res_batch_insert = utils.benchmark(
                lambda nb: empty_table(cur),
                lambda subset: batch_insert(cur, subset),
                players_by_tier,
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "batch_insert.csv", res_batch_insert)
            print("Batch insert players (ms/op):", res_batch_insert)

            # Single insert
            res_single_insert = utils.benchmark(
                lambda nb: empty_table(cur),
                lambda subset: single_insert(cur, subset),
                players_by_tier,
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "single_insert.csv", res_single_insert)
            print("Single insert players (ms/op):", res_single_insert)

            # Batch update
            res_batch_update = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: batch_update(cur, subset),
                updates_by_tier,
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "batch_update.csv", res_batch_update)
            print("Batch update players (ms/op):", res_batch_update)

            # Single update
            res_single_update = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: single_update(cur, subset),
                updates_by_tier,
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "single_update.csv", res_single_update)
            print("Single update players (ms/op):", res_single_update)

            # Fetch rank
            res_fetch_rank = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: fetch_rank(cur, random.choice(subset)[0]),
                players_by_tier,
                per_object=False
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "fetch_rank.csv", res_fetch_rank)
            print("Fetch rank (ms/op):", res_fetch_rank)

            # Fetch score
            res_fetch_score = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: fetch_score(cur, random.choice(subset)[0]),
                players_by_tier,
                per_object=False
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "fetch_score.csv", res_fetch_score)
            print("Fetch score (ms/op):", res_fetch_score)

            # Fetch range
            res_fetch_range = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: fetch_range(cur, 1500, 2000),
                players_by_tier,
                per_object=False
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "fetch_range.csv", res_fetch_range)
            print("Fetch range (ms/op):", res_fetch_range)
            
            # Fetch top N
            res_fetch_top_n = utils.benchmark(
                lambda nb: reset_table(cur, players_by_tier[nb]),
                lambda subset: fetch_top_n(cur, 10),
                players_by_tier,
                per_object=False
            )
            plots.save_times(utils.POSTGRES_RESULTS_DIR / "fetch_top_n.csv", res_fetch_top_n)
            print("Fetch top N (ms/op):", res_fetch_top_n)


if __name__ == "__main__":
    main()
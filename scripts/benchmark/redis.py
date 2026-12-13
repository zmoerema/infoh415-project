import random
import redis

from .. import utils
from .. import plots

CONFIG = {
    "password": "docker",
    "host": "localhost",
    "port": 6379,
    "decode_responses": True
}


def batch_insert(r, key, players):
    with r.pipeline(transaction=False) as pipe:
        for name, rating in players:
            pipe.zadd(key, {name: rating})

        pipe.execute()


def single_insert(r, key, players):
    for name, rating in players:
        r.zadd(key, {name: rating})


def batch_update(r, key, updates):
    with r.pipeline(transaction=False) as pipe:
        for name, diff in updates:
            pipe.zincrby(key, diff, name)

        pipe.execute()


def single_update(r, key, updates):
    for name, diff in updates:
        r.zincrby(key, diff, name)


def fetch_rank(r, key, name):
    score = r.zscore(key, name)
    return r.zcount(key, f"({score}", "+inf") + 1


def fetch_score(r, key, name):
    return r.zscore(key, name)


def fetch_range(r, key, start_elo, end_elo):
   return r.zrevrangebyscore(key, end_elo, start_elo, withscores=True)


def fetch_top_n(r, key, n):
    return r.zrevrange(key, 0, n - 1, withscores=True)


def empty_table(r, key):
    r.delete(key)


def reset_table(r, key, players):
    empty_table(r, key)
    batch_insert(r, key, players)


def main():
    players = utils.load_players(utils.OUTPUT_DIR / "players.csv")
    updates = utils.load_updates(utils.OUTPUT_DIR / "updates.csv")
    players_by_tier, updates_by_tier = utils.build_tiers(players, updates)

    with redis.Redis(**CONFIG) as conn:
        key = "leaderboard:batch_vs_single"

        # Batch insert
        res_batch_players = utils.benchmark(
            lambda nb: empty_table(conn, key),
            lambda subset: batch_insert(conn, key, subset),
            players_by_tier,
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "batch_insert.csv", res_batch_players)
        print("Batch insert players (ms/op):", res_batch_players)

        # Single insert
        res_single_players = utils.benchmark(
            lambda nb: empty_table(conn, key),
            lambda subset: single_insert(conn, key, subset),
            players_by_tier,
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "single_insert.csv", res_single_players)
        print("Single insert players (ms/op):", res_single_players)

        # Batch update
        res_batch_updates = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: batch_update(conn, key, subset),
            updates_by_tier,
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "batch_update.csv", res_batch_updates)
        print("Batch update players (ms/op):", res_batch_updates)

        # Single update
        res_single_updates = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: single_update(conn, key, subset),
            updates_by_tier,
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "single_update.csv", res_single_updates)
        print("Single update players (ms/op):", res_single_updates)

        # Fetch rank
        res_fetch_rank = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: fetch_rank(conn, key, random.choice(subset)[0]),
            players_by_tier,
            per_object=False
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "fetch_rank.csv", res_fetch_rank)
        print("Fetch rank (ms/op):", res_fetch_rank)

        # Fetch score
        res_fetch_score = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: fetch_score(conn, key, random.choice(subset)[0]),
            players_by_tier,
            per_object=False
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "fetch_score.csv", res_fetch_score)
        print("Fetch score (ms/op):", res_fetch_score)

        # Fetch range
        res_fetch_range = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: fetch_range(conn, key, 1500, 2000),
            players_by_tier,
            per_object=False
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "fetch_range.csv", res_fetch_range)
        print("Fetch range (ms/op):", res_fetch_range)
        
        # Fetch top N
        res_fetch_top = utils.benchmark(
            lambda nb: reset_table(conn, key, players_by_tier[nb]),
            lambda subset: fetch_top_n(conn, key, 10),
            players_by_tier,
            per_object=False
        )
        plots.save_times(utils.REDIS_RESULTS_DIR / "fetch_top_n.csv", res_fetch_top)
        print("Fetch top N (ms/op):", res_fetch_top)


if __name__ == "__main__":
    main()
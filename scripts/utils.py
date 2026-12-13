import csv
import os
import statistics
import time
from pathlib import Path

DATA_DIR = Path("data").resolve()
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
RESULTS_DIR = DATA_DIR / "results"
PLOTS_DIR = DATA_DIR / "plots"

POSTGRES_RESULTS_DIR = RESULTS_DIR / "postgres"
REDIS_RESULTS_DIR = RESULTS_DIR / "redis"
STORE_RESULTS_DIR = RESULTS_DIR / "store"

POSTGRES_PLOTS_DIR = PLOTS_DIR / "postgres"
REDIS_PLOTS_DIR = PLOTS_DIR / "redis"
STORE_PLOTS_DIR = PLOTS_DIR / "store"

NB_OBJECTS = [1_000, 10_000, 100_000, 1_000_000]  # 1K, 10K, 100K, and 1M

NB_RUNS_COLD = 1
NB_RUNS_WARM = 5
NB_RUNS_TOTAL = NB_RUNS_COLD + NB_RUNS_WARM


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


def benchmark(prepare, operation, objects, per_object=True):
    averages = {}

    for nb_object in NB_OBJECTS:
        subset = objects[nb_object]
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
        if per_object:
            # For write operations, we divide the total time by the number of objects to get average latency per operation
            averages[nb_object] = statistics.mean(times) * 1000 / len(subset)
        else:
            # For read operations, we just take the average time in milliseconds
            averages[nb_object] = statistics.mean(times) * 1000

    return averages

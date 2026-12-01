import matplotlib.pyplot as plt
import csv
import os

from . import utils

def save_times(csv_filename, times: dict) -> None:
    os.makedirs(utils.REDIS_RESULTS_DIR, exist_ok=True)
    os.makedirs(utils.STORE_RESULTS_DIR, exist_ok=True)
    os.makedirs(utils.POSTGRES_RESULTS_DIR, exist_ok=True)
    with open(csv_filename, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nb_object", "time"])
        for nb_object, time in times.items():
            w.writerow([nb_object, time])


def load_times(csv_filename: str) -> dict:
    with open(csv_filename, newline="") as f:
        return {int(row["nb_object"]): float(row["time"]) for row in csv.DictReader(f)}


def plot_single_times(times: dict, title: str, png_filename: str, ) -> None:
    nb_objects = sorted(times)
    op_times = [times[nb_object] for nb_object in nb_objects]

    plt.figure()
    plt.plot(nb_objects, op_times)
    plt.xscale("log")
    plt.xticks(nb_objects, [f"{nb_object:,}" for nb_object in nb_objects])
    plt.xlabel("Number of objects")
    plt.ylabel("Average time (ms)")
    plt.title(title)
    plt.savefig(png_filename)
    plt.close()


def plot_all_times(postgres_times: dict, redis_times: dict, store_times: dict, title: str, png_filename: str, ) -> None:
    postgres_nb_objects = sorted(postgres_times)
    postgres_op_times = [postgres_times[nb_object] for nb_object in postgres_nb_objects]

    redis_nb_objects = sorted(redis_times)
    redis_op_times = [redis_times[nb_object] for nb_object in redis_nb_objects]

    store_nb_objects = sorted(store_times)
    store_op_times = [store_times[nb_object] for nb_object in store_nb_objects]


    plt.figure()
    plt.plot(postgres_nb_objects, postgres_op_times, label="PostgreSQL")
    plt.plot(redis_nb_objects, redis_op_times, label="Redis")
    plt.plot(store_nb_objects, store_op_times, label="SingleStore")
    nb_objects = sorted(set(postgres_nb_objects) | set(redis_nb_objects) | set(store_nb_objects))
    plt.xscale("log")
    plt.xticks(nb_objects, [f"{nb_object:,}" for nb_object in nb_objects])
    plt.xlabel("Number of objects")
    plt.ylabel("Average time (ms)")
    plt.legend()
    plt.title(title)
    plt.savefig(png_filename)
    plt.close()


def main():
    os.makedirs(utils.PLOTS_DIR, exist_ok=True)
    os.makedirs(utils.POSTGRES_PLOTS_DIR, exist_ok=True)
    os.makedirs(utils.REDIS_PLOTS_DIR, exist_ok=True)
    os.makedirs(utils.STORE_PLOTS_DIR, exist_ok=True)

    for operation in ["batch_insert", "single_insert", "batch_update", "single_update", "fetch_rank", "fetch_score", "fetch_range", "fetch_top_n"]:
        postgres_times = load_times(utils.POSTGRES_RESULTS_DIR + f"{operation}.csv")
        redis_times = load_times(utils.REDIS_RESULTS_DIR + f"{operation}.csv")
        store_times = load_times(utils.STORE_RESULTS_DIR + f"{operation}.csv")
        plot_single_times(postgres_times, "PostgreSQL " + operation.replace("_", " ").title(), utils.POSTGRES_PLOTS_DIR + f"{operation}.png")
        plot_single_times(redis_times, "Redis " + operation.replace("_", " ").title(), utils.REDIS_PLOTS_DIR + f"{operation}.png")
        plot_single_times(store_times, "SingleStore " + operation.replace("_", " ").title(), utils.STORE_PLOTS_DIR + f"{operation}.png")
        plot_all_times(postgres_times, redis_times, store_times, operation.replace("_", " ").title(), utils.POSTGRES_PLOTS_DIR + f"{operation}.png")


if __name__ == "__main__":
    main()
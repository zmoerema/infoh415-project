import matplotlib.pyplot as plt
import csv
import os

DATA_DIR = "data/"

RESULTS_DIR = DATA_DIR + "results/"
REDIS_RESULTS_DIR = RESULTS_DIR + "redis/"
STORE_RESULTS_DIR = RESULTS_DIR + "store/"

PLOTS_DIR = DATA_DIR + "plots/"
REDIS_PLOTS_DIR = PLOTS_DIR + "redis/"
STORE_PLOTS_DIR = PLOTS_DIR + "store/"


def save_times(csv_filename, times: dict) -> None:
    os.makedirs(REDIS_RESULTS_DIR, exist_ok=True)
    os.makedirs(STORE_RESULTS_DIR, exist_ok=True)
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


def plot_both_times(redis_times: dict, store_times: dict, title: str, png_filename: str, ) -> None:
    redis_nb_objects = sorted(redis_times)
    redis_op_times = [redis_times[nb_object] for nb_object in redis_nb_objects]

    store_nb_objects = sorted(store_times)
    store_op_times = [store_times[nb_object] for nb_object in store_nb_objects]

    plt.figure()
    plt.plot(redis_nb_objects, redis_op_times, label="Redis")
    plt.plot(store_nb_objects, store_op_times, label="SingleStore")
    nb_objects = sorted(set(redis_nb_objects) | set(store_nb_objects))
    plt.xscale("log")
    plt.xticks(nb_objects, [f"{nb_object:,}" for nb_object in nb_objects])
    plt.xlabel("Number of objects")
    plt.ylabel("Average time (ms)")
    plt.legend()
    plt.title(title)
    plt.savefig(png_filename)
    plt.close()


def main():
    redis_batch_insert_times = load_times(REDIS_RESULTS_DIR + "batch_insert.csv")
    redis_single_insert_times = load_times(REDIS_RESULTS_DIR + "single_insert.csv")
    redis_batch_update_times = load_times(REDIS_RESULTS_DIR + "batch_update.csv")
    redis_single_update_times = load_times(REDIS_RESULTS_DIR + "single_update.csv")

    store_batch_insert_times = load_times(STORE_RESULTS_DIR + "batch_insert.csv")
    store_single_insert_times = load_times(STORE_RESULTS_DIR + "single_insert.csv")
    store_batch_update_times = load_times(STORE_RESULTS_DIR + "batch_update.csv")
    store_single_update_times = load_times(STORE_RESULTS_DIR + "single_update.csv")

    plot_single_times(redis_batch_insert_times, "Redis Batch Insert", REDIS_PLOTS_DIR + "batch_insert.png")
    plot_single_times(redis_single_insert_times, "Redis Single Insert", REDIS_PLOTS_DIR + "single_insert.png")
    plot_single_times(redis_batch_update_times, "Redis Batch Update", REDIS_PLOTS_DIR + "batch_update.png")
    plot_single_times(redis_single_update_times, "Redis Single Update", REDIS_PLOTS_DIR + "single_update.png")
    
    plot_single_times(store_batch_insert_times, "SingleStore Batch Insert", STORE_PLOTS_DIR + "batch_insert.png")
    plot_single_times(store_single_insert_times, "SingleStore Single Insert", STORE_PLOTS_DIR + "single_insert.png")
    plot_single_times(store_batch_update_times, "SingleStore Batch Update", STORE_PLOTS_DIR + "batch_update.png")
    plot_single_times(store_single_update_times, "SingleStore Single Update", STORE_PLOTS_DIR + "single_update.png")

    plot_both_times(redis_batch_insert_times, store_batch_insert_times, "Batch insert", PLOTS_DIR + "batch_insert.png")
    plot_both_times(redis_single_insert_times, store_single_insert_times, "Single insert", PLOTS_DIR + "single_insert.png")
    plot_both_times(redis_batch_update_times, store_batch_update_times, "Batch update", PLOTS_DIR + "batch_update.png")
    plot_both_times(redis_single_update_times, store_single_update_times, "Single update", PLOTS_DIR + "single_update.png")

if __name__ == "__main__":
    main()
import matplotlib.pyplot as plt
import csv
import os

def save_times(csv_filename, times: dict) -> None:
    os.makedirs("data/results", exist_ok=True)
    with open(csv_filename, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nb_object", "time"])
        for nb_object, time in times.items():
            w.writerow([nb_object, time])


def load_times(csv_filename: str) -> dict:
    with open(csv_filename, newline="") as f:
        return {int(row["nb_ojects"]): float(row["time"]) for row in csv.DictReader(f)}


def plot_times(title: str, times: dict) -> None:
    nb_objects = list(times.keys())
    op_times = list(times.values())

    plt.figure()
    plt.plot(nb_objects, op_times)
    plt.xlabel("Number of objects")
    plt.ylabel("Average time (ms)")
    plt.title(title)
    plt.savefig(title)


def main():
    batch_insert_times = load_times("data/results/batch_insert.csv")
    single_insert_times = load_times("data/results/single_insert.csv")
    batch_update_times = load_times("data/results/batch_update.csv")
    single_update_times = load_times("data/results/single_update.csv")

    plot_times("Batch insert", batch_insert_times)
    plot_times("Single insert", single_insert_times)
    plot_times("Batch update", batch_update_times)
    plot_times("Single update", single_update_times)

if __name__ == "__main__":
    main()
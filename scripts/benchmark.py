import singlestoredb
import statistics
import csv

NB_OBJECTS = [1000, 10000, 100000, 1000000000]  #  1K, 10K, 100K, and 1M
NB_RUNS_COLD = 1, NB_RUNS_WARM = 5,
NB_RUNS_TOTAL = NB_RUNS_COLD + NB_RUNS_WARM

def benchmark(db, object):
    all_durations = {}

    for nb_object in NB_OBJECTS:
        durations = []
        for nb_runs in range(NB_RUNS_TOTAL):
            # TODO: perform run
            duration = 0
        
            if nb_runs < NB_RUNS_COLD:
                # cold runs: discard time
                continue
            else:
                # warm runs: store time
                durations.append(duration)

        all_durations[nb_object] = statistics.mean(durations)

    return all_durations

def main():
    db = singlestoredb.connect(host='localhost', port='3306', user='root', password='docker', database='...')

    # players
    with open("data/output/players.csv", newline="") as f:
        players = []

        for row in csv.DictReader(f):
            name = row["name"]
            rating = float(row["rating"])

            players.append((name, rating))
    
    # updates
    with open("data/output/updates.csv", newline="") as f:
        updates = []

        for row in csv.DictReader(f): 
            date = row["date"]
            hour = row["time"]
            name = row["name"]
            diff = int(row["diff"])

            updates.append((date, hour, name, diff))

    # benchmark
    benchmark(db, players)
    benchmark(db, updates)

if __name__ == "__main__":
    main()

import csv
import time
import statistics
from pathlib import Path
import redis

# Connexion à Redis
r = redis.Redis(host="localhost",port=6379,password="docker", decode_responses=True)

# fichiers CSV
data = Path(__file__).resolve().parent.parent / "data"

# update
with open(data / "updates.csv", newline="") as f:

    updates = []

    for row in csv.DictReader(f): 
        date = row["date"]
        hour = row["time"]
        name = row["name"]
        diff = int(row["diff"])

        updates.append((date, hour, name, diff))
        

# players
with open(data / "players.csv", newline="") as f:
    players = []

    for row in csv.DictReader(f):
        name = row["name"]
        rating = float(row["rating"])

        players.append((name, rating))


#########################################################
#############  solo vs pipline ##########################
#########################################################


NB_PLAYERS = 1000
NB_UPDATES = 1000

test_key = "leaderboard:individual_vs_batch"

test_players = players[:NB_PLAYERS]
selected_names = set()

for name, rating in test_players:
    selected_names.add(name)

test_updates = []

for date, hour, name, diff in updates:
    if name in selected_names:
        test_updates.append((name, diff))

    if len(test_updates) == NB_UPDATES:
        break




def reset_empty():
    r.delete(test_key)


def reset_players():
    r.delete(test_key)

    with r.pipeline(transaction=False) as pipe:
        for name, rating in test_players:
            pipe.zadd(test_key, {name: rating})

        pipe.execute()


# insertion with ZADD

# indi 
def insert_individual():
    for name, rating in test_players:
        r.zadd(test_key, {name: rating})


# pipeline
def insert_batch():
    with r.pipeline(transaction=False) as pipe:
        for name, rating in test_players:
            pipe.zadd(test_key, {name: rating})

        pipe.execute()


# update with zincrby

# indi 
def update_individual():
    for name, diff in test_updates:
        r.zincrby(test_key, diff, name)


# pipeline
def update_batch():
    with r.pipeline(transaction=False) as pipe:
        for name, diff in test_updates:
            pipe.zincrby(test_key, diff, name)

        pipe.execute()




def benchmark(prepare, operation, count):
    times = []

    for repetition in range(6):
        prepare()

        start = time.perf_counter()
        operation()
        duration = time.perf_counter() - start

        # skip the first 
        if repetition > 0:
            times.append(duration)

    # mean in miliseconde
    average = statistics.mean(times)
    return average * 1000 / count


print("result :")

# ZADD i
result = benchmark(reset_empty, insert_individual, NB_PLAYERS)
print(f"ZADD i : {result:.8f} ")

# ZADD p
result = benchmark(reset_empty, insert_batch, NB_PLAYERS)
print(f"ZADD p : {result:.8f} ")

# ZINCRBY i
result = benchmark(reset_players, update_individual, NB_UPDATES)
print(f"ZINCRBY i : {result:.8f} ")

# ZINCRBY p
result = benchmark(reset_players, update_batch, NB_UPDATES)
print(f"ZINCRBY p : {result:.8f} ")


r.delete(test_key)


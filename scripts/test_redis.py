import redis
import time

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
print(r.ping())

start1 =  time.perf_counter()

r.zadd("leaderboard", {"magnus": 2850})

print(time.perf_counter() - start1)

start =  time.perf_counter()

r.zadd("leaderboard", {"lina": 1700})

print(time.perf_counter() - start)
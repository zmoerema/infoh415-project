import redis
import time

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
print(r.ping())
'''
start1 =  time.perf_counter()

r.zadd("leaderboard", {"magnus": 2850})

print(time.perf_counter() - start1)


start =  time.perf_counter()

r.zadd("leaderboard", {"lina": 1700})

print(time.perf_counter() - start);


start2 =  time.perf_counter();

r.zscore("leaderboard", "anna");

print(time.perf_counter() - start2);
'''
totalZincrby = 0.0;
totalZrevrank = 0.0;

for x in range(6):
  print("Run ", x, ":" );

  startZincrby =  time.perf_counter();
  r.zincrby("leaderboard", 150, "frances");
  runZincrby = time.perf_counter() - startZincrby
  print(runZincrby);
  
  startZrevrank =  time.perf_counter()
  r.zrevrank("leaderboard", "frances");
  runZrevrank = time.perf_counter() - startZrevrank
  print(runZrevrank);
  
  if x != 0 :
    totalZincrby += runZincrby;
    totalZrevrank += runZrevrank;

print("Average run of ZINCRBY: ", totalZincrby/5);
print("Average run of ZREVRANK: ", totalZrevrank/5);
  


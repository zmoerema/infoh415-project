import redis
import time
import random

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
print(r.ping())

number_of_players = 1000
# Delete first the key leaderboard for cleanslate
r.delete("leaderboard")

# Create Players 
for x in range(number_of_players):
  random_score = random.randint(1000, 2000)
  r.zadd("leaderboard", { "Player" + str(x + 1): random_score})

totalZrevrank = 0.0;

for x in range(6):
  print("Run ", x, ":" );
  
  startZrevrank =  time.perf_counter()
  r.zrevrank("leaderboard", "player500");
  runZrevrank = time.perf_counter() - startZrevrank
  print(runZrevrank);
  
  if x != 0 :
    totalZrevrank += runZrevrank;

print("Average run of ZREVRANK: ", totalZrevrank/5);

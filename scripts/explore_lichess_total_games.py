import io
from zstandard import ZstdDecompressor

file = open("data/raw/lichess_db_standard_rated_2013-01.pgn.zst", "rb")
decompressed_file = ZstdDecompressor().stream_reader(file)
text_file = io.TextIOWrapper(decompressed_file, encoding="utf-8")

count = 0
for line in text_file:
    if line.startswith("[Event"): count += 1
      
print(f"Number of games in the file: {count}")
    

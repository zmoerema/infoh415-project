import io
from zstandard import ZstdDecompressor

file = open("data/raw/lichess_db_standard_rated_2013-01.pgn.zst", "rb")
decompressed_file = ZstdDecompressor().stream_reader(file)
text_file = io.TextIOWrapper(decompressed_file, encoding="utf-8")

count = 0
for line in text_file:
    if count >= 20: break
    print(line, end="")
    count += 1
    

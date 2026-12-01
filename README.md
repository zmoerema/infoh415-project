# In-Memory Databases: SingleStore vs. Redis

- **Team members:**
    - Frances Joffany Navarro
    - Coline Clerbaux
    - Robin Sallé
    - Zoé Moeremans
- **Submission deadline:** December 14, 2026

## Docker Setup

### Clone the repository

```bash
git clone git@github.com:zmoerema/infoh415-project.git
cd infoh415-project/docker
```

### Setup environment variables

```bash
cp .env.example .env
```

> **Note:** You can edit the `.env` file to change the default ports and passwords for the database services if needed.

### Start the database services

To start all three database services in the background:

```bash
docker compose up -d
```

To start an individual database service:

```bash
docker compose up -d singlestore    # Starts SingleStore
docker compose up -d redis          # Starts Redis
docker compose up -d postgres       # Starts PostgreSQL
```

### Check status and logs

First, you can check the status of all running containers with the following command:

```bash
docker compose ps
```

Then, you can view the logs of each database service to ensure they are running correctly:

```bash
docker compose logs -f singlestore
docker compose logs -f redis
docker compose logs -f postgres
```

### Stop the database services

To stop all three database services:

```bash
docker compose stop
```

To stop an individual database service:

```bash
docker compose stop singlestore     # Stops SingleStore
docker compose stop redis           # Stops Redis
docker compose stop postgres        # Stops PostgreSQL
```

If you want to completely remove the containers but keep the data volumes:

```bash
docker compose down [singlestore|redis|postgres]
```

If you want to remove the containers and the associated data volumes:

```bash
docker compose down -v [singlestore|redis|postgres]
```

## Database Connections

### SingleStore

#### Container CLI

Connect and authenticate via prompt:

```bash
docker exec -it singlestore_db singlestore -u root -p
# Password: docker
```

#### SingleStore Studio GUI

Open [SingleStore Studio](http://localhost:8080) in your browser.
* **Username:** `root`
* **Password:** `docker`

### Redis

#### Container CLI

Connect and authenticate via prompt:

```bash
docker exec -it redis_db redis-cli --askpass
# Password: docker
```

#### RedisInsight GUI

* **Host:** `localhost`
* **Port:** `6379`
* **Username:** `default`
* **Password:** `docker`

### PostgreSQL

#### Container CLI

Connect and authenticate via prompt:

```bash
docker exec -it postgres_db psql -U docker -d leaderboard
# Password: docker
```

#### pgAdmin GUI

* **Host:** `localhost`
* **Port:** `5432`
* **Database:** `leaderboard`
* **Username:** `docker`
* **Password:** `docker`

## Tool Benchmarks

From the repository root, configure the database environment and install the Python dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The benchmark scripts use the default database ports and passwords in `.env.example`. If you change them, update the connection settings in the benchmark scripts too.

Place the compressed Lichess dataset at `data/input/lichess_dataset.zst`. The scripts resolve data paths relative to the repository root, not the current working directory. To use a different data directory for every script, set `INFOH415_DATA_DIR` to the directory containing the `input/`, `output/`, `results/`, and `plots/` folders; relative values are resolved from the repository root. For example:

```bash
export INFOH415_DATA_DIR=/path/to/project-data
```

From the repository root, generate the CSV files with:

```bash
python -m scripts.build
```

The script creates `data/output/players.csv` and `data/output/updates.csv`. It also accepts explicit input and output file paths, but use `INFOH415_DATA_DIR` when you want the benchmarks and plots to use a different data location too.

Start Redis and SingleStore as described in [Docker Setup](#docker-setup), then run the benchmarks from the repository root:

```bash
python -m scripts.redis.benchmark
python -m scripts.store.benchmark
```

The results are saved under `data/results/`. Plot the results with:

```bash
python -m scripts.plots
```

Plots are saved under `data/plots/`.
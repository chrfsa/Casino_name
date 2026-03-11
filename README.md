# Python Royal Casino

A number-guessing casino game built with a premium Streamlit interface, a FastAPI backend, and persistent PostgreSQL storage.

---

## Features

- 3 difficulty levels progressively unlocked (Beginner, Challenger, Master)
- 10-second timer per guess — the pressure is real
- Dynamic betting system with variable gain multipliers based on level and speed
- Full player statistics: win rate, max gain, average bet, and more
- Real-time leaderboard across all players
- PostgreSQL persistence — data survives restarts
- CLI terminal mode included as a bonus

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | [Streamlit](https://streamlit.io/) |
| Backend | [FastAPI](https://fastapi.tiangolo.com/) + Uvicorn |
| Database | PostgreSQL 15 (via Docker) |
| ORM | SQLAlchemy |
| Dependency management | [uv](https://github.com/astral-sh/uv) |

---

## Quick Start

### Prerequisites

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [Docker](https://docs.docker.com/get-docker/) + Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/your-username/python-royal-casino.git
cd python-royal-casino
```

### 2. Start the database

```bash
docker compose up -d
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Start the backend (Terminal 1)

```bash
cd back
uv run uvicorn main:app --reload --port 8000
```

### 5. Start the frontend (Terminal 2)

```bash
cd front
uv run streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## How to Play

1. Enter a username — an account is created automatically with **10.00 EUR** starting balance
2. Choose a difficulty level and place your bet
3. Guess the secret number within 10 seconds per attempt
4. Win multipliers based on how fast you guess and the difficulty level
5. Unlock higher levels by winning rounds

### Gain Multipliers

| Level | Range | Attempts | 1st guess | 2nd guess | 3rd+ guess |
|---|---|---|---|---|---|
| Beginner | 1 – 10 | 3 | x2 | x1 | x0.5 |
| Challenger | 1 – 20 | 5 | x4 | x2 | x1 |
| Master | 1 – 30 | 7 | x6 | x3 | x2 |

---

## Project Structure

```
python_ec/
├── back/
│   ├── main.py            # FastAPI application (join, start_level, play, leaderboard)
│   ├── database.py        # SQLAlchemy model and PostgreSQL connection
│   ├── terminal_app.py    # Standalone CLI version of the game
│   └── core/
│       ├── Player.py      # Player class with stats and game history
│       └── Casino.py      # Game logic (levels, gains, timer handling)
├── front/
│   └── app.py             # Streamlit frontend
├── docker-compose.yaml    # PostgreSQL service definition
└── pyproject.toml         # Project dependencies (uv)
```

---

## API Reference

Interactive documentation is available at **http://localhost:8000/docs** once the backend is running.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Server health check |
| `POST` | `/join?name=...` | Login or create a player account |
| `POST` | `/start_level` | Start a round with a bet and level selection |
| `POST` | `/play` | Submit a guess |
| `GET` | `/leaderboard` | Retrieve the global leaderboard |

---

## Terminal Mode

To play without the web interface:

```bash
cd back
uv run python terminal_app.py
```

---

## Configuration

The PostgreSQL connection is defined in `back/database.py`:

```python
DATABASE_URL = "postgresql://admin:password@localhost:5432/casino_royal"
```

These credentials match the values in `docker-compose.yaml`. Update both files together if you change them.

---

## License

MIT

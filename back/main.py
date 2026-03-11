from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
import time
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, PlayerDB
from core.Player import Player
from core.Casino import CasinoGame

# ─────────────────────────────────────────────────────────────────
#  SETUP
# ─────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(asctime)s | %(message)s")
log = logging.getLogger(__name__)

app = FastAPI(title="Casino Royal API", version="2.0")
sessions: dict[str, CasinoGame] = {}

MISE_MIN = 0.50
MISE_MAX = 1_000.0
PSEUDO_MAX_LEN = 30


# ─────────────────────────────────────────────────────────────────
#  DB DEPENDENCY
# ─────────────────────────────────────────────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────
#  GLOBAL EXCEPTION HANDLERS
# ─────────────────────────────────────────────────────────────────
@app.exception_handler(SQLAlchemyError)
async def db_error_handler(request: Request, exc: SQLAlchemyError):
    log.error(f"Database error on {request.url}: {exc}")
    return JSONResponse(
        status_code=503,
        content={"detail": "Database error. Please try again later."},
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    log.error(f"Unexpected error on {request.url}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected server error occurred."},
    )


# ─────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────
def _validate_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise HTTPException(400, "Pseudo cannot be empty.")
    if len(name) > PSEUDO_MAX_LEN:
        raise HTTPException(400, f"Pseudo too long (max {PSEUDO_MAX_LEN} characters).")
    forbidden = {"<", ">", "'", '"', ";", "--", "/*"}
    if any(c in name for c in forbidden):
        raise HTTPException(400, "Pseudo contains forbidden characters.")
    return name


def _get_session(name: str) -> CasinoGame:
    if name not in sessions:
        raise HTTPException(404, "Session expired. Please log in again.")
    return sessions[name]


def _get_db_player(name: str, db: Session) -> PlayerDB:
    db_p = db.query(PlayerDB).filter(PlayerDB.name == name).first()
    if not db_p:
        raise HTTPException(404, f"Player '{name}' not found in database.")
    return db_p


# ─────────────────────────────────────────────────────────────────
#  ENDPOINTS
# ─────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/join")
def join(name: str, db: Session = Depends(get_db)):
    name = _validate_name(name)

    db_p = db.query(PlayerDB).filter(PlayerDB.name == name).first()
    if db_p:
        player = Player(
            name=db_p.name,
            solde=db_p.solde,
            history=db_p.history or [],
            date_inscription=db_p.date_inscription,
        )
        max_l = db_p.max_level_reached
    else:
        player = Player(name=name)
        max_l = 1
        db.add(PlayerDB(
            name=name,
            dotation=10.0,
            solde=10.0,
            history=[],
            max_level_reached=1,
            date_inscription=player.date_inscription,
        ))
        try:
            db.commit()
        except SQLAlchemyError as e:
            db.rollback()
            log.error(f"Failed to create player '{name}': {e}")
            raise HTTPException(500, "Failed to create account. Please try again.")

    sessions[name] = CasinoGame(player, level=max_l)
    log.info(f"Player '{name}' joined. Solde={player.solde:.2f} MaxLvl={max_l}")
    return {"player": player.to_dict(), "max_level": max_l, "game": sessions[name].to_dict()}


@app.post("/start_level")
def start_level(name: str, mise: float, level: int, db: Session = Depends(get_db)):
    name = _validate_name(name)
    jeu = _get_session(name)

    # --- Validate level ---
    if level not in [1, 2, 3]:
        raise HTTPException(400, "Invalid level. Must be 1, 2, or 3.")

    # --- Verify level is unlocked (from DB, not memory — avoids stale state) ---
    db_p = _get_db_player(name, db)
    if level > db_p.max_level_reached:
        raise HTTPException(
            400,
            f"Level {level} is locked. Win at level {level - 1} to unlock it."
        )

    # --- Sync in-memory balance with DB to prevent stale-state overbetting ---
    jeu.player.solde = db_p.solde

    # --- Validate mise ---
    if mise < MISE_MIN:
        raise HTTPException(400, f"Minimum bet is {MISE_MIN:.2f} EUR.")
    if mise > MISE_MAX:
        raise HTTPException(400, f"Maximum bet is {MISE_MAX:.2f} EUR.")
    if mise > jeu.player.solde:
        raise HTTPException(
            400,
            f"Bet ({mise:.2f} EUR) exceeds your balance ({jeu.player.solde:.2f} EUR)."
        )

    # --- Check player is not broke ---
    if jeu.player.solde <= 0:
        raise HTTPException(400, "Your balance is zero. You cannot place a bet.")

    jeu.level = level
    config = jeu.preparer_niveau(mise)
    jeu.deadline = time.time() + 10

    log.info(f"Player '{name}' started level {level} with mise={mise:.2f}")
    return {"config": config, "deadline": jeu.deadline}


@app.post("/play")
def play(name: str, nb_user: int, db: Session = Depends(get_db)):
    name = _validate_name(name)
    jeu = _get_session(name)

    if not hasattr(jeu, "deadline"):
        raise HTTPException(400, "No active round. Please place a bet first.")

    # --- Validate guess range ---
    config = jeu._config.get(jeu.level)
    if config and nb_user != -1:  # -1 is the timeout sentinel
        if not (1 <= nb_user <= config["max"]):
            raise HTTPException(
                400,
                f"Your guess must be between 1 and {config['max']}."
            )

    if time.time() > jeu.deadline:
        res = jeu.verifier_proposition(-1)
        if res["status"] != "round_over":
            res["message"] = "Time is up! You lost this attempt."
    else:
        res = jeu.verifier_proposition(nb_user)
        if res["status"] == "continue":
            jeu.deadline = time.time() + 10

    if res["status"] == "round_over":
        raise HTTPException(409, "This round is already over. Please start a new bet.")

    if res["status"] in ["success", "failed"]:
        try:
            db_p = _get_db_player(name, db)
            db_p.solde = jeu.player.solde
            db_p.history = list(jeu.player.history)
            if res["status"] == "success":
                db_p.max_level_reached = max(db_p.max_level_reached, jeu.level)
            db.commit()
            log.info(f"Player '{name}' round ended: {res['status']}. New solde={jeu.player.solde:.2f}")
        except SQLAlchemyError as e:
            db.rollback()
            log.error(f"Failed to save round for '{name}': {e}")
            res["warning"] = "Result could not be saved. Please contact support."

    res["new_deadline"] = getattr(jeu, "deadline", None)
    res["solde"] = jeu.player.solde
    res["nb_coup_restant"] = jeu.nb_coup_restant
    return res



@app.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    users = db.query(PlayerDB).all()
    if not users:
        return []

    board = []
    for u in users:
        p = Player(
            name=u.name,
            solde=u.solde,
            history=u.history or [],
            date_inscription=u.date_inscription,
        )
        data = p.to_dict()
        board.append({
            "name": data["name"],
            "solde": data["solde"],
            "taux": data["stats"]["taux_reussite"],
            "nb_parties": data["stats"]["nb_parties"],
            "max_gain": data["stats"]["max_gain"],
            "date": data["date_inscription"],
            "max_level": u.max_level_reached,
        })

    return sorted(board, key=lambda x: x["solde"], reverse=True)
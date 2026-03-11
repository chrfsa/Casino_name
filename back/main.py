from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import time
import sys
import os

# Allow importing from back/ when running from different directories
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, PlayerDB
from core.Player import Player
from core.Casino import CasinoGame

app = FastAPI(title="Casino Royal API", version="2.0")
sessions: dict[str, CasinoGame] = {}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/join")
def join(name: str, db: Session = Depends(get_db)):
    name = name.strip()
    if not name:
        raise HTTPException(400, "Le pseudo ne peut pas être vide.")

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
        new_player = PlayerDB(
            name=name,
            dotation=10.0,
            solde=10.0,
            history=[],
            max_level_reached=1,
            date_inscription=player.date_inscription,
        )
        db.add(new_player)
        db.commit()

    sessions[name] = CasinoGame(player, level=max_l)
    return {"player": player.to_dict(), "max_level": max_l, "game": sessions[name].to_dict()}


@app.post("/start_level")
def start_level(name: str, mise: float, level: int, db: Session = Depends(get_db)):
    if name not in sessions:
        raise HTTPException(404, "Session expirée. Veuillez vous reconnecter.")

    if level not in [1, 2, 3]:
        raise HTTPException(400, "Niveau invalide (1, 2 ou 3 uniquement).")

    jeu = sessions[name]

    # Check player can access this level
    db_p = db.query(PlayerDB).filter(PlayerDB.name == name).first()
    if db_p and level > db_p.max_level_reached:
        raise HTTPException(400, f"Vous n'avez pas encore débloqué le niveau {level}.")

    if mise > jeu.player.solde:
        raise HTTPException(400, f"Mise trop élevée. Votre solde : {jeu.player.solde:.2f} €")

    if mise < 0.5:
        raise HTTPException(400, "La mise minimale est de 0.50 €")

    jeu.level = level
    config = jeu.preparer_niveau(mise)
    jeu.deadline = time.time() + 10
    return {"config": config, "deadline": jeu.deadline}


@app.post("/play")
def play(name: str, nb_user: int, db: Session = Depends(get_db)):
    if name not in sessions:
        raise HTTPException(404, "Session expirée. Veuillez vous reconnecter.")

    jeu = sessions[name]
    if not hasattr(jeu, 'deadline'):
        raise HTTPException(400, "Aucune partie en cours. Lancez d'abord une mise.")

    if time.time() > jeu.deadline:
        res = jeu.verifier_proposition(-1)
        res["message"] = "⏰ Temps écoulé ! Vous perdez cet essai."
    else:
        res = jeu.verifier_proposition(nb_user)
        if res["status"] == "continue":
            jeu.deadline = time.time() + 10

    if res["status"] in ["success", "failed"]:
        db_p = db.query(PlayerDB).filter(PlayerDB.name == name).first()
        if db_p:
            db_p.solde = jeu.player.solde
            db_p.history = list(jeu.player.history)
            if res["status"] == "success":
                db_p.max_level_reached = max(db_p.max_level_reached, jeu.level)
            db.commit()

    res["new_deadline"] = getattr(jeu, 'deadline', None)
    res["solde"] = jeu.player.solde
    return res


@app.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    users = db.query(PlayerDB).all()
    if not users:
        return []

    players_stats = []
    for u in users:
        p_obj = Player(
            name=u.name,
            solde=u.solde,
            history=u.history or [],
            date_inscription=u.date_inscription,
        )
        data = p_obj.to_dict()
        players_stats.append({
            "name": data["name"],
            "solde": data["solde"],
            "taux": data["stats"]["taux_reussite"],
            "nb_parties": data["stats"]["nb_parties"],
            "max_gain": data["stats"]["max_gain"],
            "date": data["date_inscription"],
            "max_level": u.max_level_reached,
        })

    return sorted(players_stats, key=lambda x: x['solde'], reverse=True)
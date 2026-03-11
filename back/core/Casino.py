import random

class CasinoGame:
    def __init__(self, player, level=1):
        self.player = player
        self.level = level
        self.nb_python = 0
        self.nb_coup_restant = 0
        self.mise_actuelle = 0
        self._config = {
            1: {"max": 10, "essais": 3},
            2: {"max": 20, "essais": 5},
            3: {"max": 30, "essais": 7}
        }

    def preparer_niveau(self, mise):
        conf = self._config[self.level]
        self.nb_python = random.randint(1, conf["max"])
        self.nb_coup_restant = conf["essais"]
        self.mise_actuelle = mise
        return conf

    def verifier_proposition(self, nb_user):
        if self.nb_coup_restant <= 0:
            return {"status": "round_over", "message": "This round is already over."}
        conf = self._config[self.level]

        self.nb_coup_restant -= 1
        essais_faits = conf["essais"] - self.nb_coup_restant
        
        if nb_user == self.nb_python:
            gain = self._calculer_gain(self.mise_actuelle, essais_faits)
            self.player.enregistrer_partie(self.level, self.mise_actuelle, gain, essais_faits, True)
            if self.level < 3: self.level += 1 # Monte d'un cran
            return {"status": "success", "message": f"Bingo !", "gain": gain, "nb_python": self.nb_python}

        if self.nb_coup_restant <= 0:
            self.player.enregistrer_partie(self.level, self.mise_actuelle, -self.mise_actuelle, conf["essais"], False)
            if self.level > 1: self.level -= 1 # Redescend d'un cran
            return {"status": "failed", "message": "Perdu !", "gain": -self.mise_actuelle, "nb_python": self.nb_python}

        indice = "trop grand" if nb_user > self.nb_python else "trop petit"
        return {"status": "continue", "message": f"Votre nbre est {indice} !", "nb_coup_restant": self.nb_coup_restant}

    def _calculer_gain(self, mise, coup_actuel):
        # Multiplicateurs basés sur ton workflow et la difficulté
        if self.level == 1:
            if coup_actuel == 1: return mise * 2
            if coup_actuel == 2: return mise * 1
            return mise * 0.5
        elif self.level == 2:
            if coup_actuel == 1: return mise * 4
            if coup_actuel == 2: return mise * 2
            return mise * 1
        else: # Level 3
            if coup_actuel == 1: return mise * 6
            if coup_actuel == 2: return mise * 3
            return mise * 2

    def to_dict(self):
        return {"level": self.level, "max_possible": self._config[self.level]["max"]}
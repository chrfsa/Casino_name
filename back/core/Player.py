import datetime

class Player:
    def __init__(self, name, dotation=10, solde=None, history=None, date_inscription=None):
        # Standardize on `name` attribute (not `name_user`) for API compatibility
        self.name = name
        self.dotation_init = dotation
        self.solde = solde if solde is not None else dotation
        self.history = history if history is not None else []
        self.date_inscription = date_inscription or datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

    @property
    def mise_moy(self):
        if not self.history:
            return 0
        total_mise = sum(p['mise'] for p in self.history)
        return total_mise / len(self.history)

    @property
    def taux_reussite(self):
        if not self.history:
            return 0
        victoires = sum(1 for p in self.history if p['victoire'])
        return (victoires / len(self.history)) * 100

    @property
    def nb_moyen_tentatives(self):
        succes = [p['essais_faits'] for p in self.history if p['victoire']]
        if not succes:
            return 0
        return sum(succes) / len(succes)

    @property
    def max_gain(self):
        if not self.history:
            return 0
        return max(p['gain'] for p in self.history)

    def to_dict(self):
        return {
            "name": self.name,
            "dotation": self.dotation_init,
            "solde": self.solde,
            "history": self.history,
            "date_inscription": self.date_inscription,
            "stats": {
                "mise_moy": round(self.mise_moy, 2),
                "taux_reussite": round(self.taux_reussite, 2),
                "max_gain": round(self.max_gain, 2),
                "nb_moyen_tentatives": round(self.nb_moyen_tentatives, 2),
                "nb_parties": len(self.history),
            }
        }

    def enregistrer_partie(self, level, mise, gain, essais_faits, victoire):
        self.history.append({
            'level': level,
            'mise': round(mise, 2),
            'gain': round(gain, 2),
            'essais_faits': essais_faits,
            'victoire': victoire,
        })
        self.solde = round(self.solde + gain, 2)

    def afficher_bilan_complet(self):
        print(f"\n\t- Statistiques depuis le {self.date_inscription} :")
        print(f"\t\t- Gain max : {self.max_gain} €")
        print(f"\t\t- Taux de réussite : {self.taux_reussite:.2f}%")
        print(f"\t\t- Mise moyenne : {self.mise_moy:.2f} €")
        print(f"\t\t- Tentatives moy. (victoires) : {self.nb_moyen_tentatives:.2f}")

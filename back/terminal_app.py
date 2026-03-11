import time
import os
import json
import datetime
from inputimeout import inputimeout, TimeoutOccurred

# Import de tes classes depuis le dossier core
from core.Player import Player
from core.Casino import CasinoGame

# --- CONFIGURATION DES CHEMINS (Harmonisé avec FastAPI) ---
# On cherche d'abord "backend/data", sinon on crée "data" à la racine du projet
DATA_DIR = "backend/data"
if not os.path.exists(DATA_DIR):
    DATA_DIR = "data"
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

# --- COULEURS ANSI ---
G = "\033[92m" # Vert (Gains)
R = "\033[91m" # Rouge (Pertes)
Y = "\033[93m" # Jaune (Infos)
B = "\033[94m" # Bleu (Système)
C = "\033[0m"  # Reset

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_file_path(name):
    return os.path.join(DATA_DIR, f"{name}.json")

def charger_joueur(name_user):
    path = get_file_path(name_user)
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
        print(f"\n{G}\t- Rebonjour {name_user}, Content de vous revoir au Casino !{C}")
        # Reconstruction de l'objet Player avec les données du JSON
        p = Player(
            name=data["name"],
            dotation=data["dotation"],
            solde=data["solde"],
            history=data["history"],
            date_inscription=data.get("date_inscription")
        )
        p.afficher_bilan_complet()
        return p
    else:
        print(f"\n{B}\t- Hello {name_user}, vous avez 10 €, Très bien ! Installez-vous.{C}")
        return Player(name=name_user)

def afficher_regles(level, config):
    print(f"\n{Y}\t--- RÈGLES DU LEVEL {level} ---{C}")
    print(f"\t- Je viens de penser à un nombre entre 1 et {config['max']}.")
    print(f"\t- Att : vous avez le droit à {config['essais']} essais !")
    print("\t- Gain : 1er coup (x2), 2è coup (x1), 3è coup (x0.5).")
    print(f"{R}\t- ATTENTION : 10 secondes par essai ou vous perdez votre chance !{C}\n")

def main_terminal():
    clear()
    print(f"{Y}* * * * * * * * * * * PROJET : CASINO PYTHON * * * * * * * * *{C}")
    
    name_user = input("\t- Je suis Python. Quel est votre pseudo ? ")
    player = charger_joueur(name_user)
    jeu = CasinoGame(player)

    while player.solde > 0:
        # 1. Configuration du niveau
        current_conf = jeu._config[jeu.level]
        afficher_regles(jeu.level, current_conf)
        
        # 2. Gestion de la mise
        while True:
            try:
                print(f"\t- Votre solde actuel est de : {G}{player.solde} €{C}")
                mise_in = input("\t- Le jeu commence, entrez votre mise : ")
                mise = float(mise_in)
                if 1 <= mise <= player.solde:
                    jeu.preparer_niveau(mise)
                    break
                else:
                    print(f"{R}\t- Le montant saisi n'est pas valide. Entrez entre 1 et {player.solde} € : {C}")
            except ValueError:
                print(f"{R}\t- Erreur : Veuillez entrer un nombre valide.{C}")

        # 3. Boucle des essais
        win = False
        essais_max = current_conf["essais"]
        
        while jeu.nb_coup_restant > 0:
            try:
                # LE TIMER DE 10 SECONDES (REQUIS)
                prompt_msg = f"\t- Tentative {essais_max - jeu.nb_coup_restant + 1}/{essais_max} | Alors mon nombre est : "
                user_choice = inputimeout(prompt=prompt_msg, timeout=10)
                nb_user = int(user_choice)
                
                resultat = jeu.verifier_proposition(nb_user)
                
                if resultat["status"] == "success":
                    print(f"\n{G}\t- Bingo {player.name}, vous avez gagné en {essais_max - jeu.nb_coup_restant} coup(s) !{C}")
                    print(f"{G}\t- Vous avez emporté {resultat['gain']} € !{C}")
                    win = True
                    break
                elif resultat["status"] == "failed":
                    print(f"\n{R}\t- {resultat['message']}{C}")
                    break
                else:
                    print(f"{Y}\t- {resultat['message']}{C}")
                    if jeu.nb_coup_restant == 1:
                        print(f"{R}\t- Il vous reste une dernière chance !{C}")

            except TimeoutOccurred:
                jeu.nb_coup_restant -= 1
                print(f"{R}\n\t- Vous avez dépassé le délai de 10 secondes ! Vous perdez l'essai courant !{C}")
                if jeu.nb_coup_restant <= 0:
                    # On force l'enregistrement de la perte si plus d'essais
                    player.enregistrer_partie(jeu.level, mise, -mise, essais_max, False)
                    print(f"{R}\t- Vous avez perdu ! Mon nombre était {jeu.nb_python}.{C}")
                    if jeu.level > 1: jeu.level -= 1
                    break
            except ValueError:
                print(f"{R}\t- Entrez un nombre entier entre 1 et {current_conf['max']} !{C}")

        # 4. Sauvegarde automatique après la partie
        with open(get_file_path(name_user), "w") as f:
            json.dump(player.to_dict(), f)

        # 5. Proposer de continuer ou quitter
        if player.solde <= 0:
            print(f"{R}\t- Désolé, vous n'avez plus d'argent. Au revoir !{C}")
            break
            
        choix = input(f"\n\t- Souhaitez-vous continuer la partie (O/N) ? ").upper()
        if choix != 'O':
            print(f"\n{Y}\t- Compteur de 10 secondes activé avant fermeture...{C}")
            try:
                inputimeout(prompt='\t- Appuyez sur Entrée pour quitter ou attendez...', timeout=10)
            except TimeoutOccurred:
                pass
            print(f"{B}\t- Au revoir {player.name} ! Vous finissez la partie avec {player.solde} €.{C}")
            break
        else:
            if win:
                print(f"{G}\t- Super ! Vous passez au Level {jeu.level}.{C}")
            else:
                print(f"{Y}\t- C'est reparti pour reconquérir le niveau !{C}")

if __name__ == "__main__":
    main_terminal()
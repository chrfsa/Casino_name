import streamlit as st
import requests
import time
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

# ─────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Python Royal Casino",
    layout="wide",
    page_icon="🎰",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# ─────────────────────────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=Inter:wght@300;400;600&display=swap');

/* ── Base ─────────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #080c14;
}
.main { background: #080c14; }
section[data-testid="stSidebar"] { background: #0b1020; border-right: 1px solid #1a2540; }
.block-container { padding-top: 1.5rem; }

/* ── Scrollbar ───────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0b1020; }
::-webkit-scrollbar-thumb { background: #c9a84c; border-radius: 3px; }

/* ── Hero Title ──────────────────────────────────────────── */
.casino-title {
    font-family: 'Cinzel', serif;
    font-size: 3.5rem;
    font-weight: 900;
    background: linear-gradient(135deg, #f5d060 0%, #c9a84c 40%, #f5d060 70%, #a07820 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    letter-spacing: 4px;
    margin-bottom: 0.2rem;
    text-shadow: none;
}
.casino-subtitle {
    text-align: center;
    color: #6b7a99;
    font-size: 0.9rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* ── Cards ───────────────────────────────────────────────── */
.glass-card {
    background: linear-gradient(135deg, rgba(26,37,64,0.9) 0%, rgba(11,16,32,0.95) 100%);
    border: 1px solid #c9a84c44;
    border-radius: 16px;
    padding: 28px 32px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(201,168,76,0.15);
    margin-bottom: 1.2rem;
}
.glass-card-green {
    background: linear-gradient(135deg, rgba(10,40,25,0.9) 0%, rgba(5,20,12,0.95) 100%);
    border: 1px solid #2a7a4444;
    border-radius: 16px;
    padding: 28px 32px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(42,122,68,0.2);
    margin-bottom: 1.2rem;
}
.glass-card-red {
    background: linear-gradient(135deg, rgba(60,10,10,0.9) 0%, rgba(30,5,5,0.95) 100%);
    border: 1px solid #7a222244;
    border-radius: 16px;
    padding: 28px 32px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(122,34,34,0.2);
    margin-bottom: 1.2rem;
}

/* ── Section headers ─────────────────────────────────────── */
.section-title {
    font-family: 'Cinzel', serif;
    font-size: 1.1rem;
    color: #c9a84c;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 1rem;
    border-bottom: 1px solid #c9a84c33;
    padding-bottom: 0.5rem;
}

/* ── Timer ───────────────────────────────────────────────── */
.timer-critical {
    text-align: center;
    background: linear-gradient(90deg, #7a1515, #c0392b);
    border-radius: 12px;
    padding: 12px;
    font-size: 1.3rem;
    font-weight: 700;
    color: white;
    letter-spacing: 2px;
    animation: pulse 1s infinite;
    margin-bottom: 1rem;
}
.timer-ok {
    text-align: center;
    background: linear-gradient(90deg, #0a3d25, #1a6640);
    border-radius: 12px;
    padding: 12px;
    font-size: 1.3rem;
    font-weight: 700;
    color: #7ee8a2;
    letter-spacing: 2px;
    margin-bottom: 1rem;
}
@keyframes pulse {
    0%,100% { opacity: 1; }
    50% { opacity: 0.75; }
}

/* ── Level badges ────────────────────────────────────────── */
.level-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 1px;
}
.lvl-1 { background: #1a3a66; color: #7ab3ff; border: 1px solid #3a6aaa; }
.lvl-2 { background: #3a1a66; color: #c87aff; border: 1px solid #6a3aaa; }
.lvl-3 { background: #3a1a00; color: #ffa03a; border: 1px solid #aa6000; }

/* ── History rows ────────────────────────────────────────── */
.hist-win {
    background: rgba(20, 80, 40, 0.4);
    border-left: 3px solid #2ecc71;
    border-radius: 6px;
    padding: 6px 10px;
    margin: 4px 0;
    font-size: 0.82rem;
    color: #a8f0c0;
}
.hist-loss {
    background: rgba(80, 20, 20, 0.4);
    border-left: 3px solid #e74c3c;
    border-radius: 6px;
    padding: 6px 10px;
    margin: 4px 0;
    font-size: 0.82rem;
    color: #f0a8a8;
}

/* ── Metric override ─────────────────────────────────────── */
div[data-testid="stMetricValue"] { color: #f5d060 !important; font-size: 1.6rem !important; }
div[data-testid="stMetricLabel"] { color: #7b8ab8 !important; font-size: 0.8rem !important; }

/* ── Buttons ─────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #c9a84c 0%, #f5d060 50%, #c9a84c 100%);
    color: #080c14;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 0.6rem 1.5rem;
    font-size: 0.95rem;
    width: 100%;
    transition: transform 0.15s, box-shadow 0.15s;
    box-shadow: 0 4px 15px rgba(201,168,76,0.3);
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 25px rgba(201,168,76,0.5);
}

/* ── Input fields ────────────────────────────────────────── */
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input {
    background: rgba(26, 37, 64, 0.8) !important;
    border: 1px solid #c9a84c55 !important;
    border-radius: 8px !important;
    color: #e8e8e8 !important;
}

/* ── Tabs ────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; }
.stTabs [data-baseweb="tab"] {
    background: rgba(26,37,64,0.6);
    border: 1px solid #1a2540;
    border-radius: 10px 10px 0 0;
    color: #7b8ab8;
    font-weight: 600;
    padding: 10px 20px;
}
.stTabs [aria-selected="true"] {
    background: rgba(201,168,76,0.15) !important;
    border-bottom: 2px solid #c9a84c !important;
    color: #f5d060 !important;
}

/* ── Leaderboard table ───────────────────────────────────── */
.rank-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 10px;
    margin: 6px 0;
    background: rgba(26,37,64,0.5);
    border: 1px solid #1a2540;
}
.rank-medal { font-size: 1.4rem; min-width: 36px; text-align: center; }
.rank-name { flex: 1; font-weight: 600; color: #e8e8e8; }
.rank-solde { font-weight: 700; color: #f5d060; font-size: 1rem; }
.rank-extra { font-size: 0.75rem; color: #6b7a99; }

/* ── Sidebar extras ──────────────────────────────────────── */
.sidebar-stat {
    background: rgba(201,168,76,0.08);
    border-radius: 8px;
    padding: 8px 12px;
    margin: 6px 0;
    border: 1px solid #c9a84c22;
    display: flex;
    justify-content: space-between;
    font-size: 0.85rem;
}
.sidebar-stat-label { color: #7b8ab8; }
.sidebar-stat-value { color: #f5d060; font-weight: 600; }

/* ── Alert override ──────────────────────────────────────── */
div[data-testid="stAlert"] { border-radius: 10px; }

/* ── Radio ─────────────────────────────────────────────────── */
div[data-testid="stRadio"] label { color: #b8c4d4 !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────
def api_post(endpoint: str, **params):
    try:
        r = requests.post(f"{API_URL}/{endpoint}", params=params, timeout=5)
        if r.status_code == 200:
            return r.json(), None
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        return None, str(detail)
    except requests.exceptions.ConnectionError:
        return None, "❌ Impossible de joindre le serveur. Assurez-vous que le backend FastAPI est lancé."
    except requests.exceptions.Timeout:
        return None, "⏱️ Le serveur met trop de temps à répondre."


def api_get(endpoint: str, **params):
    try:
        r = requests.get(f"{API_URL}/{endpoint}", params=params, timeout=5)
        if r.status_code == 200:
            return r.json(), None
        return None, r.text
    except requests.exceptions.ConnectionError:
        return None, "❌ Impossible de joindre le serveur."
    except requests.exceptions.Timeout:
        return None, "⏱️ Timeout serveur."


def level_badge(lvl: int) -> str:
    labels = {1: "🥉 DÉBUTANT", 2: "🥈 CHALLENGER", 3: "🥇 MAÎTRE"}
    classes = {1: "lvl-1", 2: "lvl-2", 3: "lvl-3"}
    return f'<span class="level-badge {classes[lvl]}">{labels[lvl]}</span>'


def medal(rank: int) -> str:
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")


# ─────────────────────────────────────────────────────────────────
#  SIDEBAR (always visible when logged in)
# ─────────────────────────────────────────────────────────────────
def render_sidebar():
    p = st.session_state.player
    stats = p.get("stats", {})

    st.sidebar.markdown("""
    <div style='text-align:center; padding: 10px 0;'>
        <div style='font-size:3rem;'>🎰</div>
        <div style='font-family:Cinzel,serif; color:#c9a84c; letter-spacing:2px; font-size:0.9rem;'>PYTHON ROYAL</div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()

    st.sidebar.markdown(f"<div class='section-title'>👤 {st.session_state.name}</div>", unsafe_allow_html=True)
    st.sidebar.metric("💰 Solde", f"{p['solde']:.2f} €",
                      delta=f"{p['solde'] - p['dotation']:.2f} €",
                      delta_color="normal")

    st.sidebar.markdown(f"""
    <div class='sidebar-stat'><span class='sidebar-stat-label'>🎯 Taux réussite</span><span class='sidebar-stat-value'>{stats.get('taux_reussite', 0):.1f}%</span></div>
    <div class='sidebar-stat'><span class='sidebar-stat-label'>🏆 Gain max</span><span class='sidebar-stat-value'>{stats.get('max_gain', 0):.2f} €</span></div>
    <div class='sidebar-stat'><span class='sidebar-stat-label'>🎲 Parties jouées</span><span class='sidebar-stat-value'>{stats.get('nb_parties', 0)}</span></div>
    <div class='sidebar-stat'><span class='sidebar-stat-label'>📊 Mise moy.</span><span class='sidebar-stat-value'>{stats.get('mise_moy', 0):.2f} €</span></div>
    <div class='sidebar-stat'><span class='sidebar-stat-label'>📅 Inscrit le</span><span class='sidebar-stat-value'>{p.get('date_inscription','')}</span></div>
    """, unsafe_allow_html=True)

    st.sidebar.divider()
    if st.sidebar.button("🚪 Quitter le salon", key="logout"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


# ─────────────────────────────────────────────────────────────────
#  LEADERBOARD TAB
# ─────────────────────────────────────────────────────────────────
def render_leaderboard():
    st.markdown("<div class='section-title'>🏆 TABLE DES MAÎTRES</div>", unsafe_allow_html=True)
    data, err = api_get("leaderboard")
    if err:
        st.error(err)
        return
    if not data:
        st.info("Aucun joueur enregistré pour l'instant. Soyez le premier !")
        return

    for i, row in enumerate(data, 1):
        lvl_stars = "⭐" * row.get("max_level", 1)
        st.markdown(f"""
        <div class='rank-row'>
            <div class='rank-medal'>{medal(i)}</div>
            <div class='rank-name'>{row['name']} <span style='font-size:0.75rem;color:#6b7a99;'>{lvl_stars}</span></div>
            <div>
                <div class='rank-solde'>{row['solde']:.2f} €</div>
                <div class='rank-extra'>{row.get('taux',0):.1f}% victoires · {row.get('nb_parties',0)} parties</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  HISTORY PANEL
# ─────────────────────────────────────────────────────────────────
def render_history():
    history = st.session_state.player.get("history", [])
    st.markdown("<div class='section-title'>📜 HISTORIQUE</div>", unsafe_allow_html=True)

    if not history:
        st.markdown("<div style='color:#6b7a99; text-align:center; padding:20px;'>Aucune partie jouée</div>", unsafe_allow_html=True)
        return

    for p in reversed(history[-15:]):
        icon = "✅" if p['victoire'] else "❌"
        gain_str = f"+{p['gain']:.2f} €" if p['gain'] >= 0 else f"{p['gain']:.2f} €"
        css = "hist-win" if p['victoire'] else "hist-loss"
        st.markdown(f"""
        <div class='{css}'>
            {icon} <b>Lvl {p['level']}</b> &nbsp;·&nbsp; Mise: {p['mise']:.2f}€
            &nbsp;·&nbsp; <b>{gain_str}</b>
            &nbsp;·&nbsp; {p['essais_faits']} essai(s)
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  GAME AREA — CONFIG
# ─────────────────────────────────────────────────────────────────
def render_config():
    max_lvl = st.session_state.get("max_lvl", 1)
    solde = float(st.session_state.player["solde"])

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🎰 NOUVELLE PARTIE</div>", unsafe_allow_html=True)

    # Level selector
    st.markdown("**Choisissez votre niveau :**")
    level_info = {
        1: {"label": "🥉 Niveau 1 — Débutant", "desc": "1-10 · 3 essais · x2/x1/x0.5", "locked": False},
        2: {"label": "🥈 Niveau 2 — Challenger", "desc": "1-20 · 5 essais · x4/x2/x1", "locked": max_lvl < 2},
        3: {"label": "🥇 Niveau 3 — Maître", "desc": "1-30 · 7 essais · x6/x3/x2", "locked": max_lvl < 3},
    }

    available = [k for k, v in level_info.items() if not v["locked"]]
    options = []
    for lvl in [1, 2, 3]:
        info = level_info[lvl]
        if info["locked"]:
            options.append(f"🔒 Niveau {lvl} (verrouillé)")
        else:
            options.append(f"{info['label']} — {info['desc']}")

    selected_idx = st.radio(
        "Niveaux",
        range(3),
        format_func=lambda i: options[i],
        index=min(max_lvl - 1, 2),
        label_visibility="collapsed",
    )
    level_choisi = selected_idx + 1

    if level_info[level_choisi]["locked"]:
        st.warning(f"🔒 Niveau {level_choisi} verrouillé. Gagnez au niveau précédent pour le débloquer.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    st.divider()

    if solde < 0.5:
        st.error("💸 Votre solde est insuffisant (minimum 0.50 €). Game over !")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    mise = st.number_input(
        "💶 Votre mise (€)",
        min_value=0.5,
        max_value=solde,
        value=min(2.0, solde),
        step=0.5,
        format="%.2f",
        key="mise_input",
    )

    col_btn, col_info = st.columns([1, 1])
    with col_btn:
        if st.button("🔥 PLACER LES PARIS", key="start_btn"):
            data, err = api_post("start_level", name=st.session_state.name, mise=mise, level=level_choisi)
            if err:
                st.error(err)
            else:
                st.session_state.in_round = True
                st.session_state.deadline = data["deadline"]
                st.session_state.current_lvl = level_choisi
                st.session_state.current_mise = mise
                st.session_state.game_config = data["config"]
                st.rerun()
    with col_info:
        st.markdown(f"""
        <div style='padding:8px; border-radius:8px; background:rgba(201,168,76,0.08); border:1px solid #c9a84c22; font-size:0.85rem; color:#b8c4d4;'>
            🎯 Niveau max débloqué : {level_badge(max_lvl)}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  GAME AREA — PLAY ROUND
# ─────────────────────────────────────────────────────────────────
def render_play():
    deadline = st.session_state.get("deadline", time.time())
    restant = int(deadline - time.time())
    lvl = st.session_state.get("current_lvl", 1)
    config = st.session_state.get("game_config", {})
    max_nb = config.get("max", 10)
    essais = config.get("essais", 3)

    # Timer display
    timer_placeholder = st.empty()
    if restant <= 3:
        timer_placeholder.markdown(
            f'<div class="timer-critical">⏳ {max(restant, 0)}s — DÉPÊCHEZ-VOUS !</div>',
            unsafe_allow_html=True
        )
    elif restant <= 0:
        timer_placeholder.markdown(
            '<div class="timer-critical">⏰ TEMPS ÉCOULÉ</div>',
            unsafe_allow_html=True
        )
    else:
        timer_placeholder.markdown(
            f'<div class="timer-ok">⏱️ {restant}s · Niveau {lvl} · Devinez entre 1 et {max_nb}</div>',
            unsafe_allow_html=True
        )

    # Auto-submit on timeout
    if restant <= 0:
        data, err = api_post("play", name=st.session_state.name, nb_user=-1)
        if err:
            st.error(err)
        elif data:
            _handle_result(data)
        return

    # Play card
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='section-title'>{level_badge(lvl)} — Trouvez le nombre mystère (1 à {max_nb})</div>",
        unsafe_allow_html=True
    )

    col_input, col_btn = st.columns([2, 1])
    with col_input:
        nb_user = st.number_input(
            f"Votre réponse (1 à {max_nb})",
            min_value=1, max_value=max_nb, step=1,
            key="play_input",
        )
    with col_btn:
        st.write("")
        st.write("")
        play_clicked = st.button("🎲 JOUER", key="play_btn")

    st.markdown("</div>", unsafe_allow_html=True)

    if play_clicked:
        data, err = api_post("play", name=st.session_state.name, nb_user=nb_user)
        if err:
            st.error(err)
        elif data:
            _handle_result(data)
    else:
        # Keep refreshing for timer
        time.sleep(0.8)
        st.rerun()


def _handle_result(data: dict):
    status = data.get("status")
    message = data.get("message", "")

    if status == "continue":
        nb_restant = data.get("nb_coup_restant", "?")
        st.warning(f"❌ {message} — Il vous reste **{nb_restant}** essai(s).")
        st.session_state.deadline = data.get("new_deadline", time.time() + 10)
        time.sleep(0.5)
        st.rerun()

    elif status == "success":
        gain = data.get("gain", 0)
        st.balloons()
        st.success(f"🎉 **BINGO !** {message} — Gain : **+{gain:.2f} €**")
        st.session_state.player["solde"] = data.get("solde", st.session_state.player["solde"])
        time.sleep(2.5)
        _end_round()

    elif status == "failed":
        nb_python = data.get("nb_python", "?")
        st.error(f"💀 **PERDU !** {message} — Le nombre était **{nb_python}**")
        st.session_state.player["solde"] = data.get("solde", st.session_state.player["solde"])
        time.sleep(2.5)
        _end_round()


def _end_round():
    """Refresh player data from server and return to config screen."""
    fresh, err = api_post("join", name=st.session_state.name)
    if fresh:
        st.session_state.player = fresh["player"]
        st.session_state.max_lvl = fresh["max_level"]
    if "in_round" in st.session_state:
        del st.session_state["in_round"]
    if "deadline" in st.session_state:
        del st.session_state["deadline"]
    if "game_config" in st.session_state:
        del st.session_state["game_config"]
    st.rerun()


# ─────────────────────────────────────────────────────────────────
#  PAGE : LOGIN / ACCUEIL
# ─────────────────────────────────────────────────────────────────
def render_login():
    st.markdown("<div class='casino-title'>♠ PYTHON ROYAL ♠</div>", unsafe_allow_html=True)
    st.markdown("<div class='casino-subtitle'>Le Casino des Développeurs · Est. 2025</div>", unsafe_allow_html=True)

    tab_login, tab_leader = st.tabs(["🔑 Entrer dans le Salon", "🏆 Classement"])

    with tab_login:
        col_center = st.columns([1, 2, 1])[1]
        with col_center:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("""
            <div style='text-align:center; margin-bottom:1.5rem;'>
                <div style='font-size:2.5rem;'>🃏</div>
                <div style='color:#c9a84c; font-family:Cinzel,serif; font-size:1rem; letter-spacing:2px;'>IDENTIFICATION</div>
            </div>
            """, unsafe_allow_html=True)

            name = st.text_input(
                "Votre pseudo :",
                placeholder="Ex : James Bond, Maverick...",
                key="name_input",
            )

            if st.button("🚀 Entrer dans le Salon", key="join_btn"):
                if not name or not name.strip():
                    st.warning("Veuillez entrer un pseudo valide.")
                else:
                    with st.spinner("Connexion en cours..."):
                        data, err = api_post("join", name=name.strip())
                    if err:
                        st.error(err)
                    else:
                        st.session_state.player = data["player"]
                        st.session_state.max_lvl = data["max_level"]
                        st.session_state.name = name.strip()
                        st.balloons()
                        st.rerun()

            st.markdown("""
            <div style='text-align:center; margin-top:1.5rem; color:#6b7a99; font-size:0.8rem;'>
                Nouveau joueur ? Un compte est créé automatiquement avec <b style='color:#c9a84c;'>10.00 €</b> offerts.
            </div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    with tab_leader:
        render_leaderboard()


# ─────────────────────────────────────────────────────────────────
#  PAGE : JEUX
# ─────────────────────────────────────────────────────────────────
def render_game():
    render_sidebar()

    st.markdown("<div class='casino-title' style='font-size:2rem;'>♠ PYTHON ROYAL ♠</div>", unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:1rem;'></div>", unsafe_allow_html=True)

    col_game, col_right = st.columns([2, 1])

    with col_game:
        if "in_round" not in st.session_state:
            render_config()
        else:
            render_play()

    with col_right:
        render_history()
        st.divider()
        st.markdown("<div class='section-title'>🏆 TOP 5</div>", unsafe_allow_html=True)
        data, err = api_get("leaderboard")
        if data:
            for i, row in enumerate(data[:5], 1):
                st.markdown(f"""
                <div class='rank-row' style='padding:6px 10px;'>
                    <div class='rank-medal' style='font-size:1.1rem;'>{medal(i)}</div>
                    <div class='rank-name' style='font-size:0.85rem;'>{row['name']}</div>
                    <div class='rank-solde' style='font-size:0.9rem;'>{row['solde']:.2f}€</div>
                </div>
                """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  ROUTER
# ─────────────────────────────────────────────────────────────────
if "player" not in st.session_state:
    render_login()
else:
    render_game()
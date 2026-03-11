import streamlit as st
import requests
import time
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

st.set_page_config(
    page_title="Python Royal Casino",
    layout="wide",
    page_icon="🎰",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

MISE_MIN = 0.50
MISE_MAX = 1000.0

LEVELS = {
    1: {"label": "Beginner", "range": 10, "attempts": 3, "mults": "x2 / x1 / x0.5"},
    2: {"label": "Challenger", "range": 20, "attempts": 5, "mults": "x4 / x2 / x1"},
    3: {"label": "Master",     "range": 30, "attempts": 7, "mults": "x6 / x3 / x2"},
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=Inter:wght@300;400;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; background-color: #080c14; }
.main { background: #080c14; }
.block-container { padding-top: 1.5rem; max-width: 900px; }
section[data-testid="stSidebar"] { background: #0b1020; border-right: 1px solid #1a2540; }

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0b1020; }
::-webkit-scrollbar-thumb { background: #c9a84c; border-radius: 3px; }

.page-title {
    font-family: 'Cinzel', serif;
    font-size: 2.8rem;
    font-weight: 900;
    background: linear-gradient(135deg, #f5d060 0%, #c9a84c 50%, #f5d060 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    letter-spacing: 4px;
    margin-bottom: 0.2rem;
}
.page-sub {
    text-align: center;
    color: #4a5568;
    font-size: 0.8rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

.card {
    background: linear-gradient(135deg, rgba(26,37,64,0.95) 0%, rgba(11,16,32,0.98) 100%);
    border: 1px solid #c9a84c33;
    border-radius: 16px;
    padding: 24px 28px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(201,168,76,0.1);
    margin-bottom: 1rem;
}
.card-green {
    background: linear-gradient(135deg, rgba(10,40,25,0.95) 0%, rgba(5,20,12,0.98) 100%);
    border: 1px solid #2a7a4444;
    border-radius: 16px;
    padding: 24px 28px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
    margin-bottom: 1rem;
}
.card-red {
    background: linear-gradient(135deg, rgba(60,10,10,0.95) 0%, rgba(30,5,5,0.98) 100%);
    border: 1px solid #7a222244;
    border-radius: 16px;
    padding: 24px 28px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
    margin-bottom: 1rem;
}

.section-label {
    font-family: 'Cinzel', serif;
    font-size: 0.75rem;
    color: #c9a84c;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
    border-bottom: 1px solid #c9a84c22;
    padding-bottom: 0.5rem;
}

.level-card {
    border: 1px solid #1a2540;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 8px;
    cursor: pointer;
    transition: border-color 0.2s;
    background: rgba(255,255,255,0.02);
}
.level-card.active { border-color: #c9a84c; background: rgba(201,168,76,0.06); }
.level-card.locked { opacity: 0.4; }
.level-title { font-weight: 600; font-size: 0.95rem; color: #e8e8e8; }
.level-desc { font-size: 0.78rem; color: #6b7a99; margin-top: 3px; }

.timer-ok {
    text-align: center;
    background: linear-gradient(90deg, #0a3d25, #1a6640);
    border-radius: 12px;
    padding: 16px;
    font-size: 2rem;
    font-weight: 900;
    color: #7ee8a2;
    letter-spacing: 4px;
    font-family: 'Cinzel', serif;
    margin-bottom: 1rem;
}
.timer-warn {
    text-align: center;
    background: linear-gradient(90deg, #5a3000, #8a5000);
    border-radius: 12px;
    padding: 16px;
    font-size: 2rem;
    font-weight: 900;
    color: #ffd080;
    letter-spacing: 4px;
    font-family: 'Cinzel', serif;
    margin-bottom: 1rem;
    animation: pulse 0.8s infinite;
}
.timer-red {
    text-align: center;
    background: linear-gradient(90deg, #5a0000, #8a1515);
    border-radius: 12px;
    padding: 16px;
    font-size: 2rem;
    font-weight: 900;
    color: #ff8080;
    letter-spacing: 4px;
    font-family: 'Cinzel', serif;
    margin-bottom: 1rem;
    animation: pulse 0.5s infinite;
}
@keyframes pulse { 0%,100% { opacity:1; } 50% { opacity:0.7; } }

.hint-box {
    text-align: center;
    padding: 20px;
    border-radius: 12px;
    margin: 1rem 0;
    font-size: 1rem;
    font-weight: 600;
    letter-spacing: 1px;
}
.hint-higher { background: rgba(30,80,200,0.15); border: 1px solid #4060aa; color: #88aaff; }
.hint-lower  { background: rgba(200,60,30,0.15); border: 1px solid #aa4030; color: #ff9988; }
.hint-first  { background: rgba(60,60,60,0.3);   border: 1px solid #444;    color: #aaaaaa; }

.hist-win  { background:rgba(20,80,40,0.4); border-left:3px solid #2ecc71; border-radius:6px; padding:6px 10px; margin:3px 0; font-size:0.8rem; color:#a8f0c0; }
.hist-loss { background:rgba(80,20,20,0.4); border-left:3px solid #e74c3c; border-radius:6px; padding:6px 10px; margin:3px 0; font-size:0.8rem; color:#f0a8a8; }

.rank-row { display:flex; align-items:center; gap:12px; padding:10px 14px; border-radius:10px; margin:5px 0; background:rgba(26,37,64,0.5); border:1px solid #1a2540; }
.rank-medal { font-size:1.3rem; min-width:32px; text-align:center; }
.rank-name  { flex:1; font-weight:600; color:#e8e8e8; }
.rank-solde { font-weight:700; color:#f5d060; }
.rank-extra { font-size:0.72rem; color:#6b7a99; }

.stat-row { background:rgba(201,168,76,0.06); border-radius:8px; padding:7px 12px; margin:5px 0; border:1px solid #c9a84c18; display:flex; justify-content:space-between; font-size:0.82rem; }
.stat-label { color:#6b7a99; }
.stat-value { color:#f5d060; font-weight:600; }

div[data-testid="stMetricValue"] { color: #f5d060 !important; }
div[data-testid="stMetricLabel"] { color: #6b7a99 !important; }

.stButton > button {
    background: linear-gradient(135deg, #c9a84c 0%, #f5d060 50%, #c9a84c 100%);
    color: #080c14; border: none; border-radius: 10px;
    font-weight: 700; letter-spacing: 1px; width: 100%;
    padding: 0.65rem 1.5rem; font-size: 0.95rem;
    box-shadow: 0 4px 15px rgba(201,168,76,0.3);
    transition: transform 0.15s, box-shadow 0.15s;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 25px rgba(201,168,76,0.5); }
.stButton > button:disabled { opacity: 0.4; background: #333; color: #777; transform: none; box-shadow: none; }

div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input {
    background: rgba(26,37,64,0.9) !important;
    border: 1px solid #c9a84c44 !important;
    border-radius: 8px !important;
    color: #e8e8e8 !important;
    font-size: 1rem !important;
}

.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; }
.stTabs [data-baseweb="tab"] { background: rgba(26,37,64,0.6); border:1px solid #1a2540; border-radius:10px 10px 0 0; color:#6b7a99; font-weight:600; padding:10px 20px; }
.stTabs [aria-selected="true"] { background:rgba(201,168,76,0.12) !important; border-bottom:2px solid #c9a84c !important; color:#f5d060 !important; }

div[data-testid="stAlert"] { border-radius: 10px; }
div[data-testid="stRadio"] label { color: #b8c4d4 !important; }
</style>
""", unsafe_allow_html=True)


def api_post(endpoint, **params):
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
        return None, "Cannot reach the server. Make sure the FastAPI backend is running."
    except requests.exceptions.Timeout:
        return None, "Server timeout. Please try again."


def api_get(endpoint, **params):
    try:
        r = requests.get(f"{API_URL}/{endpoint}", params=params, timeout=5)
        if r.status_code == 200:
            return r.json(), None
        return None, r.text
    except requests.exceptions.ConnectionError:
        return None, "Cannot reach the server."
    except requests.exceptions.Timeout:
        return None, "Server timeout."


def medal(rank):
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")


def level_badge(lvl):
    cfg = {1: ("lvl-1-badge", LEVELS[1]["label"]), 2: ("lvl-2-badge", LEVELS[2]["label"]), 3: ("lvl-3-badge", LEVELS[3]["label"])}
    colors = {1: "#1a3a66:#7ab3ff:#3a6aaa", 2: "#3a1a66:#c87aff:#6a3aaa", 3: "#3a1a00:#ffa03a:#aa6000"}
    bg, fg, bd = colors[lvl].split(":")
    return f'<span style="background:{bg};color:{fg};border:1px solid {bd};padding:3px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;">{LEVELS[lvl]["label"]}</span>'


def refresh_player():
    fresh, err = api_post("join", name=st.session_state.name)
    if fresh:
        st.session_state.player = fresh["player"]
        st.session_state.max_lvl = fresh["max_level"]
    return err


def end_round():
    refresh_player()
    for k in ["in_round", "deadline", "game_config", "hint", "current_lvl", "current_mise", "round_done", "nb_coup_restant"]:
        st.session_state.pop(k, None)
    st.rerun()


def render_sidebar():
    p = st.session_state.player
    stats = p.get("stats", {})

    st.sidebar.markdown("""
    <div style='text-align:center;padding:12px 0;'>
        <div style='font-family:Cinzel,serif;color:#c9a84c;letter-spacing:2px;font-size:0.85rem;'>PYTHON ROYAL</div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()
    st.sidebar.markdown(f"<div class='section-label'>Player</div>", unsafe_allow_html=True)
    st.sidebar.markdown(f"<div style='font-size:1.1rem;font-weight:600;color:#e8e8e8;margin-bottom:0.75rem;'>{st.session_state.name}</div>", unsafe_allow_html=True)
    st.sidebar.metric("Balance", f"{p['solde']:.2f} EUR", delta=f"{p['solde'] - p['dotation']:.2f} EUR")
    st.sidebar.markdown(f"""
    <div class='stat-row'><span class='stat-label'>Win rate</span><span class='stat-value'>{stats.get('taux_reussite', 0):.1f}%</span></div>
    <div class='stat-row'><span class='stat-label'>Best gain</span><span class='stat-value'>{stats.get('max_gain', 0):.2f} EUR</span></div>
    <div class='stat-row'><span class='stat-label'>Games played</span><span class='stat-value'>{stats.get('nb_parties', 0)}</span></div>
    <div class='stat-row'><span class='stat-label'>Avg bet</span><span class='stat-value'>{stats.get('mise_moy', 0):.2f} EUR</span></div>
    <div class='stat-row'><span class='stat-label'>Member since</span><span class='stat-value'>{p.get('date_inscription','')}</span></div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()
    if st.sidebar.button("Leave", key="logout"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


def render_history():
    history = st.session_state.player.get("history", [])
    st.markdown("<div class='section-label'>Recent games</div>", unsafe_allow_html=True)
    if not history:
        st.markdown("<div style='color:#4a5568;font-size:0.85rem;text-align:center;padding:16px;'>No games yet</div>", unsafe_allow_html=True)
        return
    for p in reversed(history[-12:]):
        gain_str = f"+{p['gain']:.2f}" if p['gain'] >= 0 else f"{p['gain']:.2f}"
        css = "hist-win" if p['victoire'] else "hist-loss"
        icon = "✓" if p['victoire'] else "✗"
        st.markdown(f"<div class='{css}'>{icon} Lvl {p['level']} &nbsp;·&nbsp; {gain_str} EUR &nbsp;·&nbsp; {p['essais_faits']} attempt(s)</div>", unsafe_allow_html=True)


def render_leaderboard():
    st.markdown("<div class='section-label'>Leaderboard</div>", unsafe_allow_html=True)
    data, err = api_get("leaderboard")
    if err:
        st.error(err)
        return
    if not data:
        st.info("No players yet.")
        return
    for i, row in enumerate(data, 1):
        stars = "★" * row.get("max_level", 1)
        st.markdown(f"""
        <div class='rank-row'>
            <div class='rank-medal'>{medal(i)}</div>
            <div class='rank-name'>{row['name']} <span style='color:#4a5568;font-size:0.72rem;'>{stars}</span></div>
            <div>
                <div class='rank-solde'>{row['solde']:.2f} EUR</div>
                <div class='rank-extra'>{row.get('taux',0):.1f}% wins · {row.get('nb_parties',0)} games</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_game_over():
    st.markdown("""
    <div class='card-red' style='text-align:center;padding:40px;'>
        <div style='font-family:Cinzel,serif;font-size:2rem;color:#ff6b6b;letter-spacing:4px;margin-bottom:0.5rem;'>GAME OVER</div>
        <div style='color:#b8c4d4;font-size:0.95rem;'>Your balance is zero. You have been eliminated.</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("View leaderboard", key="gameover_quit"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


def render_config():
    max_lvl = st.session_state.get("max_lvl", 1)
    solde = float(st.session_state.player["solde"])

    if solde <= 0:
        render_game_over()
        return

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>Choose your level</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, lvl in zip([col1, col2, col3], [1, 2, 3]):
        cfg = LEVELS[lvl]
        locked = lvl > max_lvl
        with col:
            active_style = "border:1px solid #c9a84c;background:rgba(201,168,76,0.07);" if not locked else "opacity:0.38;"
            lock_icon = "🔒 " if locked else ""
            st.markdown(f"""
            <div style='border-radius:12px;padding:14px;{active_style}text-align:center;'>
                <div style='font-family:Cinzel,serif;font-size:0.7rem;color:#c9a84c;letter-spacing:2px;margin-bottom:6px;'>LEVEL {lvl}</div>
                <div style='font-size:1rem;font-weight:700;color:#e8e8e8;margin-bottom:4px;'>{lock_icon}{cfg["label"]}</div>
                <div style='font-size:0.72rem;color:#6b7a99;'>1 – {cfg["range"]} &nbsp;·&nbsp; {cfg["attempts"]} attempts</div>
                <div style='font-size:0.72rem;color:#6b7a99;margin-top:2px;'>{cfg["mults"]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top:0.75rem;'></div>", unsafe_allow_html=True)

    available = [lvl for lvl in [1, 2, 3] if lvl <= max_lvl]
    level_labels = {lvl: f"Level {lvl} — {LEVELS[lvl]['label']}" for lvl in available}
    level_choisi = st.selectbox(
        "Select level",
        options=available,
        format_func=lambda l: level_labels[l],
        index=len(available) - 1,
        label_visibility="collapsed",
    )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>Place your bet</div>", unsafe_allow_html=True)

    cfg = LEVELS[level_choisi]
    st.markdown(f"""
    <div style='display:flex;gap:16px;margin-bottom:1rem;'>
        <div style='flex:1;background:rgba(201,168,76,0.06);border-radius:8px;padding:10px 14px;text-align:center;border:1px solid #c9a84c18;'>
            <div style='font-size:0.7rem;color:#6b7a99;letter-spacing:1px;'>RANGE</div>
            <div style='font-size:1rem;font-weight:700;color:#f5d060;'>1 – {cfg["range"]}</div>
        </div>
        <div style='flex:1;background:rgba(201,168,76,0.06);border-radius:8px;padding:10px 14px;text-align:center;border:1px solid #c9a84c18;'>
            <div style='font-size:0.7rem;color:#6b7a99;letter-spacing:1px;'>ATTEMPTS</div>
            <div style='font-size:1rem;font-weight:700;color:#f5d060;'>{cfg["attempts"]}</div>
        </div>
        <div style='flex:1;background:rgba(201,168,76,0.06);border-radius:8px;padding:10px 14px;text-align:center;border:1px solid #c9a84c18;'>
            <div style='font-size:0.7rem;color:#6b7a99;letter-spacing:1px;'>MULTIPLIERS</div>
            <div style='font-size:0.85rem;font-weight:700;color:#f5d060;'>{cfg["mults"]}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    mise_max = round(min(solde, MISE_MAX), 2)
    mise = st.number_input(
        f"Bet amount (min {MISE_MIN:.2f} — max {mise_max:.2f} EUR)",
        min_value=MISE_MIN,
        max_value=mise_max,
        value=round(min(2.0, mise_max), 2),
        step=0.50,
        format="%.2f",
        key="mise_input",
    )

    errors = []
    if mise < MISE_MIN:
        errors.append(f"Minimum bet is {MISE_MIN:.2f} EUR.")
    if mise > solde:
        errors.append(f"Your bet ({mise:.2f} EUR) exceeds your balance ({solde:.2f} EUR).")

    for e in errors:
        st.error(e)

    if st.button("Place Bet", key="start_btn", disabled=bool(errors)):
        with st.spinner("Starting round..."):
            data, err = api_post("start_level", name=st.session_state.name, mise=mise, level=level_choisi)
        if err:
            st.error(f"Server error: {err}")
            refresh_player()
            st.rerun()
        else:
            st.session_state.in_round = True
            st.session_state.deadline = data["deadline"]
            st.session_state.current_lvl = level_choisi
            st.session_state.current_mise = mise
            st.session_state.game_config = data["config"]
            st.session_state.hint = None
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def render_play():
    deadline = st.session_state.get("deadline", time.time())
    restant = int(deadline - time.time())
    lvl = st.session_state.get("current_lvl", 1)
    config = st.session_state.get("game_config", {})
    max_nb = config.get("max", 10)
    total_attempts = config.get("essais", 3)
    nb_restant = st.session_state.get("nb_coup_restant", total_attempts)
    hint = st.session_state.get("hint")
    round_done = st.session_state.get("round_done", False)

    if restant <= 0 and not round_done:
        timer_cls = "timer-red"
        timer_txt = "TIME'S UP"
    elif restant <= 3:
        timer_cls = "timer-red"
        timer_txt = f"{restant}s"
    elif restant <= 6:
        timer_cls = "timer-warn"
        timer_txt = f"{restant}s"
    else:
        timer_cls = "timer-ok"
        timer_txt = f"{restant}s"

    st.markdown(f"<div class='{timer_cls}'>{timer_txt}</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='text-align:center;margin-bottom:1.2rem;'>
        <div style='font-family:Cinzel,serif;font-size:0.7rem;color:#c9a84c;letter-spacing:3px;margin-bottom:6px;'>LEVEL {lvl} — {LEVELS[lvl]["label"].upper()}</div>
        <div style='font-size:1.3rem;font-weight:700;color:#e8e8e8;'>Guess the number between <span style='color:#f5d060;'>1</span> and <span style='color:#f5d060;'>{max_nb}</span></div>
        <div style='font-size:0.8rem;color:#6b7a99;margin-top:6px;'>Attempts remaining: <span style='color:#f5d060;font-weight:700;'>{nb_restant}</span> / {total_attempts}</div>
    </div>
    """, unsafe_allow_html=True)

    if hint == "higher":
        st.markdown("<div class='hint-box hint-higher'>Too low — go higher ↑</div>", unsafe_allow_html=True)
    elif hint == "lower":
        st.markdown("<div class='hint-box hint-lower'>Too high — go lower ↓</div>", unsafe_allow_html=True)
    elif hint is None:
        st.markdown("<div class='hint-box hint-first'>Make your first guess</div>", unsafe_allow_html=True)

    no_attempts_left = nb_restant <= 0 or round_done

    nb_user = st.number_input(
        "Your guess",
        min_value=1,
        max_value=max_nb,
        step=1,
        key="play_input",
        label_visibility="collapsed",
        disabled=no_attempts_left,
    )

    col_play, col_quit = st.columns([3, 1])
    with col_play:
        play_clicked = st.button("Submit Guess", key="play_btn", disabled=no_attempts_left)
    with col_quit:
        if st.button("Abandon", key="abandon_btn"):
            end_round()

    st.markdown("</div>", unsafe_allow_html=True)

    if restant <= 0 and not round_done:
        with st.spinner("Time expired — auto submitting..."):
            data, err = api_post("play", name=st.session_state.name, nb_user=-1)
        if err:
            if "already over" in str(err).lower() or "409" in str(err):
                end_round()
            else:
                st.error(f"Error: {err}")
                time.sleep(1)
                end_round()
        elif data:
            handle_result(data)
        return

    if play_clicked and not no_attempts_left:
        if not (1 <= nb_user <= max_nb):
            st.error(f"Your answer must be between 1 and {max_nb}.")
        else:
            with st.spinner("Checking..."):
                data, err = api_post("play", name=st.session_state.name, nb_user=int(nb_user))
            if err:
                if "already over" in str(err).lower() or "409" in str(err):
                    st.session_state.round_done = True
                    st.rerun()
                else:
                    st.error(f"Server error: {err}")
            elif data:
                handle_result(data)
    elif not round_done:
        time.sleep(0.3)
        st.rerun()


def handle_result(data):
    status = data.get("status")

    if status == "continue":
        msg = data.get("message", "")
        if "grand" in msg or "high" in msg.lower():
            st.session_state.hint = "lower"
        elif "petit" in msg or "low" in msg.lower():
            st.session_state.hint = "higher"
        remaining = data.get("nb_coup_restant", 0)
        st.session_state.nb_coup_restant = remaining
        st.session_state.deadline = data.get("new_deadline", time.time() + 10)
        if remaining <= 0:
            st.session_state.round_done = True
        st.warning(f"{msg}  —  {remaining} attempt(s) remaining.")
        time.sleep(0.4)
        st.rerun()

    elif status == "success":
        gain = data.get("gain", 0)
        st.balloons()
        st.success(f"Correct! You won {gain:.2f} EUR")
        st.session_state.player["solde"] = data.get("solde", st.session_state.player["solde"])
        time.sleep(2.5)
        end_round()

    elif status == "failed":
        nb_python = data.get("nb_python", "?")
        st.error(f"Wrong! The number was {nb_python}. You lost {st.session_state.get('current_mise', 0):.2f} EUR.")
        st.session_state.player["solde"] = data.get("solde", st.session_state.player["solde"])
        time.sleep(2.5)
        end_round()


def render_login():
    st.markdown("<div class='page-title'>PYTHON ROYAL</div>", unsafe_allow_html=True)
    st.markdown("<div class='page-sub'>The developer's casino &nbsp;·&nbsp; Est. 2025</div>", unsafe_allow_html=True)

    tab_login, tab_board = st.tabs(["Enter the Salon", "Leaderboard"])

    with tab_login:
        _, col, _ = st.columns([1, 2, 1])
        with col:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-label'>Identification</div>", unsafe_allow_html=True)
            name = st.text_input("Username", placeholder="Enter your name...", label_visibility="collapsed", key="name_input")
            if st.button("Enter", key="join_btn"):
                if not name or not name.strip():
                    st.warning("Please enter a valid username.")
                else:
                    with st.spinner("Connecting..."):
                        data, err = api_post("join", name=name.strip())
                    if err:
                        st.error(err)
                    else:
                        st.session_state.player = data["player"]
                        st.session_state.max_lvl = data["max_level"]
                        st.session_state.name = name.strip()
                        st.rerun()
            st.markdown("""
            <div style='text-align:center;margin-top:1rem;color:#4a5568;font-size:0.78rem;'>
                New player? An account is created automatically with <span style='color:#c9a84c;font-weight:600;'>10.00 EUR</span>.
            </div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    with tab_board:
        render_leaderboard()


def render_game():
    render_sidebar()
    st.markdown("<div class='page-title' style='font-size:1.8rem;'>PYTHON ROYAL</div>", unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:0.8rem;'></div>", unsafe_allow_html=True)

    col_game, col_right = st.columns([2, 1])

    with col_game:
        if "in_round" not in st.session_state:
            render_config()
        else:
            render_play()

    with col_right:
        render_history()
        st.divider()
        render_leaderboard()


if "player" not in st.session_state:
    render_login()
else:
    render_game()
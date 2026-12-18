import hashlib, hmac
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API = "http://127.0.0.1:8000"
TYPE_LABELS = {"login": "Connexion", "resource_view": "Consultation", "submission": "Remise"}
TYPE_COLORS = {"Connexion": "#5B6CFF", "Consultation": "#2DD4BF", "Remise": "#F59E0B"}
PALETTE = ["#5B6CFF", "#8B7CFF", "#2DD4BF", "#60A5FA", "#F59E0B", "#F472B6"]

def load_users():
    try:
        return dict(st.secrets["users"])
    except Exception:
        return {}


USERS = load_users()


def check_login(user, pwd):
    h = hashlib.sha256(pwd.encode()).hexdigest()
    return user in USERS and hmac.compare_digest(USERS[user], h)


def _svg(inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{inner}</svg>')


ICONS = {
    "⚡": _svg('<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
    "📅": _svg('<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>'),
    "📖": _svg('<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>'),
    "📤": _svg('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>'),
    "👥": _svg('<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'),
    "🔑": _svg('<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/>'),
    "📊": _svg('<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/>'),
    "🔥": _svg('<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'),
}

st.set_page_config(page_title="Learning Analytics", page_icon="🎓", layout="wide")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #e6ecfb 0%, #f1ebfb 50%, #e3f3f8 100%);
}
.block-container {padding-top: 1.5rem; max-width: 1300px;}
header[data-testid="stHeader"] {background: transparent;}

/* Sidebar verre */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.55);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,255,255,0.7);
}
[data-testid="stSidebar"] label p {font-size: 0.95rem; font-weight: 500;}

/* Cartes verre (containers avec bordure) */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.65);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.8) !important;
    border-radius: 20px !important;
    box-shadow: 0 8px 28px rgba(91,108,255,0.10);
    padding: 6px 10px;
}

/* KPI */
.kpi {
    border-radius: 20px; padding: 18px 20px; color: #000000;
    border: 1px solid rgba(255,255,255,0.8);
    box-shadow: 0 8px 24px rgba(91,108,255,0.10);
}
.kpi .icon {
    width: 42px; height: 42px; border-radius: 12px; margin-bottom: 10px;
    display: flex; align-items: center; justify-content: center;
    background: rgba(255,255,255,0.75); color: #5B6CFF;
    box-shadow: 0 4px 12px rgba(91,108,255,0.15);
}
.k2 .icon {color: #14b8a6;}
.k3 .icon {color: #f59e0b;}
.k4 .icon {color: #d946ef;}
.k5 .icon {color: #3b82f6;}
.kpi .label {font-size: 0.85rem; opacity: 1; color: #000000; font-weight: 600;}
.kpi .value {font-size: 2rem; font-weight: 700; line-height: 1.2; color: #000000;}
.k1 {background: linear-gradient(135deg, #dfe5ff, #f0f3ff);}
.k2 {background: linear-gradient(135deg, #d5f5ef, #eefaf8);}
.k3 {background: linear-gradient(135deg, #fdeccd, #fff7e8);}
.k4 {background: linear-gradient(135deg, #f5dcf0, #fcf1fa);}
.k5 {background: linear-gradient(135deg, #d9eafd, #eef6ff);}

h1 {font-weight: 700; letter-spacing: -0.5px;}
h3 {font-weight: 600;}

/* Menu sidebar moderne */
[data-testid="stSidebar"] [role="radiogroup"] {gap: 8px;}
[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%; padding: 12px 16px; border-radius: 14px;
    cursor: pointer; transition: all .2s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(91,108,255,0.10);
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {display: none;}
[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 1.02rem; font-weight: 500;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(135deg, #5B6CFF, #8B7CFF);
    box-shadow: 0 8px 20px rgba(91,108,255,0.35);
}
[data-testid="stSidebar"] h2 {font-size: 1.35rem; font-weight: 700; margin-bottom: 0;}

/* Texte noir partout */
.stApp, .stApp p, .stApp span, .stApp label, .stApp li {color: #000000;}
h1, h2, h3, h4 {color: #000000 !important;}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {color: #000000 !important; opacity: 1 !important;}
[data-testid="stWidgetLabel"] p {color: #000000 !important; font-weight: 600;}

/* Exceptions : texte blanc sur fond coloré */
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p,
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span {
    color: #ffffff !important; font-weight: 600;
}

/* Boutons aux couleurs du projet */
button[data-testid="stBaseButton-primary"],
button[kind="primary"] {
    background: linear-gradient(135deg, #5B6CFF, #8B7CFF) !important;
    border: none !important; border-radius: 12px !important;
    box-shadow: 0 8px 20px rgba(91,108,255,0.35);
    transition: all .2s ease;
}
button[data-testid="stBaseButton-primary"]:hover,
button[kind="primary"]:hover {
    filter: brightness(1.08); transform: translateY(-1px);
}
button[data-testid="stBaseButton-primary"] p,
button[kind="primary"] p {color: #ffffff !important; font-weight: 600;}

[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
[data-testid="stSidebar"] button[kind="secondary"] {
    background: linear-gradient(135deg, #5B6CFF, #8B7CFF) !important;
    border: none !important; border-radius: 12px !important;
    box-shadow: 0 6px 16px rgba(91,108,255,0.30);
    width: 100%; padding: 8px 16px;
    transition: all .2s ease;
}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stSidebar"] button[kind="secondary"]:hover {
    filter: brightness(1.08); transform: translateY(-1px);
}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] p,
[data-testid="stSidebar"] button[kind="secondary"] p {color: #ffffff !important; font-weight: 600;}
</style>
""", unsafe_allow_html=True)


# ---------- Authentification ----------
if "auth" not in st.session_state:
    st.session_state.auth = False

if not st.session_state.auth:
    st.markdown(
        "<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'] "
        "{display: none;}</style>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.write("")
        st.write("")
        with st.container(border=True):
            st.markdown("## Connexion")
            user = st.text_input("Nom d'utilisateur")
            pwd = st.text_input("Mot de passe", type="password")
            if st.button("Se connecter", type="primary", width="stretch"):
                if not USERS:
                    st.error("Aucun compte configuré : voir README (fichier .streamlit/secrets.toml).")
                elif check_login(user, pwd):
                    st.session_state.auth = True
                    st.rerun()
                else:
                    st.error("Identifiants incorrects.")
    st.stop()


@st.cache_data(ttl=60)
def get(path):
    r = requests.get(f"{API}{path}", timeout=60)
    r.raise_for_status()
    return r.json()


def kpi(col, icon, label, value, cls):
    col.markdown(
        f'<div class="kpi {cls}"><div class="icon">{ICONS.get(icon, "")}</div>'
        f'<div class="label">{label}</div><div class="value">{value}</div></div>',
        unsafe_allow_html=True)


def style(fig, height=320):
    fig.update_layout(
        template="plotly_white", height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10), legend_title_text="",
        font=dict(color="#000000", size=13),
        legend=dict(font=dict(color="#000000", size=13)),
        legend_itemclick=False, legend_itemdoubleclick=False,
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#000000", size=12),
                     title_font=dict(color="#000000", size=13), linecolor="#000000")
    fig.update_yaxes(gridcolor="rgba(0,0,0,0.12)",
                     tickfont=dict(color="#000000", size=12),
                     title_font=dict(color="#000000", size=13))
    fig.update_traces(textfont=dict(color="#000000"))
    return fig


try:
    modules = get("/modules")
except Exception:
    st.error("L'API ne répond pas. Lancez : uvicorn api.main:app --port 8000")
    st.stop()


# ---------- Sidebar ----------
PAGES = {
    "Étudiant": ":material/person:",
    "Modules": ":material/menu_book:",
    "Activité par jour": ":material/show_chart:",
    "Top étudiants": ":material/emoji_events:",
}
st.sidebar.markdown("## :material/school: L’analyse de l’apprentissage")
st.sidebar.caption("P38 · Cassandra · FastAPI · Streamlit")
page = st.sidebar.radio(
    "Navigation", list(PAGES),
    format_func=lambda p: f"{PAGES[p]} {p}",
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.caption("100 étudiants · 10 000 événements")
if st.sidebar.button("Se déconnecter"):
    st.session_state.auth = False
    st.rerun()

# ---------- Étudiant ----------
if page == "Étudiant":
    st.title("Profil d'un étudiant")
    student_id = st.selectbox("Étudiant", [f"S{i:03d}" for i in range(1, 101)])
    try:
        stats = get(f"/students/{student_id}/stats")
        c1, c2, c3, c4 = st.columns(4)
        kpi(c1, "⚡", "Événements", stats["total_events"], "k1")
        kpi(c2, "📅", "Jours actifs", stats["active_days"], "k2")
        kpi(c3, "📖", "Consultations", stats["by_type"].get("resource_view", 0), "k3")
        kpi(c4, "📤", "Remises", stats["by_type"].get("submission", 0), "k4")
        st.write("")

        col_a, col_b = st.columns([3, 2])
        with col_a:
            with st.container(border=True):
                st.subheader("Activité par module")
                df_m = pd.DataFrame({"Module": list(stats["by_module"]),
                                     "Événements": list(stats["by_module"].values())})
                fig = px.bar(df_m, x="Module", y="Événements", color="Module",
                             color_discrete_sequence=PALETTE)
                fig.update_traces(marker_cornerradius=8)
                fig.update_layout(showlegend=False)
                st.plotly_chart(style(fig), width="stretch", config={"displayModeBar": False})
        with col_b:
            with st.container(border=True):
                st.subheader("Répartition par type")
                df_t = pd.DataFrame({
                    "Type": [TYPE_LABELS.get(k, k) for k in stats["by_type"]],
                    "Nombre": list(stats["by_type"].values())})
                fig = px.pie(df_t, names="Type", values="Nombre", hole=0.6,
                             color="Type", color_discrete_map=TYPE_COLORS)
                st.plotly_chart(style(fig), width="stretch", config={"displayModeBar": False})

        with st.container(border=True):
            st.subheader("Historique des événements")
            hist = pd.DataFrame(get(f"/students/{student_id}/history")["events"])
            hist["event_type"] = hist["event_type"].map(lambda x: TYPE_LABELS.get(x, x))
            hist["event_time"] = pd.to_datetime(hist["event_time"]).dt.strftime("%d/%m/%Y %H:%M")
            st.dataframe(
                hist[["event_time", "event_type", "module_id", "resource_id"]].rename(columns={
                    "event_time": "Date", "event_type": "Type",
                    "module_id": "Module", "resource_id": "Ressource"}),
                width="stretch", hide_index=True, height=320)
    except Exception:
        st.warning("Aucune activité trouvée pour cet étudiant.")

# ---------- Modules ----------
elif page == "Modules":
    st.title("Indicateurs par module")
    module = st.selectbox("Module", modules)
    ind = None
    try:
        ind = get(f"/modules/{module}/indicators")
        c1, c2, c3, c4, c5 = st.columns(5)
        kpi(c1, "⚡", "Événements", ind["total_events"], "k1")
        kpi(c2, "👥", "Étudiants actifs", ind["active_students"], "k2")
        kpi(c3, "🔑", "Connexions", ind["logins"], "k5")
        kpi(c4, "📖", "Consultations", ind["resource_views"], "k3")
        kpi(c5, "📤", "Remises", ind["submissions"], "k4")
    except Exception:
        st.warning("Aucune donnée pour ce module.")
    st.write("")

    rows = []
    for m in modules:
        try:
            i = get(f"/modules/{m}/indicators")
            rows.append({"Module": m, "Connexion": i["logins"],
                         "Consultation": i["resource_views"], "Remise": i["submissions"]})
        except Exception:
            pass
    if rows:
        col_a, col_b = st.columns([3, 2])
        with col_a:
            with st.container(border=True):
                st.subheader("Comparaison des modules")
                df = pd.DataFrame(rows).melt("Module", var_name="Type", value_name="Nombre")
                fig = px.bar(df, x="Module", y="Nombre", color="Type", barmode="group",
                             color_discrete_map=TYPE_COLORS)
                fig.update_traces(marker_cornerradius=6)
                # Met en évidence le module sélectionné
                if module in modules:
                    i = modules.index(module)
                    fig.add_vrect(x0=i - 0.5, x1=i + 0.5, fillcolor="#5B6CFF",
                                  opacity=0.12, line_width=0, layer="below")
                st.plotly_chart(style(fig, 400), width="stretch", config={"displayModeBar": False})
        with col_b:
            with st.container(border=True):
                st.subheader(f"Détail : {module}")
                if ind:
                    df_d = pd.DataFrame({
                        "Type": ["Connexion", "Consultation", "Remise"],
                        "Nombre": [ind["logins"], ind["resource_views"], ind["submissions"]]})
                    fig = px.pie(df_d, names="Type", values="Nombre", hole=0.6,
                                 color="Type", color_discrete_map=TYPE_COLORS)
                    st.plotly_chart(style(fig, 400), width="stretch", config={"displayModeBar": False})
                else:
                    st.info("Aucune donnée pour ce module.")

# ---------- Par jour ----------
elif page == "Activité par jour":
    st.title("Activité globale par jour")
    daily = pd.DataFrame(get("/events/daily"))
    if not daily.empty:
        c1, c2, c3 = st.columns(3)
        kpi(c1, "⚡", "Total événements", int(daily["events"].sum()), "k1")
        kpi(c2, "📊", "Moyenne / jour", int(daily["events"].mean()), "k2")
        kpi(c3, "🔥", "Pic d'activité", int(daily["events"].max()), "k3")
        st.write("")
        with st.container(border=True):
            fig = px.area(daily, x="day", y="events", markers=True,
                          labels={"day": "Jour", "events": "Événements"})
            fig.update_traces(line_color="#5B6CFF", fillcolor="rgba(91,108,255,0.20)")
            st.plotly_chart(style(fig, 420), width="stretch", config={"displayModeBar": False})

# ---------- Top étudiants ----------
else:
    st.title("Étudiants les plus actifs")
    limit = st.slider("Nombre d'étudiants", 5, 100, 10)
    top = pd.DataFrame(get(f"/stats/top-students?limit={limit}"))
    if not top.empty:
        with st.container(border=True):
            fig = px.bar(top.sort_values("events"), x="events", y="student_id",
                         orientation="h", color="events",
                         color_continuous_scale=["#c9d1ff", "#5B6CFF"],
                         labels={"events": "Événements", "student_id": "Étudiant"})
            fig.update_traces(marker_cornerradius=8)
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(style(fig, max(440, limit * 24)), width="stretch", config={"displayModeBar": False})
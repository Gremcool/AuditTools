import html
import os
import sqlite3

import streamlit as st

st.set_page_config(
    page_title="RMS Audit Tools",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# DATABASE SETUP & SEEDING
# -----------------------------------------------------------------------------
# On Railway, point DB_PATH at a mounted volume (e.g. /data/modules.db) so modules
# added through the admin panel survive redeploys.
DB_FILE = os.environ.get("DB_PATH", "modules.db")

# Only used to seed an empty database. After that, the admin panel is the source
# of truth, so edits and deletions are never overwritten on restart.
DEFAULT_MODULES = [
    (
        "HR Audit Tracker",
        "https://hrtracker.up.railway.app/",
        "🧑‍💼",
        "HR Audit Findings & Follow-up",
    ),
    (
        "Finance Audit Tracker",
        "https://fstracker.up.railway.app/",
        "💰",
        "Finance Audit Findings & Follow-up",
    ),
    (
        "OAG Audit Tracker",
        "https://audit-tracker.up.railway.app/",
        "🏛️",
        "Office of the Auditor General Audit Tracking",
    ),
]


def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS modules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            icon TEXT NOT NULL,
            description TEXT
        )
    """
    )
    c.execute("SELECT COUNT(*) FROM modules")
    if c.fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO modules (title, url, icon, description) VALUES (?, ?, ?, ?)",
            DEFAULT_MODULES,
        )
    conn.commit()
    conn.close()


def get_modules():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, title, url, icon, description FROM modules")
    rows = c.fetchall()
    conn.close()
    return [
        {"id": r[0], "title": r[1], "url": r[2], "icon": r[3], "desc": r[4]}
        for r in rows
    ]


def add_module(title, url, icon, desc):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "INSERT INTO modules (title, url, icon, description) VALUES (?, ?, ?, ?)",
        (title, url, icon, desc),
    )
    conn.commit()
    conn.close()


def update_module(module_id, title, url, icon, desc):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "UPDATE modules SET title=?, url=?, icon=?, description=? WHERE id=?",
        (title, url, icon, desc, module_id),
    )
    conn.commit()
    conn.close()


def delete_module(module_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM modules WHERE id=?", (module_id,))
    conn.commit()
    conn.close()


init_db()

# -----------------------------------------------------------------------------
# VIBRANT COLOR PALETTES
# -----------------------------------------------------------------------------
COLOR_THEMES = [
    {
        "bg": "linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%)",
        "border": "#A5B4FC",
        "icon_bg": "#FFFFFF",
        "title": "#1E1B4B",
        "desc": "#4338CA",
    },  # Indigo
    {
        "bg": "linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%)",
        "border": "#FCD34D",
        "icon_bg": "#FFFFFF",
        "title": "#451A03",
        "desc": "#B45309",
    },  # Warm Yellow
    {
        "bg": "linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)",
        "border": "#6EE7B7",
        "icon_bg": "#FFFFFF",
        "title": "#064E3B",
        "desc": "#047857",
    },  # Emerald Green
    {
        "bg": "linear-gradient(135deg, #F0F9FF 0%, #E0F2FE 100%)",
        "border": "#7DD3FC",
        "icon_bg": "#FFFFFF",
        "title": "#0C4A6E",
        "desc": "#0369A1",
    },  # Sky Blue
    {
        "bg": "linear-gradient(135deg, #FAF5FF 0%, #F3E8FF 100%)",
        "border": "#C084FC",
        "icon_bg": "#FFFFFF",
        "title": "#581C87",
        "desc": "#7E22CE",
    },  # Purple
]

# -----------------------------------------------------------------------------
# CUSTOM STYLING & FIXED CORNER BUTTON
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    #MainMenu, header, footer {visibility: hidden;}

    .stMainBlockContainer, .block-container {
        padding-top: 0.5rem !important;
        padding-bottom: 1rem !important;
    }

    .stApp {
        background: #F8FAFC;
    }

    .portal-header {
        text-align: center;
        padding: 5px 20px 10px 20px;
    }
    .portal-badge {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: #FFFFFF;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 6px;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
    }
    .portal-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.5px;
        margin-bottom: 4px;
    }
    .portal-subtitle {
        color: #64748B;
        font-size: 0.95rem;
        margin-bottom: 20px;
    }

    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 18px;
        max-width: 1400px;
        margin: 0 auto;
        padding: 10px 20px 20px 20px;
    }

    .shortcut-card {
        border-radius: 20px;
        padding: 24px 16px;
        text-align: center;
        text-decoration: none !important;
        transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
        display: flex;
        flex-direction: column;
        align-items: center;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.04);
        height: 100%;
    }

    .shortcut-card:hover {
        transform: translateY(-6px);
        box-shadow: 0 16px 24px -4px rgba(0, 0, 0, 0.1);
    }

    .icon-wrapper {
        font-size: 2.2rem;
        width: 66px;
        height: 66px;
        border-radius: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 12px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
        transition: transform 0.25s ease;
    }

    .shortcut-card:hover .icon-wrapper {
        transform: scale(1.1);
    }

    .card-title {
        font-weight: 700;
        font-size: 1.05rem;
        margin-bottom: 6px;
    }

    .card-desc {
        font-size: 0.82rem;
        line-height: 1.35;
        opacity: 0.9;
    }

    /* Fixed Floating Admin Settings Icon at True Bottom Right Corner */
    div[data-testid="stElementContainer"]:has(button[help="Admin Settings"]),
    div.stButton:has(button[help="Admin Settings"]) {
        position: fixed !important;
        bottom: 25px !important;
        right: 25px !important;
        z-index: 999999 !important;
    }

    div[data-testid="stElementContainer"]:has(button[help="Admin Settings"]) button {
        border-radius: 50% !important;
        width: 46px !important;
        height: 46px !important;
        border: 1px solid #CBD5E1 !important;
        background: #FFFFFF !important;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12) !important;
        font-size: 1.2rem !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }

    div[data-testid="stElementContainer"]:has(button[help="Admin Settings"]) button:hover {
        transform: scale(1.1) !important;
        border-color: #3B82F6 !important;
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.25) !important;
    }
    </style>
""",
    unsafe_allow_html=True,
)

if "admin_mode" not in st.session_state:
    st.session_state.admin_mode = False

# -----------------------------------------------------------------------------
# PUBLIC PORTAL VIEW
# -----------------------------------------------------------------------------
if not st.session_state.admin_mode:
    st.markdown(
        """
        <div class="portal-header">
            <div class="portal-badge">RMS Suite</div>
            <div class="portal-title">RMS Audit Tools</div>
            <div class="portal-subtitle">Select an audit tracker to open in a new tab</div>
        </div>
    """,
        unsafe_allow_html=True,
    )

    modules = get_modules()
    cards_html = '<div class="grid-container">'

    for idx, mod in enumerate(modules):
        theme = COLOR_THEMES[idx % len(COLOR_THEMES)]

        if mod["icon"].startswith("http"):
            icon_element = f'<img src="{html.escape(mod["icon"], quote=True)}" style="width: 38px; height: 38px; object-fit: contain;" />'
        else:
            icon_element = html.escape(mod["icon"])
        url = html.escape(mod["url"], quote=True)
        title = html.escape(mod["title"])
        desc = html.escape(mod["desc"] or "")

        cards_html += (
            f'<a href="{url}" target="_blank" class="shortcut-card" '
            f'style="background: {theme["bg"]}; border: 2px solid {theme["border"]};">'
            f'<div class="icon-wrapper" style="background: {theme["icon_bg"]};">{icon_element}</div>'
            f'<div class="card-title" style="color: {theme["title"]};">{title}</div>'
            f'<div class="card-desc" style="color: {theme["desc"]};">{desc}</div>'
            f"</a>"
        )

    cards_html += "</div>"
    st.markdown(cards_html, unsafe_allow_html=True)

    # FLOATING ADMIN SETTINGS BUTTON
    if st.button("⚙️", help="Admin Settings"):
        st.session_state.admin_mode = True
        st.rerun()

# -----------------------------------------------------------------------------
# ADMIN PANEL VIEW
# -----------------------------------------------------------------------------
else:
    col_title, col_back = st.columns([10, 2])
    with col_title:
        st.title("⚙️ Portal Control Center")
    with col_back:
        if st.button("← Back to Portal"):
            st.session_state.admin_mode = False
            st.rerun()

    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
    if not ADMIN_PASSWORD:
        try:
            ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD")
        except Exception:
            ADMIN_PASSWORD = None

    if not ADMIN_PASSWORD:
        st.error(
            "No admin password is configured. Set an ADMIN_PASSWORD variable "
            "in Railway (Variables tab) and redeploy."
        )
        st.stop()

    pwd_input = st.text_input("Enter Admin Password", type="password")

    if pwd_input == ADMIN_PASSWORD:
        st.success("Authenticated.")
        modules = get_modules()

        tab1, tab2 = st.tabs(["➕ Add New Module", "✏️ Edit / Delete Existing"])

        ICON_PRESETS = [
            "👑 Crown / RMS",
            "📦 Procurement / Box",
            "📜 Contract / Document",
            "🚚 Shipping / Truck",
            "🏥 Medical / Hospital",
            "📊 Analytics / Chart",
            "💼 Business / Briefcase",
            "📁 Folder / Drive",
            "💬 Messages / Chat",
            "⚙️ Settings / System",
            "🔗 Link / External",
            "🧑‍💼 HR / People",
            "💰 Finance / Money",
            "🏛️ Government / OAG",
            "🔍 Audit / Review",
            "✅ Compliance / Checklist",
        ]

        with tab1:
            with st.form("add_form", clear_on_submit=True):
                new_title = st.text_input("Module Name")
                new_url = st.text_input("URL Link (e.g., https://app.up.railway.app)")

                icon_type = st.radio(
                    "Icon Format",
                    ["Preset Emoji Icon", "Custom Logo Image URL"],
                    horizontal=True,
                )
                if icon_type == "Preset Emoji Icon":
                    selected_preset = st.selectbox("Choose Preset Icon", ICON_PRESETS)
                    final_icon = selected_preset.split(" ")[0]
                else:
                    final_icon = st.text_input(
                        "Image / Logo URL",
                        placeholder="https://domain.com/logo.png",
                    )

                new_desc = st.text_input("Short Description")

                if st.form_submit_button("Create Module"):
                    if new_title and new_url:
                        add_module(new_title, new_url, final_icon, new_desc)
                        st.success(f"Added '{new_title}' successfully!")
                        st.rerun()
                    else:
                        st.error("Module Name and URL Link are required.")

        with tab2:
            if modules:
                mod_options = {m["title"]: m for m in modules}
                selected_name = st.selectbox(
                    "Select Module to Modify", list(mod_options.keys())
                )
                selected_mod = mod_options[selected_name]

                with st.form(f"edit_form_{selected_mod['id']}"):
                    edit_title = st.text_input(
                        "Module Name", value=selected_mod["title"]
                    )
                    edit_url = st.text_input("URL Link", value=selected_mod["url"])

                    edit_icon_type = st.radio(
                        "Icon Format",
                        [
                            "Keep Current Icon",
                            "Preset Emoji Icon",
                            "Custom Logo Image URL",
                        ],
                        horizontal=True,
                    )
                    if edit_icon_type == "Keep Current Icon":
                        edit_final_icon = selected_mod["icon"]
                    elif edit_icon_type == "Preset Emoji Icon":
                        selected_edit_preset = st.selectbox(
                            "Choose Preset Icon", ICON_PRESETS
                        )
                        edit_final_icon = selected_edit_preset.split(" ")[0]
                    else:
                        edit_final_icon = st.text_input(
                            "Image / Logo URL", value=selected_mod["icon"]
                        )

                    edit_desc = st.text_input(
                        "Description", value=selected_mod["desc"] or ""
                    )

                    col_save, col_del = st.columns([1, 1])
                    with col_save:
                        save_btn = st.form_submit_button("Save Changes")
                    with col_del:
                        del_btn = st.form_submit_button("Delete Module")

                    if save_btn:
                        update_module(
                            selected_mod["id"],
                            edit_title,
                            edit_url,
                            edit_final_icon,
                            edit_desc,
                        )
                        st.success("Module updated!")
                        st.rerun()

                    if del_btn:
                        delete_module(selected_mod["id"])
                        st.warning("Module deleted!")
                        st.rerun()

    elif pwd_input:
        st.error("Incorrect administrator password.")
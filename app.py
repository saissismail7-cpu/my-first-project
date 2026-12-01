
import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Football Scout AI",
    page_icon="⚽",
    layout="wide"
)

DB = "football_scout.db"

# =========================
# DATABASE
# =========================

def connect():
    return sqlite3.connect(DB)

def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                nationality TEXT,
                position TEXT,
                club TEXT,
                height INTEGER,
                foot TEXT,
                level TEXT,
                goals INTEGER,
                assists INTEGER,
                video TEXT,
                date_added TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS evaluations (
                player_id INTEGER PRIMARY KEY,
                technical INTEGER,
                passing INTEGER,
                physical INTEGER,
                tactical INTEGER,
                defending INTEGER,
                shooting INTEGER,
                overall INTEGER,
                FOREIGN KEY(player_id) REFERENCES players(id)
            )
        """)

def get_players():
    with connect() as conn:
        return pd.read_sql_query(
            "SELECT * FROM players ORDER BY id DESC",
            conn
        )

def get_evaluation(player_id):
    with connect() as conn:
        return pd.read_sql_query(
            "SELECT * FROM evaluations WHERE player_id = ?",
            conn,
            params=(player_id,)
        )

initialize_database()

# =========================
# DESIGN
# =========================

st.markdown("""
<style>
.stApp {
    background-color: #101820;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #17252f;
}
h1, h2, h3 {
    color: #ffffff;
}
.stButton button {
    background-color: #00c781;
    color: #071b14;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}
.stButton button:hover {
    background-color: #00e096;
    color: #071b14;
}
[data-testid="stMetric"] {
    background-color: #1c303b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #29424d;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================

st.sidebar.title("⚽ FOOTBALL SCOUT AI")
st.sidebar.caption("Player Scouting Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Add Player",
        "Player Database",
        "AI Scouting"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Football Scout AI | Version 3.0")

# =========================
# DASHBOARD
# =========================

players = get_players()

if page == "Dashboard":

    st.title("⚽ Football Scout AI")
    st.subheader("Player Scouting & Performance Platform")

    st.write("Welcome to your professional scouting platform.")

    total = len(players)

    professionals = (
        len(players[players["level"] == "Professional"])
        if total else 0
    )

    evaluations_count = 0

    with connect() as conn:
        evaluations_count = conn.execute(
            "SELECT COUNT(*) FROM evaluations"
        ).fetchone()[0]

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Players", total)
    c2.metric("Professional Players", professionals)
    c3.metric("Player Evaluations", evaluations_count)

    st.divider()

    st.subheader("Latest Registered Players")

    if total:
        st.dataframe(
            players[[
                "name", "age", "nationality",
                "position", "club", "level"
            ]].head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No players registered yet. Start by adding your first player.")

# =========================
# ADD PLAYER
# =========================

elif page == "Add Player":

    st.title("➕ Register New Player")
    st.write("Add a new football talent to your database.")

    with st.form("add_player_form"):

        name = st.text_input("Player Name")

        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input("Age", 15, 45, 20)
            nationality = st.text_input("Nationality")
            club = st.text_input("Current Club")
            height = st.number_input("Height (cm)", 140, 220, 175)

        with col2:
            position = st.selectbox(
                "Position",
                [
                    "Goalkeeper",
                    "Centre Back",
                    "Right Back",
                    "Left Back",
                    "Defensive Midfielder",
                    "Central Midfielder",
                    "Attacking Midfielder",
                    "Right Winger",
                    "Left Winger",
                    "Striker"
                ]
            )

            foot = st.selectbox(
                "Preferred Foot",
                ["Right", "Left", "Both"]
            )

            level = st.selectbox(
                "Player Level",
                ["Amateur", "Semi-Professional", "Professional"]
            )

        st.divider()

        col3, col4 = st.columns(2)

        with col3:
            goals = st.number_input("Goals", 0, 1000, 0)

        with col4:
            assists = st.number_input("Assists", 0, 1000, 0)

        video = st.text_input("Player Video URL")

        submitted = st.form_submit_button(
            "Save Player",
            use_container_width=True
        )

        if submitted:

            if name.strip():

                with connect() as conn:
                    conn.execute("""
                        INSERT INTO players (
                            name, age, nationality, position,
                            club, height, foot, level,
                            goals, assists, video, date_added
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        name.strip(), age, nationality,
                        position, club, height, foot,
                        level, goals, assists, video,
                        datetime.now().strftime("%Y-%m-%d")
                    ))

                st.success(f"{name} added successfully!")
                st.rerun()

            else:
                st.error("Please enter the player's name.")

# =========================
# PLAYER DATABASE
# =========================

elif page == "Player Database":

    st.title("📋 Player Database")

    players = get_players()

    if not players.empty:

        search = st.text_input("🔍 Search Player")

        if search:
            players = players[
                players["name"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            players,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Download Database CSV",
            players.to_csv(index=False).encode("utf-8-sig"),
            "football_players.csv",
            "text/csv"
        )

        st.divider()
        st.subheader("Delete Player")

        player_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in players.iterrows()
        }

        selected = st.selectbox(
            "Select Player",
            list(player_options.keys())
        )

        if st.button("Delete Selected Player"):

            player_id = player_options[selected]

            with connect() as conn:
                conn.execute(
                    "DELETE FROM evaluations WHERE player_id = ?",
                    (int(player_id),)
                )
                conn.execute(
                    "DELETE FROM players WHERE id = ?",
                    (int(player_id),)
                )

            st.success("Player deleted successfully!")
            st.rerun()

    else:
        st.info("No players found.")

# =========================
# AI SCOUTING
# =========================

elif page == "AI Scouting":

    st.title("🤖 AI Player Scouting")
    st.subheader("Player Performance Evaluation")

    players = get_players()

    if not players.empty:

        player_options = {
            f"{row['name']} - {row['position']}": row["id"]
            for _, row in players.iterrows()
        }

        selected = st.selectbox(
            "Select Player",
            list(player_options.keys())
        )

        player_id = int(player_options[selected])

        player = players[
            players["id"] == player_id
        ].iloc[0]

        saved = get_evaluation(player_id)

        if not saved.empty:
            old = saved.iloc[0]
        else:
            old = {
                "technical": 75,
                "passing": 75,
                "physical": 75,
                "tactical": 75,
                "defending": 75,
                "shooting": 75
            }

        st.divider()

        st.header(f"⚽ {player['name']}")

        c1, c2, c3 = st.columns(3)

        c1.metric("Age", player["age"])
        c2.metric("Club", player["club"] or "Free Agent")
        c3.metric("Position", player["position"])

        st.divider()

        st.header("📊 Technical Evaluation")

        technical = st.slider(
            "Technical Skills", 0, 100,
            int(old["technical"]),
            key=f"tech_{player_id}"
        )

        passing = st.slider(
            "Passing & Vision", 0, 100,
            int(old["passing"]),
            key=f"pass_{player_id}"
        )

        physical = st.slider(
            "Physical Performance", 0, 100,
            int(old["physical"]),
            key=f"phys_{player_id}"
        )

        tactical = st.slider(
            "Tactical Intelligence", 0, 100,
            int(old["tactical"]),
            key=f"tact_{player_id}"
        )

        defending = st.slider(
            "Defensive Contribution", 0, 100,
            int(old["defending"]),
            key=f"def_{player_id}"
        )

        shooting = st.slider(
            "Shooting & Finishing", 0, 100,
            int(old["shooting"]),
            key=f"shoot_{player_id}"
        )

        overall = round(
            (technical + passing + physical +
             tactical + defending + shooting) / 6
        )

        st.divider()

        st.header("🏆 Scouting Results")

        st.metric("Overall Rating", f"{overall}/100")
        st.progress(overall / 100)

        if overall >= 85:
            st.success("Excellent Player - High Performance")
        elif overall >= 70:
            st.info("Good Player - Promising Performance")
        elif overall >= 50:
            st.warning("Average Player - Needs Improvement")
        else:
            st.error("Player Needs Significant Improvement")

        st.divider()

        if st.button("💾 Save Player Evaluation",
                     use_container_width=True):

            with connect() as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO evaluations (
                        player_id, technical, passing,
                        physical, tactical, defending,
                        shooting, overall
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    player_id, technical, passing,
                    physical, tactical, defending,
                    shooting, overall
                ))

            st.success("Evaluation saved successfully!")
            st.rerun()

        st.caption(
            "Evaluations are scout assessments, not verified AI predictions."
        )

        if player["video"]:
            st.divider()
            st.subheader("🎥 Player Video")
            st.link_button("Watch Player Video", player["video"])

    else:
        st.warning("Please add players to the database first.")



import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Football Scout AI",
    page_icon="⚽",
    layout="wide"
)

# Initialize database
if "players" not in st.session_state:
    st.session_state.players = []

st.title("⚽ Football Scout AI")
st.subheader("Player Scouting & Performance Platform")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "Add Player", "Player Database"]
)

# DASHBOARD
if page == "Dashboard":

    st.title("Welcome to Football Scout AI")
    st.write("Discover and evaluate football talents.")

    col1, col2, col3 = st.columns(3)

    col1.metric("Players", len(st.session_state.players))
    col2.metric("Platform", "Version 2.0")

    professionals = sum(
        p["Level"] == "Professional"
        for p in st.session_state.players
    )
    col3.metric("Professional Players", professionals)

    st.info("Your football scouting platform starts here!")

# ADD PLAYER
elif page == "Add Player":

    st.title("Register a New Player")

    with st.form("player_form"):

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

                st.session_state.players.append({
                    "Name": name.strip(),
                    "Age": age,
                    "Nationality": nationality,
                    "Position": position,
                    "Club": club,
                    "Height": height,
                    "Preferred Foot": foot,
                    "Level": level,
                    "Goals": goals,
                    "Assists": assists,
                    "Video": video
                })

                st.success(f"{name} added successfully!")

            else:
                st.error("Please enter the player's name.")

# PLAYER DATABASE
elif page == "Player Database":

    st.title("Player Database")

    if st.session_state.players:

        df = pd.DataFrame(st.session_state.players)

        search = st.text_input("Search Player")

        if search:
            df = df[
                df["Name"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Player Database",
            df.to_csv(index=False).encode("utf-8-sig"),
            "football_players.csv",
            "text/csv"
        )

        st.divider()

        st.subheader("Delete a Player")

        player_names = [
            p["Name"] for p in st.session_state.players
        ]

        selected = st.selectbox(
            "Select Player",
            player_names
        )

        if st.button("Delete Player"):
            st.session_state.players = [
                p for p in st.session_state.players
                if p["Name"] != selected
            ]
            st.rerun()

    else:
        st.info("No players registered yet.")


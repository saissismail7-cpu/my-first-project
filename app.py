
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Football Scout AI",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Football Scout AI")
st.subheader("Player Scouting & Performance Platform")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "Add Player", "Player Database"]
)

if "players" not in st.session_state:
    st.session_state.players = []

if page == "Dashboard":
    st.title("Welcome to Football Scout AI")
    st.write("Discover and evaluate football talents.")

    col1, col2 = st.columns(2)
    col1.metric("Players", len(st.session_state.players))
    col2.metric("Platform", "Version 1.0")

    st.info("Your football scouting platform starts here!")

elif page == "Add Player":
    st.title("Register a New Player")

    with st.form("player_form"):
        name = st.text_input("Player Name")
        age = st.number_input("Age", 15, 45, 20)
        position = st.selectbox(
            "Position",
            ["Goalkeeper", "Defender", "Midfielder",
             "Right Winger", "Left Winger", "Striker"]
        )
        club = st.text_input("Current Club")
        nationality = st.text_input("Nationality")
        goals = st.number_input("Goals", 0, 1000, 0)
        assists = st.number_input("Assists", 0, 1000, 0)

        submitted = st.form_submit_button("Save Player")

        if submitted:
            if name.strip():
                st.session_state.players.append({
                    "Name": name,
                    "Age": age,
                    "Position": position,
                    "Club": club,
                    "Nationality": nationality,
                    "Goals": goals,
                    "Assists": assists
                })
                st.success("Player added successfully!")
            else:
                st.error("Please enter the player's name.")

elif page == "Player Database":
    st.title("Player Database")

    if st.session_state.players:
        df = pd.DataFrame(st.session_state.players)
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Player Database",
            df.to_csv(index=False).encode("utf-8"),
            "football_players.csv",
            "text/csv"
        )
    else:
        st.info("No players registered yet.")

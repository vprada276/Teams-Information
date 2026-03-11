import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Soccer Teams Data", page_icon="⚽", layout="wide")

#API
API_TOKEN = "49bfb5d6933849ae9693b3998a1c9611"
headers = {"X-Auth-Token": API_TOKEN}

#Functions
@st.cache_data
def get_teams_by_league(league_code):
    url = f"https://api.football-data.org/v4/competitions/{league_code}/teams"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        st.error(f"Error fetching league {league_code}: {r.status_code}")
        return []
    return r.json().get("teams", [])

@st.cache_data
def get_league_standings(league_code):
    url = f"https://api.football-data.org/v4/competitions/{league_code}/standings"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        st.error("Failed to fetch standings.")
        return None
    return r.json()

@st.cache_data
def get_team_details(team_id):
    url = f"https://api.football-data.org/v4/teams/{team_id}"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        st.error(f"Error fetching team {team_id}: {r.status_code}")
        return None
    return r.json()

@st.cache_data
def get_last_matches(team_name, limit):
    team = next((t for t in all_teams if t["name"] == team_name), None)
    if team is None:
        return None
    team_id = team["id"]
    url = f"https://api.football-data.org/v4/teams/{team_id}/matches?status=FINISHED&limit={limit}"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        return None
    data = r.json().get("matches", [])
    return data

def format_form(team_name, matches):
    result = []
    for m in matches:
        winner = m["score"]["winner"]
        home = m["homeTeam"]["name"]
        away = m["awayTeam"]["name"]

        if winner == "DRAW":
            result.append("D")
        elif winner == "HOME_TEAM":
            result.append("W" if home == team_name else "L")
        elif winner == "AWAY_TEAM":
            result.append("W" if away == team_name else "L")
        else:
            result.append("?")
    return " ".join(result)


def calculate_win_rate(team_name, matches):
    wins = 0
    for m in matches:
        winner = m["score"]["winner"]
        if winner == "HOME_TEAM" and m["homeTeam"]["name"] == team_name:
            wins += 1
        elif winner == "AWAY_TEAM" and m["awayTeam"]["name"] == team_name:
            wins += 1
    if len(matches) == 0:
        return 0
    return round((wins / len(matches)) * 100, 1)



@st.cache_data
def get_scorers(league_code):
    url = f"https://api.football-data.org/v4/competitions/{league_code}/scorers"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        return None
    return r.json()


leagues = {
    "Premier League": "PL",
    "La Liga": "PD",
    "Serie A": "SA",
    "Bundesliga": "BL1",
    "Ligue 1": "FL1"
}

all_teams = []
for league_name, league_code in leagues.items():
    teams = get_teams_by_league(league_code)
    for t in teams:
        t["league"] = league_name
    all_teams.extend(teams)

team_names = sorted([t["name"] for t in all_teams])

league_coords = {
    "Premier League": (53.4, -2.9),
    "La Liga": (40.4, -3.7),
    "Serie A": (41.9, 12.5),
    "Bundesliga": (51.2, 10.5),
    "Ligue 1": (48.8, 2.3)
}

#Sidebar
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio(
    "Go to:",
    ["Home", "Team Explorer", "League Details", "Team Form Comparison"]
)

#PAGES
#Home
if page == "Home":
    st.title("⚽ Soccer Teams Data")
    st.markdown("""
    Welcome! 
    
    New comers or experts, this is the page for you.
    
    Explore European 5 biggest leagues soccer teams, squads, maps, and league details.
    
    This app is for soccer fans who want quick stats and comparisons.
    
    It helps to:
    - Explore information easily.
    - Learn about facts that often are not told.
    - Have the latest information of the sport's world.
    
    Use the sidebar to navigate among sections.
    """)

    st.subheader("🎥 What Makes Everyone Fall In Love With This Game")
    st.video("https://www.youtube.com/watch?v=fzlxLtlVWlU")
# Team Explorer
elif page == "Team Explorer":
    st.title("🔍 Team Explorer")
    selected_team_name = st.selectbox("Select a team:", team_names)
    show_squad = st.checkbox("Show team squad")
    if show_squad:
        st.success("Squad Table at the Bottom")
    team_data = next((t for t in all_teams if t["name"] == selected_team_name), None)
    coach = team_data.get("coach", {})
    first_name = coach.get("firstName")
    last_name = coach.get("lastName")
    if not team_data:
        st.error("Team not found.")
        st.stop()
    #st.write(team_data)
    st.subheader("Team Information")
    st.write(f"**Name:** {team_data['name']}")
    st.write(f"**Short Name:** {team_data.get('shortName')}")
    st.write(f"**League:** {team_data.get('league')}")
    st.write(f"**Stadium:** {team_data.get('venue')}")
    st.write(f"**Colors:** {team_data.get('clubColors')}")
    st.write(f"**Coach:** {first_name} {last_name}")
    st.write(f"**Address:** {team_data.get('address')}")

    if team_data.get("crest"):
        st.image(team_data["crest"], width=150)

    if show_squad:
        details = get_team_details(team_data["id"])
        if details and "squad" in details:
            squad_df = pd.DataFrame([{
                "Name": p["name"],
                "Position": p.get("position"),
                "Nationality": p.get("nationality"),
                "Date of Birth": p.get("dateOfBirth")
            } for p in details["squad"]])
            st.subheader("👥 Squad")
            st.dataframe(squad_df, use_container_width=True, hide_index=True)
        else:
            st.info("No squad info available.")


    lat, lon = league_coords.get(team_data["league"], (0, 0))
    map_data = pd.DataFrame({"lat": [lat], "lon": [lon]})
    with st.expander("Map of Country"):
        st.map(map_data)


#League Details
elif page == "League Details":
    st.title("📊 League Details")

    selected_league = st.selectbox("Select league:", list(leagues.keys()))
    league_code = leagues[selected_league]

    standings_data = get_league_standings(league_code)
    if not standings_data:
        st.error("Unable to load standings.")
        st.stop()

    table = standings_data["standings"][0]["table"]

    df = pd.DataFrame([{
        "Position": t["position"],
        "Team": t["team"]["name"],
        "Played": t["playedGames"],
        "Won": t["won"],
        "Draw": t["draw"],
        "Lost": t["lost"],
        "GF": t["goalsFor"],
        "GA": t["goalsAgainst"],
        "GD": t["goalDifference"],
        "Points": t["points"]
    } for t in table])
    st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("Top Scorers"):
        scorers_data = get_scorers(league_code)
        df2 = pd.DataFrame([{
            "Name": s["player"]["name"],
            "Team": s["team"]["name"],
            "Goals": s["goals"],
            "Assists": s["assists"]
        } for s in scorers_data["scorers"]])
        st.dataframe(df2, use_container_width=True, hide_index=True)

    #st.write(scorers_data)

# Team Form Comparison
elif page == "Team Form Comparison":
    st.title("📈 Team Form Comparison")

    team1_name = st.selectbox("Select Team 1:", team_names, key="form_team1")
    team2_name = st.selectbox("Select Team 2:", team_names, key="form_team2")
    number = st.slider("Number of Games:", min_value=2, max_value=10, step=1)
    if team1_name == team2_name:
        st.warning("Select two different teams.")
        st.stop()

    matches_team1 = get_last_matches(team1_name, number)
    matches_team2 = get_last_matches(team2_name, number)



    def plot_form_graph(team_name, matches):

        wins = sum(1 for m in matches if (
                (m["score"]["winner"] == "HOME_TEAM" and m["homeTeam"]["name"] == team_name) or
                (m["score"]["winner"] == "AWAY_TEAM" and m["awayTeam"]["name"] == team_name)
        ))
        draws = sum(1 for m in matches if m["score"]["winner"] == "DRAW")
        losses = len(matches) - wins - draws

        labels = ["Wins", "Draws", "Losses"]
        values = [wins, draws, losses]

        fig, ax = plt.subplots()
        ax.bar(labels, values, color=["green", "gray", "red"])
        ax.set_title(f"{team_name} — Last {len(matches)} Matches")
        ax.set_ylabel("Count")
        st.pyplot(fig)


    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"{team1_name} — Last {number} Matches")
        st.write(format_form(team1_name, matches_team1))
        st.write(f"**Win rate:** {calculate_win_rate(team1_name, matches_team1)}%")
        plot_form_graph(team1_name, matches_team1)

    with col2:
        st.subheader(f"{team2_name} — Last {number} Matches")
        st.write(format_form(team2_name, matches_team2))
        st.write(f"**Win rate:** {calculate_win_rate(team2_name, matches_team2)}%")
        plot_form_graph(team2_name, matches_team2)


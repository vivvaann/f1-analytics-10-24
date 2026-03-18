import streamlit as st
import pandas as pd
import plotly.express as px
import time

st.set_page_config(page_title="F1 Analytics Elite", layout="wide")

# ---------- LOADING ----------
with st.spinner("Loading F1 Analytics..."):
    time.sleep(1)

# ---------- STYLE ----------
st.markdown("""
<style>
.stApp { background-color: #0b0f1a; color: white; }
.title { font-size: 42px; font-weight: 700; color: #e10600; }
.card { padding: 20px; border-radius: 15px; background: #111827; }
.fade-in { animation: fadeIn 1s ease-in; }
@keyframes fadeIn {
    0% {opacity: 0;}
    100% {opacity: 1;}
}
</style>
""", unsafe_allow_html=True)

# ---------- DATA ----------
df = pd.read_csv("f1_realistic_clean.csv")

driver_images = {
    "Max Verstappen": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/verstappen.jpg",
    "Lewis Hamilton": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/hamilton.jpg",
    "Charles Leclerc": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/leclerc.jpg",
    "Sergio Perez": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/perez.jpg",
    "Lando Norris": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/norris.jpg",
    "Fernando Alonso": "https://media.formula1.com/content/dam/fom-website/drivers/2024Drivers/alonso.jpg",
}

team_colors = {
    "Red Bull": "#0600EF",
    "Mercedes": "#00D2BE",
    "Ferrari": "#DC0000",
    "McLaren": "#FF8700",
    "Aston Martin": "#006F62",
    "Toro Rosso": "#0033A0",
    "Sauber": "#52E252"
}

# ---------- SIDEBAR ----------
st.sidebar.title("F1 Elite Dashboard")

page = st.sidebar.radio("Navigate", [
    "Home", "Driver Comparison", "Points Trend",
    "Wins Analysis", "Leaderboard", "Insights"
])

year_range = st.sidebar.slider(
    "Year Range",
    int(df["year"].min()),
    int(df["year"].max()),
    (2015, 2024)
)

teams = st.sidebar.multiselect("Team Filter", sorted(df["team"].unique()))

# FILTER
df = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]
if teams:
    df = df[df["team"].isin(teams)]

# ---------- COMMON GRAPH STYLE ----------
def style(fig):
    fig.update_layout(
        plot_bgcolor="#0b0f1a",
        paper_bgcolor="#0b0f1a",
        font=dict(color="white")
    )
    return fig

# ---------- HOME ----------
if page == "Home":
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)

    st.markdown('<div class="title">F1 Analytics Elite</div>', unsafe_allow_html=True)
    st.write("Performance trends of top F1 drivers from 2010 to 2024")

    c1, c2, c3 = st.columns(3)
    c1.metric("Drivers", df["driver"].nunique())
    c2.metric("Teams", df["team"].nunique())
    c3.metric("Records", len(df))

    st.subheader("Top Performances")
    top = df.sort_values("points", ascending=False).head(3)

    cols = st.columns(3)
    for i, row in enumerate(top.itertuples()):
        with cols[i]:
            if row.driver in driver_images:
                st.image(driver_images[row.driver], width=120)
            st.write(row.driver)
            st.write(f"{row.points} pts")
            st.caption(f"Year {row.year}")

# ---------- DRIVER COMPARISON ----------
elif page == "Driver Comparison":
    st.title("Driver Comparison")
    st.write("Compare drivers across seasons")

    drivers = st.multiselect("Drivers", sorted(df["driver"].unique()))

    if drivers:
        data = df[df["driver"].isin(drivers)]
        fig = px.line(data, x="year", y="points", color="driver", markers=True)
        st.plotly_chart(style(fig), use_container_width=True)

# ---------- POINTS ----------
elif page == "Points Trend":
    st.title("Points Trend")
    st.write("Track one driver's performance")

    driver = st.selectbox("Driver", sorted(df["driver"].unique()))
    data = df[df["driver"] == driver].sort_values("year")

    fig = px.line(data, x="year", y="points", markers=True)
    fig.update_traces(hovertemplate="Year %{x}<br>Points %{y}")
    st.plotly_chart(style(fig), use_container_width=True)

# ---------- WINS ----------
elif page == "Wins Analysis":
    st.title("Wins Analysis")
    st.write("Wins distribution in a season")

    year = st.selectbox("Year", sorted(df["year"].unique()))
    data = df[df["year"] == year]

    fig = px.bar(
        data, x="wins", y="driver",
        orientation="h", color="team",
        color_discrete_map=team_colors
    )
    st.plotly_chart(style(fig), use_container_width=True)

# ---------- LEADERBOARD ----------
elif page == "Leaderboard":
    st.title("Leaderboard")
    st.write("Season rankings")

    year = st.selectbox("Year", sorted(df["year"].unique()))
    data = df[df["year"] == year].sort_values("points", ascending=False)

    data["rank"] = range(1, len(data) + 1)
    st.dataframe(data[["rank", "driver", "team", "points", "wins"]])

# ---------- INSIGHTS ----------
elif page == "Insights":
    st.title("Insights")

    team_points = df.groupby("team")["points"].sum().reset_index()
    fig = px.pie(team_points, values="points", names="team")

    st.plotly_chart(style(fig), use_container_width=True)
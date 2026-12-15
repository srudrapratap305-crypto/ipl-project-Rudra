"""IPL Player Performance & Analytics Dashboard (2008-2024).

Deployable Streamlit application backed by the cleaned Kaggle/Cricsheet
IPL dataset (1,095 matches, 260,920 deliveries, 731 players).
"""

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
PROCESSED = ROOT / "data" / "processed"
VALIDATION = ROOT / "data" / "validation"

NAVY = "#0F2544"
ORANGE = "#F26522"
TEAL = "#0EA5E9"
SLATE = "#475569"

st.set_page_config(
    page_title="IPL Player Performance Dashboard (2008-2024)",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
    .hero-banner {{
        background: linear-gradient(135deg, {NAVY} 0%, #1E3A5F 65%, #274B7A 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 14px;
        border-left: 6px solid {ORANGE};
        color: #FFFFFF;
        margin-bottom: 1.2rem;
    }}
    .hero-banner h1 {{
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        color: #FFFFFF;
    }}
    .hero-banner p {{
        margin: 0.35rem 0 0 0;
        color: #CBD5E1;
        font-size: 0.95rem;
    }}
    .player-card {{
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid {ORANGE};
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 2px 8px rgba(15, 37, 68, 0.06);
    }}
    .kpi-box {{
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid {NAVY};
        border-radius: 10px;
        padding: 0.85rem 1rem;
        box-shadow: 0 1px 4px rgba(15, 37, 68, 0.05);
    }}
    .kpi-label {{
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {SLATE};
        font-weight: 600;
    }}
    .kpi-value {{
        font-size: 1.55rem;
        font-weight: 700;
        color: {NAVY};
        margin-top: 0.15rem;
    }}
    .kpi-sub {{
        font-size: 0.78rem;
        color: #64748B;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading IPL 2008-2024 analytics data...")
def load_datasets():
    matches = pd.read_csv(PROCESSED / "cleaned_matches.csv")
    batting = pd.read_csv(PROCESSED / "batting_statistics.csv")
    bowling = pd.read_csv(PROCESSED / "bowling_statistics.csv")
    season = pd.read_csv(PROCESSED / "season_statistics.csv")
    comparison = pd.read_csv(PROCESSED / "player_comparison.csv")
    val_results = pd.read_csv(VALIDATION / "validation_results.csv")
    five_verify = pd.read_csv(VALIDATION / "five_player_verification.csv")
    deliveries = pd.read_csv(
        PROCESSED / "cleaned_deliveries.csv",
        usecols=[
            "match_id",
            "inning",
            "batting_team",
            "bowling_team",
            "over",
            "batter",
            "bowler",
            "batsman_runs",
            "total_runs",
            "is_wicket",
            "player_dismissed",
            "is_super_over",
            "is_legal_ball",
            "is_ball_faced",
            "bowler_runs_conceded",
            "is_bowler_wicket",
        ],
    )
    return {
        "matches": matches,
        "batting": batting,
        "bowling": bowling,
        "season": season,
        "comparison": comparison,
        "val_results": val_results,
        "five_verify": five_verify,
        "deliveries": deliveries,
    }


def kpi_card(label: str, value: str, sub: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-box">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_num(val, decimals=0):
    if pd.isna(val):
        return "N/A"
    if decimals == 0:
        return f"{int(val):,}"
    return f"{float(val):,.{decimals}f}"


data = load_datasets()
matches = data["matches"]
batting = data["batting"]
bowling = data["bowling"]
season = data["season"]
comparison = data["comparison"]
val_results = data["val_results"]
five_verify = data["five_verify"]
deliveries = data["deliveries"]

# Sidebar navigation & global filters
with st.sidebar:
    st.markdown(f"### 🏏 IPL Analytics Hub")
    st.caption("Seasons 2008 – 2024 | BCCI-Aligned Rules")
    page = st.radio(
        "Navigate Dashboard",
        [
            "Executive Overview",
            "Player Performance Card",
            "Player Comparison & Matchups",
            "Season Leaders (Orange & Purple Cap)",
            "Data Quality & Verification Audit",
        ],
    )
    st.divider()
    all_seasons = sorted(matches["season_year"].unique())
    season_range = st.select_slider(
        "Season Window",
        options=all_seasons,
        value=(all_seasons[0], all_seasons[-1]),
    )
    all_teams = sorted(set(matches["team1"]) | set(matches["team2"]))
    selected_teams = st.multiselect(
        "Filter by Franchise (Optional)",
        options=all_teams,
        default=[],
    )
    st.divider()
    st.markdown(
        """
        **Project Owner**  
        Rudra Pratap Singh  
        Roll No: `2500321530162`  
        [GitHub Repository](https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git)
        """
    )

# Filtered main-innings deliveries based on sidebar season & team slicers
filtered_matches = matches[
    (matches["season_year"] >= season_range[0])
    & (matches["season_year"] <= season_range[1])
]
if selected_teams:
    filtered_matches = filtered_matches[
        filtered_matches["team1"].isin(selected_teams)
        | filtered_matches["team2"].isin(selected_teams)
    ]

filtered_match_ids = set(filtered_matches["id"])
main_del = deliveries[
    (deliveries["is_super_over"] == 0) & (deliveries["match_id"].isin(filtered_match_ids))
]
if selected_teams:
    bat_del = main_del[main_del["batting_team"].isin(selected_teams)]
    bowl_del = main_del[main_del["bowling_team"].isin(selected_teams)]
else:
    bat_del = main_del
    bowl_del = main_del

st.markdown(
    """
    <div class="hero-banner">
        <h1>IPL Cricket Player Performance Dashboard (2008–2024)</h1>
        <p>End-to-end ball-by-ball analytics across 1,095 matches &amp; 260,920 deliveries &bull; Super Overs excluded per official BCCI/IPL rules</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# ---------------------------------------------------------------------------
if page == "Executive Overview":
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Matches Played", format_num(len(filtered_matches)), f"{season_range[0]}–{season_range[1]}")
    with c2:
        kpi_card("Deliveries Audited", format_num(len(main_del)), "Main innings only")
    with c3:
        kpi_card("Total Runs Scored", format_num(main_del["total_runs"].sum()), f"Bat runs: {format_num(main_del['batsman_runs'].sum())}")
    with c4:
        kpi_card("Bowler Wickets", format_num(main_del["is_bowler_wicket"].sum()), "Excludes run-outs/retired")
    with c5:
        sixes_cnt = int((main_del["batsman_runs"] == 6).sum())
        fours_cnt = int((main_del["batsman_runs"] == 4).sum())
        kpi_card("Boundaries Hit", format_num(sixes_cnt + fours_cnt), f"{fours_cnt:,} 4s | {sixes_cnt:,} 6s")

    st.markdown("#### ")
    col_left, col_right = st.columns(2)

    # Top 10 Run Scorers in current filter
    top_bat = (
        bat_del.groupby("batter", as_index=False)
        .agg(runs=("batsman_runs", "sum"), balls=("is_ball_faced", "sum"))
        .sort_values("runs", ascending=False)
        .head(10)
    )
    top_bat["strike_rate"] = (top_bat["runs"] / top_bat["balls"].replace(0, np.nan) * 100).round(2)

    with col_left:
        fig_bat = px.bar(
            top_bat.sort_values("runs"),
            x="runs",
            y="batter",
            orientation="h",
            text="runs",
            color="strike_rate",
            color_continuous_scale=["#1E3A5F", ORANGE],
            title=f"Top 10 Run Scorers ({season_range[0]}–{season_range[1]})",
            labels={"runs": "Runs", "batter": "", "strike_rate": "SR"},
        )
        fig_bat.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_bat.update_layout(height=420, margin=dict(l=10, r=30, t=45, b=10))
        st.plotly_chart(fig_bat, width="stretch")

    # Top 10 Wicket Takers in current filter (tie-aware!)
    top_bowl = (
        bowl_del.groupby("bowler", as_index=False)
        .agg(
            wickets=("is_bowler_wicket", "sum"),
            runs=("bowler_runs_conceded", "sum"),
            balls=("is_legal_ball", "sum"),
        )
        .sort_values(["wickets", "runs"], ascending=[False, True])
        .head(10)
    )
    top_bowl["economy"] = (top_bowl["runs"] / (top_bowl["balls"].replace(0, np.nan) / 6.0)).round(2)

    with col_right:
        fig_bowl = px.bar(
            top_bowl.sort_values("wickets"),
            x="wickets",
            y="bowler",
            orientation="h",
            text="wickets",
            color="economy",
            color_continuous_scale=[TEAL, NAVY],
            title=f"Top 10 Wicket Takers ({season_range[0]}–{season_range[1]})",
            labels={"wickets": "Wickets", "bowler": "", "economy": "Econ"},
        )
        fig_bowl.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_bowl.update_layout(height=420, margin=dict(l=10, r=30, t=45, b=10))
        st.plotly_chart(fig_bowl, width="stretch")

    # Season scoring trend
    season_trend = (
        main_del.merge(filtered_matches[["id", "season_year"]], left_on="match_id", right_on="id")
        .groupby("season_year", as_index=False)
        .agg(
            total_runs=("total_runs", "sum"),
            legal_balls=("is_legal_ball", "sum"),
            sixes=("batsman_runs", lambda s: int((s == 6).sum())),
            fours=("batsman_runs", lambda s: int((s == 4).sum())),
        )
    )
    season_trend["run_rate"] = (season_trend["total_runs"] / (season_trend["legal_balls"] / 6.0)).round(2)

    col_t1, col_t2 = st.columns([1.25, 1])
    with col_t1:
        fig_rr = px.line(
            season_trend,
            x="season_year",
            y="run_rate",
            markers=True,
            title="Scoring Intensity: Tournament Run Rate by Season",
            labels={"season_year": "Season", "run_rate": "Runs / Over"},
        )
        fig_rr.update_traces(line=dict(color=ORANGE, width=3), marker=dict(size=8, color=NAVY))
        fig_rr.update_layout(height=360, xaxis=dict(dtick=1))
        st.plotly_chart(fig_rr, width="stretch")

    with col_t2:
        fig_b = go.Figure()
        fig_b.add_trace(go.Bar(x=season_trend["season_year"], y=season_trend["fours"], name="Fours (4s)", marker_color=NAVY))
        fig_b.add_trace(go.Bar(x=season_trend["season_year"], y=season_trend["sixes"], name="Sixes (6s)", marker_color=ORANGE))
        fig_b.update_layout(
            barmode="group",
            title="Boundary Explosion Across Seasons",
            xaxis_title="Season",
            yaxis_title="Count",
            height=360,
            legend=dict(orientation="h", y=1.08),
        )
        st.plotly_chart(fig_b, width="stretch")

    st.subheader("Tied Bowling Ranks & Career Leaderboards")
    tab1, tab2 = st.tabs(["Career Batting Top 25", "Career Bowling Top 25 (Ties Preserved)"])
    with tab1:
        st.dataframe(
            batting.head(25)[
                [
                    "runs_rank",
                    "player",
                    "primary_team",
                    "innings_batted",
                    "not_outs",
                    "total_runs",
                    "highest_score",
                    "batting_average",
                    "strike_rate",
                    "fifties",
                    "hundreds",
                    "fours",
                    "sixes",
                ]
            ],
            width="stretch",
            hide_index=True,
        )
    with tab2:
        st.dataframe(
            bowling.head(25)[
                [
                    "wickets_rank",
                    "wickets_dense_rank",
                    "player",
                    "primary_team",
                    "matches_bowled",
                    "overs_bowled",
                    "runs_conceded",
                    "wickets",
                    "best_bowling",
                    "economy_rate",
                    "bowling_average",
                    "bowling_strike_rate",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

# ---------------------------------------------------------------------------
# PAGE 2: PLAYER PERFORMANCE CARD
# ---------------------------------------------------------------------------
elif page == "Player Performance Card":
    player_list = comparison["player"].tolist()
    default_idx = player_list.index("V Kohli") if "V Kohli" in player_list else 0
    selected_player = st.selectbox("Select Player (731 Standardized Players)", player_list, index=default_idx)

    prof = comparison.loc[comparison["player"] == selected_player].iloc[0]
    p_season = season[season["player"] == selected_player].sort_values("season_year")

    st.markdown(
        f"""
        <div class="player-card">
            <h2 style="margin:0; color:{NAVY};">{prof['player']}</h2>
            <p style="margin:0.25rem 0 0 0; color:{SLATE};">
                <strong>Primary Franchise:</strong> {prof['primary_team']} &nbsp;|&nbsp;
                <strong>Role:</strong> {prof['role_tag']} &nbsp;|&nbsp;
                <strong>IPL Span:</strong> {int(prof['first_season'])}–{int(prof['last_season'])}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("#### Batting Card")
    b1, b2, b3, b4, b5, b6 = st.columns(6)
    with b1:
        kpi_card("Runs", format_num(prof["total_runs"]), f"Rank #{format_num(prof['runs_rank'])}" if pd.notna(prof["runs_rank"]) else "—")
    with b2:
        kpi_card("Innings / NO", f"{int(prof['innings_batted'])} / {int(prof['not_outs'])}", f"Dismissals: {int(prof['dismissals'])}")
    with b3:
        kpi_card("Batting Avg", format_num(prof["batting_average"], 2), "Runs / Dismissals")
    with b4:
        kpi_card("Strike Rate", format_num(prof["strike_rate"], 2), f"Balls: {format_num(prof['balls_faced'])}")
    with b5:
        kpi_card("High Score", format_num(prof["highest_score"]), f"50s: {int(prof['fifties'])} | 100s: {int(prof['hundreds'])}")
    with b6:
        kpi_card("Boundaries", f"{int(prof['fours'])} / {int(prof['sixes'])}", "Fours / Sixes")

    st.markdown("#### Bowling Card")
    w1, w2, w3, w4, w5 = st.columns(5)
    with w1:
        kpi_card("Wickets", format_num(prof["wickets"]), f"Rank #{format_num(prof['wickets_rank'])}" if pd.notna(prof["wickets_rank"]) else "—")
    with w2:
        kpi_card("Overs Bowled", str(prof["overs_bowled"]), f"Matches: {int(prof['matches_bowled'])}")
    with w3:
        kpi_card("Economy", format_num(prof["economy_rate"], 2), f"Runs: {format_num(prof['runs_conceded'])}")
    with w4:
        kpi_card("Bowling Avg", format_num(prof["bowling_average"], 2), f"Strike Rate: {format_num(prof['bowling_strike_rate'], 2)}")
    with w5:
        kpi_card("Best Figures", str(prof["best_bowling"]), f"4W: {int(prof['four_wickets'])} | 5W: {int(prof['five_wickets'])}")

    c_left, c_right = st.columns(2)
    with c_left:
        if not p_season.empty and p_season["runs"].sum() > 0:
            fig_ps = px.bar(
                p_season,
                x="season_year",
                y="runs",
                text="runs",
                color="strike_rate",
                color_continuous_scale=["#1E3A5F", ORANGE],
                title=f"{selected_player}: Season-by-Season Batting Runs",
                labels={"season_year": "Season", "runs": "Runs", "strike_rate": "SR"},
            )
            fig_ps.update_traces(textposition="outside")
            fig_ps.update_layout(height=370, xaxis=dict(dtick=1))
            st.plotly_chart(fig_ps, width="stretch")
        elif not p_season.empty:
            fig_pw = px.bar(
                p_season,
                x="season_year",
                y="wickets",
                text="wickets",
                title=f"{selected_player}: Season-by-Season Wickets",
                labels={"season_year": "Season", "wickets": "Wickets"},
            )
            fig_pw.update_traces(marker_color=NAVY, textposition="outside")
            fig_pw.update_layout(height=370, xaxis=dict(dtick=1))
            st.plotly_chart(fig_pw, width="stretch")

    with c_right:
        # Phase breakdown (Powerplay 0-5, Middle 6-14, Death 15-19)
        p_bat_del = deliveries[(deliveries["is_super_over"] == 0) & (deliveries["batter"] == selected_player)].copy()
        if not p_bat_del.empty:
            p_bat_del["phase"] = pd.cut(
                p_bat_del["over"],
                bins=[-1, 5, 14, 25],
                labels=["Powerplay (1-6)", "Middle (7-15)", "Death (16-20)"],
            )
            phase_df = p_bat_del.groupby("phase", observed=False, as_index=False).agg(
                runs=("batsman_runs", "sum"),
                balls=("is_ball_faced", "sum"),
            )
            phase_df["strike_rate"] = (phase_df["runs"] / phase_df["balls"].replace(0, np.nan) * 100).round(2)
            fig_ph = px.bar(
                phase_df,
                x="phase",
                y="strike_rate",
                text="runs",
                color="phase",
                color_discrete_sequence=[TEAL, NAVY, ORANGE],
                title=f"{selected_player}: Batting Strike Rate by Match Phase (bar labels = runs)",
                labels={"phase": "Innings Phase", "strike_rate": "Strike Rate"},
            )
            fig_ph.update_traces(texttemplate="%{text:,} runs", textposition="outside")
            fig_ph.update_layout(height=370, showlegend=False)
            st.plotly_chart(fig_ph, width="stretch")
        else:
            p_bowl_del = deliveries[(deliveries["is_super_over"] == 0) & (deliveries["bowler"] == selected_player)].copy()
            p_bowl_del["phase"] = pd.cut(
                p_bowl_del["over"],
                bins=[-1, 5, 14, 25],
                labels=["Powerplay (1-6)", "Middle (7-15)", "Death (16-20)"],
            )
            phase_df = p_bowl_del.groupby("phase", observed=False, as_index=False).agg(
                wickets=("is_bowler_wicket", "sum"),
                runs=("bowler_runs_conceded", "sum"),
                balls=("is_legal_ball", "sum"),
            )
            phase_df["economy"] = (phase_df["runs"] / (phase_df["balls"].replace(0, np.nan) / 6.0)).round(2)
            fig_ph = px.bar(
                phase_df,
                x="phase",
                y="economy",
                text="wickets",
                color="phase",
                color_discrete_sequence=[TEAL, NAVY, ORANGE],
                title=f"{selected_player}: Bowling Economy by Match Phase (labels = wickets)",
                labels={"phase": "Innings Phase", "economy": "Economy Rate"},
            )
            fig_ph.update_traces(texttemplate="%{text} wkts", textposition="outside")
            fig_ph.update_layout(height=370, showlegend=False)
            st.plotly_chart(fig_ph, width="stretch")

# ---------------------------------------------------------------------------
# PAGE 3: PLAYER COMPARISON & MATCHUPS
# ---------------------------------------------------------------------------
elif page == "Player Comparison & Matchups":
    players = comparison["player"].tolist()
    idx_a = players.index("V Kohli") if "V Kohli" in players else 0
    idx_b = players.index("DA Warner") if "DA Warner" in players else 1

    col_sel1, col_sel2 = st.columns(2)
    with col_sel1:
        player_a = st.selectbox("Select Player A", players, index=idx_a)
    with col_sel2:
        player_b = st.selectbox("Select Player B", players, index=idx_b)

    row_a = comparison.loc[comparison["player"] == player_a].iloc[0]
    row_b = comparison.loc[comparison["player"] == player_b].iloc[0]

    comp_table = pd.DataFrame(
        {
            "Metric": [
                "Primary Team",
                "IPL Span",
                "Innings Batted",
                "Not-Outs",
                "Total Runs",
                "Batting Average",
                "Strike Rate",
                "Highest Score",
                "50s / 100s",
                "Fours / Sixes",
                "Bowling Wickets",
                "Economy Rate",
                "Best Bowling",
            ],
            player_a: [
                row_a["primary_team"],
                f"{int(row_a['first_season'])}–{int(row_a['last_season'])}",
                format_num(row_a["innings_batted"]),
                format_num(row_a["not_outs"]),
                format_num(row_a["total_runs"]),
                format_num(row_a["batting_average"], 2),
                format_num(row_a["strike_rate"], 2),
                format_num(row_a["highest_score"]),
                f"{int(row_a['fifties'])} / {int(row_a['hundreds'])}",
                f"{int(row_a['fours'])} / {int(row_a['sixes'])}",
                format_num(row_a["wickets"]),
                format_num(row_a["economy_rate"], 2),
                str(row_a["best_bowling"]),
            ],
            player_b: [
                row_b["primary_team"],
                f"{int(row_b['first_season'])}–{int(row_b['last_season'])}",
                format_num(row_b["innings_batted"]),
                format_num(row_b["not_outs"]),
                format_num(row_b["total_runs"]),
                format_num(row_b["batting_average"], 2),
                format_num(row_b["strike_rate"], 2),
                format_num(row_b["highest_score"]),
                f"{int(row_b['fifties'])} / {int(row_b['hundreds'])}",
                f"{int(row_b['fours'])} / {int(row_b['sixes'])}",
                format_num(row_b["wickets"]),
                format_num(row_b["economy_rate"], 2),
                str(row_b["best_bowling"]),
            ],
        }
    )

    c1, c2 = st.columns([1.05, 1.15])
    with c1:
        st.subheader("Side-by-Side Statistical Comparison")
        st.dataframe(comp_table, width="stretch", hide_index=True, height=495)

    with c2:
        # Season-by-season trajectory comparison
        s_ab = season[season["player"].isin([player_a, player_b])].sort_values("season_year")
        fig_traj = px.line(
            s_ab,
            x="season_year",
            y="runs",
            color="player",
            markers=True,
            color_discrete_map={player_a: NAVY, player_b: ORANGE},
            title=f"Season Runs Trajectory: {player_a} vs {player_b}",
            labels={"season_year": "Season", "runs": "Runs", "player": "Player"},
        )
        fig_traj.update_layout(height=250, margin=dict(l=10, r=10, t=40, b=10), xaxis=dict(dtick=1))
        st.plotly_chart(fig_traj, width="stretch")

        # Normalized radar comparison
        metrics = ["total_runs", "batting_average", "strike_rate", "sixes", "wickets"]
        labels = ["Runs", "Bat Avg", "Strike Rate", "Sixes", "Wickets"]
        max_vals = [max(comparison[m].max(), 1) for m in metrics]
        vals_a = [0 if pd.isna(row_a[m]) else float(row_a[m]) / mx * 100 for m, mx in zip(metrics, max_vals)]
        vals_b = [0 if pd.isna(row_b[m]) else float(row_b[m]) / mx * 100 for m, mx in zip(metrics, max_vals)]

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(r=vals_a + [vals_a[0]], theta=labels + [labels[0]], fill="toself", name=player_a, line_color=NAVY))
        fig_radar.add_trace(go.Scatterpolar(r=vals_b + [vals_b[0]], theta=labels + [labels[0]], fill="toself", name=player_b, line_color=ORANGE))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            title="Percentile-Normalized Profile Radar (0–100)",
            height=265,
            margin=dict(l=20, r=20, t=40, b=10),
        )
        st.plotly_chart(fig_radar, width="stretch")

    st.subheader("Direct Head-to-Head Batter vs Bowler Matchup")
    h2h_ab = deliveries[
        (deliveries["is_super_over"] == 0)
        & (
            ((deliveries["batter"] == player_a) & (deliveries["bowler"] == player_b))
            | ((deliveries["batter"] == player_b) & (deliveries["bowler"] == player_a))
        )
    ]
    if h2h_ab.empty:
        st.info(f"No direct ball-by-ball encounters recorded between {player_a} and {player_b} in main innings.")
    else:
        summary = (
            h2h_ab.groupby(["batter", "bowler"], as_index=False)
            .agg(
                balls_faced=("is_ball_faced", "sum"),
                runs_scored=("batsman_runs", "sum"),
                fours=("batsman_runs", lambda s: int((s == 4).sum())),
                sixes=("batsman_runs", lambda s: int((s == 6).sum())),
                dismissals=("is_bowler_wicket", "sum"),
            )
        )
        summary["matchup_sr"] = (summary["runs_scored"] / summary["balls_faced"].replace(0, np.nan) * 100).round(2)
        st.dataframe(summary, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# PAGE 4: SEASON LEADERS
# ---------------------------------------------------------------------------
elif page == "Season Leaders (Orange & Purple Cap)":
    sel_year = st.selectbox("Select IPL Season", sorted(season["season_year"].unique(), reverse=True))
    s_year = season[season["season_year"] == sel_year]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"### 🧡 Top 10 Batters — IPL {sel_year}")
        top_s_bat = s_year.sort_values(["runs", "strike_rate"], ascending=[False, False]).head(10)
        st.dataframe(
            top_s_bat[
                ["season_runs_rank", "player", "team", "batting_matches", "runs", "balls_faced", "batting_average", "strike_rate", "fours", "sixes"]
            ],
            width="stretch",
            hide_index=True,
        )
    with col2:
        st.markdown(f"### 💜 Top 10 Bowlers — IPL {sel_year}")
        top_s_bowl = s_year.sort_values(["wickets", "economy_rate"], ascending=[False, True]).head(10)
        st.dataframe(
            top_s_bowl[
                ["season_wickets_rank", "player", "team", "bowling_matches", "wickets", "runs_conceded", "economy_rate"]
            ],
            width="stretch",
            hide_index=True,
        )

    st.divider()
    st.subheader("All-Time Season-by-Season Cap Winners (2008–2024)")
    orange_caps = season[season["season_runs_rank"] == 1].sort_values("season_year", ascending=False)[
        ["season_year", "player", "team", "runs", "strike_rate", "fours", "sixes"]
    ].rename(columns={"player": "Orange Cap Winner", "runs": "Runs", "strike_rate": "SR"})
    purple_caps = season[season["season_wickets_rank"] == 1].sort_values("season_year", ascending=False)[
        ["season_year", "player", "team", "wickets", "economy_rate"]
    ].rename(columns={"player": "Purple Cap Winner", "wickets": "Wickets", "economy_rate": "Economy"})
    cap_merged = orange_caps.merge(purple_caps, on="season_year", suffixes=("_Bat", "_Bowl"))
    st.dataframe(cap_merged, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# PAGE 5: DATA QUALITY & VERIFICATION AUDIT
# ---------------------------------------------------------------------------
else:
    st.subheader("Automated Pipeline Validation Results (10/10 Checks)")
    st.dataframe(val_results[["check_id", "check_name", "status", "details"]], width="stretch", hide_index=True)

    st.subheader("Five-Player (+ Bonus 6th) Official BCCI/IPL Verification")
    st.dataframe(
        five_verify[
            [
                "player_display",
                "dataset_name",
                "seasons",
                "innings",
                "not_outs",
                "calc_runs",
                "official_runs",
                "calc_avg",
                "official_avg",
                "calc_sr",
                "official_sr",
                "status",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

    st.info(
        "All statistics strictly exclude Super Over deliveries (`is_super_over == 0`), count non-striker run-outs "
        "by grouping dismissals on `player_dismissed`, exclude `retired hurt` from dismissals, and exclude wides "
        "from batting balls faced."
    )

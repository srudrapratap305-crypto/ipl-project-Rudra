# 🏏 IPL Player Performance Dashboard (2008–2024)

**Project 21 — Sports & Entertainment Analytics**  
**Owner:** Rudra Pratap Singh | **Roll No:** `2500321530162`  
**GitHub Repository:** https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git

An end-to-end, live **Streamlit** analytics dashboard, **Python ETL + validation** pipeline, and **Oracle SQL** star-schema warehouse built on the genuine Kaggle/Cricsheet IPL dataset (**1,095 matches**, **260,920 deliveries**, **731 standardized players** across 17 seasons, 2008–2024).

---

## ✨ Key Features & Capabilities
- **Executive Overview**: Tournament KPIs, season window & franchise slicers, Top 10 Run Scorers & Wicket Takers, scoring intensity trends, and tie-aware career leaderboards (`SP Narine` & `R Ashwin` both Rank 5 at 180 wickets).
- **Player Performance Cards**: Individual batting & bowling drill-down for all 731 IPL players with Powerplay/Middle/Death phase breakdown and season trajectories.
- **Head-to-Head Player Comparison**: Side-by-side KPI comparison, normalized 5-axis profile radar, season career trajectory overlay, and direct Batter-vs-Bowler matchups.
- **Season Leaders (Orange & Purple Cap)**: Season-by-season top performers from 2008 to 2024.
- **Automated Quality & Official Verification**: **10/10 automated validation checks** passing and **100% exact verification** against official BCCI/IPL career records (Kohli `8,004`, Dhawan `6,769`, Warner `6,565`, Raina `5,528`, Gayle `4,965`, AB de Villiers `5,162`).

---

## 🏗️ Architecture & Repository Structure

```text
ipl-project-Rudra/
├── app.py                              # Live Streamlit Dashboard (5 interactive pages)
├── requirements.txt                    # Dependencies for Streamlit Cloud & local setup
├── .streamlit/config.toml              # Navy & Orange theme configuration
├── data/
│   ├── raw/                            # Untouched Kaggle matches.csv & deliveries.csv
│   ├── processed/                      # 6 cleaned & aggregated CSV tables
│   └── validation/                     # validation_results.csv & five_player_verification.csv
├── python/                             # ETL, aggregation & automated validation scripts
├── sql/                                # Oracle SQL DDL, load checks, 10 queries & 4 views
├── notebooks/                          # 3 executed Jupyter notebooks
├── powerbi/                            # DAX measures, JSON theme & 4-page design guide
├── diagrams/                           # ER_Diagram.png & Project_Architecture.png
├── documentation/                      # Problem statement, QA, verification & final reports
├── reports/                            # 2 formatted PDF reports (with owner cover metadata)
└── tests/                              # Pytest validation suite
```

---

## 🚀 Quick Start (Local & Streamlit Cloud)

### Run Locally
```bash
git clone https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git
cd ipl-project-Rudra
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run ETL & Verification Pipeline
python python/main.py
pytest -v

# Launch Live Streamlit Dashboard
streamlit run app.py
```

### Deploy on Streamlit Community Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **New app** and select repository `srudrapratap305-crypto/ipl-project-Rudra`.
3. Set branch to `main` and main file path to `app.py`.
4. Click **Deploy** — all processed datasets are self-contained inside `data/processed/`.

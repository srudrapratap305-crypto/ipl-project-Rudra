# Final Project Report — Project 21: IPL Player Performance Dashboard

- **Author / Owner:** Rudra Pratap Singh
- **Roll No:** `2500321530162`
- **Domain:** Sports & Entertainment Analytics
- **GitHub Repository:** https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git

## 1. Overview & Objectives
This project delivers an end-to-end, deployable analytics solution for Indian Premier League (IPL) player performance from 2008 to 2024 using the genuine Kaggle Complete Dataset (`1,095` matches, `260,920` deliveries, `731` standardized players).

## 2. Technology Stack & Deliverables
- **Python ETL & Validation (`python/`)**: Non-destructive cleaning, franchise/venue/player standardization, BCCI rule flags (`is_super_over`, `is_legal_ball`, `is_ball_faced`, `is_bowler_wicket`), and 10 automated conservation/edge-case tests.
- **Oracle SQL Star Schema (`sql/`)**: `DIM_MATCH`, `DIM_PLAYER`, `DIM_TEAM`, `DIM_VENUE`, `FACT_DELIVERY`, 10 analytical queries (`RANK()`, `DENSE_RANK()`, season caps, head-to-head), and 4 analytical views (`VW_BATTING_STATS`, `VW_BOWLING_STATS`, `VW_SEASON_PERFORMERS`, `VW_PLAYER_COMPARISON`).
- **Live Streamlit Application (`app.py`)**: Deployable 5-page interactive dashboard covering Executive Overview, Player Cards, Player Comparison & Matchups, Season Leaders, and Data Quality Audit.
- **Power BI Assets (`powerbi/`)**: Complete DAX measure library, custom Navy/Orange theme JSON, and 4-page design guide.
- **Executed Notebooks (`notebooks/`) & Diagrams (`diagrams/`)**: 3 executed Jupyter notebooks plus Star-Schema ER Diagram and Architecture PNGs.
- **PDF Audit Reports (`reports/`)**: Two formatted PDFs with owner attribution and full data quality & 5-player official verification details.

# Demo Video Recording Script (4-Minute Walkthrough)

- **0:00 – 0:40 | Problem & Architecture**: Introduce Project 21 (IPL Player Performance Dashboard), the Kaggle/Cricsheet 2008–2024 dataset (1,095 matches, 260,920 deliveries), and `diagrams/Project_Architecture.png`.
- **0:40 – 1:30 | Python ETL & Validation**: Run `python3 python/main.py` and `pytest -v`, showing 10/10 automated checks passing and exact alignment with official BCCI stats for Virat Kohli (8,004), Dhawan (6,769), Warner (6,565), Raina (5,528), and Gayle (4,965).
- **1:30 – 2:20 | Oracle SQL Star Schema**: Walk through `sql/01_create_tables.sql` and `sql/04_bowling_queries.sql`, highlighting `RANK()` / `DENSE_RANK()` tie preservation (Narine & Ashwin at Rank 5).
- **2:20 – 3:40 | Live Streamlit Dashboard (`streamlit run app.py`)**: Demonstrate the 5 interactive tabs: Executive Overview with Season/Franchise filters, Player Performance Card (phase breakdown), Head-to-Head Comparison & Radar, Season Cap Leaders, and QA Audit Panel.
- **3:40 – 4:00 | Wrap-Up & PDF Reports**: Showcase the two generated PDF reports in `reports/` and GitHub deployment readiness.

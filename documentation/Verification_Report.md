# Five-Player Official Statistics Verification Report

**Project Owner:** Rudra Pratap Singh (Roll No: `2500321530162`)  
**Repository:** https://github.com/srudrapratap305-crypto/ipl-project-Rudra.git

## 1. Verification Scope
- **Dataset**: Kaggle IPL Complete Dataset (2008–2024; 17 seasons, 1,095 matches, April 18, 2008 – May 26, 2024).
- **Scope**: Main match innings only (`is_super_over = 0`).

## 2. Five-Player Verification Table (+ Bonus 6th Player)

| Player | Dataset Name | Seasons | Innings | NO | Outs | Balls | Calc Runs | Official Runs | Calc Avg | Official Avg | Calc SR | Official SR | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Virat Kohli | `V Kohli` | 2008–2024 | 244 | 37 | 207 | 6,065 | **8,004** | 8,004 | **38.67** | 38.67 | **131.97** | 131.97 | Verified Exact |
| Shikhar Dhawan | `S Dhawan` | 2008–2024 | 221 | 29 | 192 | 5,324 | **6,769** | 6,769 | **35.26** | 35.26 | **127.14** | 127.14 | Verified Exact |
| David Warner | `DA Warner` | 2009–2024 | 184 | 22 | 162 | 4,697 | **6,565** | 6,565 | **40.52** | 40.52 | **139.77** | 139.77 | Verified Exact |
| Suresh Raina | `SK Raina` | 2008–2021 | 200 | 30 | 170 | 4,043 | **5,528** | 5,528 | **32.52** | 32.52 | **136.73** | 136.73 | Verified Exact |
| Chris Gayle | `CH Gayle` | 2009–2021 | 141 | 16 | 125 | 3,333 | **4,965** | 4,965 | **39.72** | 39.72 | **148.96** | 148.96 | Verified Exact |
| AB de Villiers (Bonus) | `AB de Villiers` | 2008–2021 | 170 | 40 | 130 | 3,403 | **5,162** | 5,162 | **39.71** | 39.71 | **151.69** | 151.69 | Verified Exact |

## 3. Super Over Impact Highlight
Without `is_super_over = 0` filtering, career runs would be erroneously inflated:
- `V Kohli`: 8,014 instead of **8,004** (+10 Super Over runs)
- `DA Warner`: 6,567 instead of **6,565** (+2 Super Over runs)
- `CH Gayle`: 4,997 instead of **4,965** (+32 Super Over runs)

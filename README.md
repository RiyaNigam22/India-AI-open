# 🦉 Zippto Night Owl — Late-Night Delivery Operations & Unit Economics

[![Live Streamlit App](https://img.shields.io/badge/🚀%20Live%20Demo-Streamlit%20App-FF2E93?style=for-the-badge&logo=streamlit&logoColor=white)](https://india-ai-open-izwnac7qzqzwbg7gi8sspv.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)

> **Should Zippto scale its late-night delivery pilot and roll out blanket free delivery?**  
> An end-to-end analytics case study evaluating **316,981 delivered orders** across 16 weeks, 28 dark stores (16 night-enabled), and a **42,000-user A/B test**—translating raw operational data into a clear CFO recommendation.

### 🔗 Quick Links
* **Live Interactive Dashboard (No Login Required):** [Launch Streamlit App →](https://india-ai-open-izwnac7qzqzwbg7gi8sspv.streamlit.app)
* **CFO Memorandum:** [`reports/cfo_memo.md`](reports/cfo_memo.md)
* **Power BI Report:** [`dashboard/zippto_night_owl.pbix`](dashboard/zippto_night_owl.pbix)

---

## ⚡ Executive Summary (The TL;DR)

* **Night operations lose −₹21.52 per order** after fixed store costs (**₹2,300/store-night** across 16 night-enabled hubs), despite beating daytime on-time delivery (**80.31%** night vs. **66.58%** day).
* **Losses are heavily concentrated in two cities:** Gurugram (**−₹50.65/order**) and Hyderabad (**−₹52.14/order**) sit at roughly half their break-even volume, whereas Bengaluru (**−₹1.77/order**) is only **1.6 orders/store-night** from profitability.
* **Blanket free delivery fails unit economics:** The A/B test drove a **+14.85% order lift** (`0.75` vs. `0.65` orders/assigned user), but eroded variable contribution margin by **−₹12.48 per user**.
* **Recommended Action:** Consolidate Gurugram & Hyderabad from **4 → 2 night hubs** (**~₹515K saved per 8-week cycle**), hold pricing in Bengaluru & Mumbai, and **reject blanket free delivery**.

---

## 📊 Dashboard Previews

> Prefer exploring interactively? **[Open the Live Streamlit Dashboard →](https://india-ai-open-izwnac7qzqzwbg7gi8sspv.streamlit.app)** (zero login required).

### Page 1 — Executive Overview
*Day vs. Night KPIs, hourly demand vs. on-time SLA curve, and city-level Net GMV (interactive City filter).*

![Executive Overview](reports/figures/page1_executive_overview.png)

### Page 2 — City Break-Even & Free-Delivery Verdict
*Actual vs. break-even orders per store-night, net contribution margin by city, A/B test lift, and key business decisions.*

![Break-Even & A/B Test](reports/figures/page2_breakeven_ab_test.png)

---

## 🔎 Key Analytical Findings

### 1. Post-Launch Performance (Sep 28 – Nov 22, 2026)

| Metric | Day (`is_night = 0`) | Night (`is_night = 1`) | Blended / Total |
| :--- | :---: | :---: | :---: |
| **Post-Launch Orders** | 144,383 | 29,343 | **173,726** |
| **Night Order Share** | — | **16.89%** | — |
| **AOV (GMV)** | ₹575 | ₹475 | **₹558** |
| **On-Time %** | 66.58% | **80.31%** | 68.90% |
| **Refund Rate %** | 1.81% | 2.72% | 1.94% |
| **Avg Variable CM / Order** | ₹97.17 | ₹48.71 | **₹88.99** |
| **Net Night CM / Order** *(after fixed cost)* | — | **−₹21.52** | — |

### 2. City-Level Break-Even Analysis (4 Night-Enabled Stores per City)

| City | Actual Orders / Store-Night | Break-Even Orders / Store-Night | Night CM / Order | Strategic Action |
| :--- | :---: | :---: | :---: | :--- |
| **Bengaluru** | 45 | 47 | **−₹1.77** | Hold pricing; near break-even (1.6 gap) |
| **Mumbai** | 40 | 48 | **−₹9.41** | Hold pricing; scale organically |
| **Gurugram** | 23 | 48 | **−₹50.65** | Consolidate 4 → 2 night hubs |
| **Hyderabad** | 23 | 46 | **−₹52.14** | Consolidate 4 → 2 night hubs |

### 3. Free-Delivery A/B Experiment (42,000 Assigned Users)

| Group | Night Orders / Assigned User | Lift vs. Control | Variable CM Impact / User |
| :--- | :---: | :---: | :---: |
| **Control** | 0.65 | — | Baseline |
| **Free Delivery** | **0.75** | **+14.85%** | **−₹12.48** |

---

## 🏗️ Architecture & Tech Stack

```text
Raw CSVs (Orders, Stores, Customers, Riders, A/B Test, Rider Cost)
        │
        ▼
Python (`pandas`, `SQLAlchemy`, `PyMySQL`, `python-dotenv`)
  • UTC → IST timestamp normalization (`format="mixed", dayfirst=True`)
  • Data validation & informative NULL preservation (`promo_code`)
  • Automated chunked loading via `.env` credentials
        │
        ▼
MySQL 8.0 (`zippto_night_owl`)
  • 7 structured tables including `orders_clean_delivered` (316,981 rows)
  • Verified store-level flags & reconciled SQL business queries
        │
        ├──▶ Power BI (`dashboard/zippto_night_owl.pbix`)
        │      • 2-page CFO-ready interactive report
        │      • DAX measures reconciled 1:1 against Python & SQL outputs
        │
        └──▶ Streamlit + Plotly (`app.py`)
               • Public, zero-login live executive dashboard
               • Deployed on Streamlit Community Cloud
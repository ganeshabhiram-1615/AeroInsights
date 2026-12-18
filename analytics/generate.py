import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from database.db import read_df
from config import CHART_DIR

sns.set_theme(style="whitegrid")
CHART_DIR.mkdir(parents=True, exist_ok=True)

def read(sql):
    return read_df(sql)

def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHART_DIR / name, dpi=150, bbox_inches="tight")
    plt.close(fig)

def main():
    airline = read('SELECT airline, AVG(arrival_delay) avg_delay FROM flights\nWHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY airline ORDER BY avg_delay DESC')
    if not airline.empty:
        fig, ax = plt.subplots(figsize=(10,5))
        sns.barplot(data=airline, x="airline", y="avg_delay", ax=ax)
        ax.set(title="Average Arrival Delay by Airline", xlabel="Airline", ylabel="Average delay (minutes)")
        ax.tick_params(axis="x", rotation=45)
        save(fig, "airline_delays.png")

    monthly = read('SELECT month, AVG(arrival_delay) avg_delay FROM flights\nWHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY month ORDER BY month')
    if not monthly.empty:
        fig, ax = plt.subplots(figsize=(9,4))
        sns.lineplot(data=monthly, x="month", y="avg_delay", marker="o", ax=ax)
        ax.set(title="Average Arrival Delay by Month", xlabel="Month", ylabel="Minutes")
        save(fig, "monthly_trend.png")

    status = read('SELECT delay_status, COUNT(*) total FROM flights GROUP BY delay_status')
    if not status.empty:
        fig, ax = plt.subplots(figsize=(7,5))
        ax.pie(status.total, labels=status.delay_status, autopct="%1.1f%%", startangle=90)
        ax.set_title("Flight Status Distribution")
        save(fig, "flight_status.png")

    causes = read('SELECT SUM(carrier_delay) carrier, SUM(weather_delay) weather,\nSUM(nas_delay) nas, SUM(security_delay) security,\nSUM(late_aircraft_delay) late_aircraft FROM flights')
    if not causes.empty:
        melted = causes.melt(var_name="cause", value_name="minutes").dropna()
        fig, ax = plt.subplots(figsize=(9,4))
        sns.barplot(data=melted, y="cause", x="minutes", ax=ax)
        ax.set(title="Reported Delay Minutes by Cause", xlabel="Total minutes", ylabel="Cause")
        save(fig, "delay_causes.png")

    heat = read('SELECT airline, month, AVG(arrival_delay) avg_delay FROM flights\nWHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY airline, month')
    if not heat.empty:
        pivot = heat.pivot(index="airline", columns="month", values="avg_delay")
        fig, ax = plt.subplots(figsize=(11,6))
        sns.heatmap(pivot, cmap="YlOrRd", annot=False, ax=ax)
        ax.set_title("Airline vs Month: Average Arrival Delay")
        save(fig, "delay_heatmap.png")

    routes = read('SELECT route, AVG(arrival_delay) avg_delay, COUNT(*) n FROM flights\nWHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY route\nHAVING COUNT(*)>=100 ORDER BY avg_delay DESC LIMIT 10')
    if not routes.empty:
        fig, ax = plt.subplots(figsize=(10,5))
        sns.barplot(data=routes, y="route", x="avg_delay", ax=ax)
        ax.set(title="Top 10 Delayed Routes (minimum 100 flights)", xlabel="Average delay (minutes)", ylabel="Route")
        save(fig, "top_routes.png")
    print(f"Charts generated in {CHART_DIR}")

if __name__ == "__main__":
    main()

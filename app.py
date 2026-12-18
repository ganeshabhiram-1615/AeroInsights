from flask import Flask, render_template, request, jsonify
import pandas as pd
from config import SECRET_KEY, CHART_DIR
from database.db import read_df
from analytics.queries import QUERIES

app = Flask(__name__)
app.secret_key = SECRET_KEY

def query(sql, params=()):
    return read_df(sql, params)

def scalar(sql):
    df = query(sql)
    return 0 if df.empty or pd.isna(df.iloc[0,0]) else df.iloc[0,0]

@app.route("/")
def index():
    try:
        kpis = {
            "total": int(scalar("SELECT COUNT(*) FROM flights")),
            "cancelled": int(scalar("SELECT COUNT(*) FROM flights WHERE cancelled=1")),
            "avg_delay": round(float(scalar("SELECT AVG(arrival_delay) FROM flights WHERE cancelled=0")), 2),
            "delayed": int(scalar("SELECT COUNT(*) FROM flights WHERE delay_status='Delayed'"))
        }
        kpis["cancel_rate"] = round(100*kpis["cancelled"]/kpis["total"],2) if kpis["total"] else 0
        airline = query(QUERIES["Airline average delay"])
        monthly = query(QUERIES["Monthly delay trend"])
        routes = query(QUERIES["Most delayed routes"])
        return render_template("index.html", kpis=kpis, airline=airline.to_dict("records"),
                               monthly=monthly.to_dict("records"), routes=routes.to_dict("records"))
    except Exception as e:
        return render_template("setup.html", error=str(e))

@app.route("/airlines")
def airlines():
    return render_template("table.html", title="Airline Performance",
                           rows=query(QUERIES["Airline average delay"]).to_dict("records"))

@app.route("/routes")
def routes():
    return render_template("table.html", title="Route Analysis",
                           rows=query(QUERIES["Most delayed routes"]).to_dict("records"))

@app.route("/explorer")
def explorer():
    airline = request.args.get("airline", "")
    sql = "SELECT airline, flight_number, origin_airport, destination_airport, departure_delay, arrival_delay, cancelled, delay_status FROM flights"
    params = ()
    if airline:
        sql += " WHERE airline = " + ("%s" if __import__("config").DATABASE_MODE=="postgres" else "?")
        params = (airline,)
    sql += " LIMIT 500"
    rows = query(sql, params)
    choices = query("SELECT DISTINCT airline FROM flights ORDER BY airline").get("airline", pd.Series(dtype=str)).tolist()
    return render_template("explorer.html", rows=rows.to_dict("records"), airlines=choices, selected=airline)

@app.route("/api/insights")
def api_insights():
    return jsonify({name: query(sql).to_dict("records") for name, sql in QUERIES.items()})

if __name__ == "__main__":
    app.run(debug=True)

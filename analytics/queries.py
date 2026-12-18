QUERIES = {
"Airline average delay": """SELECT airline, ROUND(CAST(AVG(arrival_delay) AS NUMERIC),2) AS avg_delay
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL
GROUP BY airline ORDER BY avg_delay DESC""",
"Monthly delay trend": """SELECT month, ROUND(CAST(AVG(arrival_delay) AS NUMERIC),2) AS avg_delay, COUNT(*) AS flights
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL
GROUP BY month ORDER BY month""",
"Top routes by volume": """SELECT route, COUNT(*) AS total_flights FROM flights
GROUP BY route ORDER BY total_flights DESC LIMIT 10""",
"Cancellation by airline": """SELECT airline, COUNT(*) AS total_flights,
SUM(CASE WHEN cancelled=1 THEN 1 ELSE 0 END) AS cancelled_flights,
ROUND(100.0*SUM(CASE WHEN cancelled=1 THEN 1 ELSE 0 END)/COUNT(*),2) AS cancellation_pct
FROM flights GROUP BY airline ORDER BY cancellation_pct DESC""",
"Most delayed routes": """SELECT route, ROUND(CAST(AVG(arrival_delay) AS NUMERIC),2) AS avg_delay, COUNT(*) AS flights
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL
GROUP BY route HAVING COUNT(*)>=100 ORDER BY avg_delay DESC LIMIT 10""",
"Delay causes": """SELECT
SUM(carrier_delay) AS carrier_delay, SUM(weather_delay) AS weather_delay,
SUM(nas_delay) AS nas_delay, SUM(security_delay) AS security_delay,
SUM(late_aircraft_delay) AS late_aircraft_delay FROM flights"""
}

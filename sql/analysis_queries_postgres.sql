-- Run after loading the flights table into Supabase PostgreSQL.
-- These statements are also present in analysis_queries.sql and are PostgreSQL-compatible.
SELECT airline, ROUND(AVG(arrival_delay)::numeric,2) AS avg_delay
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY airline ORDER BY avg_delay DESC;
SELECT month, ROUND(AVG(arrival_delay)::numeric,2) AS avg_delay, COUNT(*) AS flights
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL GROUP BY month ORDER BY month;
SELECT route, COUNT(*) AS total_flights FROM flights GROUP BY route ORDER BY total_flights DESC LIMIT 10;
SELECT airline, COUNT(*) AS total_flights,
SUM(CASE WHEN cancelled=1 THEN 1 ELSE 0 END) AS cancelled_flights,
ROUND(100.0*SUM(CASE WHEN cancelled=1 THEN 1 ELSE 0 END)/COUNT(*),2) AS cancellation_pct
FROM flights GROUP BY airline ORDER BY cancellation_pct DESC;
SELECT route, ROUND(AVG(arrival_delay)::numeric,2) AS avg_delay, COUNT(*) AS flights
FROM flights WHERE cancelled=0 AND arrival_delay IS NOT NULL
GROUP BY route HAVING COUNT(*)>=100 ORDER BY avg_delay DESC LIMIT 10;
SELECT SUM(carrier_delay), SUM(weather_delay), SUM(nas_delay), SUM(security_delay), SUM(late_aircraft_delay) FROM flights;

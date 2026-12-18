# AeroInsights — Flight Delay Analysis

A Flask + Pandas + Matplotlib/Seaborn analytics dashboard for the 2015 US Flight Delays and Cancellations dataset.

## Important scope and data notes
- The expected source is the Kaggle **2015 Flight Delays and Cancellations** dataset (commonly distributed as `flights.csv`, `airlines.csv`, and `airports.csv`).
- Download the CSV yourself from Kaggle and place `flights.csv` at `data/raw/flights.csv`.
- This repository does not include the large Kaggle dataset.
- The project analyzes the 2015 US dataset, not current or Indian flight performance.
- A cancelled flight legitimately has no arrival delay. The cleaning script preserves that as NULL.
- Outliers are flagged using IQR for analysis; genuine extreme delays are not automatically deleted.
- Default database is SQLite, satisfying the assignment's SQLite requirement. You can optionally use Supabase PostgreSQL by setting `DATABASE_MODE=postgres` and `DATABASE_URL`.

## Setup (Windows PowerShell / VS Code)
```powershell
cd AeroInsights
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env`. For the first run keep `DATABASE_MODE=sqlite`.

## 1. Add the dataset
Download the 2015 Flight Delays and Cancellations dataset from Kaggle. Put the main `flights.csv` in:
`data/raw/flights.csv`

The original dataset can be very large. By default, the preprocessing script samples at most 100,000 rows reproducibly to keep local/cloud database operations manageable. Set `MAX_ROWS=0` in your terminal to process all rows, if your machine and database can handle it.

## 2. Clean and load data
```powershell
python -m preprocessing.clean_data
python -m database.load_data
```
The cleaned file is written to `data/processed/cleaned_flights.csv`. The loader creates the database table and inserts rows in batches.

## 3. Generate charts and analysis
```powershell
python -m analytics.generate
```
Charts are saved under `static/charts/`.

## 4. Run the website
```powershell
python app.py
```
Open http://127.0.0.1:5000

## Supabase PostgreSQL setup
1. Create a Supabase project.
2. In Project Settings → Database, obtain the PostgreSQL connection string. Prefer the Session Pooler connection string if your network cannot resolve the direct database host.
3. Set `DATABASE_MODE=postgres` in `.env`.
4. Set `DATABASE_URL` to the connection string. Keep the password private.
5. Run `python -m database.load_data` again.
6. Execute `sql/analysis_queries_postgres.sql` in Supabase SQL Editor if you want to inspect the queries there.

Supabase PostgreSQL is not SQLite or MySQL. The default SQLite mode is included to meet the assignment wording; PostgreSQL is an additional cloud copy. Do not put database passwords or service-role keys in frontend code or GitHub.

## Project requirements covered
- Data acquisition from Kaggle (user downloads dataset)
- Missing-value, duplicate, inconsistent-type and outlier handling
- Categorical encoding output for analysis
- Six Matplotlib/Seaborn visualizations
- SQLite database by default; optional Supabase PostgreSQL
- Six SQL insight queries
- Flask backend and responsive web interface

## Troubleshooting
- `FileNotFoundError`: check that `data/raw/flights.csv` exists and is named exactly.
- Supabase connection errors: verify the connection string, password, network access, and pooler settings.
- Large uploads: reduce `MAX_ROWS` to 20000 or 50000 and rerun.
- If charts are blank, run `python -m analytics.generate` after loading data.

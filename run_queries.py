
from analytics.queries import QUERIES
from database.db import read_df

print("\n========== AEROINSIGHTS SQL RESULTS ==========\n")

for name, sql in QUERIES.items():
    print(f"\n--- {name} ---")

    try:
        result = read_df(sql)

        if result.empty:
            print("No results found.")
        else:
            print(result.to_string(index=False))

        print(f"\nRows returned: {len(result)}")

    except Exception as error:
        print(f"ERROR: {error}")

print("\n========== SQL TESTING COMPLETED ==========")

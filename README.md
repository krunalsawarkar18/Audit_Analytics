# Audit Analytics: Procure to Pay and Journal Entry Testing

All data is **synthetic**, with errors planted on purpose.

## Run
    pip install -r requirements.txt
    python generate.py
    python pipeline.py
    python dashboard.py      # then open output/dashboard.html

## Flow
CSV data -> validation (Pandas) -> database (SQLite) -> SQL and Python tests
-> Isolation Forest -> Excel workpaper and CSV -> Power BI

## Power BI dashboard (build it yourself)
1. Get data > Text/CSV > `output/exceptions.csv`.
2. Cards: exception count, total amount.
3. Bar chart: count by `test`. Bar chart: count by `owner`.
4. Slicers: `risk`, `test`.

The same record can appear under more than one test, so total amount can double count.

## Using PostgreSQL
This version uses SQLite so it runs without setup. As practice, import the CSVs into
PostgreSQL and run the queries in `tests.sql` there.

## Not included yet
VBA macro, LLM summaries, React/Node.js app, Alteryx, Azure/Databricks.

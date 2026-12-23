"""Stages 2-6: load, validate, test, detect anomalies and export."""
import sqlite3
import pandas as pd
from sklearn.ensemble import IsolationForest

names = ['vendors', 'purchase_orders', 'invoices', 'payments', 'journals']
data = {n: pd.read_csv(f'data/{n}.csv') for n in names}

# Validate: no missing values, unique keys, control totals
for n, df in data.items():
    assert not df.isna().any().any(), f'{n}: missing values'
    assert df.iloc[:, 0].is_unique, f'{n}: duplicate key'
    print(f'{n}: {len(df)} rows')
for n, col in [('invoices', 'invoice_amount'), ('payments', 'paid_amount')]:
    print(f'Control total {n}: {data[n][col].sum():,.2f}')

# Load into SQLite and run the SQL tests
con = sqlite3.connect('output/audit.db')
for n, df in data.items():
    df.to_sql(n, con, index=False, if_exists='replace')

results = []
for block in open('tests.sql').read().split('-- name: ')[1:]:
    title, query = block.split('\n', 1)
    results.append(pd.read_sql(query, con).assign(test=title))

# Python tests on journals
j = data['journals'].copy()
when = pd.to_datetime(j['posted_at'])
j = j.rename(columns={'entry_id': 'record_id', 'created_by': 'owner'})
cols = ['record_id', 'owner', 'amount']
results.append(j.loc[when.dt.dayofweek >= 5, cols].assign(test='Weekend posting', risk='Medium'))

# Machine learning: flag unusual amounts (a prompt for review, not proof)
model = IsolationForest(contamination=0.01, random_state=1)
flag = model.fit_predict(j[['amount']]) == -1
results.append(j.loc[flag, cols].assign(test='Unusual amount (ML)', risk='Low'))

out = pd.concat(results, ignore_index=True)
out.to_csv('output/exceptions.csv', index=False)

with pd.ExcelWriter('output/audit_workpaper.xlsx', engine='openpyxl') as xl:
    pd.crosstab(out['test'], out['risk']).to_excel(xl, sheet_name='Summary')
    out.to_excel(xl, sheet_name='Exceptions', index=False)
    for ws in xl.sheets.values():
        for c in 'ABCDE':
            ws.column_dimensions[c].width = 24
    xl.sheets['Exceptions'].auto_filter.ref = xl.sheets['Exceptions'].dimensions

print(out['test'].value_counts().to_string())

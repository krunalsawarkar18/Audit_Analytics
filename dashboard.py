"""Stage 7: build an HTML dashboard from output/exceptions.csv."""
import html
import pandas as pd

df = pd.read_csv('output/exceptions.csv')

def bars(title, series):
    top = series.max()
    rows = ''.join(
        f'<div class="row"><span>{html.escape(str(k))}</span>'
        f'<div><i style="width:{v / top * 100:.0f}%"></i></div><b>{v}</b></div>'
        for k, v in series.items())
    return f'<section><h2>{title}</h2>{rows}</section>'

cards = ''.join(f'<section><h2>{k}</h2><p>{v}</p></section>' for k, v in [
    ('Exceptions', len(df)),
    ('Records to review', df['record_id'].nunique()),
    ('High risk', (df['risk'] == 'High').sum())])

page = f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Audit Exceptions Dashboard</title>
<style>
body{{font-family:Arial,sans-serif;background:#f4f5f7;color:#1f2430;max-width:960px;margin:auto;padding:16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-bottom:12px}}
section{{background:#fff;border-radius:8px;padding:14px}}
h2{{font-size:14px;margin:0 0 10px}} p{{font-size:32px;margin:0}}
.row{{display:grid;grid-template-columns:130px 1fr 28px;gap:8px;font-size:13px;margin:6px 0}}
i{{display:block;height:14px;background:#2b6cb0}}
.wide{{overflow-x:auto}} table{{width:100%;border-collapse:collapse;font-size:13px}}
td,th{{text-align:left;padding:5px;border-bottom:1px solid #ddd}}
</style>
<h1>Audit Exceptions Dashboard</h1><p style="font-size:13px">Synthetic data</p>
<div class="grid">{cards}</div>
<div class="grid">{bars('By test', df['test'].value_counts())}
{bars('By risk', df['risk'].value_counts())}
{bars('Top owners', df['owner'].value_counts().head(8))}</div>
<section class="wide"><h2>All exceptions</h2>{df.to_html(index=False, border=0)}</section>"""

open('output/dashboard.html', 'w', encoding='utf-8').write(page)
print('Saved output/dashboard.html')

"""Stage 1: create synthetic Procure to Pay and journal data with planted errors."""
import random
from datetime import datetime, timedelta
import pandas as pd

random.seed(7)

def day():
    while True:
        d = datetime(2026, 1, 1) + timedelta(days=random.randrange(330))
        if d.weekday() < 5:
            return d

vendors = [{'vendor_id': f'V{i:03d}', 'vendor_name': f'Vendor {i}'} for i in range(1, 41)]
pos, invoices, payments, journals = [], [], [], []
for i in range(1, 801):
    vendor = random.choice(vendors)['vendor_id']
    amount = round(random.uniform(1000, 80000), 2)
    d = day()
    pos.append({'po_id': f'PO{i:04d}', 'vendor_id': vendor, 'po_date': d.date(), 'po_amount': amount})
    invoices.append({'invoice_id': f'IN{i:04d}', 'po_id': f'PO{i:04d}', 'vendor_id': vendor,
                     'invoice_date': (d + timedelta(days=5)).date(), 'invoice_amount': amount})
    payments.append({'payment_id': f'PY{i:04d}', 'invoice_id': f'IN{i:04d}',
                     'payment_date': (d + timedelta(days=30)).date(), 'paid_amount': amount})
    maker, checker = random.sample(['asha', 'ravi', 'meena', 'john', 'sara'], 2)
    journals.append({'entry_id': f'JE{i:04d}',
                     'posted_at': d.replace(hour=random.randint(9, 18)), 'amount': amount,
                     'created_by': maker, 'approved_by': checker})

# Planted errors
for i in (10, 20, 30):                      # invoice higher than purchase order
    invoices[i]['invoice_amount'] = payments[i]['paid_amount'] = round(pos[i]['po_amount'] * 1.25, 2)
for i in (40, 50):                          # invoice with no purchase order
    invoices[i]['po_id'] = 'NONE'
for n, i in enumerate((60, 70, 80)):        # invoice paid twice
    payments.append({**payments[i], 'payment_id': f'PYD{n}'})
for i in (90, 100):                         # self-approved journal
    journals[i]['approved_by'] = journals[i]['created_by']
for i in (110, 120):                        # unusually large journal
    journals[i]['amount'] = 900000.0
for i in (130, 140):                        # weekend posting
    journals[i]['posted_at'] = datetime(2026, 5, 9, 11)

for name, rows in [('vendors', vendors), ('purchase_orders', pos), ('invoices', invoices),
                   ('payments', payments), ('journals', journals)]:
    pd.DataFrame(rows).to_csv(f'data/{name}.csv', index=False)

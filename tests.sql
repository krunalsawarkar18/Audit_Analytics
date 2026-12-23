-- name: Invoice exceeds PO
SELECT i.invoice_id AS record_id, v.vendor_name AS owner, i.invoice_amount AS amount, 'High' AS risk
FROM invoices i
JOIN purchase_orders p ON p.po_id = i.po_id
JOIN vendors v ON v.vendor_id = i.vendor_id
WHERE i.invoice_amount > p.po_amount;
-- name: Invoice without PO
SELECT i.invoice_id AS record_id, v.vendor_name AS owner, i.invoice_amount AS amount, 'High' AS risk
FROM invoices i
JOIN vendors v ON v.vendor_id = i.vendor_id
WHERE i.po_id NOT IN (SELECT po_id FROM purchase_orders);
-- name: Paid more than once
SELECT i.invoice_id AS record_id, v.vendor_name AS owner, SUM(p.paid_amount) AS amount, 'High' AS risk
FROM payments p
JOIN invoices i ON i.invoice_id = p.invoice_id
JOIN vendors v ON v.vendor_id = i.vendor_id
GROUP BY i.invoice_id, v.vendor_name
HAVING COUNT(*) > 1;
-- name: Self approved journal
SELECT entry_id AS record_id, created_by AS owner, amount, 'Medium' AS risk
FROM journals WHERE created_by = approved_by;

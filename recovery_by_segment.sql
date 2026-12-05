-- Separa los pagos registrados hasta el corte de los pagos del plazo siguiente.
-- Conserva los importes en céntimos enteros hasta presentar el resultado.
WITH payment_totals AS (
    SELECT
        a.account_id,
        a.product,
        CAST(julianday(:cutoff) - julianday(a.due_date) AS INTEGER) AS dpd,
        a.amount_due_cents,
        SUM(CASE WHEN p.paid_on <= :cutoff THEN p.amount_cents ELSE 0 END)
            AS paid_at_cutoff_cents,
        SUM(CASE WHEN p.paid_on > :cutoff THEN p.amount_cents ELSE 0 END)
            AS paid_in_window_cents
    FROM accounts AS a
    LEFT JOIN payments AS p
        ON p.account_id = a.account_id AND p.paid_on <= :window_end
    WHERE a.due_date < :cutoff
    GROUP BY a.account_id, a.product, a.due_date, a.amount_due_cents
),
open_accounts AS (
    SELECT
        product,
        CASE
            WHEN dpd <= 30 THEN '1-30'
            WHEN dpd <= 60 THEN '31-60'
            WHEN dpd <= 90 THEN '61-90'
            ELSE '91+'
        END AS dpd_band,
        amount_due_cents - paid_at_cutoff_cents AS opening_cents,
        paid_in_window_cents
    FROM payment_totals
    WHERE amount_due_cents > paid_at_cutoff_cents
)
SELECT
    product,
    dpd_band,
    COUNT(*) AS accounts,
    SUM(opening_cents) AS opening_cents,
    SUM(MIN(opening_cents, paid_in_window_cents)) AS recovered_cents,
    1.0 * SUM(MIN(opening_cents, paid_in_window_cents)) / SUM(opening_cents)
        AS recovery_rate
FROM open_accounts
GROUP BY product, dpd_band
ORDER BY product, CASE dpd_band WHEN '1-30' THEN 1 WHEN '31-60' THEN 2
                               WHEN '61-90' THEN 3 ELSE 4 END;

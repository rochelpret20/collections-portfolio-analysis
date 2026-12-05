# Collections Portfolio Analysis

A reproducible Python and SQLite case study on 30-day collections. It asks which product and delinquency segments hold the most overdue balance, and how much of that balance is collected over the next 30 days.

The Python generator creates 1,200 synthetic accounts and their payment histories. Amounts are in Peruvian soles (PEN). The project uses no customer records and needs no database server or credentials.

## Run the analysis

From the repository root, use Python 3.10 or later:

```bash
python3 analysis.py
python3 -m unittest -v
```

Open [`collections_analysis.ipynb`](collections_analysis.ipynb) to follow the workflow and see the saved output. To rerun it in Jupyter, use the same directory as the notebook and select a Python kernel. The analysis itself uses the Python standard library.

## Results for the default seed

On the September 30, 2026 cutoff, 1,115 accounts held **PEN 2.14 million** in overdue balances. In the following 30 days, the simulated ledger recovered **PEN 623,668.55 (29.1%)**.

| Days past due | Overdue accounts | Opening balance (PEN) | Recovered in 30 days (PEN) | Recovery rate |
| --- | ---: | ---: | ---: | ---: |
| 1–30 | 290 | 557,058.80 | 241,907.85 | 43.4% |
| 31–60 | 268 | 517,913.00 | 169,183.25 | 32.7% |
| 61–90 | 271 | 532,239.60 | 128,844.85 | 24.2% |
| 91+ | 286 | 534,945.00 | 83,732.60 | 15.7% |

The 91+ group starts with roughly the same overdue balance as the 1–30 group and collects about a third as much cash. The generator deliberately makes payments less likely as delinquency increases, so this comparison illustrates the analysis method.

## Metric definitions

- **Opening balance** is the amount overdue at the cutoff after payments posted through that date. Accounts fully paid by then are excluded.
- **Recovered amount** counts payments after the cutoff through day 30, capped at each account’s opening balance.
- **Recovery rate** divides total recovered amount by total opening balance for the segment. It is weighted by balance.

[`analysis.py`](analysis.py) builds the ledger and runs the report. [`recovery_by_segment.sql`](recovery_by_segment.sql) performs the cutoff calculation and groups results by product and days past due. The tests cover the date boundaries, zero-balance accounts, and payment caps.

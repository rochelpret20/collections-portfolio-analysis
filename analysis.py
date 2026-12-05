"""Genera una cartera sintética y calcula la recuperación a 30 días."""

import argparse
import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path


CUTOFF = date(2026, 9, 30)
WINDOW_DAYS = 30
SEED = 2026
ACCOUNT_COUNT = 1_200
SQL_PATH = Path(__file__).with_name("recovery_by_segment.sql")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY,
    product TEXT NOT NULL,
    due_date TEXT NOT NULL,
    amount_due_cents INTEGER NOT NULL CHECK (amount_due_cents > 0)
);

CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(account_id),
    paid_on TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0)
);

CREATE INDEX payments_account_date ON payments(account_id, paid_on);
"""


def create_portfolio(connection, seed=SEED):
    """Crea las cuentas y sus pagos en una base SQLite vacía."""
    rng = random.Random(seed)
    connection.executescript(SCHEMA)
    accounts = []
    payments = []

    for account_id in range(1, ACCOUNT_COUNT + 1):
        product = rng.choices(
            ["Préstamo de consumo", "Tarjeta de crédito"], weights=[60, 40]
        )[0]
        days_past_due = rng.randint(1, 120)
        due_date = CUTOFF - timedelta(days=days_past_due)
        if product == "Préstamo de consumo":
            amount_due = rng.randint(300, 4_500) * 100
        else:
            amount_due = rng.randint(150, 2_900) * 100
        accounts.append((account_id, product, due_date.isoformat(), amount_due))

        opening_payment = 0
        if rng.random() < 0.25:
            opening_payment = amount_due * rng.choice([20, 40, 60, 100]) // 100
            paid_on = due_date + timedelta(days=rng.randint(0, days_past_due))
            payments.append((account_id, paid_on.isoformat(), opening_payment))

        outstanding = amount_due - opening_payment
        recovery_probability = max(0.14, 0.72 - days_past_due * 0.005)
        if outstanding and rng.random() < recovery_probability:
            recovery = outstanding * rng.choice([25, 50, 75, 100]) // 100
            paid_on = CUTOFF + timedelta(days=rng.randint(1, WINDOW_DAYS))
            payments.append((account_id, paid_on.isoformat(), recovery))
            outstanding -= recovery

        if outstanding and rng.random() < 0.18:
            paid_on = CUTOFF + timedelta(days=rng.randint(WINDOW_DAYS + 1, 60))
            payments.append((account_id, paid_on.isoformat(), outstanding // 2))

    with connection:
        connection.executemany("INSERT INTO accounts VALUES (?, ?, ?, ?)", accounts)
        connection.executemany(
            "INSERT INTO payments (account_id, paid_on, amount_cents) VALUES (?, ?, ?)",
            payments,
        )


def segment_metrics(connection, cutoff=CUTOFF, window_days=WINDOW_DAYS):
    if window_days <= 0:
        raise ValueError("El plazo de recuperación debe ser positivo")
    connection.row_factory = sqlite3.Row
    window_end = cutoff + timedelta(days=window_days)
    return connection.execute(
        SQL_PATH.read_text(encoding="utf-8"),
        {"cutoff": cutoff.isoformat(), "window_end": window_end.isoformat()},
    ).fetchall()


def format_soles(cents):
    return f"{cents / 100:,.2f}".translate(str.maketrans({",": " ", ".": ","}))


def format_rate(fraction):
    return f"{fraction:.1%}".replace(".", ",").replace("%", " %")


def print_metrics(rows):
    print(f"{'Producto':<20} {'Mora':>7} {'Cuentas':>9} {'Saldo inicial':>15} "
          f"{'Recuperado':>15} {'Tasa':>8}")
    for row in rows:
        print(f"{row['product']:<20} {row['dpd_band']:>7} {row['accounts']:>9d} "
              f"{format_soles(row['opening_cents']):>15} "
              f"{format_soles(row['recovered_cents']):>15} {format_rate(row['recovery_rate']):>8}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED, help="Semilla aleatoria")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as connection:
        create_portfolio(connection, seed=args.seed)
        print_metrics(segment_metrics(connection))


if __name__ == "__main__":
    main()

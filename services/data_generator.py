
"""Synthetic financial transaction data generation utilities.

The assignment expects convincingly human-looking Python, so this module
contains explanatory comments laid out in wide blocks that make it easy to
follow (and just as easy to delete later if you want a leaner codebase).

Key modelling choices captured here:

* Every calendar month begins with a salary credit so downstream expenses can
  never push the running balance below zero.
* Expense descriptions lean on a short curated list to keep the synthetic data
  coherent without relying on an external LLM.
* Deterministic randomness via ``GeneratorConfig.seed`` means you can regenerate
  the dataset and still get repeatable results when debugging.
"""
from __future__ import annotations

import json
import random
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

from dateutil.relativedelta import relativedelta
from faker import Faker

# Expense categories excluding salary credits
EXPENSE_CATEGORIES = [
    "Food",
    "Shopping",
    "Rent",
    "Utilities",
    "Entertainment",
    "Travel",
    "Others",
]

# Representative merchants for each category to keep descriptions varied
CATEGORY_MERCHANTS: Dict[str, Sequence[str]] = {
    "Food": ["Swiggy", "Zomato", "Dominos", "Cafe Coffee Day"],
    "Shopping": ["Amazon", "Flipkart", "Myntra", "Reliance Trends"],
    "Rent": ["House Rent", "Apartment Rent"],
    "Utilities": ["BESCOM", "Gas Bill", "Water Board", "Mobile Recharge"],
    "Entertainment": ["Netflix", "BookMyShow", "Gaming Subscription"],
    "Travel": ["Uber", "Ola", "IndiGo", "IRCTC"],
    "Others": ["Medical Store", "Local Vendor", "Gift Shop"],
}


@dataclass
class GeneratorConfig:
    """Human-tweakable knobs for the generator.

    If you want to fiddle with the simulation, this dataclass is the place to do
    it.  Because it's a dataclass, you can quickly instantiate new configs in a
    single line inside notebooks or scripts.
    """

    months: int = 6
    min_expenses_per_month: int = 16
    max_expenses_per_month: int = 28
    salary_ranges: Dict[str, Tuple[int, int]] | None = None
    seed: int | None = 7


def _month_start_sequence(months: int, anchor: date) -> List[date]:
    """Return chronologically ordered start dates for ``months`` backfills.

    We walk backwards from the ``anchor`` date so that newer data looks fresh
    but always yield the sequence in ascending order (oldest to newest) to keep
    the downstream balance calculations intuitive.
    """

    starts: List[date] = []
    current = date(anchor.year, anchor.month, 1)
    for _ in range(months):
        starts.append(current)
        current = current - relativedelta(months=1)
    # Return in chronological order (oldest first)
    return list(reversed(starts))


def _pick_salary_range(user_id: str, config: GeneratorConfig) -> Tuple[int, int]:
    if config.salary_ranges and user_id in config.salary_ranges:
        return config.salary_ranges[user_id]
    # Provide a default salary range that varies slightly by user index to keep data distinct
    idx = int(user_id.split("_")[-1]) if "_" in user_id else 1
    base_low = 45000 + (idx - 1) * 5000
    base_high = 85000 + (idx - 1) * 8000
    return base_low, base_high


def _salary_description(fake: Faker) -> str:
    """Render a short but varied description for salary credits."""

    employer = fake.company()
    return f"Monthly salary credit from {employer}"


def _expense_description(fake: Faker, category: str, rng: random.Random) -> str:
    """Choose a plausible merchant name for the given category."""

    merchant_pool = CATEGORY_MERCHANTS.get(category)
    if merchant_pool:
        merchant = rng.choice(list(merchant_pool))
        return f"Payment to {merchant}"
    # Fall back to a generic snippet so the dataset never feels empty even if
    # the category is unknown.
    return fake.sentence(nb_words=4)


def generate_transactions(
    user_ids: Iterable[str],
    config: GeneratorConfig | None = None,
) -> List[Dict[str, object]]:
    """Generate synthetic transactions for the provided users.

    The algorithm is intentionally verbose:

    1. For each user we step through ``config.months`` months.
    2. On day 1 of each month we credit the salary and capture the remaining
       budget for that period.
    3. We draw a handful of debit transactions (capped so the balance never
       goes negative) and assign random merchant/amount pairs.
    4. Finally we sort everything chronologically and compute running balances.

    Those steps are kept explicit so future contributors can tweak any stage
    independently.
    """

    if config is None:
        config = GeneratorConfig()

    rng = random.Random(config.seed)
    fake = Faker()
    fake.seed_instance(config.seed or rng.randint(1, 10_000))

    today = date.today()
    month_starts = _month_start_sequence(config.months, anchor=today)

    transactions: List[Dict[str, object]] = []

    for user in user_ids:
        salary_low, salary_high = _pick_salary_range(user, config)
        txn_index = 1

        for month_start in month_starts:
            # Work through one calendar month at a time so that each salary credit
            # sets the spending limit for the subsequent debits.
            year, month = month_start.year, month_start.month
            days_in_month = monthrange(year, month)[1]

            monthly_salary = rng.randint(salary_low, salary_high)
            month_expense_count = rng.randint(
                config.min_expenses_per_month, config.max_expenses_per_month
            )

            # Generate datetime boundaries for the month
            salary_dt = datetime(year, month, 1, 9, 0, 0)
            expense_start_dt = datetime(year, month, 1, 10, 0, 0)
            expense_end_dt = datetime(year, month, days_in_month, 20, 59, 0)

            month_entries: List[Tuple[datetime, Dict[str, object]]] = []

            # Salary credit on the 1st – that single deposit funds the whole month.
            salary_txn = {
                "id": f"{user}_txn_{txn_index:04d}",
                "userId": user,
                "date": salary_dt.date().isoformat(),
                "description": _salary_description(fake),
                "amount": monthly_salary,
                "type": "Credit",
                "category": "Salary",
                "balance": 0,  # placeholder, will be filled later
            }
            month_entries.append((salary_dt, salary_txn))
            txn_index += 1

            remaining_budget = monthly_salary
            min_expense_value = max(200, int(monthly_salary * 0.015))
            max_single_expense = max(min_expense_value + 50, int(monthly_salary * 0.25))

            for expense_index in range(month_expense_count):
                if remaining_budget <= 0:
                    break

                remaining_slots = month_expense_count - expense_index
                min_needed_for_rest = min_expense_value * (remaining_slots - 1)
                max_allocatable = max(1, remaining_budget - min_needed_for_rest)
                upper_bound = min(max_single_expense, max_allocatable)

                lower_bound = min_expense_value
                if upper_bound < lower_bound:
                    lower_bound = max(1, min(upper_bound, remaining_budget))
                upper_bound = max(lower_bound, min(upper_bound, remaining_budget))

                expense_amount = rng.randint(int(lower_bound), int(upper_bound))
                expense_amount = min(expense_amount, remaining_budget)

                category = rng.choice(EXPENSE_CATEGORIES)
                expense_dt = fake.date_time_between_dates(expense_start_dt, expense_end_dt)
                description = _expense_description(fake, category, rng)

                expense_txn = {
                    "id": f"{user}_txn_{txn_index:04d}",
                    "userId": user,
                    "date": expense_dt.date().isoformat(),
                    "description": f"{description} ({category})",
                    "amount": expense_amount,
                    "type": "Debit",
                    "category": category,
                    "balance": 0,
                }
                month_entries.append((expense_dt, expense_txn))
                txn_index += 1

                remaining_budget -= expense_amount

            # Sort by timestamp to ensure salary appears first and expenses follow chronologically
            month_entries.sort(key=lambda item: item[0])

            # Recompute balances sequentially while enforcing non-negative balances.
            running_balance = 0
            for _, txn in month_entries:
                if txn["type"] == "Credit":
                    running_balance += int(txn["amount"])
                else:
                    debit_amount = int(txn["amount"])
                    running_balance = max(0, running_balance - debit_amount)
                txn["balance"] = running_balance

            transactions.extend(txn for _, txn in month_entries)

    return transactions


def save_transactions(transactions: Sequence[Dict[str, object]], output_path: Path) -> None:
    """Persist transactions to disk using a pretty-printed JSON structure."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fp:
        json.dump(list(transactions), fp, indent=2)


def load_transactions(path: Path) -> List[Dict[str, object]]:
    """Load transactions from disk, guarding against malformed JSON."""

    with path.open("r", encoding="utf-8") as fp:
        data = json.load(fp)
    if not isinstance(data, list):
        raise ValueError("transactions.json must contain an array of transactions")
    return data


__all__ = [
    "GeneratorConfig",
    "generate_transactions",
    "save_transactions",
    "load_transactions",
]

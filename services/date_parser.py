
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import re
from typing import Tuple, Optional, Dict

# Pre-compile regex for performance
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MONTH_REGEX = re.compile(r"in\s+({})".format("|".join(MONTHS)), re.IGNORECASE)
YEAR_REGEX = re.compile(r"in\s+(\d{4})", re.IGNORECASE)
LAST_MONTH_REGEX = re.compile(r"last\s+month", re.IGNORECASE)
THIS_MONTH_REGEX = re.compile(r"this\s+month", re.IGNORECASE)

def get_month_from_name(month_name: str) -> int:
    """Converts a month name string to its number."""
    return MONTHS.index(month_name.lower()) + 1

def parse_date_range_from_query(query: str) -> Tuple[Optional[datetime], Optional[datetime], str]:
    """
    Parses a natural language query to find a date range.

    Returns:
        A tuple containing (start_date, end_date, cleaned_query).
        Returns (None, None, original_query) if no range is found.
    """
    today = datetime.now()
    start_date, end_date = None, None
    cleaned_query = query

    # Check for "last month"
    match = LAST_MONTH_REGEX.search(query)
    if match:
        last_month_date = today - relativedelta(months=1)
        start_date = datetime(last_month_date.year, last_month_date.month, 1)
        end_date = datetime(today.year, today.month, 1) - timedelta(days=1)
        cleaned_query = LAST_MONTH_REGEX.sub(' ', query).strip()
        return start_date, end_date, cleaned_query

    # Check for "this month"
    match = THIS_MONTH_REGEX.search(query)
    if match:
        start_date = datetime(today.year, today.month, 1)
        end_date = today
        cleaned_query = THIS_MONTH_REGEX.sub(' ', query).strip()
        return start_date, end_date, cleaned_query

    # Check for "in [MonthName]"
    match = MONTH_REGEX.search(query)
    if match:
        month_name = match.group(1)
        month_num = get_month_from_name(month_name)
        # Assume current year if not specified
        year = today.year 
        start_date = datetime(year, month_num, 1)
        end_date = start_date + relativedelta(months=1) - timedelta(days=1)
        cleaned_query = MONTH_REGEX.sub(' ', query).strip()
        return start_date, end_date, cleaned_query

    # Check for "in [Year]"
    match = YEAR_REGEX.search(query)
    if match:
        year = int(match.group(1))
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        cleaned_query = YEAR_REGEX.sub(' ', query).strip()
        return start_date, end_date, cleaned_query

    return None, None, query

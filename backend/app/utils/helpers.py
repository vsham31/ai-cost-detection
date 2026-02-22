"""
Utils Module - Helper functions
"""

from datetime import datetime, timedelta
from typing import List, Dict


def get_date_range(period: str) -> tuple:
    """
    Get start and end dates for a given period
    
    Args:
        period: "today", "week", "month", "year"
    
    Returns:
        (start_date, end_date)
    """
    end_date = datetime.utcnow()
    
    if period == "today":
        start_date = end_date.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "week":
        start_date = end_date - timedelta(days=7)
    elif period == "month":
        start_date = end_date - timedelta(days=30)
    elif period == "year":
        start_date = end_date - timedelta(days=365)
    else:
        start_date = end_date - timedelta(days=30)  # Default to 30 days
    
    return start_date, end_date


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency string"""
    if currency == "USD":
        return f"${amount:.2f}"
    elif currency == "INR":
        return f"₹{amount:.2f}"
    return f"{amount:.2f}"


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0 if new_value == 0 else 100.0
    return ((new_value - old_value) / old_value) * 100


def group_by_provider(records: List[Dict]) -> Dict[str, List[Dict]]:
    """Group cost records by provider"""
    grouped = {}
    for record in records:
        provider = record.get("provider", "unknown")
        if provider not in grouped:
            grouped[provider] = []
        grouped[provider].append(record)
    return grouped


def sum_costs_by_provider(records: List[Dict]) -> Dict[str, float]:
    """Calculate total cost per provider"""
    grouped = group_by_provider(records)
    return {
        provider: sum(r.get("cost_usd", 0) for r in records)
        for provider, records in grouped.items()
    }


def get_days_in_month() -> int:
    """Get number of days in current month"""
    today = datetime.today()
    next_month = today.replace(day=28) + timedelta(days=4)
    return (next_month - timedelta(days=next_month.day)).day


def get_days_remaining_in_month() -> int:
    """Get days remaining in current month"""
    today = datetime.today()
    days_in_month = get_days_in_month()
    return days_in_month - today.day

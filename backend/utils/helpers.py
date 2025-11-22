"""
Helper utilities for the application
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def calculate_return(initial_value: float, current_value: float) -> float:
    """Calculate percentage return"""
    if initial_value == 0:
        return 0.0
    return ((current_value - initial_value) / initial_value) * 100


def calculate_volatility(returns: List[float]) -> float:
    """Calculate volatility (standard deviation of returns)"""
    if len(returns) < 2:
        return 0.0

    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    return variance ** 0.5


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if len(returns) < 2:
        return 0.0

    mean_return = sum(returns) / len(returns)
    volatility = calculate_volatility(returns)

    if volatility == 0:
        return 0.0

    return (mean_return - risk_free_rate) / volatility


def get_date_range(period: str) -> tuple:
    """Get start and end dates for a period"""
    end_date = datetime.now()

    period_map = {
        "1D": timedelta(days=1),
        "1W": timedelta(weeks=1),
        "1M": timedelta(days=30),
        "3M": timedelta(days=90),
        "6M": timedelta(days=180),
        "YTD": None,  # Special case
        "1Y": timedelta(days=365),
        "5Y": timedelta(days=1825),
        "ALL": timedelta(days=3650)  # 10 years
    }

    if period == "YTD":
        start_date = datetime(end_date.year, 1, 1)
    elif period in period_map:
        delta = period_map[period]
        start_date = end_date - delta
    else:
        start_date = end_date - timedelta(days=30)

    return start_date, end_date


def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"${amount:,.2f}"


def format_percentage(value: float) -> str:
    """Format value as percentage"""
    return f"{value:+.2f}%"


def aggregate_holdings(holdings_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Aggregate holdings across multiple accounts"""
    holdings_dict = {}

    for holding in holdings_list:
        symbol = holding.get("symbol")
        if not symbol:
            continue

        if symbol not in holdings_dict:
            holdings_dict[symbol] = {
                "symbol": symbol,
                "name": holding.get("name", ""),
                "quantity": 0,
                "market_value": 0,
                "unrealized_gain_loss": 0,
                "asset_type": holding.get("asset_type", ""),
                "sector": holding.get("sector", ""),
                "industry": holding.get("industry", "")
            }

        holdings_dict[symbol]["quantity"] += holding.get("quantity", 0)
        holdings_dict[symbol]["market_value"] += holding.get("market_value", 0)
        holdings_dict[symbol]["unrealized_gain_loss"] += holding.get("unrealized_gain_loss", 0)

    # Calculate weighted average cost
    for symbol, data in holdings_dict.items():
        if data["quantity"] > 0:
            data["average_cost"] = data["market_value"] / data["quantity"]
            data["unrealized_gain_loss_percent"] = (
                (data["unrealized_gain_loss"] / (data["market_value"] - data["unrealized_gain_loss"])) * 100
                if (data["market_value"] - data["unrealized_gain_loss"]) > 0 else 0
            )

    return list(holdings_dict.values())


def calculate_asset_allocation(holdings: List[Dict[str, Any]]) -> Dict[str, float]:
    """Calculate asset allocation by type"""
    total_value = sum(h.get("market_value", 0) for h in holdings)

    if total_value == 0:
        return {}

    allocation = {}
    for holding in holdings:
        asset_type = holding.get("asset_type", "other")
        market_value = holding.get("market_value", 0)

        if asset_type not in allocation:
            allocation[asset_type] = 0

        allocation[asset_type] += market_value

    # Convert to percentages
    return {k: (v / total_value) * 100 for k, v in allocation.items()}


def calculate_sector_allocation(holdings: List[Dict[str, Any]]) -> Dict[str, float]:
    """Calculate sector allocation"""
    total_value = sum(h.get("market_value", 0) for h in holdings)

    if total_value == 0:
        return {}

    allocation = {}
    for holding in holdings:
        sector = holding.get("sector", "Other")
        market_value = holding.get("market_value", 0)

        if sector not in allocation:
            allocation[sector] = 0

        allocation[sector] += market_value

    # Convert to percentages
    return {k: (v / total_value) * 100 for k, v in allocation.items()}

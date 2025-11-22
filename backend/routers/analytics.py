"""
Analytics and performance metrics routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from backend.database.database import get_db
from backend.database.models import User, BrokerageAccount, Holding, Transaction, PortfolioSnapshot
from backend.routers.auth import get_current_user
from backend.utils.helpers import (
    calculate_return,
    calculate_volatility,
    calculate_sharpe_ratio,
    get_date_range
)

logger = logging.getLogger(__name__)
router = APIRouter()


class PerformanceMetrics(BaseModel):
    """Performance metrics response"""
    period: str
    total_return: float
    total_return_percent: float
    start_value: float
    end_value: float
    period_start: datetime
    period_end: datetime


class DiversificationMetrics(BaseModel):
    """Diversification metrics"""
    total_positions: int
    unique_sectors: int
    unique_asset_types: int
    concentration_ratio: float  # Percentage of portfolio in top 5 holdings
    herfindahl_index: float  # Concentration measure (0-1, lower is more diversified)


@router.get("/performance/{period}", response_model=PerformanceMetrics)
async def get_performance(
    period: str = "1M",  # 1D, 1W, 1M, 3M, 6M, YTD, 1Y, 5Y, ALL
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get portfolio performance for a specific period"""
    # Get date range
    start_date, end_date = get_date_range(period)

    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get current value
    current_holdings = db.query(Holding).filter(
        Holding.account_id.in_(account_ids)
    ).all()
    current_value = sum(h.market_value or 0.0 for h in current_holdings)

    # Get historical snapshot near start date
    start_snapshot = db.query(PortfolioSnapshot).filter(
        PortfolioSnapshot.account_id.in_(account_ids),
        PortfolioSnapshot.snapshot_date >= start_date
    ).order_by(PortfolioSnapshot.snapshot_date.asc()).first()

    if start_snapshot:
        start_value = start_snapshot.total_value
    else:
        # If no snapshot, estimate from transactions
        # Calculate total cost basis from transactions
        transactions = db.query(Transaction).filter(
            Transaction.account_id.in_(account_ids),
            Transaction.transaction_date <= start_date
        ).all()

        start_value = sum(
            t.amount if t.transaction_type in ["buy", "deposit"] else -t.amount
            for t in transactions
        )

    total_return = current_value - start_value
    total_return_percent = (total_return / start_value * 100) if start_value > 0 else 0.0

    return PerformanceMetrics(
        period=period,
        total_return=total_return,
        total_return_percent=total_return_percent,
        start_value=start_value,
        end_value=current_value,
        period_start=start_date,
        period_end=end_date
    )


@router.get("/diversification", response_model=DiversificationMetrics)
async def get_diversification_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get portfolio diversification metrics"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get holdings
    holdings = db.query(Holding).filter(
        Holding.account_id.in_(account_ids)
    ).all()

    if not holdings:
        return DiversificationMetrics(
            total_positions=0,
            unique_sectors=0,
            unique_asset_types=0,
            concentration_ratio=0.0,
            herfindahl_index=0.0
        )

    # Calculate metrics
    total_positions = len(holdings)
    unique_sectors = len(set(h.sector for h in holdings if h.sector))
    unique_asset_types = len(set(h.asset_type for h in holdings if h.asset_type))

    # Calculate concentration ratio (top 5 holdings)
    sorted_holdings = sorted(holdings, key=lambda h: h.market_value or 0.0, reverse=True)
    total_value = sum(h.market_value or 0.0 for h in holdings)

    if total_value > 0:
        top_5_value = sum(h.market_value or 0.0 for h in sorted_holdings[:5])
        concentration_ratio = (top_5_value / total_value) * 100

        # Calculate Herfindahl-Hirschman Index
        # Sum of squared market share percentages
        herfindahl_index = sum(
            ((h.market_value or 0.0) / total_value) ** 2
            for h in holdings
        )
    else:
        concentration_ratio = 0.0
        herfindahl_index = 0.0

    return DiversificationMetrics(
        total_positions=total_positions,
        unique_sectors=unique_sectors,
        unique_asset_types=unique_asset_types,
        concentration_ratio=concentration_ratio,
        herfindahl_index=herfindahl_index
    )


@router.get("/historical-values")
async def get_historical_portfolio_values(
    period: str = "1M",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get historical portfolio values for charting"""
    # Get date range
    start_date, end_date = get_date_range(period)

    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get snapshots
    snapshots = db.query(PortfolioSnapshot).filter(
        PortfolioSnapshot.account_id.in_(account_ids),
        PortfolioSnapshot.snapshot_date >= start_date,
        PortfolioSnapshot.snapshot_date <= end_date
    ).order_by(PortfolioSnapshot.snapshot_date.asc()).all()

    # Aggregate by date
    date_values = {}
    for snapshot in snapshots:
        date_key = snapshot.snapshot_date.date()
        if date_key not in date_values:
            date_values[date_key] = 0.0
        date_values[date_key] += snapshot.total_value

    result = [
        {
            "date": date,
            "value": value
        }
        for date, value in sorted(date_values.items())
    ]

    return result


@router.get("/risk-metrics")
async def get_risk_metrics(
    period: str = "1M",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculate risk metrics (volatility, Sharpe ratio, etc.)"""
    # Get date range
    start_date, end_date = get_date_range(period)

    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get snapshots for the period
    snapshots = db.query(PortfolioSnapshot).filter(
        PortfolioSnapshot.account_id.in_(account_ids),
        PortfolioSnapshot.snapshot_date >= start_date,
        PortfolioSnapshot.snapshot_date <= end_date
    ).order_by(PortfolioSnapshot.snapshot_date.asc()).all()

    if len(snapshots) < 2:
        return {
            "volatility": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown": 0.0,
            "data_points": len(snapshots)
        }

    # Aggregate by date
    date_values = {}
    for snapshot in snapshots:
        date_key = snapshot.snapshot_date.date()
        if date_key not in date_values:
            date_values[date_key] = 0.0
        date_values[date_key] += snapshot.total_value

    sorted_values = [value for _, value in sorted(date_values.items())]

    # Calculate daily returns
    daily_returns = []
    for i in range(1, len(sorted_values)):
        if sorted_values[i-1] > 0:
            ret = (sorted_values[i] - sorted_values[i-1]) / sorted_values[i-1]
            daily_returns.append(ret)

    # Calculate metrics
    volatility = calculate_volatility(daily_returns)
    sharpe = calculate_sharpe_ratio(daily_returns)

    # Calculate max drawdown
    max_drawdown = 0.0
    peak = sorted_values[0]
    for value in sorted_values:
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak if peak > 0 else 0
        max_drawdown = max(max_drawdown, drawdown)

    return {
        "volatility": volatility * 100,  # As percentage
        "sharpe_ratio": sharpe,
        "max_drawdown": max_drawdown * 100,  # As percentage
        "data_points": len(snapshots)
    }


@router.get("/dividend-summary")
async def get_dividend_summary(
    period: str = "1Y",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dividend income summary"""
    # Get date range
    start_date, end_date = get_date_range(period)

    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get dividend transactions
    dividends = db.query(Transaction).filter(
        Transaction.account_id.in_(account_ids),
        Transaction.transaction_type == "dividend",
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).all()

    total_dividends = sum(d.amount for d in dividends)

    # Group by symbol
    by_symbol = {}
    for div in dividends:
        symbol = div.symbol or "Unknown"
        if symbol not in by_symbol:
            by_symbol[symbol] = 0.0
        by_symbol[symbol] += div.amount

    return {
        "total_dividends": total_dividends,
        "dividend_count": len(dividends),
        "by_symbol": by_symbol,
        "period": period
    }


@router.get("/tax-loss-harvesting")
async def get_tax_loss_opportunities(
    min_loss_percent: float = -5.0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Identify tax-loss harvesting opportunities"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get holdings with losses
    holdings_with_losses = db.query(Holding).filter(
        Holding.account_id.in_(account_ids),
        Holding.unrealized_gain_loss < 0,
        Holding.unrealized_gain_loss_percent <= min_loss_percent
    ).order_by(Holding.unrealized_gain_loss.asc()).all()

    opportunities = [
        {
            "symbol": h.symbol,
            "name": h.name,
            "quantity": h.quantity,
            "market_value": h.market_value,
            "unrealized_loss": h.unrealized_gain_loss,
            "loss_percent": h.unrealized_gain_loss_percent,
            "potential_tax_savings": abs(h.unrealized_gain_loss or 0.0) * 0.15  # Assuming 15% cap gains rate
        }
        for h in holdings_with_losses
    ]

    total_potential_loss = sum(abs(h.unrealized_gain_loss or 0.0) for h in holdings_with_losses)

    return {
        "opportunities": opportunities,
        "total_potential_loss": total_potential_loss,
        "total_potential_tax_savings": total_potential_loss * 0.15,
        "count": len(opportunities)
    }

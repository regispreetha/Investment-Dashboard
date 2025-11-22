"""
Portfolio data routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from backend.database.database import get_db
from backend.database.models import User, BrokerageAccount, Holding, Transaction, PortfolioSnapshot
from backend.routers.auth import get_current_user
from backend.utils.helpers import (
    aggregate_holdings,
    calculate_asset_allocation,
    calculate_sector_allocation,
    format_currency,
    format_percentage
)

logger = logging.getLogger(__name__)
router = APIRouter()


class PortfolioOverview(BaseModel):
    """Portfolio overview response"""
    total_value: float
    total_cash: float
    total_invested: float
    total_gain_loss: float
    total_gain_loss_percent: float
    account_count: int
    holdings_count: int


class HoldingResponse(BaseModel):
    """Holding response schema"""
    id: int
    account_id: int
    symbol: str
    name: Optional[str]
    quantity: float
    average_cost: Optional[float]
    current_price: Optional[float]
    market_value: Optional[float]
    unrealized_gain_loss: Optional[float]
    unrealized_gain_loss_percent: Optional[float]
    asset_type: Optional[str]
    sector: Optional[str]
    industry: Optional[str]

    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    """Transaction response schema"""
    id: int
    account_id: int
    transaction_date: datetime
    symbol: Optional[str]
    transaction_type: str
    quantity: Optional[float]
    price: Optional[float]
    amount: float
    fees: float
    description: Optional[str]

    class Config:
        from_attributes = True


class AccountBalance(BaseModel):
    """Account balance summary"""
    account_id: int
    account_name: str
    broker: str
    total_value: float
    cash: float
    invested: float
    gain_loss: float
    gain_loss_percent: float


@router.get("/overview", response_model=PortfolioOverview)
async def get_portfolio_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall portfolio overview across all accounts"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    if not accounts:
        return PortfolioOverview(
            total_value=0.0,
            total_cash=0.0,
            total_invested=0.0,
            total_gain_loss=0.0,
            total_gain_loss_percent=0.0,
            account_count=0,
            holdings_count=0
        )

    # Get all holdings
    account_ids = [acc.id for acc in accounts]
    holdings = db.query(Holding).filter(Holding.account_id.in_(account_ids)).all()

    # Calculate totals
    total_invested = sum(h.market_value or 0.0 for h in holdings)
    total_gain_loss = sum(h.unrealized_gain_loss or 0.0 for h in holdings)
    cost_basis = total_invested - total_gain_loss

    return PortfolioOverview(
        total_value=total_invested,
        total_cash=0.0,  # TODO: Add cash balance tracking
        total_invested=total_invested,
        total_gain_loss=total_gain_loss,
        total_gain_loss_percent=(total_gain_loss / cost_basis * 100) if cost_basis > 0 else 0.0,
        account_count=len(accounts),
        holdings_count=len(holdings)
    )


@router.get("/holdings", response_model=List[HoldingResponse])
async def get_all_holdings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all holdings across all accounts"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get holdings
    holdings = db.query(Holding).filter(
        Holding.account_id.in_(account_ids)
    ).order_by(Holding.market_value.desc()).all()

    return holdings


@router.get("/holdings/aggregated")
async def get_aggregated_holdings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get holdings aggregated by symbol across all accounts"""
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

    # Convert to dict format
    holdings_list = [
        {
            "symbol": h.symbol,
            "name": h.name,
            "quantity": h.quantity,
            "market_value": h.market_value or 0.0,
            "unrealized_gain_loss": h.unrealized_gain_loss or 0.0,
            "asset_type": h.asset_type,
            "sector": h.sector,
            "industry": h.industry
        }
        for h in holdings
    ]

    # Aggregate
    aggregated = aggregate_holdings(holdings_list)

    return aggregated


@router.get("/allocation/asset")
async def get_asset_allocation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get asset allocation breakdown"""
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

    # Convert to dict format
    holdings_list = [
        {
            "asset_type": h.asset_type or "other",
            "market_value": h.market_value or 0.0
        }
        for h in holdings
    ]

    allocation = calculate_asset_allocation(holdings_list)

    return {
        "allocation": allocation,
        "total_value": sum(h.market_value or 0.0 for h in holdings)
    }


@router.get("/allocation/sector")
async def get_sector_allocation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get sector allocation breakdown"""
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

    # Convert to dict format
    holdings_list = [
        {
            "sector": h.sector or "Other",
            "market_value": h.market_value or 0.0
        }
        for h in holdings
    ]

    allocation = calculate_sector_allocation(holdings_list)

    return {
        "allocation": allocation,
        "total_value": sum(h.market_value or 0.0 for h in holdings)
    }


@router.get("/transactions", response_model=List[TransactionResponse])
async def get_all_transactions(
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recent transactions across all accounts"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get transactions
    transactions = db.query(Transaction).filter(
        Transaction.account_id.in_(account_ids)
    ).order_by(Transaction.transaction_date.desc()).limit(limit).all()

    return transactions


@router.get("/accounts/balances", response_model=List[AccountBalance])
async def get_account_balances(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get balance summary for each account"""
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    balances = []
    for account in accounts:
        holdings = db.query(Holding).filter(Holding.account_id == account.id).all()

        total_value = sum(h.market_value or 0.0 for h in holdings)
        total_gain_loss = sum(h.unrealized_gain_loss or 0.0 for h in holdings)
        cost_basis = total_value - total_gain_loss

        balances.append(AccountBalance(
            account_id=account.id,
            account_name=account.account_name,
            broker=account.broker,
            total_value=total_value,
            cash=0.0,  # TODO: Add cash tracking
            invested=total_value,
            gain_loss=total_gain_loss,
            gain_loss_percent=(total_gain_loss / cost_basis * 100) if cost_basis > 0 else 0.0
        ))

    return balances


@router.get("/top-performers")
async def get_top_performers(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get top performing holdings"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get top performers by percentage gain
    holdings = db.query(Holding).filter(
        Holding.account_id.in_(account_ids),
        Holding.unrealized_gain_loss_percent.isnot(None)
    ).order_by(Holding.unrealized_gain_loss_percent.desc()).limit(limit).all()

    return [
        {
            "symbol": h.symbol,
            "name": h.name,
            "market_value": h.market_value,
            "gain_loss": h.unrealized_gain_loss,
            "gain_loss_percent": h.unrealized_gain_loss_percent
        }
        for h in holdings
    ]


@router.get("/top-losers")
async def get_top_losers(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get worst performing holdings"""
    # Get all user accounts
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id,
        BrokerageAccount.is_active == True
    ).all()

    account_ids = [acc.id for acc in accounts]

    # Get top losers by percentage loss
    holdings = db.query(Holding).filter(
        Holding.account_id.in_(account_ids),
        Holding.unrealized_gain_loss_percent.isnot(None)
    ).order_by(Holding.unrealized_gain_loss_percent.asc()).limit(limit).all()

    return [
        {
            "symbol": h.symbol,
            "name": h.name,
            "market_value": h.market_value,
            "gain_loss": h.unrealized_gain_loss,
            "gain_loss_percent": h.unrealized_gain_loss_percent
        }
        for h in holdings
    ]

"""
Brokerage account management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from backend.database.database import get_db
from backend.database.models import User, BrokerageAccount, Holding, Transaction
from backend.routers.auth import get_current_user
from backend.services.broker_factory import BrokerFactory
from backend.utils.security import credential_encryption

logger = logging.getLogger(__name__)
router = APIRouter()


class BrokerageAccountCreate(BaseModel):
    """Schema for creating a brokerage account"""
    account_name: str
    broker: str
    credentials: Dict[str, Any]
    account_number: Optional[str] = None


class BrokerageAccountResponse(BaseModel):
    """Schema for brokerage account response"""
    id: int
    account_name: str
    broker: str
    account_number: Optional[str]
    is_active: bool
    last_synced: Optional[datetime]
    sync_status: str
    sync_error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AccountSyncRequest(BaseModel):
    """Schema for account sync request"""
    account_id: int


async def sync_account_data(account_id: int, db: Session):
    """Background task to sync account data"""
    try:
        account = db.query(BrokerageAccount).filter(BrokerageAccount.id == account_id).first()
        if not account:
            return

        # Update sync status
        account.sync_status = "syncing"
        db.commit()

        # Decrypt credentials
        credentials = credential_encryption.decrypt_credentials(account.encrypted_credentials)

        # Create broker instance
        broker = BrokerFactory.create_broker(account.broker, credentials)

        # Authenticate
        if not await broker.authenticate():
            account.sync_status = "error"
            account.sync_error = "Authentication failed"
            db.commit()
            return

        # Get holdings
        holdings = await broker.get_holdings()

        # Clear existing holdings
        db.query(Holding).filter(Holding.account_id == account_id).delete()

        # Add new holdings
        for holding_data in holdings:
            holding = Holding(
                account_id=account_id,
                symbol=holding_data.get("symbol"),
                name=holding_data.get("name"),
                quantity=holding_data.get("quantity"),
                average_cost=holding_data.get("average_cost"),
                current_price=holding_data.get("current_price"),
                market_value=holding_data.get("market_value"),
                unrealized_gain_loss=holding_data.get("unrealized_gain_loss"),
                unrealized_gain_loss_percent=holding_data.get("unrealized_gain_loss_percent"),
                asset_type=holding_data.get("asset_type"),
                sector=holding_data.get("sector"),
                industry=holding_data.get("industry")
            )
            db.add(holding)

        # Get transactions (last 90 days)
        from datetime import timedelta
        start_date = datetime.now() - timedelta(days=90)
        transactions = await broker.get_transactions(start_date=start_date)

        # Add new transactions (check for duplicates)
        for trans_data in transactions:
            # Simple duplicate check - improve this in production
            existing = db.query(Transaction).filter(
                Transaction.account_id == account_id,
                Transaction.transaction_date == trans_data.get("date"),
                Transaction.symbol == trans_data.get("symbol"),
                Transaction.amount == trans_data.get("amount")
            ).first()

            if not existing:
                transaction = Transaction(
                    account_id=account_id,
                    transaction_date=trans_data.get("date"),
                    symbol=trans_data.get("symbol"),
                    transaction_type=trans_data.get("type"),
                    quantity=trans_data.get("quantity"),
                    price=trans_data.get("price"),
                    amount=trans_data.get("amount"),
                    fees=trans_data.get("fees", 0.0),
                    description=trans_data.get("description")
                )
                db.add(transaction)

        # Update account
        account.last_synced = datetime.now()
        account.sync_status = "success"
        account.sync_error = None
        db.commit()

        # Disconnect
        await broker.disconnect()

        logger.info(f"Successfully synced account {account_id}")

    except Exception as e:
        logger.error(f"Error syncing account {account_id}: {str(e)}")
        account = db.query(BrokerageAccount).filter(BrokerageAccount.id == account_id).first()
        if account:
            account.sync_status = "error"
            account.sync_error = str(e)
            db.commit()


@router.post("/", response_model=BrokerageAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: BrokerageAccountCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new brokerage account"""
    # Validate broker
    if not BrokerFactory.is_broker_supported(account_data.broker):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported broker. Supported brokers: {', '.join(BrokerFactory.get_supported_brokers())}"
        )

    # Encrypt credentials
    encrypted_creds = credential_encryption.encrypt_credentials(account_data.credentials)

    # Create account
    new_account = BrokerageAccount(
        user_id=current_user.id,
        account_name=account_data.account_name,
        broker=account_data.broker.lower(),
        account_number=account_data.account_number,
        encrypted_credentials=encrypted_creds,
        sync_status="pending"
    )

    db.add(new_account)
    db.commit()
    db.refresh(new_account)

    # Trigger initial sync in background
    background_tasks.add_task(sync_account_data, new_account.id, db)

    return new_account


@router.get("/", response_model=List[BrokerageAccountResponse])
async def get_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all brokerage accounts for current user"""
    accounts = db.query(BrokerageAccount).filter(
        BrokerageAccount.user_id == current_user.id
    ).all()
    return accounts


@router.get("/{account_id}", response_model=BrokerageAccountResponse)
async def get_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific brokerage account"""
    account = db.query(BrokerageAccount).filter(
        BrokerageAccount.id == account_id,
        BrokerageAccount.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    return account


@router.post("/sync")
async def sync_account(
    sync_request: AccountSyncRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually trigger account sync"""
    account = db.query(BrokerageAccount).filter(
        BrokerageAccount.id == sync_request.account_id,
        BrokerageAccount.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    # Trigger sync in background
    background_tasks.add_task(sync_account_data, account.id, db)

    return {"message": "Account sync started", "account_id": account.id}


@router.delete("/{account_id}")
async def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a brokerage account"""
    account = db.query(BrokerageAccount).filter(
        BrokerageAccount.id == account_id,
        BrokerageAccount.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    db.delete(account)
    db.commit()

    return {"message": "Account deleted successfully"}


@router.get("/supported-brokers", response_model=List[str])
async def get_supported_brokers():
    """Get list of supported brokers"""
    return BrokerFactory.get_supported_brokers()

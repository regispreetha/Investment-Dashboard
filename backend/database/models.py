"""
Database models for the investment dashboard
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database.database import Base
from datetime import datetime


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    brokerage_accounts = relationship("BrokerageAccount", back_populates="user", cascade="all, delete-orphan")


class BrokerageAccount(Base):
    """Brokerage account model"""
    __tablename__ = "brokerage_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_name = Column(String(100), nullable=False)
    broker = Column(String(50), nullable=False)  # etrade, robinhood, moomoo, vanguard
    account_number = Column(String(100))
    encrypted_credentials = Column(Text, nullable=False)  # Encrypted JSON of credentials
    is_active = Column(Boolean, default=True)
    last_synced = Column(DateTime(timezone=True))
    sync_status = Column(String(20), default="pending")  # pending, syncing, success, error
    sync_error = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="brokerage_accounts")
    holdings = relationship("Holding", back_populates="account", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")
    snapshots = relationship("PortfolioSnapshot", back_populates="account", cascade="all, delete-orphan")


class Holding(Base):
    """Current holdings in a brokerage account"""
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("brokerage_accounts.id"), nullable=False)
    symbol = Column(String(20), nullable=False, index=True)
    name = Column(String(200))
    quantity = Column(Float, nullable=False)
    average_cost = Column(Float)
    current_price = Column(Float)
    market_value = Column(Float)
    unrealized_gain_loss = Column(Float)
    unrealized_gain_loss_percent = Column(Float)
    asset_type = Column(String(20))  # stock, etf, mutual_fund, option, crypto
    sector = Column(String(50))
    industry = Column(String(100))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    account = relationship("BrokerageAccount", back_populates="holdings")


class Transaction(Base):
    """Transaction history"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("brokerage_accounts.id"), nullable=False)
    transaction_date = Column(DateTime(timezone=True), nullable=False)
    symbol = Column(String(20), index=True)
    transaction_type = Column(String(20), nullable=False)  # buy, sell, dividend, deposit, withdrawal
    quantity = Column(Float)
    price = Column(Float)
    amount = Column(Float, nullable=False)
    fees = Column(Float, default=0.0)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    account = relationship("BrokerageAccount", back_populates="transactions")


class PortfolioSnapshot(Base):
    """Historical portfolio snapshots for performance tracking"""
    __tablename__ = "portfolio_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("brokerage_accounts.id"), nullable=False)
    snapshot_date = Column(DateTime(timezone=True), nullable=False, index=True)
    total_value = Column(Float, nullable=False)
    cash_balance = Column(Float, default=0.0)
    invested_value = Column(Float, default=0.0)
    total_gain_loss = Column(Float)
    total_gain_loss_percent = Column(Float)
    holdings_data = Column(JSON)  # Snapshot of holdings at this time
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    account = relationship("BrokerageAccount", back_populates="snapshots")


class MarketData(Base):
    """Cached market data for securities"""
    __tablename__ = "market_data"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200))
    current_price = Column(Float)
    previous_close = Column(Float)
    day_change = Column(Float)
    day_change_percent = Column(Float)
    volume = Column(Integer)
    market_cap = Column(Float)
    pe_ratio = Column(Float)
    dividend_yield = Column(Float)
    sector = Column(String(50))
    industry = Column(String(100))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Alert(Base):
    """Price alerts and notifications"""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol = Column(String(20), nullable=False, index=True)
    alert_type = Column(String(20), nullable=False)  # price_above, price_below, percent_change
    threshold_value = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

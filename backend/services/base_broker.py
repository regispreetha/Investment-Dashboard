"""
Base broker interface that all brokerage integrations should implement
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime


class BaseBroker(ABC):
    """Abstract base class for brokerage integrations"""

    def __init__(self, credentials: Dict[str, Any]):
        """
        Initialize broker with credentials

        Args:
            credentials: Dictionary containing authentication credentials
        """
        self.credentials = credentials
        self.authenticated = False

    @abstractmethod
    async def authenticate(self) -> bool:
        """
        Authenticate with the brokerage API

        Returns:
            bool: True if authentication successful
        """
        pass

    @abstractmethod
    async def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information

        Returns:
            Dict containing account details (account_number, type, status, etc.)
        """
        pass

    @abstractmethod
    async def get_account_balance(self) -> Dict[str, float]:
        """
        Get account balance information

        Returns:
            Dict with balance details:
            {
                "cash": float,
                "invested": float,
                "total_value": float,
                "buying_power": float
            }
        """
        pass

    @abstractmethod
    async def get_holdings(self) -> List[Dict[str, Any]]:
        """
        Get current holdings/positions

        Returns:
            List of holdings, each containing:
            {
                "symbol": str,
                "name": str,
                "quantity": float,
                "average_cost": float,
                "current_price": float,
                "market_value": float,
                "unrealized_gain_loss": float,
                "unrealized_gain_loss_percent": float,
                "asset_type": str
            }
        """
        pass

    @abstractmethod
    async def get_transactions(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Get transaction history

        Args:
            start_date: Start date for transactions
            end_date: End date for transactions

        Returns:
            List of transactions, each containing:
            {
                "date": datetime,
                "symbol": str,
                "type": str,  # buy, sell, dividend, etc.
                "quantity": float,
                "price": float,
                "amount": float,
                "fees": float,
                "description": str
            }
        """
        pass

    @abstractmethod
    async def get_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "day"
    ) -> List[Dict[str, Any]]:
        """
        Get historical price data for a symbol

        Args:
            symbol: Stock symbol
            start_date: Start date
            end_date: End date
            interval: Data interval (day, hour, etc.)

        Returns:
            List of price data points
        """
        pass

    async def disconnect(self):
        """Disconnect from the brokerage API"""
        self.authenticated = False

    def is_authenticated(self) -> bool:
        """Check if currently authenticated"""
        return self.authenticated

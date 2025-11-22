"""
Robinhood brokerage integration using robin_stocks library
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import robin_stocks.robinhood as rh
import logging
from backend.services.base_broker import BaseBroker

logger = logging.getLogger(__name__)


class RobinhoodBroker(BaseBroker):
    """Robinhood API integration"""

    def __init__(self, credentials: Dict[str, Any]):
        super().__init__(credentials)
        self.username = credentials.get("username")
        self.password = credentials.get("password")
        self.mfa_code = credentials.get("mfa_code")

    async def authenticate(self) -> bool:
        """Authenticate with Robinhood"""
        try:
            # Login to Robinhood
            login_result = rh.login(
                username=self.username,
                password=self.password,
                mfa_code=self.mfa_code,
                store_session=False
            )

            if login_result:
                self.authenticated = True
                logger.info("Successfully authenticated with Robinhood")
                return True
            else:
                logger.error("Failed to authenticate with Robinhood")
                return False

        except Exception as e:
            logger.error(f"Robinhood authentication error: {str(e)}")
            return False

    async def get_account_info(self) -> Dict[str, Any]:
        """Get Robinhood account information"""
        try:
            profile = rh.profiles.load_account_profile()
            user_profile = rh.profiles.load_basic_profile()

            return {
                "account_number": profile.get("account_number", ""),
                "account_type": profile.get("type", ""),
                "username": user_profile.get("username", ""),
                "email": user_profile.get("email", ""),
                "created_at": profile.get("created_at", "")
            }

        except Exception as e:
            logger.error(f"Error fetching Robinhood account info: {str(e)}")
            return {}

    async def get_account_balance(self) -> Dict[str, float]:
        """Get Robinhood account balance"""
        try:
            # Get portfolio data
            portfolio = rh.profiles.load_portfolio_profile()

            return {
                "cash": float(portfolio.get("withdrawable_amount", 0)),
                "invested": float(portfolio.get("market_value", 0)),
                "total_value": float(portfolio.get("equity", 0)),
                "buying_power": float(portfolio.get("buying_power", 0)),
                "excess_margin": float(portfolio.get("excess_margin", 0))
            }

        except Exception as e:
            logger.error(f"Error fetching Robinhood balance: {str(e)}")
            return {
                "cash": 0.0,
                "invested": 0.0,
                "total_value": 0.0,
                "buying_power": 0.0
            }

    async def get_holdings(self) -> List[Dict[str, Any]]:
        """Get Robinhood holdings"""
        holdings = []

        try:
            # Get stock positions
            positions = rh.account.build_holdings()

            for symbol, data in positions.items():
                try:
                    quantity = float(data.get("quantity", 0))
                    average_cost = float(data.get("average_buy_price", 0))
                    current_price = float(data.get("price", 0))
                    market_value = quantity * current_price
                    cost_basis = quantity * average_cost
                    unrealized_gain_loss = market_value - cost_basis
                    unrealized_gain_loss_percent = (
                        (unrealized_gain_loss / cost_basis * 100) if cost_basis > 0 else 0
                    )

                    holdings.append({
                        "symbol": symbol,
                        "name": data.get("name", symbol),
                        "quantity": quantity,
                        "average_cost": average_cost,
                        "current_price": current_price,
                        "market_value": market_value,
                        "unrealized_gain_loss": unrealized_gain_loss,
                        "unrealized_gain_loss_percent": unrealized_gain_loss_percent,
                        "asset_type": "stock",
                        "sector": data.get("sector", ""),
                        "industry": data.get("industry", "")
                    })

                except Exception as e:
                    logger.error(f"Error processing position {symbol}: {str(e)}")

            # Get crypto positions
            try:
                crypto_positions = rh.crypto.get_crypto_positions()
                for position in crypto_positions:
                    if float(position.get("quantity", 0)) > 0:
                        symbol = position.get("currency", {}).get("code", "")
                        quantity = float(position.get("quantity", 0))
                        cost_basis = float(position.get("cost_bases", [{}])[0].get("direct_cost_basis", 0))

                        # Get current price
                        quote = rh.crypto.get_crypto_quote(symbol)
                        current_price = float(quote.get("mark_price", 0))

                        market_value = quantity * current_price
                        unrealized_gain_loss = market_value - cost_basis
                        unrealized_gain_loss_percent = (
                            (unrealized_gain_loss / cost_basis * 100) if cost_basis > 0 else 0
                        )

                        holdings.append({
                            "symbol": symbol,
                            "name": position.get("currency", {}).get("name", symbol),
                            "quantity": quantity,
                            "average_cost": cost_basis / quantity if quantity > 0 else 0,
                            "current_price": current_price,
                            "market_value": market_value,
                            "unrealized_gain_loss": unrealized_gain_loss,
                            "unrealized_gain_loss_percent": unrealized_gain_loss_percent,
                            "asset_type": "crypto",
                            "sector": "Cryptocurrency",
                            "industry": "Digital Currency"
                        })

            except Exception as e:
                logger.error(f"Error fetching crypto positions: {str(e)}")

            return holdings

        except Exception as e:
            logger.error(f"Error fetching Robinhood holdings: {str(e)}")
            return []

    async def get_transactions(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Get Robinhood transaction history"""
        transactions = []

        try:
            # Get stock orders
            orders = rh.orders.get_all_stock_orders()

            for order in orders:
                try:
                    created_at = datetime.fromisoformat(order.get("created_at", "").replace("Z", "+00:00"))

                    # Filter by date range
                    if start_date and created_at < start_date:
                        continue
                    if end_date and created_at > end_date:
                        continue

                    # Only include executed orders
                    if order.get("state") != "filled":
                        continue

                    quantity = float(order.get("cumulative_quantity", 0))
                    price = float(order.get("average_price", 0))
                    amount = quantity * price

                    transactions.append({
                        "date": created_at,
                        "symbol": rh.stocks.get_symbol_by_url(order.get("instrument", "")),
                        "type": order.get("side", ""),  # buy or sell
                        "quantity": quantity,
                        "price": price,
                        "amount": amount,
                        "fees": 0.0,  # Robinhood has no fees
                        "description": f"{order.get('side', '')} {quantity} shares"
                    })

                except Exception as e:
                    logger.error(f"Error processing order: {str(e)}")

            # Get dividends
            dividends = rh.account.get_dividends()
            for dividend in dividends:
                try:
                    if dividend.get("state") == "paid":
                        paid_at = datetime.fromisoformat(dividend.get("paid_at", "").replace("Z", "+00:00"))

                        if start_date and paid_at < start_date:
                            continue
                        if end_date and paid_at > end_date:
                            continue

                        amount = float(dividend.get("amount", 0))

                        transactions.append({
                            "date": paid_at,
                            "symbol": rh.stocks.get_symbol_by_url(dividend.get("instrument", "")),
                            "type": "dividend",
                            "quantity": 0,
                            "price": 0,
                            "amount": amount,
                            "fees": 0.0,
                            "description": f"Dividend payment"
                        })

                except Exception as e:
                    logger.error(f"Error processing dividend: {str(e)}")

            return sorted(transactions, key=lambda x: x["date"], reverse=True)

        except Exception as e:
            logger.error(f"Error fetching Robinhood transactions: {str(e)}")
            return []

    async def get_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "day"
    ) -> List[Dict[str, Any]]:
        """Get historical price data from Robinhood"""
        try:
            # Robinhood intervals: '5minute', '10minute', 'hour', 'day', 'week'
            span_map = {
                "day": "day",
                "hour": "hour",
                "week": "week"
            }
            span = span_map.get(interval, "day")

            historical = rh.stocks.get_stock_historicals(
                symbol,
                interval=interval,
                span=span
            )

            result = []
            for data_point in historical:
                result.append({
                    "date": datetime.fromisoformat(data_point.get("begins_at", "").replace("Z", "+00:00")),
                    "open": float(data_point.get("open_price", 0)),
                    "high": float(data_point.get("high_price", 0)),
                    "low": float(data_point.get("low_price", 0)),
                    "close": float(data_point.get("close_price", 0)),
                    "volume": int(data_point.get("volume", 0))
                })

            return result

        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {str(e)}")
            return []

    async def disconnect(self):
        """Logout from Robinhood"""
        try:
            rh.logout()
            self.authenticated = False
            logger.info("Logged out from Robinhood")
        except Exception as e:
            logger.error(f"Error logging out from Robinhood: {str(e)}")

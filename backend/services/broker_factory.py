"""
Factory for creating broker instances
"""
from typing import Dict, Any
from backend.services.base_broker import BaseBroker
from backend.services.robinhood_api import RobinhoodBroker
from backend.services.etrade_api import ETradeBroker
from backend.services.moomoo_api import MoomooBroker
from backend.services.vanguard_api import VanguardBroker


class BrokerFactory:
    """Factory class to create broker instances"""

    SUPPORTED_BROKERS = {
        "robinhood": RobinhoodBroker,
        "etrade": ETradeBroker,
        "moomoo": MoomooBroker,
        "vanguard": VanguardBroker
    }

    @staticmethod
    def create_broker(broker_name: str, credentials: Dict[str, Any]) -> BaseBroker:
        """
        Create a broker instance

        Args:
            broker_name: Name of the broker (robinhood, etrade, moomoo, vanguard)
            credentials: Dictionary of credentials for authentication

        Returns:
            BaseBroker instance

        Raises:
            ValueError: If broker is not supported
        """
        broker_name = broker_name.lower()

        if broker_name not in BrokerFactory.SUPPORTED_BROKERS:
            raise ValueError(
                f"Unsupported broker: {broker_name}. "
                f"Supported brokers: {', '.join(BrokerFactory.SUPPORTED_BROKERS.keys())}"
            )

        broker_class = BrokerFactory.SUPPORTED_BROKERS[broker_name]
        return broker_class(credentials)

    @staticmethod
    def get_supported_brokers() -> list:
        """Get list of supported brokers"""
        return list(BrokerFactory.SUPPORTED_BROKERS.keys())

    @staticmethod
    def is_broker_supported(broker_name: str) -> bool:
        """Check if a broker is supported"""
        return broker_name.lower() in BrokerFactory.SUPPORTED_BROKERS

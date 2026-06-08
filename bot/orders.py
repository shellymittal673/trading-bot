"""
Order placement logic and result formatting.
Separates business logic from the CLI and client layers.
"""

from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


class OrderResult:
    """Structured representation of a placed order."""

    def __init__(self, raw: Dict[str, Any]):
        self.raw = raw
        self.order_id: Optional[int] = raw.get("orderId")
        self.symbol: str = raw.get("symbol", "")
        self.side: str = raw.get("side", "")
        self.order_type: str = raw.get("type", "")
        self.status: str = raw.get("status", "")
        self.orig_qty: str = raw.get("origQty", "0")
        self.executed_qty: str = raw.get("executedQty", "0")
        self.avg_price: str = raw.get("avgPrice", "0")
        self.price: str = raw.get("price", "0")
        self.client_order_id: str = raw.get("clientOrderId", "")

    def summary(self) -> str:
        """Return a human-readable summary of the order result."""
        lines = [
            "=" * 55,
            "  ORDER PLACED SUCCESSFULLY",
            "=" * 55,
            f"  Order ID       : {self.order_id}",
            f"  Symbol         : {self.symbol}",
            f"  Side           : {self.side}",
            f"  Type           : {self.order_type}",
            f"  Status         : {self.status}",
            f"  Orig Qty       : {self.orig_qty}",
            f"  Executed Qty   : {self.executed_qty}",
        ]
        if float(self.avg_price) > 0:
            lines.append(f"  Avg Fill Price : {self.avg_price}")
        if self.order_type != "MARKET" and float(self.price) > 0:
            lines.append(f"  Limit Price    : {self.price}")
        lines.append("=" * 55)
        return "\n".join(lines)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResult:
    """
    Place a MARKET order.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair
        side: 'BUY' or 'SELL'
        quantity: Order quantity

    Returns:
        OrderResult with response details

    Raises:
        BinanceClientError: On API failure
    """
    logger.info("Submitting MARKET order: %s %s %.8f", side, symbol, quantity)
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
    )
    return OrderResult(raw)


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """
    Place a LIMIT order.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair
        side: 'BUY' or 'SELL'
        quantity: Order quantity
        price: Limit price
        time_in_force: GTC / IOC / FOK

    Returns:
        OrderResult with response details

    Raises:
        BinanceClientError: On API failure
    """
    logger.info("Submitting LIMIT order: %s %s %.8f @ %.8f", side, symbol, quantity, price)
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
    )
    return OrderResult(raw)


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """
    Place a STOP_LIMIT order (bonus order type).

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair
        side: 'BUY' or 'SELL'
        quantity: Order quantity
        price: Limit price
        stop_price: Stop trigger price
        time_in_force: GTC / IOC / FOK

    Returns:
        OrderResult with response details

    Raises:
        BinanceClientError: On API failure
    """
    logger.info(
        "Submitting STOP_LIMIT order: %s %s %.8f | stop=%.8f limit=%.8f",
        side, symbol, quantity, stop_price, price,
    )
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="STOP",  # Binance uses "STOP" for stop-limit futures orders
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        time_in_force=time_in_force,
    )
    return OrderResult(raw)

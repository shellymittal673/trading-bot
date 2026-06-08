"""
Input validation for trading bot CLI arguments.
Validates symbol, side, order type, quantity, and price.
"""

from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize a trading symbol.

    Args:
        symbol: e.g. 'btcusdt' or 'BTCUSDT'

    Returns:
        Uppercase symbol string

    Raises:
        ValidationError: If symbol is empty or contains invalid characters
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Use alphanumeric characters only (e.g. BTCUSDT).")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive)

    Returns:
        Uppercase side string

    Raises:
        ValidationError: If side is not BUY or SELL
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}.")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT' (case-insensitive)

    Returns:
        Uppercase order type string

    Raises:
        ValidationError: If order_type is not recognised
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Quantity as string

    Returns:
        Positive float quantity

    Raises:
        ValidationError: If quantity is not a positive number
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}.")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate order price (required for LIMIT and STOP_LIMIT orders).

    Args:
        price: Price as string, or None
        order_type: The validated order type string

    Returns:
        Positive float price, or None for MARKET orders

    Raises:
        ValidationError: If price is required but missing/invalid
    """
    if order_type == "MARKET":
        return None  # Price is ignored for market orders

    if price is None or str(price).strip() == "":
        raise ValidationError(f"Price is required for {order_type} orders.")

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValidationError(f"Price must be greater than 0. Got: {p}.")
    return p


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate stop price (required for STOP_LIMIT orders).

    Args:
        stop_price: Stop price as string, or None
        order_type: The validated order type string

    Returns:
        Positive float stop price, or None

    Raises:
        ValidationError: If stop price is required but missing/invalid
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None or str(stop_price).strip() == "":
        raise ValidationError("Stop price is required for STOP_LIMIT orders.")

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a positive number.")
    if sp <= 0:
        raise ValidationError(f"Stop price must be greater than 0. Got: {sp}.")
    return sp

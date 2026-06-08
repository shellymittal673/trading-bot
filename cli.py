"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
    # Market buy
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit sell
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

    # Stop-Limit buy (bonus)
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64500
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()

logger = setup_logger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on the Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--symbol", required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side", required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", dest="order_type", required=True,
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity", required=True,
        help="Order quantity (e.g. 0.001 for BTC)",
    )
    parser.add_argument(
        "--price",
        help="Limit price (required for LIMIT and STOP_LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        help="Stop trigger price (required for STOP_LIMIT orders)",
    )
    parser.add_argument(
        "--tif", default="GTC",
        help="Time in force: GTC (default), IOC, or FOK",
    )
    parser.add_argument(
        "--api-key",
        help="Binance API key (overrides BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        help="Binance API secret (overrides BINANCE_API_SECRET env var)",
    )
    return parser


def resolve_credentials(args: argparse.Namespace):
    """Load API credentials from args, then env, then raise if missing."""
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key:
        logger.error("API key not provided. Set BINANCE_API_KEY or pass --api-key.")
        sys.exit(1)
    if not api_secret:
        logger.error("API secret not provided. Set BINANCE_API_SECRET or pass --api-secret.")
        sys.exit(1)

    return api_key, api_secret


def print_request_summary(symbol, side, order_type, quantity, price, stop_price):
    """Print a clear summary of the order about to be placed."""
    print("\n" + "=" * 55)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 55)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price is not None:
        print(f"  Price      : {price}")
    if stop_price is not None:
        print(f"  Stop Price : {stop_price}")
    print("=" * 55 + "\n")


def main():
    parser = build_parser()
    args = parser.parse_args()

    # --- Validate inputs ---
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n[ERROR] {exc}\n")
        sys.exit(1)

    logger.info(
        "CLI request | symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # --- Print request summary ---
    print_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # --- Resolve credentials ---
    api_key, api_secret = resolve_credentials(args)

    # --- Create client ---
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # --- Place order ---
    try:
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            result = place_limit_order(client, symbol, side, quantity, price, time_in_force=args.tif)
        else:  # STOP_LIMIT
            result = place_stop_limit_order(client, symbol, side, quantity, price, stop_price, time_in_force=args.tif)

        print(result.summary())
        logger.info("Order workflow completed successfully.")

    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n[FAILURE] Order not placed: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error during order placement: %s", exc)
        print(f"\n[FAILURE] Unexpected error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

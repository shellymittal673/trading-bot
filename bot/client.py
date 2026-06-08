"""
Binance Futures Testnet API client wrapper.
Handles authentication, request signing, and raw HTTP communication.
"""

import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("trading_bot.client")


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, message: str, code: Optional[int] = None):
        self.code = code
        super().__init__(message)


class BinanceClient:
    """
    Lightweight wrapper around the Binance Futures Testnet REST API.

    Supports signed endpoints (order placement) and public endpoints
    (exchange info, price tickers). Uses direct requests/httpx-style
    REST calls — no third-party SDK required.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.debug("BinanceClient initialised (base_url=%s)", self.base_url)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Append a HMAC-SHA256 signature to the parameter dict."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Parse response JSON and raise on API-level errors."""
        logger.debug("HTTP %s %s", response.status_code, response.url)
        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response body: %s", response.text)
            raise BinanceClientError(f"Unexpected non-JSON response: {response.text}")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            msg = data.get("msg", "Unknown API error")
            code = data.get("code")
            logger.error("API error %s: %s", code, msg)
            raise BinanceClientError(f"API error {code}: {msg}", code=code)

        response.raise_for_status()
        return data

    def _get(self, endpoint: str, params: Optional[Dict] = None, signed: bool = False) -> Any:
        """Perform a GET request."""
        params = params or {}
        if signed:
            params = self._sign(params)
        url = f"{self.base_url}{endpoint}"
        logger.debug("GET %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            response = self.session.get(url, params=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        return self._handle_response(response)

    def _post(self, endpoint: str, params: Dict[str, Any], signed: bool = True) -> Any:
        """Perform a POST request."""
        if signed:
            params = self._sign(params)
        url = f"{self.base_url}{endpoint}"
        logger.debug("POST %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            response = self.session.post(url, data=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        return self._handle_response(response)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_server_time(self) -> int:
        """Return Binance server time in milliseconds."""
        data = self._get("/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self) -> Dict[str, Any]:
        """Return exchange information including symbol details."""
        return self._get("/fapi/v1/exchangeInfo")

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """Return the latest mark price for a symbol."""
        return self._get("/fapi/v1/ticker/price", params={"symbol": symbol})

    def get_account(self) -> Dict[str, Any]:
        """Return account information (signed)."""
        return self._get("/fapi/v2/account", signed=True)

    # ------------------------------------------------------------------
    # Order placement
    # ------------------------------------------------------------------

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a futures order on the testnet.

        Args:
            symbol: Trading pair, e.g. 'BTCUSDT'
            side: 'BUY' or 'SELL'
            order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'
            quantity: Order quantity
            price: Limit price (required for LIMIT / STOP_LIMIT)
            stop_price: Stop trigger price (required for STOP_LIMIT)
            time_in_force: 'GTC', 'IOC', 'FOK' (default GTC)

        Returns:
            Raw API response dict

        Raises:
            BinanceClientError: On API or network failure
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type in ("LIMIT", "STOP_LIMIT"):
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_LIMIT":
            params["stopPrice"] = stop_price

        logger.info(
            "Placing %s %s order | symbol=%s qty=%s price=%s",
            side, order_type, symbol, quantity, price,
        )
        response = self._post("/fapi/v1/order", params=params)
        logger.info("Order placed successfully | orderId=%s status=%s", response.get("orderId"), response.get("status"))
        logger.debug("Full order response: %s", response)
        return response

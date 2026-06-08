# Trading Bot — Binance Futures Testnet (USDT-M)

A clean, structured Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com). Built with proper logging, input validation, and error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance REST API wrapper (signing, HTTP)
│   ├── orders.py            # Order placement logic + result formatting
│   ├── validators.py        # CLI input validation
│   └── logging_config.py   # Dual console/file logger setup
├── cli.py                   # CLI entry point (argparse)
├── logs/                    # Auto-created; log files stored here
├── .env.example             # Template for API credentials
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Prerequisites

- Python 3.8+
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account

### 2. Clone / download the project

```bash
git clone <your-repo-url>
cd trading_bot
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your testnet credentials:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> **Note:** Generate credentials at https://testnet.binancefuture.com → Account → API Management.

---

## Usage

```
python cli.py --symbol SYMBOL --side SIDE --type TYPE --quantity QTY [--price PRICE] [--stop-price STOP] [--tif TIF]
```

### Arguments

| Argument | Required | Description |
|---|---|---|
| `--symbol` | Yes | Trading pair, e.g. `BTCUSDT` |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET`, `LIMIT`, or `STOP_LIMIT` |
| `--quantity` | Yes | Order quantity |
| `--price` | LIMIT / STOP_LIMIT | Limit price |
| `--stop-price` | STOP_LIMIT | Stop trigger price |
| `--tif` | No | Time in force: `GTC` (default), `IOC`, `FOK` |
| `--api-key` | No | Overrides `BINANCE_API_KEY` env var |
| `--api-secret` | No | Overrides `BINANCE_API_SECRET` env var |

---

## Examples

### Market Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Output:**
```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
=======================================================

=======================================================
  ORDER PLACED SUCCESSFULLY
=======================================================
  Order ID       : 4033437422
  Symbol         : BTCUSDT
  Side           : BUY
  Type           : MARKET
  Status         : FILLED
  Orig Qty       : 0.001
  Executed Qty   : 0.001
  Avg Fill Price : 67340.50000
=======================================================
```

---

### Limit Sell

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 68000
```

**Output:**
```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol     : BTCUSDT
  Side       : SELL
  Type       : LIMIT
  Quantity   : 0.001
  Price      : 68000.0
=======================================================

=======================================================
  ORDER PLACED SUCCESSFULLY
=======================================================
  Order ID       : 4033441899
  Symbol         : BTCUSDT
  Side           : SELL
  Type           : LIMIT
  Status         : NEW
  Orig Qty       : 0.001
  Executed Qty   : 0
  Limit Price    : 68000
=======================================================
```

---

### Stop-Limit Buy (Bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64500
```

---

### Validation Error Example

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001
# ERROR: Price is required for LIMIT orders.
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`. Each log entry includes:

- Timestamp
- Log level (`DEBUG` / `INFO` / `ERROR`)
- Logger name (module)
- Message (request params, response details, errors)

Console output shows `INFO` and above. The log file captures full `DEBUG` detail including raw API responses.

---

## Assumptions

- The Binance Futures Testnet base URL is `https://testnet.binancefuture.com`.
- All orders are placed in the **USDT-M** perpetual futures market.
- Stop-Limit orders use Binance's `STOP` type (stop-limit for futures).
- Credentials are loaded from `.env` (via `python-dotenv`) or passed as CLI flags.
- Quantity precision must satisfy the symbol's `LOT_SIZE` filter — check exchange info for your symbol if orders are rejected.

---

## Running Tests (Manual)

```bash
# Test connectivity (no credentials needed)
python -c "from bot.client import BinanceClient; c = BinanceClient('key','secret'); print(c.get_server_time())"

# Test validators
python -c "from bot.validators import *; print(validate_symbol('btcusdt'))"
```

# Binance Futures Trading Bot

A comprehensive CLI-based trading bot for Binance USDT-M Futures supporting multiple order types, advanced strategies, and robust logging.

## Features

### Core Orders (Mandatory)
- **Market Orders**: Instant execution at current market price
- **Limit Orders**: Execute at specified price or better with order management

### Advanced Orders (Bonus)
- **OCO (One-Cancels-the-Other)**: Simultaneous take-profit and stop-loss orders
- **TWAP (Time-Weighted Average Price)**: Split large orders into smaller chunks over time
- **Grid Strategy**: Automated buy-low/sell-high within defined price ranges

### Validation & Logging
- ✅ Input validation (symbol, quantity, price thresholds)
- 📝 Structured logging with timestamps in `bot.log`
- 🔍 Real-time order monitoring and error handling
- 💰 Account balance and profit tracking

## Setup Instructions

### 1. Binance Testnet Account Setup
1. Register at [Binance Testnet](https://testnet.binancefuture.com)
2. Generate API credentials:
   - Go to **API Management**
   - Create new API key
   - Enable **Futures trading** permissions
   - Save your **API Key** and **Secret Key**

### 2. Installation
```bash
# Clone or download the project
cd binance_futures_bot

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Setup
Replace `YOUR_API_KEY` and `YOUR_API_SECRET` with your actual testnet credentials in the commands below.

## Usage Examples

### Core Orders

#### Market Orders
```bash
# Buy 0.01 BTC at market price
python src/market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Sell 0.1 ETH at market price
python src/market_orders.py ETHUSDT SELL 0.1 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET
```

#### Limit Orders
```bash
# Buy 0.01 BTC at $45,000
python src/limit_orders.py BTCUSDT BUY 0.01 45000 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Sell 0.1 ETH at $3,000
python src/limit_orders.py ETHUSDT SELL 0.1 3000 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Cancel specific order
python src/limit_orders.py BTCUSDT --cancel 12345 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# List open orders
python src/limit_orders.py --list BTCUSDT --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET
```

### Advanced Orders

#### OCO (One-Cancels-the-Other)
```bash
# Buy OCO: Take profit at 50000, stop loss at 45000/44500
python src/advanced/oco.py BTCUSDT BUY 0.01 50000 45000 44500 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Sell OCO: Take profit at 45000, stop loss at 50000/50500
python src/advanced/oco.py BTCUSDT SELL 0.01 45000 50000 50500 --monitor --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET
```

#### TWAP Strategy
```bash
# Buy 0.1 BTC over 30 minutes in 6 intervals (5 minutes each)
python src/advanced/twap.py BTCUSDT BUY 0.1 30 6 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Preview TWAP strategy without executing
python src/advanced/twap.py ETHUSDT SELL 1.0 60 12 --preview
```

#### Grid Strategy
```bash
# Create 5-level grid for BTCUSDT between $45,000-$50,000, 0.01 BTC per level
python src/advanced/grid_strategy.py BTCUSDT 0.01 45000 50000 5 --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET

# Create and monitor grid with automatic rebalancing
python src/advanced/grid_strategy.py ETHUSDT 0.1 2800 3200 10 --monitor --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET
```

## Project Structure
```
binance_futures_bot/
│
├── src/                          # All source code
│   ├── base_bot.py              # Base bot class with logging & validation
│   ├── market_orders.py         # Market order implementation
│   ├── limit_orders.py          # Limit order implementation
│   └── advanced/                # Advanced order strategies
│       ├── oco.py              # OCO order logic
│       ├── twap.py             # TWAP strategy
│       └── grid_strategy.py    # Grid trading strategy
│
├── bot.log                      # Execution logs (auto-generated)
├── requirements.txt             # Python dependencies
└── README.md                   # This file
```

## Logging

All bot activities are logged to `bot.log` with structured timestamps:
- 📊 API requests and responses
- 📈 Order placements and executions
- ❌ Errors and exceptions with detailed traces
- 🔄 Strategy execution details and profit tracking
- ⚡ Real-time monitoring updates

### Sample Log Output
```
2024-01-15 10:30:15,123 - MarketOrderBot - INFO - Bot initialized - Testnet: True
2024-01-15 10:30:15,456 - MarketOrderBot - INFO - Validating symbol: BTCUSDT
2024-01-15 10:30:15,789 - MarketOrderBot - INFO - Current price for BTCUSDT: 45123.45
2024-01-15 10:30:16,012 - MarketOrderBot - INFO - MARKET Order Executed Successfully:
2024-01-15 10:30:16,013 - MarketOrderBot - INFO - Order ID: 123456789
```

## Error Handling

The bot includes comprehensive error handling for:
- ❌ Invalid symbols and trading pairs
- 💰 Insufficient account balance
- 🌐 Network connectivity issues
- ⏱️ API rate limits and timeouts
- 📊 Invalid parameters and price filters
- 🔄 Order execution failures

## Security Best Practices

- 🔐 Never commit API credentials to version control
- 🧪 Always use testnet for development and testing
- ✅ All inputs are validated before API calls
- 📝 Monitor logs for suspicious activity
- 🛡️ API keys should have minimal required permissions

## API Endpoints Used

- **Base URL**: `https://testnet.binancefuture.com`
- **Exchange Info**: `GET /fapi/v1/exchangeInfo`
- **Account Info**: `GET /fapi/v2/account`
- **New Order**: `POST /fapi/v1/order`
- **Cancel Order**: `DELETE /fapi/v1/order`
- **Open Orders**: `GET /fapi/v1/openOrders`
- **Order Status**: `GET /fapi/v1/order`
- **Symbol Ticker**: `GET /fapi/v1/ticker/price`

## Advanced Features

### TWAP Strategy Benefits
- 📊 Reduces market impact for large orders
- ⏰ Time-based execution reduces slippage
- 📈 Volume-weighted average price calculation
- 🔄 Configurable intervals and duration

### Grid Strategy Benefits
- 🤖 Automated profit-taking in ranging markets
- 📊 Configurable grid levels and spacing
- 💰 Real-time profit tracking
- 🔄 Automatic rebalancing when orders fill

### OCO Order Benefits
- 🎯 Simultaneous risk management
- 📈 Take-profit and stop-loss automation
- 🔄 Real-time order monitoring
- ⚡ Automatic order cancellation

## Troubleshooting

### Common Issues

1. **Invalid Symbol Error**
   ```
   Solution: Ensure symbol exists and is active (e.g., BTCUSDT, ETHUSDT)
   ```

2. **Insufficient Balance**
   ```
   Solution: Check account balance and reduce order size
   ```

3. **API Authentication Errors**
   ```
   Solution: Verify API credentials and permissions
   ```

4. **Price Filter Violations**
   ```
   Solution: Check symbol's price filters and adjust accordingly
   ```

### Log Analysis
- Check `bot.log` for detailed error messages
- Look for API error codes and descriptions
- Monitor order execution traces
- Review validation failures

## Development Notes

- 💱 All prices are in USDT for USDT-M futures
- 📏 Minimum order quantities vary by symbol
- 🎯 Use appropriate decimal precision for prices and quantities
- 🧪 Test thoroughly on testnet before live trading
- 📊 Monitor position sizes and risk management
- ⚡ Respect API rate limits (1200 requests per minute)

## Live Trading Setup

⚠️ **Warning**: Live trading involves real money. Use with caution!

```bash
# Add --live flag for live trading
python src/market_orders.py BTCUSDT BUY 0.01 --live --api-key YOUR_LIVE_API_KEY --api-secret YOUR_LIVE_API_SECRET
```

## Support

For issues and questions:
1. Check the `bot.log` file for detailed error information
2. Verify API credentials and permissions
3. Ensure sufficient account balance
4. Test on testnet first

---

**Disclaimer**: This bot is for educational purposes. Trading cryptocurrencies involves substantial risk. Always test on testnet and never risk more than you can afford to lose.
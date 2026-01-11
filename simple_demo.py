#!/usr/bin/env python3
"""
Simple demo script to show bot functionality
"""

def main():
    print("Binance Futures Trading Bot - Demo")
    print("=" * 50)
    print()
    
    print("Project Structure:")
    print("binance_futures_bot/")
    print("  src/")
    print("    base_bot.py          # Base bot class")
    print("    market_orders.py     # Market orders")
    print("    limit_orders.py      # Limit orders")
    print("    advanced/")
    print("      oco.py            # OCO orders")
    print("      twap.py           # TWAP strategy")
    print("      grid_strategy.py  # Grid trading")
    print("  requirements.txt       # Dependencies")
    print("  README.md             # Documentation")
    print("  bot.log               # Execution logs")
    print()
    
    print("Available Trading Strategies:")
    print("1. Market Orders - Instant execution")
    print("2. Limit Orders - Execute at specific price")
    print("3. OCO Orders - One-Cancels-the-Other")
    print("4. TWAP Strategy - Time-Weighted Average Price")
    print("5. Grid Strategy - Automated grid trading")
    print()
    
    print("Example Commands:")
    print()
    print("Market Order:")
    print("py src\\market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print()
    
    print("Limit Order:")
    print("py src\\limit_orders.py BTCUSDT BUY 0.01 45000 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print()
    
    print("OCO Order:")
    print("py src\\advanced\\oco.py BTCUSDT BUY 0.01 50000 45000 44500 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print()
    
    print("TWAP Strategy (Preview):")
    print("py src\\advanced\\twap.py BTCUSDT BUY 0.1 30 6 --preview")
    print()
    
    print("Grid Strategy:")
    print("py src\\advanced\\grid_strategy.py BTCUSDT 0.01 45000 50000 5 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print()
    
    print("Setup Requirements:")
    print("1. Get Binance Testnet API credentials from: https://testnet.binancefuture.com")
    print("2. Replace YOUR_KEY and YOUR_SECRET with actual credentials")
    print("3. Run commands from the project root directory")
    print()
    
    print("Features:")
    print("- Comprehensive logging to bot.log")
    print("- Input validation and error handling")
    print("- Testnet support (safe for testing)")
    print("- Real-time order monitoring")
    print("- Account balance checking")
    print()
    
    print("Important Notes:")
    print("- Uses testnet by default (add --live for real trading)")
    print("- Always test strategies on testnet first")
    print("- Monitor logs for detailed execution info")
    print("- All prices are in USDT for USDT-M futures")

if __name__ == "__main__":
    main()
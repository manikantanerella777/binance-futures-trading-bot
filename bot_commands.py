#!/usr/bin/env python3
"""
Bot Command Reference - All available commands
"""

def show_commands():
    print("BINANCE FUTURES TRADING BOT - COMMAND REFERENCE")
    print("=" * 60)
    
    print("\n1. MARKET ORDERS (Instant Execution)")
    print("   py src\\market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\market_orders.py ETHUSDT SELL 0.1 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n2. LIMIT ORDERS (Price-Specific)")
    print("   py src\\limit_orders.py BTCUSDT BUY 0.01 45000 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\limit_orders.py ETHUSDT SELL 0.1 3200 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n3. ORDER MANAGEMENT")
    print("   py src\\limit_orders.py --list BTCUSDT --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\limit_orders.py --cancel BTCUSDT 12345 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n4. OCO ORDERS (One-Cancels-the-Other)")
    print("   py src\\advanced\\oco.py BTCUSDT BUY 0.01 50000 45000 44500 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\advanced\\oco.py BTCUSDT SELL 0.01 45000 50000 50500 --monitor --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n5. TWAP STRATEGY (Time-Weighted Average Price)")
    print("   py src\\advanced\\twap.py BTCUSDT BUY 0.1 30 6 --preview  # No API needed")
    print("   py src\\advanced\\twap.py BTCUSDT BUY 0.1 30 6 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\advanced\\twap.py ETHUSDT SELL 1.0 60 12 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n6. GRID STRATEGY (Automated Grid Trading)")
    print("   py src\\advanced\\grid_strategy.py BTCUSDT 0.01 45000 50000 5 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    print("   py src\\advanced\\grid_strategy.py ETHUSDT 0.1 2800 3200 10 --monitor --api-key YOUR_KEY --api-secret YOUR_SECRET")
    
    print("\n7. HELP COMMANDS")
    print("   py src\\market_orders.py --help")
    print("   py src\\limit_orders.py --help")
    print("   py src\\advanced\\oco.py --help")
    print("   py src\\advanced\\twap.py --help")
    print("   py src\\advanced\\grid_strategy.py --help")
    
    print("\n" + "=" * 60)
    print("SETUP REQUIRED:")
    print("1. Get API credentials: https://testnet.binancefuture.com")
    print("2. Replace YOUR_KEY and YOUR_SECRET with actual values")
    print("3. Bot uses testnet by default (add --live for real trading)")
    print("=" * 60)

if __name__ == "__main__":
    show_commands()
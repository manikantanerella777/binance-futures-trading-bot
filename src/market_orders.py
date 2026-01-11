#!/usr/bin/env python3
"""
Market Orders Implementation for Binance Futures
Executes buy/sell orders at current market price
"""

import sys
import argparse
from base_bot import BaseFuturesBot
from binance.exceptions import BinanceAPIException

class MarketOrderBot(BaseFuturesBot):
    def place_market_order(self, symbol, side, quantity):
        """Place a market order on Binance Futures"""
        try:
            # Validate inputs
            if not self.validate_symbol(symbol):
                return None
                
            if not self.validate_quantity(symbol, quantity):
                return None
                
            if side.upper() not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
                return None
                
            self.logger.info(f"Placing {side.upper()} market order for {quantity} {symbol.upper()}")
            
            # Get current price for logging
            current_price = self.get_current_price(symbol)
            if current_price:
                estimated_value = quantity * current_price
                self.logger.info(f"Estimated order value: {estimated_value:.2f} USDT")
            
            # Place the market order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='MARKET',
                quantity=quantity
            )
            
            self.log_order_result("MARKET", order)
            return order
            
        except BinanceAPIException as e:
            self.handle_api_error(e, "market order placement")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing market order: {str(e)}")
            return None

def main():
    parser = argparse.ArgumentParser(
        description='Place market orders on Binance USDT-M Futures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_KEY --api-secret YOUR_SECRET
  python market_orders.py ETHUSDT SELL 0.1 --api-key YOUR_KEY --api-secret YOUR_SECRET
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT, ETHUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('--api-key', required=True, help='Binance API key')
    parser.add_argument('--api-secret', required=True, help='Binance API secret')
    parser.add_argument('--live', action='store_true', help='Use live trading (default: testnet)')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = MarketOrderBot(args.api_key, args.api_secret, testnet=not args.live)
        
        # Check account balance
        balance = bot.get_account_balance()
        if balance is None:
            print("Failed to get account balance. Check API credentials.")
            sys.exit(1)
            
        # Place market order
        result = bot.place_market_order(args.symbol, args.side, args.quantity)
        
        if result:
            print(f"✓ Market order placed successfully!")
            print(f"Order ID: {result['orderId']}")
            print(f"Symbol: {result['symbol']}")
            print(f"Side: {result['side']}")
            print(f"Quantity: {result['origQty']}")
            print(f"Status: {result['status']}")
        else:
            print("✗ Failed to place market order. Check logs for details.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Limit Orders Implementation for Binance Futures
Executes buy/sell orders at specified price or better
"""

import sys
import argparse
from base_bot import BaseFuturesBot
from binance.exceptions import BinanceAPIException

class LimitOrderBot(BaseFuturesBot):
    def place_limit_order(self, symbol, side, quantity, price):
        """Place a limit order on Binance Futures"""
        try:
            # Validate inputs
            if not self.validate_symbol(symbol):
                return None
                
            if not self.validate_quantity(symbol, quantity):
                return None
                
            if not self.validate_price(symbol, price):
                return None
                
            if side.upper() not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
                return None
                
            self.logger.info(f"Placing {side.upper()} limit order for {quantity} {symbol.upper()} at {price}")
            
            # Get current price for comparison
            current_price = self.get_current_price(symbol)
            if current_price:
                price_diff = ((price - current_price) / current_price) * 100
                self.logger.info(f"Current price: {current_price}, Limit price: {price} ({price_diff:+.2f}%)")
                
                # Warn about potentially problematic orders
                if side.upper() == 'BUY' and price > current_price * 1.05:
                    self.logger.warning("Buy limit price is significantly above market price")
                elif side.upper() == 'SELL' and price < current_price * 0.95:
                    self.logger.warning("Sell limit price is significantly below market price")
            
            # Calculate order value
            order_value = quantity * price
            self.logger.info(f"Order value: {order_value:.2f} USDT")
            
            # Place the limit order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                timeInForce='GTC',  # Good Till Cancelled
                quantity=quantity,
                price=price
            )
            
            self.log_order_result("LIMIT", order)
            return order
            
        except BinanceAPIException as e:
            self.handle_api_error(e, "limit order placement")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing limit order: {str(e)}")
            return None
            
    def cancel_order(self, symbol, order_id):
        """Cancel an existing order"""
        try:
            self.logger.info(f"Cancelling order {order_id} for {symbol}")
            
            result = self.client.futures_cancel_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
            
            self.logger.info(f"Order {order_id} cancelled successfully")
            return result
            
        except BinanceAPIException as e:
            self.handle_api_error(e, "order cancellation")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error cancelling order: {str(e)}")
            return None
            
    def get_open_orders(self, symbol=None):
        """Get all open orders for symbol or all symbols"""
        try:
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol.upper())
                self.logger.info(f"Retrieved {len(orders)} open orders for {symbol}")
            else:
                orders = self.client.futures_get_open_orders()
                self.logger.info(f"Retrieved {len(orders)} total open orders")
                
            return orders
            
        except BinanceAPIException as e:
            self.handle_api_error(e, "retrieving open orders")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error getting open orders: {str(e)}")
            return None

def main():
    parser = argparse.ArgumentParser(
        description='Place limit orders on Binance USDT-M Futures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python limit_orders.py BTCUSDT BUY 0.01 45000 --api-key YOUR_KEY --api-secret YOUR_SECRET
  python limit_orders.py ETHUSDT SELL 0.1 3000 --api-key YOUR_KEY --api-secret YOUR_SECRET
  python limit_orders.py --cancel BTCUSDT 12345 --api-key YOUR_KEY --api-secret YOUR_SECRET
  python limit_orders.py --list BTCUSDT --api-key YOUR_KEY --api-secret YOUR_SECRET
        """
    )
    
    # Main order arguments
    parser.add_argument('symbol', nargs='?', help='Trading symbol (e.g., BTCUSDT, ETHUSDT)')
    parser.add_argument('side', nargs='?', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', nargs='?', type=float, help='Order quantity')
    parser.add_argument('price', nargs='?', type=float, help='Limit price')
    
    # API credentials
    parser.add_argument('--api-key', required=True, help='Binance API key')
    parser.add_argument('--api-secret', required=True, help='Binance API secret')
    parser.add_argument('--live', action='store_true', help='Use live trading (default: testnet)')
    
    # Additional operations
    parser.add_argument('--cancel', metavar='ORDER_ID', help='Cancel order by ID')
    parser.add_argument('--list', action='store_true', help='List open orders')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = LimitOrderBot(args.api_key, args.api_secret, testnet=not args.live)
        
        # Handle different operations
        if args.cancel:
            if not args.symbol:
                print("Symbol required for order cancellation")
                sys.exit(1)
                
            result = bot.cancel_order(args.symbol, args.cancel)
            if result:
                print(f"✓ Order {args.cancel} cancelled successfully")
            else:
                print("✗ Failed to cancel order")
                sys.exit(1)
                
        elif args.list:
            orders = bot.get_open_orders(args.symbol)
            if orders is not None:
                if orders:
                    print(f"Open orders for {args.symbol or 'all symbols'}:")
                    for order in orders:
                        print(f"  ID: {order['orderId']}, {order['symbol']}, {order['side']}, "
                              f"{order['origQty']} @ {order['price']}, Status: {order['status']}")
                else:
                    print("No open orders found")
            else:
                print("✗ Failed to retrieve orders")
                sys.exit(1)
                
        else:
            # Place limit order
            if not all([args.symbol, args.side, args.quantity, args.price]):
                print("Symbol, side, quantity, and price are required for placing orders")
                parser.print_help()
                sys.exit(1)
                
            # Check account balance
            balance = bot.get_account_balance()
            if balance is None:
                print("Failed to get account balance. Check API credentials.")
                sys.exit(1)
                
            result = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
            
            if result:
                print(f"✓ Limit order placed successfully!")
                print(f"Order ID: {result['orderId']}")
                print(f"Symbol: {result['symbol']}")
                print(f"Side: {result['side']}")
                print(f"Quantity: {result['origQty']}")
                print(f"Price: {result['price']}")
                print(f"Status: {result['status']}")
            else:
                print("✗ Failed to place limit order. Check logs for details.")
                sys.exit(1)
                
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
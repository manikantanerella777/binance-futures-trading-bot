#!/usr/bin/env python3
"""
OCO (One-Cancels-the-Other) Orders Implementation for Binance Futures
Places simultaneous take-profit and stop-loss orders
"""

import sys
import argparse
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from base_bot import BaseFuturesBot
from binance.exceptions import BinanceAPIException

class OCOOrderBot(BaseFuturesBot):
    def place_oco_order(self, symbol, side, quantity, limit_price, stop_price, stop_limit_price):
        """
        Place OCO order with take-profit and stop-loss
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            limit_price: Take-profit limit price
            stop_price: Stop-loss trigger price
            stop_limit_price: Stop-loss limit price
        """
        try:
            # Validate inputs
            if not self.validate_symbol(symbol):
                return None
                
            if not self.validate_quantity(symbol, quantity):
                return None
                
            if not all([self.validate_price(symbol, p) for p in [limit_price, stop_price, stop_limit_price]]):
                return None
                
            if side.upper() not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
                return None
                
            # Validate price relationships
            current_price = self.get_current_price(symbol)
            if not current_price:
                return None
                
            if side.upper() == 'BUY':
                # For BUY: limit_price > current_price > stop_price > stop_limit_price
                if not (limit_price > current_price and current_price > stop_price and stop_price >= stop_limit_price):
                    self.logger.error("Invalid price relationship for BUY OCO order")
                    self.logger.error(f"Required: limit_price({limit_price}) > current({current_price}) > stop_price({stop_price}) >= stop_limit_price({stop_limit_price})")
                    return None
            else:  # SELL
                # For SELL: limit_price < current_price < stop_price <= stop_limit_price
                if not (limit_price < current_price and current_price < stop_price and stop_price <= stop_limit_price):
                    self.logger.error("Invalid price relationship for SELL OCO order")
                    self.logger.error(f"Required: limit_price({limit_price}) < current({current_price}) < stop_price({stop_price}) <= stop_limit_price({stop_limit_price})")
                    return None
                    
            self.logger.info(f"Placing {side.upper()} OCO order for {quantity} {symbol.upper()}")
            self.logger.info(f"Take-profit at: {limit_price}")
            self.logger.info(f"Stop-loss trigger: {stop_price}")
            self.logger.info(f"Stop-loss limit: {stop_limit_price}")
            
            # Note: Binance Futures doesn't have native OCO orders
            # We'll simulate by placing a limit order and monitoring for stop-loss
            orders = self._simulate_oco_order(symbol, side, quantity, limit_price, stop_price, stop_limit_price)
            
            return orders
            
        except BinanceAPIException as e:
            self.handle_api_error(e, "OCO order placement")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing OCO order: {str(e)}")
            return None
            
    def _simulate_oco_order(self, symbol, side, quantity, limit_price, stop_price, stop_limit_price):
        """Simulate OCO by placing limit order and monitoring for stop condition"""
        try:
            # Place the take-profit limit order
            self.logger.info("Placing take-profit limit order...")
            limit_order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=limit_price
            )
            
            self.log_order_result("LIMIT (Take-Profit)", limit_order)
            
            # Place the stop-loss order
            self.logger.info("Placing stop-loss order...")
            stop_side = 'SELL' if side.upper() == 'BUY' else 'BUY'  # Opposite side for stop-loss
            
            stop_order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=stop_side,
                type='STOP',
                timeInForce='GTC',
                quantity=quantity,
                stopPrice=stop_price,
                price=stop_limit_price
            )
            
            self.log_order_result("STOP (Stop-Loss)", stop_order)
            
            return {
                'take_profit_order': limit_order,
                'stop_loss_order': stop_order,
                'oco_id': f"OCO_{int(time.time())}"
            }
            
        except Exception as e:
            self.logger.error(f"Error simulating OCO order: {str(e)}")
            return None
            
    def monitor_oco_orders(self, symbol, take_profit_id, stop_loss_id, check_interval=5):
        """Monitor OCO orders and cancel the remaining when one is filled"""
        try:
            self.logger.info(f"Monitoring OCO orders: TP={take_profit_id}, SL={stop_loss_id}")
            
            while True:
                # Check take-profit order status
                tp_order = self.client.futures_get_order(symbol=symbol, orderId=take_profit_id)
                sl_order = self.client.futures_get_order(symbol=symbol, orderId=stop_loss_id)
                
                if tp_order['status'] == 'FILLED':
                    self.logger.info("Take-profit order filled! Cancelling stop-loss order...")
                    self.client.futures_cancel_order(symbol=symbol, orderId=stop_loss_id)
                    return 'TAKE_PROFIT_FILLED'
                    
                elif sl_order['status'] == 'FILLED':
                    self.logger.info("Stop-loss order filled! Cancelling take-profit order...")
                    self.client.futures_cancel_order(symbol=symbol, orderId=take_profit_id)
                    return 'STOP_LOSS_FILLED'
                    
                elif tp_order['status'] == 'CANCELED' or sl_order['status'] == 'CANCELED':
                    self.logger.info("One of the OCO orders was cancelled")
                    return 'CANCELLED'
                    
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("OCO monitoring stopped by user")
            return 'INTERRUPTED'
        except Exception as e:
            self.logger.error(f"Error monitoring OCO orders: {str(e)}")
            return 'ERROR'

def main():
    parser = argparse.ArgumentParser(
        description='Place OCO (One-Cancels-the-Other) orders on Binance USDT-M Futures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Buy OCO: Take profit at 50000, stop loss at 45000/44500
  python oco.py BTCUSDT BUY 0.01 50000 45000 44500 --api-key YOUR_KEY --api-secret YOUR_SECRET
  
  # Sell OCO: Take profit at 45000, stop loss at 50000/50500
  python oco.py BTCUSDT SELL 0.01 45000 50000 50500 --api-key YOUR_KEY --api-secret YOUR_SECRET
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('limit_price', type=float, help='Take-profit limit price')
    parser.add_argument('stop_price', type=float, help='Stop-loss trigger price')
    parser.add_argument('stop_limit_price', type=float, help='Stop-loss limit price')
    parser.add_argument('--api-key', required=True, help='Binance API key')
    parser.add_argument('--api-secret', required=True, help='Binance API secret')
    parser.add_argument('--live', action='store_true', help='Use live trading (default: testnet)')
    parser.add_argument('--monitor', action='store_true', help='Monitor OCO orders until completion')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = OCOOrderBot(args.api_key, args.api_secret, testnet=not args.live)
        
        # Check account balance
        balance = bot.get_account_balance()
        if balance is None:
            print("Failed to get account balance. Check API credentials.")
            sys.exit(1)
            
        # Place OCO order
        result = bot.place_oco_order(
            args.symbol, args.side, args.quantity,
            args.limit_price, args.stop_price, args.stop_limit_price
        )
        
        if result:
            print(f"✓ OCO orders placed successfully!")
            print(f"Take-Profit Order ID: {result['take_profit_order']['orderId']}")
            print(f"Stop-Loss Order ID: {result['stop_loss_order']['orderId']}")
            print(f"OCO ID: {result['oco_id']}")
            
            if args.monitor:
                print("\nMonitoring OCO orders... Press Ctrl+C to stop")
                outcome = bot.monitor_oco_orders(
                    args.symbol,
                    result['take_profit_order']['orderId'],
                    result['stop_loss_order']['orderId']
                )
                print(f"OCO monitoring completed: {outcome}")
        else:
            print("✗ Failed to place OCO orders. Check logs for details.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
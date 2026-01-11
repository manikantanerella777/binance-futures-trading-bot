#!/usr/bin/env python3
"""
TWAP (Time-Weighted Average Price) Strategy for Binance Futures
Splits large orders into smaller chunks executed over time
"""

import sys
import argparse
import time
import math
from datetime import datetime, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from base_bot import BaseFuturesBot
from binance.exceptions import BinanceAPIException

class TWAPBot(BaseFuturesBot):
    def execute_twap_strategy(self, symbol, side, total_quantity, duration_minutes, intervals):
        """
        Execute TWAP strategy by splitting order into time-based intervals
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            total_quantity: Total quantity to trade
            duration_minutes: Total time to spread orders over
            intervals: Number of intervals to split the order
        """
        try:
            # Validate inputs
            if not self.validate_symbol(symbol):
                return None
                
            if not self.validate_quantity(symbol, total_quantity):
                return None
                
            if side.upper() not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
                return None
                
            if intervals <= 0 or duration_minutes <= 0:
                self.logger.error("Intervals and duration must be positive")
                return None
                
            # Calculate order parameters
            quantity_per_order = total_quantity / intervals
            interval_duration = duration_minutes / intervals  # minutes per interval
            
            self.logger.info(f"Starting TWAP strategy for {symbol.upper()}")
            self.logger.info(f"Total quantity: {total_quantity}")
            self.logger.info(f"Duration: {duration_minutes} minutes")
            self.logger.info(f"Intervals: {intervals}")
            self.logger.info(f"Quantity per order: {quantity_per_order}")
            self.logger.info(f"Time between orders: {interval_duration} minutes")
            
            # Validate individual order quantity
            if not self.validate_quantity(symbol, quantity_per_order):
                self.logger.error(f"Individual order quantity {quantity_per_order} is invalid")
                return None
                
            # Execute TWAP strategy
            executed_orders = []
            total_executed = 0
            start_time = datetime.now()
            
            for i in range(intervals):
                try:
                    # Calculate current order quantity (handle rounding for last order)
                    if i == intervals - 1:
                        current_quantity = total_quantity - total_executed
                    else:
                        current_quantity = quantity_per_order
                        
                    self.logger.info(f"TWAP Order {i+1}/{intervals}: {current_quantity} {symbol.upper()}")
                    
                    # Get current market price for reference
                    current_price = self.get_current_price(symbol)
                    if current_price:
                        self.logger.info(f"Current market price: {current_price}")
                    
                    # Place market order for this interval
                    order = self.client.futures_create_order(
                        symbol=symbol.upper(),
                        side=side.upper(),
                        type='MARKET',
                        quantity=current_quantity
                    )
                    
                    executed_orders.append({
                        'order': order,
                        'interval': i + 1,
                        'timestamp': datetime.now(),
                        'quantity': current_quantity
                    })
                    
                    total_executed += current_quantity
                    
                    self.log_order_result(f"TWAP-{i+1}", order)
                    
                    # Wait for next interval (except for last order)
                    if i < intervals - 1:
                        wait_seconds = interval_duration * 60
                        self.logger.info(f"Waiting {wait_seconds:.1f} seconds until next order...")
                        time.sleep(wait_seconds)
                        
                except BinanceAPIException as e:
                    self.handle_api_error(e, f"TWAP order {i+1}")
                    # Continue with remaining orders
                    continue
                except Exception as e:
                    self.logger.error(f"Error in TWAP order {i+1}: {str(e)}")
                    continue
                    
            # Calculate TWAP statistics
            end_time = datetime.now()
            total_duration = (end_time - start_time).total_seconds() / 60
            
            if executed_orders:
                # Calculate volume-weighted average price
                total_value = 0
                total_qty = 0
                
                for order_info in executed_orders:
                    order = order_info['order']
                    if 'fills' in order:
                        for fill in order['fills']:
                            fill_qty = float(fill['qty'])
                            fill_price = float(fill['price'])
                            total_value += fill_qty * fill_price
                            total_qty += fill_qty
                            
                vwap = total_value / total_qty if total_qty > 0 else 0
                
                self.logger.info(f"TWAP Strategy Completed!")
                self.logger.info(f"Total orders executed: {len(executed_orders)}")
                self.logger.info(f"Total quantity executed: {total_executed}")
                self.logger.info(f"Volume-weighted average price: {vwap:.4f}")
                self.logger.info(f"Total duration: {total_duration:.2f} minutes")
                
                return {
                    'executed_orders': executed_orders,
                    'total_quantity': total_executed,
                    'vwap': vwap,
                    'duration_minutes': total_duration,
                    'success_rate': len(executed_orders) / intervals
                }
            else:
                self.logger.error("No orders were executed successfully")
                return None
                
        except KeyboardInterrupt:
            self.logger.info("TWAP strategy interrupted by user")
            return {
                'executed_orders': executed_orders,
                'total_quantity': total_executed,
                'status': 'INTERRUPTED'
            }
        except Exception as e:
            self.logger.error(f"Unexpected error in TWAP strategy: {str(e)}")
            return None
            
    def get_twap_preview(self, symbol, side, total_quantity, duration_minutes, intervals):
        """Preview TWAP strategy without executing orders"""
        try:
            quantity_per_order = total_quantity / intervals
            interval_duration = duration_minutes / intervals
            current_price = self.get_current_price(symbol)
            
            print(f"\n=== TWAP Strategy Preview ===")
            print(f"Symbol: {symbol.upper()}")
            print(f"Side: {side.upper()}")
            print(f"Total Quantity: {total_quantity}")
            print(f"Duration: {duration_minutes} minutes")
            print(f"Number of Intervals: {intervals}")
            print(f"Quantity per Order: {quantity_per_order}")
            print(f"Time between Orders: {interval_duration:.2f} minutes")
            
            if current_price:
                estimated_value = total_quantity * current_price
                print(f"Current Price: {current_price}")
                print(f"Estimated Total Value: {estimated_value:.2f} USDT")
                
            print(f"\nOrder Schedule:")
            start_time = datetime.now()
            for i in range(intervals):
                order_time = start_time + timedelta(minutes=i * interval_duration)
                if i == intervals - 1:
                    remaining_qty = total_quantity - (quantity_per_order * (intervals - 1))
                    print(f"  Order {i+1}: {remaining_qty} at {order_time.strftime('%H:%M:%S')}")
                else:
                    print(f"  Order {i+1}: {quantity_per_order} at {order_time.strftime('%H:%M:%S')}")
                    
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating TWAP preview: {str(e)}")
            return False

def main():
    parser = argparse.ArgumentParser(
        description='Execute TWAP (Time-Weighted Average Price) strategy on Binance USDT-M Futures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Buy 0.1 BTC over 30 minutes in 6 intervals (5 minutes each)
  python twap.py BTCUSDT BUY 0.1 30 6 --api-key YOUR_KEY --api-secret YOUR_SECRET
  
  # Sell 1 ETH over 60 minutes in 12 intervals (5 minutes each)
  python twap.py ETHUSDT SELL 1.0 60 12 --api-key YOUR_KEY --api-secret YOUR_SECRET
  
  # Preview strategy without executing
  python twap.py BTCUSDT BUY 0.1 30 6 --preview
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('total_quantity', type=float, help='Total quantity to trade')
    parser.add_argument('duration_minutes', type=int, help='Duration in minutes to spread orders')
    parser.add_argument('intervals', type=int, help='Number of intervals to split the order')
    parser.add_argument('--api-key', help='Binance API key')
    parser.add_argument('--api-secret', help='Binance API secret')
    parser.add_argument('--live', action='store_true', help='Use live trading (default: testnet)')
    parser.add_argument('--preview', action='store_true', help='Preview strategy without executing')
    
    args = parser.parse_args()
    
    try:
        if args.preview:
            # Preview mode doesn't require API credentials
            if args.api_key and args.api_secret:
                bot = TWAPBot(args.api_key, args.api_secret, testnet=not args.live)
                bot.get_twap_preview(args.symbol, args.side, args.total_quantity, 
                                   args.duration_minutes, args.intervals)
            else:
                print("Preview mode (no API credentials provided):")
                quantity_per_order = args.total_quantity / args.intervals
                interval_duration = args.duration_minutes / args.intervals
                
                print(f"\n=== TWAP Strategy Preview ===")
                print(f"Symbol: {args.symbol.upper()}")
                print(f"Side: {args.side.upper()}")
                print(f"Total Quantity: {args.total_quantity}")
                print(f"Duration: {args.duration_minutes} minutes")
                print(f"Number of Intervals: {args.intervals}")
                print(f"Quantity per Order: {quantity_per_order}")
                print(f"Time between Orders: {interval_duration:.2f} minutes")
            return
            
        if not args.api_key or not args.api_secret:
            print("API key and secret are required for execution")
            sys.exit(1)
            
        # Initialize bot
        bot = TWAPBot(args.api_key, args.api_secret, testnet=not args.live)
        
        # Check account balance
        balance = bot.get_account_balance()
        if balance is None:
            print("Failed to get account balance. Check API credentials.")
            sys.exit(1)
            
        # Show preview before execution
        print("Strategy Preview:")
        bot.get_twap_preview(args.symbol, args.side, args.total_quantity, 
                           args.duration_minutes, args.intervals)
        
        # Confirm execution
        confirm = input("\nExecute TWAP strategy? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Strategy cancelled")
            sys.exit(0)
            
        # Execute TWAP strategy
        print(f"\nExecuting TWAP strategy... Press Ctrl+C to stop")
        result = bot.execute_twap_strategy(
            args.symbol, args.side, args.total_quantity,
            args.duration_minutes, args.intervals
        )
        
        if result and 'executed_orders' in result:
            print(f"\n✓ TWAP strategy completed!")
            print(f"Orders executed: {len(result['executed_orders'])}")
            print(f"Total quantity: {result['total_quantity']}")
            if 'vwap' in result:
                print(f"Volume-weighted average price: {result['vwap']:.4f}")
            print(f"Duration: {result.get('duration_minutes', 0):.2f} minutes")
        else:
            print("✗ TWAP strategy failed. Check logs for details.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\nTWAP strategy interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Grid Trading Strategy for Binance Futures
Automated buy-low/sell-high within a defined price range
"""

import sys
import argparse
import time
import math
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from base_bot import BaseFuturesBot
from binance.exceptions import BinanceAPIException

class GridStrategyBot(BaseFuturesBot):
    def __init__(self, api_key, api_secret, testnet=True):
        super().__init__(api_key, api_secret, testnet)
        self.active_orders = {}
        self.grid_profits = []
        
    def create_grid_strategy(self, symbol, quantity_per_grid, lower_price, upper_price, grid_levels):
        """
        Create a grid trading strategy
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            quantity_per_grid: Quantity for each grid level
            lower_price: Lower bound of the grid
            upper_price: Upper bound of the grid
            grid_levels: Number of grid levels
        """
        try:
            # Validate inputs
            if not self.validate_symbol(symbol):
                return None
                
            if not self.validate_quantity(symbol, quantity_per_grid):
                return None
                
            if not all([self.validate_price(symbol, p) for p in [lower_price, upper_price]]):
                return None
                
            if lower_price >= upper_price:
                self.logger.error("Lower price must be less than upper price")
                return None
                
            if grid_levels < 2:
                self.logger.error("Grid levels must be at least 2")
                return None
                
            # Calculate grid parameters
            price_range = upper_price - lower_price
            price_step = price_range / (grid_levels - 1)
            
            current_price = self.get_current_price(symbol)
            if not current_price:
                return None
                
            self.logger.info(f"Creating grid strategy for {symbol.upper()}")
            self.logger.info(f"Price range: {lower_price} - {upper_price}")
            self.logger.info(f"Grid levels: {grid_levels}")
            self.logger.info(f"Price step: {price_step:.4f}")
            self.logger.info(f"Quantity per grid: {quantity_per_grid}")
            self.logger.info(f"Current price: {current_price}")
            
            # Generate grid levels
            grid_prices = []
            for i in range(grid_levels):
                price = lower_price + (i * price_step)
                grid_prices.append(price)
                
            self.logger.info(f"Grid prices: {grid_prices}")
            
            # Place initial grid orders
            buy_orders = []
            sell_orders = []
            
            for i, price in enumerate(grid_prices):
                try:
                    if price < current_price:
                        # Place buy orders below current price
                        order = self.client.futures_create_order(
                            symbol=symbol.upper(),
                            side='BUY',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=quantity_per_grid,
                            price=price
                        )
                        buy_orders.append(order)
                        self.active_orders[order['orderId']] = {
                            'type': 'BUY',
                            'price': price,
                            'level': i,
                            'quantity': quantity_per_grid
                        }
                        self.logger.info(f"Placed BUY order at level {i}: {price}")
                        
                    elif price > current_price:
                        # Place sell orders above current price
                        order = self.client.futures_create_order(
                            symbol=symbol.upper(),
                            side='SELL',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=quantity_per_grid,
                            price=price
                        )
                        sell_orders.append(order)
                        self.active_orders[order['orderId']] = {
                            'type': 'SELL',
                            'price': price,
                            'level': i,
                            'quantity': quantity_per_grid
                        }
                        self.logger.info(f"Placed SELL order at level {i}: {price}")
                        
                except BinanceAPIException as e:
                    self.handle_api_error(e, f"grid order at level {i}")
                    continue
                    
            grid_info = {
                'symbol': symbol.upper(),
                'grid_prices': grid_prices,
                'buy_orders': buy_orders,
                'sell_orders': sell_orders,
                'quantity_per_grid': quantity_per_grid,
                'total_orders': len(buy_orders) + len(sell_orders),
                'created_at': datetime.now()
            }
            
            self.logger.info(f"Grid strategy created with {len(buy_orders)} buy orders and {len(sell_orders)} sell orders")
            return grid_info
            
        except Exception as e:
            self.logger.error(f"Error creating grid strategy: {str(e)}")
            return None
            
    def monitor_grid_strategy(self, symbol, grid_info, rebalance=True, check_interval=30):
        """
        Monitor grid strategy and rebalance when orders are filled
        
        Args:
            symbol: Trading pair
            grid_info: Grid strategy information
            rebalance: Whether to place new orders when filled
            check_interval: Check interval in seconds
        """
        try:
            self.logger.info(f"Starting grid strategy monitoring for {symbol}")
            self.logger.info(f"Rebalancing: {'Enabled' if rebalance else 'Disabled'}")
            
            while True:
                try:
                    # Check status of all active orders
                    filled_orders = []
                    
                    for order_id, order_info in list(self.active_orders.items()):
                        try:
                            order_status = self.client.futures_get_order(
                                symbol=symbol.upper(),
                                orderId=order_id
                            )
                            
                            if order_status['status'] == 'FILLED':
                                filled_orders.append((order_id, order_info, order_status))
                                del self.active_orders[order_id]
                                
                                # Log the filled order
                                fill_price = float(order_status['avgPrice'])
                                fill_qty = float(order_status['executedQty'])
                                
                                self.logger.info(f"Grid order filled: {order_info['type']} {fill_qty} at {fill_price}")
                                
                                # Calculate profit if this completes a grid cycle
                                if order_info['type'] == 'SELL':
                                    # Selling means we previously bought at a lower level
                                    buy_price = grid_info['grid_prices'][order_info['level'] - 1] if order_info['level'] > 0 else None
                                    if buy_price:
                                        profit = (fill_price - buy_price) * fill_qty
                                        self.grid_profits.append(profit)
                                        self.logger.info(f"Grid profit realized: {profit:.4f} USDT")
                                        
                        except Exception as e:
                            self.logger.error(f"Error checking order {order_id}: {str(e)}")
                            continue
                            
                    # Rebalance grid if orders were filled
                    if filled_orders and rebalance:
                        self._rebalance_grid(symbol, grid_info, filled_orders)
                        
                    # Log current status
                    if len(self.active_orders) > 0:
                        total_profit = sum(self.grid_profits)
                        self.logger.info(f"Active orders: {len(self.active_orders)}, Total profit: {total_profit:.4f} USDT")
                    
                    time.sleep(check_interval)
                    
                except KeyboardInterrupt:
                    self.logger.info("Grid monitoring stopped by user")
                    break
                except Exception as e:
                    self.logger.error(f"Error in grid monitoring: {str(e)}")
                    time.sleep(check_interval)
                    continue
                    
            return {
                'total_profit': sum(self.grid_profits),
                'completed_cycles': len(self.grid_profits),
                'active_orders': len(self.active_orders)
            }
            
        except Exception as e:
            self.logger.error(f"Error monitoring grid strategy: {str(e)}")
            return None
            
    def _rebalance_grid(self, symbol, grid_info, filled_orders):
        """Rebalance grid by placing new orders when existing ones are filled"""
        try:
            for order_id, order_info, filled_order in filled_orders:
                level = order_info['level']
                
                if order_info['type'] == 'BUY':
                    # Buy order filled, place sell order at next level up
                    if level + 1 < len(grid_info['grid_prices']):
                        sell_price = grid_info['grid_prices'][level + 1]
                        
                        new_order = self.client.futures_create_order(
                            symbol=symbol.upper(),
                            side='SELL',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=order_info['quantity'],
                            price=sell_price
                        )
                        
                        self.active_orders[new_order['orderId']] = {
                            'type': 'SELL',
                            'price': sell_price,
                            'level': level + 1,
                            'quantity': order_info['quantity']
                        }
                        
                        self.logger.info(f"Rebalanced: Placed SELL order at level {level + 1}: {sell_price}")
                        
                elif order_info['type'] == 'SELL':
                    # Sell order filled, place buy order at next level down
                    if level - 1 >= 0:
                        buy_price = grid_info['grid_prices'][level - 1]
                        
                        new_order = self.client.futures_create_order(
                            symbol=symbol.upper(),
                            side='BUY',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=order_info['quantity'],
                            price=buy_price
                        )
                        
                        self.active_orders[new_order['orderId']] = {
                            'type': 'BUY',
                            'price': buy_price,
                            'level': level - 1,
                            'quantity': order_info['quantity']
                        }
                        
                        self.logger.info(f"Rebalanced: Placed BUY order at level {level - 1}: {buy_price}")
                        
        except Exception as e:
            self.logger.error(f"Error rebalancing grid: {str(e)}")
            
    def cancel_all_grid_orders(self, symbol):
        """Cancel all active grid orders"""
        try:
            cancelled_count = 0
            for order_id in list(self.active_orders.keys()):
                try:
                    self.client.futures_cancel_order(symbol=symbol.upper(), orderId=order_id)
                    del self.active_orders[order_id]
                    cancelled_count += 1
                except Exception as e:
                    self.logger.error(f"Error cancelling order {order_id}: {str(e)}")
                    
            self.logger.info(f"Cancelled {cancelled_count} grid orders")
            return cancelled_count
            
        except Exception as e:
            self.logger.error(f"Error cancelling grid orders: {str(e)}")
            return 0

def main():
    parser = argparse.ArgumentParser(
        description='Execute Grid Trading Strategy on Binance USDT-M Futures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create 5-level grid for BTCUSDT between 45000-50000, 0.01 BTC per level
  python grid_strategy.py BTCUSDT 0.01 45000 50000 5 --api-key YOUR_KEY --api-secret YOUR_SECRET
  
  # Create and monitor grid with rebalancing
  python grid_strategy.py ETHUSDT 0.1 2800 3200 10 --monitor --api-key YOUR_KEY --api-secret YOUR_SECRET
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('quantity_per_grid', type=float, help='Quantity for each grid level')
    parser.add_argument('lower_price', type=float, help='Lower bound of the grid')
    parser.add_argument('upper_price', type=float, help='Upper bound of the grid')
    parser.add_argument('grid_levels', type=int, help='Number of grid levels')
    parser.add_argument('--api-key', required=True, help='Binance API key')
    parser.add_argument('--api-secret', required=True, help='Binance API secret')
    parser.add_argument('--live', action='store_true', help='Use live trading (default: testnet)')
    parser.add_argument('--monitor', action='store_true', help='Monitor and rebalance grid')
    parser.add_argument('--no-rebalance', action='store_true', help='Disable automatic rebalancing')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = GridStrategyBot(args.api_key, args.api_secret, testnet=not args.live)
        
        # Check account balance
        balance = bot.get_account_balance()
        if balance is None:
            print("Failed to get account balance. Check API credentials.")
            sys.exit(1)
            
        # Calculate estimated capital requirement
        total_quantity = args.quantity_per_grid * args.grid_levels
        avg_price = (args.lower_price + args.upper_price) / 2
        estimated_capital = total_quantity * avg_price
        
        print(f"Grid Strategy Parameters:")
        print(f"Symbol: {args.symbol.upper()}")
        print(f"Price Range: {args.lower_price} - {args.upper_price}")
        print(f"Grid Levels: {args.grid_levels}")
        print(f"Quantity per Level: {args.quantity_per_grid}")
        print(f"Total Quantity: {total_quantity}")
        print(f"Estimated Capital Required: {estimated_capital:.2f} USDT")
        print(f"Available Balance: {balance} USDT")
        
        if estimated_capital > float(balance) * 0.8:  # Use max 80% of balance
            print("⚠️  Warning: Estimated capital requirement exceeds 80% of available balance")
            
        # Confirm execution
        confirm = input("\nCreate grid strategy? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Grid strategy cancelled")
            sys.exit(0)
            
        # Create grid strategy
        grid_info = bot.create_grid_strategy(
            args.symbol, args.quantity_per_grid,
            args.lower_price, args.upper_price, args.grid_levels
        )
        
        if grid_info:
            print(f"✓ Grid strategy created successfully!")
            print(f"Total orders placed: {grid_info['total_orders']}")
            print(f"Buy orders: {len(grid_info['buy_orders'])}")
            print(f"Sell orders: {len(grid_info['sell_orders'])}")
            
            if args.monitor:
                print(f"\nMonitoring grid strategy... Press Ctrl+C to stop")
                rebalance = not args.no_rebalance
                result = bot.monitor_grid_strategy(args.symbol, grid_info, rebalance)
                
                if result:
                    print(f"\nGrid Strategy Results:")
                    print(f"Total Profit: {result['total_profit']:.4f} USDT")
                    print(f"Completed Cycles: {result['completed_cycles']}")
                    print(f"Active Orders: {result['active_orders']}")
                    
                # Ask if user wants to cancel remaining orders
                if result['active_orders'] > 0:
                    cancel = input("\nCancel remaining grid orders? (y/N): ").strip().lower()
                    if cancel == 'y':
                        cancelled = bot.cancel_all_grid_orders(args.symbol)
                        print(f"Cancelled {cancelled} orders")
        else:
            print("✗ Failed to create grid strategy. Check logs for details.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\nGrid strategy interrupted by user")
        # Try to cancel remaining orders
        try:
            cancelled = bot.cancel_all_grid_orders(args.symbol)
            print(f"Cancelled {cancelled} remaining orders")
        except:
            pass
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
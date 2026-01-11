import logging
import json
import time
from datetime import datetime
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

class BaseFuturesBot:
    def __init__(self, api_key, api_secret, testnet=True):
        """Initialize the Binance Futures bot with API credentials"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.client = Client(api_key, api_secret, testnet=testnet)
        self.setup_logging()
        
    def setup_logging(self):
        """Setup structured logging with timestamps"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bot.log', mode='a'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.info(f"Bot initialized - Testnet: {self.testnet}")
        
    def validate_symbol(self, symbol):
        """Validate if symbol exists and is active on Binance Futures"""
        try:
            self.logger.info(f"Validating symbol: {symbol}")
            exchange_info = self.client.futures_exchange_info()
            valid_symbols = [s['symbol'] for s in exchange_info['symbols'] if s['status'] == 'TRADING']
            
            if symbol.upper() in valid_symbols:
                self.logger.info(f"Symbol {symbol} is valid")
                return True
            else:
                self.logger.error(f"Invalid or inactive symbol: {symbol}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error validating symbol {symbol}: {str(e)}")
            return False
            
    def validate_quantity(self, symbol, quantity):
        """Validate quantity against symbol's trading rules"""
        try:
            exchange_info = self.client.futures_exchange_info()
            symbol_info = next((s for s in exchange_info['symbols'] if s['symbol'] == symbol.upper()), None)
            
            if not symbol_info:
                return False
                
            lot_size_filter = next((f for f in symbol_info['filters'] if f['filterType'] == 'LOT_SIZE'), None)
            if lot_size_filter:
                min_qty = float(lot_size_filter['minQty'])
                max_qty = float(lot_size_filter['maxQty'])
                step_size = float(lot_size_filter['stepSize'])
                
                if quantity < min_qty or quantity > max_qty:
                    self.logger.error(f"Quantity {quantity} outside allowed range [{min_qty}, {max_qty}]")
                    return False
                    
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating quantity: {str(e)}")
            return False
            
    def validate_price(self, symbol, price):
        """Validate price against symbol's price filters"""
        try:
            exchange_info = self.client.futures_exchange_info()
            symbol_info = next((s for s in exchange_info['symbols'] if s['symbol'] == symbol.upper()), None)
            
            if not symbol_info:
                return False
                
            price_filter = next((f for f in symbol_info['filters'] if f['filterType'] == 'PRICE_FILTER'), None)
            if price_filter:
                min_price = float(price_filter['minPrice'])
                max_price = float(price_filter['maxPrice'])
                tick_size = float(price_filter['tickSize'])
                
                if price < min_price or price > max_price:
                    self.logger.error(f"Price {price} outside allowed range [{min_price}, {max_price}]")
                    return False
                    
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating price: {str(e)}")
            return False
            
    def get_account_balance(self):
        """Get current account balance"""
        try:
            account = self.client.futures_account()
            balance = float(account['totalWalletBalance'])
            self.logger.info(f"Account balance: {balance} USDT")
            return balance
        except Exception as e:
            self.logger.error(f"Error getting account balance: {str(e)}")
            return None
            
    def get_current_price(self, symbol):
        """Get current market price for symbol"""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol.upper())
            price = float(ticker['price'])
            self.logger.info(f"Current price for {symbol}: {price}")
            return price
        except Exception as e:
            self.logger.error(f"Error getting current price for {symbol}: {str(e)}")
            return None
            
    def log_order_result(self, order_type, order_result):
        """Log order execution results"""
        if order_result:
            self.logger.info(f"{order_type} Order Executed Successfully:")
            self.logger.info(f"Order ID: {order_result.get('orderId')}")
            self.logger.info(f"Symbol: {order_result.get('symbol')}")
            self.logger.info(f"Side: {order_result.get('side')}")
            self.logger.info(f"Quantity: {order_result.get('origQty')}")
            self.logger.info(f"Price: {order_result.get('price', 'Market')}")
            self.logger.info(f"Status: {order_result.get('status')}")
            self.logger.info(f"Full Response: {json.dumps(order_result, indent=2)}")
        else:
            self.logger.error(f"{order_type} Order Failed")
            
    def handle_api_error(self, e, operation):
        """Handle Binance API errors with detailed logging"""
        if isinstance(e, BinanceAPIException):
            self.logger.error(f"Binance API Error during {operation}:")
            self.logger.error(f"Code: {e.code}")
            self.logger.error(f"Message: {e.message}")
        elif isinstance(e, BinanceOrderException):
            self.logger.error(f"Binance Order Error during {operation}:")
            self.logger.error(f"Code: {e.code}")
            self.logger.error(f"Message: {e.message}")
        else:
            self.logger.error(f"Unexpected error during {operation}: {str(e)}")
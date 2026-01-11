#!/usr/bin/env python3
"""Simple bot runner with example credentials"""

import subprocess
import sys

# Example commands (replace with your API credentials)
API_KEY = "YOUR_API_KEY_HERE"
API_SECRET = "YOUR_API_SECRET_HERE"

def run_market_order():
    cmd = [
        "py", "src/market_orders.py", 
        "BTCUSDT", "BUY", "0.01",
        "--api-key", API_KEY,
        "--api-secret", API_SECRET
    ]
    subprocess.run(cmd)

def run_limit_order():
    cmd = [
        "py", "src/limit_orders.py",
        "BTCUSDT", "BUY", "0.01", "45000",
        "--api-key", API_KEY,
        "--api-secret", API_SECRET
    ]
    subprocess.run(cmd)

if __name__ == "__main__":
    print("1. Market Order")
    print("2. Limit Order")
    choice = input("Choose (1-2): ")
    
    if choice == "1":
        run_market_order()
    elif choice == "2":
        run_limit_order()
#!/usr/bin/env python3
"""
Bot Demo Runner - Shows bot functionality
"""

import subprocess
import sys
import os

def run_twap_preview():
    """Run TWAP strategy preview (no API needed)"""
    print("=== Running TWAP Strategy Preview ===")
    cmd = ["py", "src\\advanced\\twap.py", "BTCUSDT", "BUY", "0.1", "30", "6", "--preview"]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    print(f"Return code: {result.returncode}")
    print("-" * 50)

def show_help_commands():
    """Show help for all bot modules"""
    commands = [
        ("Market Orders", ["py", "src\\market_orders.py", "--help"]),
        ("Limit Orders", ["py", "src\\limit_orders.py", "--help"]),
        ("OCO Orders", ["py", "src\\advanced\\oco.py", "--help"]),
        ("TWAP Strategy", ["py", "src\\advanced\\twap.py", "--help"]),
        ("Grid Strategy", ["py", "src\\advanced\\grid_strategy.py", "--help"])
    ]
    
    for name, cmd in commands:
        print(f"=== {name} Help ===")
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
        print(result.stdout)
        print("-" * 50)

def test_error_handling():
    """Test error handling with invalid credentials"""
    print("=== Testing Error Handling ===")
    cmd = ["py", "src\\market_orders.py", "BTCUSDT", "BUY", "0.01", "--api-key", "invalid", "--api-secret", "invalid"]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
    print("Expected: API key format error")
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)
    print(f"Return code: {result.returncode}")
    print("-" * 50)

def main():
    print("Binance Futures Trading Bot - Live Demo")
    print("=" * 60)
    
    # Change to project directory
    os.chdir("c:\\binance_futures_bot")
    
    print("\n1. TWAP Strategy Preview (No API Required)")
    run_twap_preview()
    
    print("\n2. Help Commands for All Modules")
    show_help_commands()
    
    print("\n3. Error Handling Test")
    test_error_handling()
    
    print("\nBot Demo Complete!")
    print("\nTo run with real API credentials:")
    print("1. Get testnet credentials from: https://testnet.binancefuture.com")
    print("2. Replace 'invalid' with your actual API key and secret")
    print("3. Run: py src\\market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_KEY --api-secret YOUR_SECRET")

if __name__ == "__main__":
    main()
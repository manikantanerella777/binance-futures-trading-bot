#!/usr/bin/env python3
"""
Test script for Binance Futures Trading Bot
Verifies project structure and basic functionality without requiring API credentials
"""

import os
import sys

def test_project_structure():
    """Test if all required files exist"""
    print("=== Binance Futures Trading Bot Structure Test ===\n")
    
    required_files = [
        'src/base_bot.py',
        'src/market_orders.py',
        'src/limit_orders.py',
        'src/advanced/oco.py',
        'src/advanced/twap.py',
        'src/advanced/grid_strategy.py',
        'requirements.txt',
        'README.md'
    ]
    
    print("1. File Structure Check:")
    all_files_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"   [OK] {file_path}")
        else:
            print(f"   [MISSING] {file_path}")
            all_files_exist = False
    
    print(f"\nFile structure: {'[COMPLETE]' if all_files_exist else '[INCOMPLETE]'}")
    return all_files_exist

def test_imports():
    """Test if core modules can be imported"""
    print("\n2. Import Test:")
    
    try:
        sys.path.append('src')
        from base_bot import BaseFuturesBot
        print("   [OK] BaseFuturesBot class imported successfully")
    except ImportError as e:
        print(f"   [ERROR] Failed to import BaseFuturesBot: {e}")
        return False
    except Exception as e:
        print(f"   [WARNING] Import warning (missing binance module): {e}")
    
    return True

def show_usage_examples():
    """Display usage examples"""
    print("\n3. Usage Examples:")
    print("   After installing dependencies: pip install -r requirements.txt\n")
    
    examples = [
        ("Market Order", "python src/market_orders.py BTCUSDT BUY 0.01 --api-key YOUR_KEY --api-secret YOUR_SECRET"),
        ("Limit Order", "python src/limit_orders.py BTCUSDT BUY 0.01 45000 --api-key YOUR_KEY --api-secret YOUR_SECRET"),
        ("OCO Order", "python src/advanced/oco.py BTCUSDT BUY 0.01 50000 45000 44500 --api-key YOUR_KEY --api-secret YOUR_SECRET"),
        ("TWAP Strategy", "python src/advanced/twap.py BTCUSDT BUY 0.1 30 6 --api-key YOUR_KEY --api-secret YOUR_SECRET"),
        ("Grid Strategy", "python src/advanced/grid_strategy.py BTCUSDT 0.01 45000 50000 5 --api-key YOUR_KEY --api-secret YOUR_SECRET")
    ]
    
    for name, command in examples:
        print(f"   {name}:")
        print(f"     {command}\n")

def show_setup_instructions():
    """Display setup instructions"""
    print("4. Setup Instructions:")
    print("   1. Register at https://testnet.binancefuture.com")
    print("   2. Generate API credentials with Futures permissions")
    print("   3. Install dependencies: pip install -r requirements.txt")
    print("   4. Replace YOUR_KEY and YOUR_SECRET with actual credentials")
    print("   5. Run any of the example commands above")

def main():
    """Main test function"""
    structure_ok = test_project_structure()
    imports_ok = test_imports()
    
    if structure_ok and imports_ok:
        show_usage_examples()
        show_setup_instructions()
        print("\n=== Test Complete ===")
        print("[SUCCESS] Project structure is ready for deployment!")
        return True
    else:
        print("\n=== Test Failed ===")
        print("[ERROR] Project setup incomplete. Please check missing files or dependencies.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
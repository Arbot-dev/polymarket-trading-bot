import sys
import os

# Add src to path so we can import ExchangeInterface
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from exchange_interface import ExchangeInterface
from dotenv import load_dotenv

def test_connection():
    load_dotenv()
    print("Testing Polymarket API connectivity...")
    
    try:
        interface = ExchangeInterface()
        print("Successfully initialized ExchangeInterface.")
        
        balance = interface.get_balance()
        if balance is not None:
            print(f"Successfully fetched balance: {balance}")
        else:
            print("Failed to fetch balance.")
            
        markets = interface.get_active_markets()
        if markets is not None:
            print(f"Successfully fetched active markets. Count: {len(markets)}")
        else:
            print("Failed to fetch active markets.")
            
        print("\nConnection test completed successfully!")
    except Exception as e:
        print(f"\nConnection test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_connection()

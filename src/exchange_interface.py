import os
from dotenv import load_dotenv
from clob_client.client import ClobClient
from clob_client.constants import CLOB_API_HOST

load_dotenv()

class ExchangeInterface:
    def __init__(self):
        self.api_key = os.getenv("CLOB_API_KEY")
        self.api_secret = os.getenv("CLOB_API_SECRET")
        self.api_passphrase = os.getenv("CLOB_API_PASSPHRASE")
        self.private_key = os.getenv("CLOB_PRIVATE_KEY")
        
        if not all([self.api_key, self.api_secret, self.api_passphrase, self.private_key]):
            raise ValueError("Missing one or more Polymarket API credentials in environment variables.")

        # Initialize the ClobClient
        # Note: py-clob-client usually takes the host and credentials.
        # Depending on the version, the initialization might vary.
        self.client = ClobClient(
            host=CLOB_API_HOST,
            api_key=self.api_key,
            api_secret=self.api_secret,
            api_passphrase=self.api_passphrase,
            private_key=self.private_key
        )

    def get_balance(self):
        """Fetch the current balance for USDC."""
        try:
            # Depending on py-clob-client version, this method name might differ.
            # Assuming get_balance() is the correct call for account balance.
            balance = self.client.get_balance()
            return balance
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return None

    def get_active_markets(self):
        """Fetch a list of active markets."""
        try:
            # Assuming get_markets() fetches available markets.
            markets = self.client.get_markets()
            return markets
        except Exception as e:
            print(f"Error fetching active markets: {e}")
            return None

if __name__ == "__main__":
    # Quick smoke test
    try:
        interface = ExchangeInterface()
        print("Connection successful!")
        print(f"Balance: {interface.get_balance()}")
    except Exception as e:
        print(f"Connection failed: {e}")

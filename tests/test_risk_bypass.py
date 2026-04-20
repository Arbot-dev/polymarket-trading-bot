import unittest
from unittest.mock import MagicMock
import sys

# Mock all external dependencies and internal modules that require them
sys.modules['dotenv'] = MagicMock()
sys.modules['clob_client'] = MagicMock()
sys.modules['clob_client.client'] = MagicMock()
sys.modules['clob_client.constants'] = MagicMock()
sys.modules['py_clob_client'] = MagicMock()
sys.modules['psycopg2'] = MagicMock()
sys.modules['psycopg2_binary'] = MagicMock()

# Mock the exchange interface and other core components to avoid their internal imports
sys.modules['src.exchange_interface'] = MagicMock()
sys.modules['src.data_manager'] = MagicMock()
sys.modules['src.position_manager'] = MagicMock()

# Now import the necessary classes from the actual files, but we'll have to handle the relative imports
# Since we mocked the modules, we might need to manually import the classes we need
# or just mock the BotCore initialization.

# Let's try importing BotCore now.
try:
    from src.bot_core import BotCore
    from src.risk_engine import RiskEngine
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

class TestBoldStrategiesRisk(unittest.TestCase):
    def setUp(self):
        self.config = {
            'enable_sentiment': True,
            'sentiment_params': {'sentiment_threshold': 0.5, 'trade_amount': 10000},
            'enable_momentum': True,
            'momentum_params': {'trade_amount': 10000},
            'risk': {
                'max_position_size': 500,
                'max_total_exposure': 2000,
                'kill_switch_drawdown': 0.05
            }
        }
        
        # BotCore.__init__ creates instances of ExchangeInterface, etc.
        # Since we mocked the modules, BotCore will be importing Mocks.
        self.bot = BotCore(self.config)

    def test_sentiment_risk_bypass(self):
        signal = {
            'action': 'SENTIMENT_BUY',
            'amount': 10000,
            'market_id': 'market_1',
            'score': 0.9
        }
        self.bot._execute_trade = lambda x: self.fail("Trade should have been rejected by RiskEngine")
        self.bot._process_signal(signal)

    def test_momentum_risk_bypass(self):
        signal = {
            'action': 'MOMENTUM_BUY',
            'amount': 10000,
            'price': 0.5,
            'market_id': 'market_1'
        }
        self.bot._execute_trade = lambda x: self.fail("Trade should have been rejected by RiskEngine")
        self.bot._process_signal(signal)

if __name__ == '__main__':
    unittest.main()

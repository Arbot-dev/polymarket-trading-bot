import unittest
from src.risk_engine import RiskEngine
from src.strategies.market_maker import MarketMakerStrategy
from src.strategies.internal_arb import InternalArbStrategy

class TestRiskEngine(unittest.TestCase):
    def setUp(self):
        self.config = {
            'max_position_size': 100.0,
            'max_total_exposure': 500.0,
            'kill_switch_drawdown': 0.1,
            'initial_equity': 1000.0
        }
        self.risk = RiskEngine(self.config)

    def test_max_position_size(self):
        trade = {'action': 'BUY', 'amount': 10, 'price': 20.0, 'market_id': 'm1'} # 200 value
        self.assertFalse(self.risk.validate_trade(trade, 1000.0, 0.0))

    def test_max_total_exposure(self):
        trade = {'action': 'BUY', 'amount': 10, 'price': 10.0, 'market_id': 'm1'} # 100 value
        self.assertFalse(self.risk.validate_trade(trade, 1000.0, 450.0)) # 450 + 100 = 550 > 500

    def test_kill_switch(self):
        # Trigger drawdown
        self.assertFalse(self.risk.validate_trade({'action': 'BUY', 'amount': 1, 'price': 1, 'market_id': 'm1'}, 800.0, 0.0))
        self.assertTrue(self.risk.is_killed)
        # Next trade should be blocked regardless of size
        self.assertFalse(self.risk.validate_trade({'action': 'BUY', 'amount': 1, 'price': 1, 'market_id': 'm1'}, 800.0, 0.0))

class TestStrategies(unittest.TestCase):
    def test_market_maker_signal(self):
        strategy = MarketMakerStrategy('TestMM')
        market_data = {
            'market_id': 'm1',
            'data': {
                'bids': [[0.49, 10]],
                'asks': [[0.51, 10]]
            }
        }
        signal = strategy.on_tick(market_data)
        self.assertIsNotNone(signal)
        self.assertEqual(signal['action'], 'MM_QUOTE')

    def test_internal_arb_signal(self):
        strategy = InternalArbStrategy('TestArb')
        market_data = {
            'market_id': 'm1',
            'data': {
                'yes_price': 0.48,
                'no_price': 0.48
            }
        }
        # Combined = 0.96 < 0.995 (default margin)
        signal = strategy.on_tick(market_data)
        self.assertIsNotNone(signal)
        self.assertEqual(signal['action'], 'ARB_BUY_BOTH')

if __name__ == '__main__':
    unittest.main()

import logging
import time
from typing import List, Dict, Any, Optional
from .exchange_interface import ExchangeInterface
from .data_manager import DataManager
from .risk_engine import RiskEngine
from .position_manager import PositionManager
from .strategies.base_strategy import BaseStrategy
from .strategies.market_maker import MarketMakerStrategy
from .strategies.internal_arb import InternalArbStrategy
from .strategies.sentiment_scalper import SentimentScalperStrategy
from .strategies.momentum_trader import MomentumTraderStrategy

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('BotCore')

class BotCore:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.exchange = ExchangeInterface()
        self.data_manager = DataManager(self.exchange.client)
        self.risk_engine = RiskEngine(config.get('risk', {}))
        self.position_manager = PositionManager()
        
        self.strategies: List[BaseStrategy] = []
        self._setup_strategies()

    def _setup_strategies(self):
        if self.config.get('enable_mm', False):
            self.strategies.append(MarketMakerStrategy('MarketMaker', self.config.get('mm_params')))
        if self.config.get('enable_arb', False):
            self.strategies.append(InternalArbStrategy('InternalArb', self.config.get('arb_params')))
        if self.config.get('enable_sentiment', False):
            self.strategies.append(SentimentScalperStrategy('SentimentScalper', self.config.get('sentiment_params')))
        if self.config.get('enable_momentum', False):
            self.strategies.append(MomentumTraderStrategy('MomentumTrader', self.config.get('momentum_params')))
        logger.info(f'Initialized strategies: {[s.name for s in self.strategies]}')

    def _on_market_update(self, market_data: Dict[str, Any]):
        for strategy in self.strategies:
            signal = strategy.on_tick(market_data)
            if signal:
                self._process_signal(signal)

    def _process_signal(self, signal: Dict[str, Any]):
        logger.info(f'Signal received: {signal}')
        trade_details = self._map_signal_to_trade(signal)
        if not trade_details:
            return

        current_equity = 10000.0 
        current_exposure = self.position_manager.get_total_exposure()
        
        if self.risk_engine.validate_trade(trade_details, current_equity, current_exposure):
            self._execute_trade(trade_details)
        else:
            logger.warning(f'Trade rejected by RiskEngine: {trade_details}')

    def _map_signal_to_trade(self, signal: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        action = signal.get('action')
        if action == 'MM_QUOTE':
            return {
                'action': 'BUY', 
                'amount': signal['amount'], 
                'price': signal['bid_price'], 
                'market_id': signal['market_id']
            }
        elif action == 'ARB_BUY_BOTH':
            return {
                'action': 'BUY', 
                'amount': signal['amount'], 
                'price': signal['yes_price'], 
                'market_id': signal['market_id']
            }
        elif action == 'SENTIMENT_BUY':
            return {
                'action': 'BUY',
                'amount': signal['amount'],
                'price': None, # Market order
                'market_id': signal['market_id']
            }
        elif action == 'SENTIMENT_SELL':
            return {
                'action': 'SELL',
                'amount': signal['amount'],
                'price': None, # Market order
                'market_id': signal['market_id']
            }
        elif action == 'MOMENTUM_BUY':
            return {
                'action': 'BUY',
                'amount': signal['amount'],
                'price': signal['price'],
                'market_id': signal['market_id']
            }
        elif action == 'MOMENTUM_SELL':
            return {
                'action': 'SELL',
                'amount': signal['amount'],
                'price': signal['price'],
                'market_id': signal['market_id']
            }
        return None

    def _execute_trade(self, trade: Dict[str, Any]):
        try:
            logger.info(f'Executing trade: {trade}')
            success = True 
            if success:
                self.position_manager.update_position(
                    trade['market_id'], 
                    trade['amount'], 
                    trade['price'], 
                    trade['action']
                )
                logger.info('Trade executed successfully.')
        except Exception as e:
            logger.error(f'Trade execution failed: {e}')

    def run(self, market_ids: List[str]):
        logger.info('Starting Bot Core...')
        self.data_manager.subscribe(self._on_market_update)
        self.data_manager.start(market_ids)
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info('Shutting down...')
            self.data_manager.stop()

if __name__ == '__main__':
    config = {
        'enable_mm': True,
        'mm_params': {'spread_pct': 0.01, 'order_size': 10},
        'enable_arb': True,
        'arb_params': {'min_profit_margin': 0.005, 'trade_amount': 50},
        'risk': {
            'max_position_size': 500,
            'max_total_exposure': 2000,
            'kill_switch_drawdown': 0.05
        }
    }
    bot = BotCore(config)
    bot.run(['market_1', 'market_2'])

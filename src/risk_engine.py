import logging
from typing import Dict, Any, Optional

class RiskEngine:
    '''
    Ensures all trades adhere to risk limits to prevent catastrophic losses.
    '''
    def __init__(self, config: Dict[str, Any]):
        self.logger = logging.getLogger('risk_engine')
        self.max_position_size = config.get('max_position_size', 1000.0)
        self.max_total_exposure = config.get('max_total_exposure', 5000.0)
        self.max_slippage = config.get('max_slippage', 0.01) # 1%
        self.kill_switch_drawdown = config.get('kill_switch_drawdown', 0.10) # 10%
        
        self.current_total_exposure = 0.0
        self.initial_equity = config.get('initial_equity', 10000.0)
        self.current_equity = self.initial_equity
        self.is_killed = False

    def validate_trade(self, trade: Dict[str, Any], current_equity: float, current_exposure: float) -> bool:
        '''
        Validates a trade against risk parameters.
        
        trade: {'action': 'BUY'/'SELL', 'amount': float, 'price': float, 'market_id': str}
        '''
        if self.is_killed:
            self.logger.warning('Risk Engine: Global kill-switch is active. Trade rejected.')
            return False

        self.current_equity = current_equity
        drawdown = (self.initial_equity - self.current_equity) / self.initial_equity
        if drawdown >= self.kill_switch_drawdown:
            self.logger.critical(f'Risk Engine: Drawdown {drawdown:.2%} exceeded limit. Activating Kill-switch!')
            self.is_killed = True
            return False

        amount = trade.get('amount', 0)
        price = trade.get('price')
        if price is None:
            price = 1.0 # Conservative estimate for market orders (max price on Polymarket)
        trade_value = amount * price

        if trade_value > self.max_position_size:
            self.logger.warning(f'Risk Engine: Trade value {trade_value} exceeds max position size {self.max_position_size}.')
            return False

        if current_exposure + trade_value > self.max_total_exposure:
            self.logger.warning(f'Risk Engine: Total exposure would exceed limit. Current: {current_exposure}, Trade: {trade_value}')
            return False

        return True

    def update_exposure(self, new_exposure: float):
        self.current_total_exposure = new_exposure

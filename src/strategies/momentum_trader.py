from typing import Dict, Any, Optional, List
from .base_strategy import BaseStrategy

class MomentumTraderStrategy(BaseStrategy):
    '''
    Logic to detect price trends and ride them with trailing stop-losses.
    '''
    def __init__(self, name: str, params: Optional[Dict[str, Any]] = None):
        super().__init__(name, params)
        # params: {'window_size': 5, 'momentum_threshold': 0.02, 'trailing_stop_pct': 0.05, 'trade_amount': 100}
        self.window_size = self.params.get('window_size', 5)
        self.momentum_threshold = self.params.get('momentum_threshold', 0.02)
        self.trailing_stop_pct = self.params.get('trailing_stop_pct', 0.05)
        self.trade_amount = self.params.get('trade_amount', 100)
        
        self.price_history: Dict[str, List[float]] = {}
        self.peak_prices: Dict[str, float] = {}

    def on_tick(self, market_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        market_id = market_data.get('market_id')
        price = market_data.get('price')
        
        if not market_id or price is None:
            return None

        # Maintain price history
        if market_id not in self.price_history:
            self.price_history[market_id] = []
        
        history = self.price_history[market_id]
        history.append(price)
        if len(history) > self.window_size:
            history.pop(0)

        if len(history) < self.window_size:
            return None

        # Calculate momentum (simple % change over window)
        start_price = history[0]
        momentum = (price - start_price) / start_price

        # Trailing stop loss logic
        if market_id in self.peak_prices:
            self.peak_prices[market_id] = max(self.peak_prices[market_id], price)
            drop = (self.peak_prices[market_id] - price) / self.peak_prices[market_id]
            if drop >= self.trailing_stop_pct:
                self.logger.info(f'Trailing stop triggered for {market_id} at {price}')
                return {
                    'action': 'MOMENTUM_SELL',
                    'amount': self.trade_amount,
                    'price': price,
                    'market_id': market_id
                }

        # Entry logic
        if momentum >= self.momentum_threshold:
            self.logger.info(f'Positive momentum detected for {market_id}: {momentum:.2%}')
            self.peak_prices[market_id] = price
            return {
                'action': 'MOMENTUM_BUY',
                'amount': self.trade_amount,
                'price': price,
                'market_id': market_id
            }
        elif momentum <= -self.momentum_threshold:
            self.logger.info(f'Negative momentum detected for {market_id}: {momentum:.2%}')
            return {
                'action': 'MOMENTUM_SELL',
                'amount': self.trade_amount,
                'price': price,
                'market_id': market_id
            }

        return None

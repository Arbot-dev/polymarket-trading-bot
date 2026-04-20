import logging
from typing import Dict, Any

class PositionManager:
    '''
    Tracks open positions, calculated PnL, and total exposure in real-time.
    '''
    def __init__(self):
        self.logger = logging.getLogger('position_manager')
        self.positions: Dict[str, Dict[str, Any]] = {} # market_id -> position details
        self.total_exposure = 0.0
        self.realized_pnl = 0.0

    def update_position(self, market_id: str, amount: float, price: float, action: str):
        '''Update position when a trade is executed.'''
        if market_id not in self.positions:
            self.positions[market_id] = {'amount': 0.0, 'avg_price': 0.0}
        
        pos = self.positions[market_id]
        
        if action == 'BUY':
            new_amount = pos['amount'] + amount
            if new_amount != 0:
                pos['avg_price'] = ((pos['amount'] * pos['avg_price']) + (amount * price)) / new_amount
            pos['amount'] = new_amount
        elif action == 'SELL':
            if pos['amount'] > 0:
                realized = amount * (price - pos['avg_price'])
                self.realized_pnl += realized
            pos['amount'] -= amount

        self.total_exposure = sum(p['amount'] * p['avg_price'] for p in self.positions.values() if p['amount'] > 0)
        self.logger.info(f'Position updated for {market_id}: {pos}')

    def get_total_exposure(self) -> float:
        return self.total_exposure

    def get_unrealized_pnl(self, current_prices: Dict[str, float]) -> float:
        '''Calculate current unrealized PnL based on market prices.'''
        unrealized = 0.0
        for market_id, pos in self.positions.items():
            if market_id in current_prices:
                unrealized += pos['amount'] * (current_prices[market_id] - pos['avg_price'])
        return unrealized

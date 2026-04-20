from typing import Dict, Any, Optional
from .base_strategy import BaseStrategy

class MarketMakerStrategy(BaseStrategy):
    '''
    Safe Market Making strategy: places buy and sell orders around the mid-price
    to capture the bid-ask spread.
    '''
    def __init__(self, name: str, params: Optional[Dict[str, Any]] = None):
        super().__init__(name, params)
        self.params.setdefault('spread_pct', 0.01)  # 1% spread
        self.params.setdefault('order_size', 10.0)   # Amount in USDC

    def on_tick(self, market_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        market_id = market_data.get('market_id')
        book = market_data.get('data')
        
        if not book or not book.get('bids') or not book.get('asks'):
            return None

        best_bid = float(book['bids'][0][0])
        best_ask = float(book['asks'][0][0])
        mid_price = (best_bid + best_ask) / 2

        spread = best_ask - best_bid
        if spread > (mid_price * self.params['spread_pct']):
            return {
                'action': 'MM_QUOTE',
                'market_id': market_id,
                'bid_price': best_bid + 0.001,
                'ask_price': best_ask - 0.001,
                'amount': self.params['order_size']
            }

        return None

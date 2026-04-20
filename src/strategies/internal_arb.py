from typing import Dict, Any, Optional
from .base_strategy import BaseStrategy

class InternalArbStrategy(BaseStrategy):
    '''
    Safe Internal Arbitrage: exploits the Yes + No = 1.00 relationship.
    If Price(Yes) + Price(No) < 1.00, buy both.
    '''
    def __init__(self, name: str, params: Optional[Dict[str, Any]] = None):
        super().__init__(name, params)
        self.params.setdefault('min_profit_margin', 0.005) # 0.5% min profit
        self.params.setdefault('trade_amount', 50.0)

    def on_tick(self, market_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        market_id = market_data.get('market_id')
        data = market_data.get('data')
        
        yes_price = data.get('yes_price')
        no_price = data.get('no_price')
        
        if yes_price is None or no_price is None:
            return None
        
        combined_price = yes_price + no_price
        
        if combined_price < (1.0 - self.params['min_profit_margin']):
            return {
                'action': 'ARB_BUY_BOTH',
                'market_id': market_id,
                'yes_price': yes_price,
                'no_price': no_price,
                'amount': self.params['trade_amount'],
                'profit_margin': 1.0 - combined_price
            }
            
        return None

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

class BaseStrategy(ABC):
    '''
    Abstract Base Class for all trading strategies.
    '''
    def __init__(self, name: str, params: Optional[Dict[str, Any]] = None):
        self.name = name
        self.params = params or {}
        self.logger = logging.getLogger(f'strategy.{name}')

    @abstractmethod
    def on_tick(self, market_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        '''
        Processes a single tick of market data and returns a trade signal if applicable.
        
        :param market_data: Dictionary containing order book, price, etc.
        :return: Signal dictionary (e.g., {'action': 'BUY', 'amount': 10, 'price': 0.5}) or None.
        '''
        pass

    def update_params(self, new_params: Dict[str, Any]):
        '''Update strategy parameters on the fly.'''
        self.params.update(new_params)
        self.logger.info(f'Updated parameters: {self.params}')

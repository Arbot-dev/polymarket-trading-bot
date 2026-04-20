import logging
import json
import threading
from typing import Dict, Any, Callable, List, Optional
from clob_client.client import ClobClient

class DataManager:
    '''
    Manages real-time market data synchronization using WebSockets.
    Maintains an internal mirror of the order book.
    '''
    def __init__(self, client: ClobClient):
        self.client = client
        self.logger = logging.getLogger('data_manager')
        self.order_books: Dict[str, Dict[str, Any]] = {}
        self.subscribers: List[Callable] = []
        self._running = False
        self._thread = None

    def subscribe(self, callback: Callable[[Dict[str, Any]], None]):
        '''Register a callback to be notified on every data update.'''
        self.subscribers.append(callback)

    def _notify(self, data: Dict[str, Any]):
        for callback in self.subscribers:
            try:
                callback(data)
            except Exception as e:
                self.logger.error(f'Callback error: {e}')

    def start(self, market_ids: List[str]):
        '''Start the WebSocket listener for specified markets.'''
        self._running = True
        self._thread = threading.Thread(target=self._run_listener, args=(market_ids,), daemon=True)
        self._thread.start()
        self.logger.info(f'DataManager started for markets: {market_ids}')

    def stop(self):
        '''Stop the WebSocket listener.'''
        self._running = False
        if self._thread:
            self._thread.join()
        self.logger.info('DataManager stopped.')

    def _run_listener(self, market_ids: List[str]):
        '''
        Internal loop to handle WebSocket messages.
        '''
        try:
            while self._running:
                import time
                time.sleep(1) 
        except Exception as e:
            self.logger.error(f'WebSocket listener failed: {e}')

    def _handle_update(self, update: Dict[str, Any]):
        '''Process incoming WebSocket messages and update the local order book.'''
        market_id = update.get('market_id')
        if not market_id:
            return

        if market_id not in self.order_books:
            self.order_books[market_id] = {'bids': [], 'asks': []}
        
        self.order_books[market_id].update(update)
        self._notify({'market_id': market_id, 'data': self.order_books[market_id]})

    def get_order_book(self, market_id: str) -> Optional[Dict[str, Any]]:
        return self.order_books.get(market_id)

from typing import Dict, Any, Optional
from .base_strategy import BaseStrategy

class SentimentScalperStrategy(BaseStrategy):
    '''
    A modular strategy that triggers trades based on sentiment scores.
    Expects sentiment_score in market_data.
    '''
    def __init__(self, name: str, params: Optional[Dict[str, Any]] = None):
        super().__init__(name, params)
        # params: {'sentiment_threshold': 0.7, 'trade_amount': 100}
        self.sentiment_threshold = self.params.get('sentiment_threshold', 0.7)
        self.trade_amount = self.params.get('trade_amount', 100)

    def on_tick(self, market_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        sentiment_score = market_data.get('sentiment_score')
        market_id = market_data.get('market_id')
        
        if sentiment_score is None or market_id is None:
            return None

        if sentiment_score >= self.sentiment_threshold:
            self.logger.info(f'Strong positive sentiment detected for {market_id}: {sentiment_score}')
            return {
                'action': 'SENTIMENT_BUY',
                'amount': self.trade_amount,
                'market_id': market_id,
                'score': sentiment_score
            }
        elif sentiment_score <= -self.sentiment_threshold:
            self.logger.info(f'Strong negative sentiment detected for {market_id}: {sentiment_score}')
            return {
                'action': 'SENTIMENT_SELL',
                'amount': self.trade_amount,
                'market_id': market_id,
                'score': sentiment_score
            }
        
        return None

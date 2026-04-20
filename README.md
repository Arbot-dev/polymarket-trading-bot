# Polymarket Trading Bot

A high-frequency trading bot designed for the Polymarket prediction market, featuring modular strategies, a robust risk engine, and production-ready deployment configurations.

## Features

- **Modular Strategy Architecture**: Easily add and swap trading strategies.
- **Risk Management**: Integrated Risk Engine with position limits, total exposure caps, and a global kill-switch based on drawdown.
- **Strategies**:
  - `MarketMaker`: Provides liquidity by quoting bid/ask spreads.
  - `InternalArb`: Exploits price discrepancies within the market.
  - `SentimentScalper` (Bold): Triggers trades based on external sentiment analysis scores.
  - `MomentumTrader` (Bold): Follows price trends with trailing stop-losses.
- **Production Ready**: Dockerized deployment with resource limits and CI/CD pipelines.

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Arbot-dev/polymarket-bot.git
   cd polymarket-bot
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**:
   Create a `.env` file in the root directory:
   ```env
   POLYMARKET_API_KEY=your_api_key
   POLYMARKET_SECRET=your_secret
   # Strategy Settings
   ENABLE_MM=true
   ENABLE_ARB=true
   ENABLE_SENTIMENT=false
   ENABLE_MOMENTUM=false
   ```

## Running the Bot

### Development
```bash
python src/bot_core.py
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Configuration

The bot is configured via a dictionary in `bot_core.py` (or via `.env` in production). Key risk parameters include:
- `max_position_size`: Maximum USD value for a single trade.
- `max_total_exposure`: Maximum aggregate USD exposure across all markets.
- `kill_switch_drawdown`: Percentage of initial equity loss that triggers an immediate halt of all trading.

## Risk Warning

**Trading prediction markets involves significant risk of loss.** This bot is provided "as is". Always test strategies in a paper-trading environment before deploying real capital. The Risk Engine is designed to mitigate catastrophic loss but does not guarantee profitability.

## License
MIT

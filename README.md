# Ginko - Dharmic Quantitative Trading System

Autonomous signal generation, paper trading, and intelligence reports.

Extracted from [dharma_swarm](https://github.com/shakti-saraswati/dharma_swarm) as a standalone deployable service.

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 2. Run with Docker Compose
docker compose up -d
```

The API is available at `http://localhost:8080`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/state` | Current Ginko system state |
| GET | `/api/signals` | Latest signal report |
| GET | `/api/fleet` | Agent fleet status |
| GET | `/api/portfolio` | Paper portfolio snapshot |
| GET | `/api/brier` | Brier prediction dashboard |
| GET | `/api/attribution` | P&L attribution breakdown |
| GET | `/api/regime` | Market regime detection |
| POST | `/api/cycle` | Trigger a manual full cycle |
| GET | `/api/cycle/status` | Check if a cycle is running |

## Architecture

Two services via `docker-compose.yml`:

- **web**: FastAPI app serving the dashboard API on port 8080
- **cron**: Runs `action_full_cycle()` every 6 hours (data pull, regime detection, signal generation, paper trading, reconciliation, report)

Shared volume `ginko-data` persists all state at `~/.dharma/ginko/`.

## Full Cycle Pipeline

1. **Data Pull** -- FRED (macro), finnhub (stocks), CoinGecko (crypto)
2. **Regime Detection** -- HMM/GARCH/rule-based market classification
3. **Signal Generation** -- Technical indicators + regime context
4. **Paper Trading** -- $100K simulated portfolio with stop-loss
5. **Brier Scoring** -- Prediction tracking and calibration
6. **Report Generation** -- Daily intelligence reports

## Autonomy Ladder

- **Stage 1**: Signal generation + Brier tracking (no capital)
- **Stage 2**: Paper trading on testnet (weekly review)
- **Stage 3**: Micro-capital ($100-500, per-trade approval)

## Environment Variables

| Variable | Required | Source |
|----------|----------|--------|
| `FRED_API_KEY` | Yes | [FRED](https://fred.stlouisfed.org/docs/api/api_key.html) (free) |
| `FINNHUB_API_KEY` | Yes | [finnhub](https://finnhub.io/register) (free) |
| `OPENROUTER_API_KEY` | Yes | [OpenRouter](https://openrouter.ai) |
| `X_BEARER_TOKEN` | No | X/Twitter API v2 (for sentiment) |

## Optional Dependencies

The core system uses only `httpx`, `fastapi`, `uvicorn`, and `numpy`. These optional packages enhance specific modules:

- `yfinance` -- Historical data for backtesting
- `hmmlearn` -- HMM-based regime detection (falls back to rule-based)
- `arch` -- GARCH volatility forecasting (falls back to rule-based)

## Running Locally (without Docker)

```bash
pip install -r requirements.txt
export PYTHONPATH=.

# Start the API
uvicorn ginko.api:app --reload --port 8080

# Run a full cycle manually
python -c "import asyncio; from ginko.orchestrator import action_full_cycle; print(asyncio.run(action_full_cycle()))"
```

## Module Reference

| Module | Purpose |
|--------|---------|
| `agents.py` | 6-agent AI fleet via OpenRouter |
| `attribution.py` | P&L decomposition by agent/signal/regime/symbol |
| `audit.py` | Self-healing continuous audit system |
| `backtest.py` | Historical strategy validation |
| `brier.py` | Prediction tracking with SATYA honesty |
| `data.py` | Async market data from FRED/finnhub/CoinGecko |
| `evolution.py` | Darwin Engine prompt evolution |
| `live_test.py` | End-to-end pipeline validation |
| `orchestrator.py` | Daily cycle coordinator |
| `paper_trade.py` | Simulated $100K portfolio |
| `regime.py` | HMM/GARCH market regime detection |
| `report_gen.py` | Daily intelligence reports |
| `risk.py` | Portfolio risk metrics (VaR, concentration, beta) |
| `sec.py` | SEC EDGAR filing fetcher |
| `sentiment.py` | X/Twitter sentiment analysis |
| `signals.py` | Technical indicator signal generation |
| `api.py` | FastAPI dashboard service |

"""Ginko API -- minimal FastAPI service for the Dharmic Quant dashboard.

Endpoints:
  GET  /api/health         -- health check
  GET  /api/state          -- current GinkoState
  GET  /api/signals        -- latest signal report
  GET  /api/fleet          -- agent fleet status
  GET  /api/portfolio      -- paper portfolio snapshot
  GET  /api/brier          -- Brier prediction dashboard
  GET  /api/attribution    -- P&L attribution breakdown
  GET  /api/regime         -- latest regime detection
  POST /api/cycle          -- trigger a full cycle manually
"""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


_cycle_lock = asyncio.Lock()
_cycle_running = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Ginko API starting up")
    yield
    logger.info("Ginko API shutting down")


app = FastAPI(
    title="Ginko - Dharmic Quant",
    version="1.0.0",
    description="Autonomous quantitative trading system API",
    lifespan=lifespan,
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "ginko"}


@app.get("/api/state")
async def get_state() -> dict[str, Any]:
    from ginko.orchestrator import load_state
    state = load_state()
    from dataclasses import asdict
    return asdict(state)


@app.get("/api/signals")
async def get_signals() -> dict[str, Any]:
    from ginko.signals import load_latest_report
    report = load_latest_report()
    if report is None:
        return {"signals": [], "message": "No signal report available yet"}
    from dataclasses import asdict
    return asdict(report)


@app.get("/api/fleet")
async def get_fleet() -> dict[str, Any]:
    from ginko.agents import GinkoFleet
    fleet = GinkoFleet()
    fleet.load_all()
    agents = []
    for agent in fleet.agents.values():
        from dataclasses import asdict
        agents.append(asdict(agent))
    return {"agents": agents, "count": len(agents)}


@app.get("/api/portfolio")
async def get_portfolio() -> dict[str, Any]:
    from ginko.paper_trade import PaperPortfolio
    portfolio = PaperPortfolio()
    portfolio.load()
    snapshot = portfolio.get_snapshot()
    from dataclasses import asdict
    return asdict(snapshot)


@app.get("/api/brier")
async def get_brier() -> dict[str, Any]:
    from ginko.brier import build_dashboard
    dashboard = build_dashboard()
    from dataclasses import asdict
    return asdict(dashboard)


@app.get("/api/attribution")
async def get_attribution() -> dict[str, Any]:
    from ginko.attribution import load_trades, compute_attribution, get_attribution_api_data
    trades = load_trades()
    report = compute_attribution(trades)
    return get_attribution_api_data(report)


@app.get("/api/regime")
async def get_regime() -> dict[str, Any]:
    from ginko.regime import load_regime_history
    history = load_regime_history()
    if not history:
        return {"regime": "unknown", "history": []}
    from dataclasses import asdict
    latest = history[-1]
    return {
        "current": asdict(latest),
        "history_count": len(history),
        "recent": [asdict(h) for h in history[-10:]],
    }


async def _run_cycle() -> dict[str, Any]:
    global _cycle_running
    _cycle_running = True
    try:
        from ginko.orchestrator import action_full_cycle
        result = await action_full_cycle()
        return result
    finally:
        _cycle_running = False


@app.post("/api/cycle")
async def trigger_cycle(background_tasks: BackgroundTasks) -> dict[str, Any]:
    global _cycle_running
    if _cycle_running:
        return JSONResponse(
            status_code=409,
            content={"status": "busy", "message": "A cycle is already running"},
        )
    background_tasks.add_task(_run_cycle)
    return {"status": "started", "message": "Full cycle triggered in background"}


@app.get("/api/cycle/status")
async def cycle_status() -> dict[str, Any]:
    return {"running": _cycle_running}

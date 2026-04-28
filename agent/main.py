import os
from contextlib import asynccontextmanager

import structlog
import uvicorn
from fastapi import FastAPI, HTTPException, Request

from agent.config import load_config
from agent.triage import TriageEngine

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    cfg = load_config()
    app.state.engine = TriageEngine(cfg)
    log.info("warden_started", port=cfg.webhook_port)
    yield
    log.info("warden_stopped")


app = FastAPI(title="Warden", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/alert")
async def receive_alert(request: Request):
    payload = await request.json()
    # Alertmanager wraps alerts in a list; support both formats.
    alerts = payload.get("alerts", [payload])

    engine: TriageEngine = request.app.state.engine
    results = []
    for alert in alerts:
        try:
            decision = engine.process_alert(alert)
            results.append(decision)
        except Exception as exc:
            log.error("alert_processing_failed", error=str(exc))
            raise HTTPException(status_code=500, detail=str(exc))

    return {"processed": len(results), "results": results}


if __name__ == "__main__":
    port = int(os.environ.get("WARDEN_WEBHOOK_PORT", "8080"))
    uvicorn.run("agent.main:app", host="0.0.0.0", port=port, log_config=None)

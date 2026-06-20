import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from db import get_db, engine
from db_models import Base, Run, Asset, TractionMetric
from schemas import (
    NewRunRequest, RunResponse, AssetResponse,
    TractionMetricRequest, TractionMetricResponse, TractionDashboardResponse,
)
from utils import init_graph, create_run, get_run, get_assets, add_traction_metric, get_traction_dashboard
from langgraph.checkpoint.postgres import PostgresSaver

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)

DB_URI_GRAPH = os.getenv("DB_URI_GRAPH")

Base.metadata.create_all(bind=engine)

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

log = logging.getLogger("cofounder")


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting CoFounder API...")
    log.info(f"Connecting PostgresSaver checkpointer to graph DB...")
    checkpointer_cm = PostgresSaver.from_conn_string(DB_URI_GRAPH)
    checkpointer = checkpointer_cm.__enter__()
    checkpointer.setup()
    log.info("PostgresSaver tables created/verified")
    init_graph(checkpointer)
    log.info("CoFounder API ready — all systems go")
    yield
    log.info("Shutting down CoFounder API...")
    checkpointer_cm.__exit__(None, None, None)
    log.info("Checkpointer connection closed")


app = FastAPI(title="CoFounder API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


@app.post("/runs", response_model=RunResponse)
def start_run(req: NewRunRequest, db: Session = Depends(get_db)):
    log.info(f"[API] POST /runs — niche=\"{req.niche}\" audience=\"{req.target_audience}\"")
    run = create_run(req.niche, req.target_audience)
    log.info(f"[API] Run {run.id[:8]} returned with status={run.status}")
    return run


@app.get("/runs/{run_id}", response_model=RunResponse)
def poll_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@app.get("/runs/{run_id}/assets", response_model=AssetResponse)
def get_run_assets(run_id: str, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.run_id == run_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Assets not found for this run")
    return asset


@app.post("/runs/{run_id}/traction", response_model=TractionMetricResponse)
def log_traction(run_id: str, req: TractionMetricRequest, db: Session = Depends(get_db)):
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    metric = add_traction_metric(run_id, req.model_dump())
    return metric


@app.get("/runs/{run_id}/traction", response_model=TractionDashboardResponse)
def get_traction(run_id: str, db: Session = Depends(get_db)):
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    dashboard = get_traction_dashboard(run_id)
    return dashboard

from fastapi import APIRouter, HTTPException
from schemas import (
    NewRunRequest, RunResponse, AssetResponse,
    TractionMetricRequest, TractionMetricResponse, TractionDashboardResponse,
)
from utils import create_run, get_run, get_assets, add_traction_metric, get_traction_dashboard

router = APIRouter()


@router.post("/runs", response_model=RunResponse)
def start_run(req: NewRunRequest):
    run = create_run(req.niche, req.target_audience)
    return run


@router.get("/runs/{run_id}", response_model=RunResponse)
def poll_run(run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/runs/{run_id}/assets", response_model=AssetResponse)
def fetch_assets(run_id: str):
    assets = get_assets(run_id)
    if not assets:
        raise HTTPException(status_code=404, detail="Assets not found for this run")
    return assets


@router.post("/runs/{run_id}/traction", response_model=TractionMetricResponse)
def log_traction(run_id: str, req: TractionMetricRequest):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    metric = add_traction_metric(run_id, req.model_dump())
    return metric


@router.get("/runs/{run_id}/traction", response_model=TractionDashboardResponse)
def fetch_traction(run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return get_traction_dashboard(run_id)

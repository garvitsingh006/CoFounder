import time
import logging
from db import SessionLocal
from db_models import Run, Asset, TractionMetric
from models.business_agent import build_graph
import uuid

log = logging.getLogger("cofounder.agent")

graph = None


def init_graph(checkpointer):
    global graph
    log.info("Initializing LangGraph with PostgresSaver checkpointer...")
    graph = build_graph(checkpointer=checkpointer)
    log.info("Graph ready — all nodes compiled")


def create_run(niche: str, target_audience: str = None) -> Run:
    db = SessionLocal()
    try:
        run_id = str(uuid.uuid4())
        run = Run(id=run_id, niche=niche, target_audience=target_audience, status="running")
        db.add(run)
        db.commit()
        db.refresh(run)

        log.info("=" * 60)
        log.info(f"NEW RUN: {run_id}")
        log.info(f"  Niche: {niche}")
        log.info(f"  Target Audience: {target_audience or 'general consumers'}")
        log.info(f"  Thread ID: {run_id}")
        log.info("=" * 60)

        initial_state = {
            "niche": niche,
            "target_audience": target_audience or "general consumers",
            "market_data": "",
            "competitor_data": "",
            "ad_data": "",
            "opportunities": [],
            "selected_opportunity": None,
            "validation": None,
            "competitors": [],
            "landing_page": None,
            "ad_copy": None,
            "content_calendar": None,
            "traction": None,
            "current_node": "start",
            "error": None,
            "retry_count": 0,
        }

        langgraph_config = {"configurable": {"thread_id": run_id}}

        t_start = time.time()
        try:
            log.info(f"[RUN {run_id[:8]}] Invoking graph...")
            final_state = graph.invoke(initial_state, config=langgraph_config)
            total = time.time() - t_start

            asset = Asset(
                run_id=run_id,
                landing_page=final_state.get("landing_page"),
                ad_copy=final_state.get("ad_copy"),
                content_calendar=final_state.get("content_calendar"),
                competitor_report={"competitors": final_state.get("competitors", [])},
            )
            db.add(asset)

            run.status = "completed"
            run.current_node = "done"
            db.commit()
            db.refresh(run)

            log.info("=" * 60)
            log.info(f"RUN COMPLETE: {run_id[:8]} | Total time: {total:.1f}s")
            log.info("=" * 60)
            return run
        except Exception as e:
            total = time.time() - t_start
            log.error(f"RUN FAILED: {run_id[:8]} after {total:.1f}s | Error: {e}")
            run.status = "failed"
            run.error = str(e)
            run.current_node = final_state.get("current_node", "unknown") if 'final_state' in dir() else "unknown"
            db.commit()
            db.refresh(run)
            return run
    finally:
        db.close()


def get_run(run_id: str) -> Run | None:
    db = SessionLocal()
    try:
        return db.query(Run).filter(Run.id == run_id).first()
    finally:
        db.close()


def get_assets(run_id: str) -> Asset | None:
    db = SessionLocal()
    try:
        return db.query(Asset).filter(Asset.run_id == run_id).first()
    finally:
        db.close()


def add_traction_metric(run_id: str, data: dict) -> TractionMetric:
    db = SessionLocal()
    try:
        impressions = data.get("impressions", 0)
        clicks = data.get("clicks", 0)
        conversions = data.get("conversions", 0)

        metric = TractionMetric(
            run_id=run_id,
            source=data.get("source", "manual"),
            impressions=impressions,
            clicks=clicks,
            conversions=conversions,
            revenue=data.get("revenue", 0.0),
            notes=data.get("notes"),
            ctr=(clicks / impressions * 100) if impressions > 0 else 0.0,
            conversion_rate=(conversions / clicks * 100) if clicks > 0 else 0.0,
        )
        db.add(metric)
        db.commit()
        db.refresh(metric)
        return metric
    finally:
        db.close()


def get_traction_dashboard(run_id: str) -> dict:
    db = SessionLocal()
    try:
        metrics = db.query(TractionMetric).filter(TractionMetric.run_id == run_id).order_by(TractionMetric.recorded_at.desc()).all()

        total_impressions = sum(m.impressions for m in metrics)
        total_clicks = sum(m.clicks for m in metrics)
        total_conversions = sum(m.conversions for m in metrics)
        total_revenue = sum(m.revenue for m in metrics)

        summary = {
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_conversions": total_conversions,
            "total_revenue": total_revenue,
            "avg_ctr": (total_clicks / total_impressions * 100) if total_impressions > 0 else 0.0,
            "avg_conversion_rate": (total_conversions / total_clicks * 100) if total_clicks > 0 else 0.0,
        }

        return {"metrics": metrics, "summary": summary}
    finally:
        db.close()

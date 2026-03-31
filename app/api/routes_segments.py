from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.application.use_cases.segmentation_use_case import run_segmentation
from app.core.database import SessionLocal, get_db
from app.core.logger import log
from app.models.customer_segment import CustomerSegment
from app.schemas import segment as segment_schema

router = APIRouter()


def _run_segmentation_in_background(num_segments: int) -> None:
    """Opens its own session because the request session will already be closed."""
    log.info("Background: iniciando segmentação com {} clusters.", num_segments)
    db = SessionLocal()
    try:
        run_segmentation(db, num_segments=num_segments)
    except Exception as exc:
        log.error("Background: falha na segmentação — {}", exc)
    finally:
        db.close()


@router.post("/segments/run", status_code=202)
def run_segmentation_job(
    background_tasks: BackgroundTasks,
    num_segments: int = Query(default=4, ge=2, le=10, description="Número de segmentos (2–10)"),
) -> dict:
    """Triggers KMeans RFM customer segmentation as a background task."""
    background_tasks.add_task(_run_segmentation_in_background, num_segments)
    return {"message": f"Segmentação de clientes iniciada em background ({num_segments} segmentos)."}


@router.get("/segments/", response_model=List[segment_schema.Segment])
def list_segments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> list:
    return db.query(CustomerSegment).offset(skip).limit(limit).all()


@router.get("/segments/{segment_id}", response_model=segment_schema.Segment)
def get_segment(segment_id: int, db: Session = Depends(get_db)) -> CustomerSegment:
    segment = db.query(CustomerSegment).filter(CustomerSegment.id == segment_id).first()
    if segment is None:
        raise HTTPException(status_code=404, detail="Segmento não encontrado.")
    return segment

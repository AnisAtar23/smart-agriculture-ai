"""
Agronomist Review Workflow and Freshness Queue API (Phase T6)
Provides administrative and specialist endpoints to:
1. View pending management items with exact source quotes and page numbers.
2. Sign off / approve items (promoting from Tier B -> Tier A) or reject/edit them.
3. Export review queue to CSV.
4. Detect expired CIB&RC registers and produce 're-check due' reports.
"""

from typing import List, Literal, Optional
from datetime import datetime, timedelta
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.api.deps import get_db
from app.db.models.treatment_knowledge import ManagementItem, ChemicalRegistryRow, Problem, Source
from app.db.models.knowledge import Crop

router = APIRouter(prefix="/treatment-review", tags=["Treatment KB Review & Governance"])


class ReviewActionRequest(BaseModel):
    reviewer_name: str = Field(..., min_length=2, max_length=150, description="Agronomist or specialist full name")
    notes: Optional[str] = Field(None, max_length=500, description="Optional sign-off or rejection rationale")


class EditManagementItemRequest(BaseModel):
    reviewer_name: str = Field(..., min_length=2, max_length=150)
    text: str = Field(..., min_length=5)
    quote: str = Field(..., max_length=500, description="Exact short quote (<= 25 words)")
    page: Optional[int] = None
    notes: Optional[str] = None


@router.get("/queue", summary="List management items in review queue")
def list_review_queue(
    status_filter: Literal["needs_review", "approved", "rejected", "all"] = Query("needs_review"),
    crop_name: Optional[str] = None,
    item_type: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(ManagementItem).join(Problem).join(Crop)

    if status_filter != "all":
        query = query.filter(ManagementItem.review_status == status_filter)

    if crop_name:
        query = query.filter(Crop.name.ilike(f"%{crop_name}%"))

    if item_type:
        query = query.filter(ManagementItem.type == item_type)

    total_count = query.count()
    items = query.order_by(ManagementItem.created_at.desc()).offset(offset).limit(limit).all()

    result = []
    for it in items:
        result.append({
            "id": it.id,
            "crop": it.problem.crop.name if it.problem and it.problem.crop else "Unknown",
            "problem": it.problem.name_en if it.problem else "Unknown",
            "category": it.problem.category if it.problem else "Unknown",
            "type": it.type,
            "stage": it.stage,
            "text": it.text,
            "quote": it.quote,
            "page": it.page,
            "source_id": it.source_id,
            "review_status": it.review_status,
            "reviewed_by": it.reviewed_by,
            "reviewed_on": it.reviewed_on.isoformat() if it.reviewed_on else None,
            "valid_until": it.valid_until.isoformat() if it.valid_until else None,
            "evidence_tier": "A" if it.review_status == "approved" else "B",
        })

    return {
        "total": total_count,
        "offset": offset,
        "limit": limit,
        "items": result,
    }


@router.post("/{item_id}/approve", summary="Approve item (Promotes from Tier B to Tier A)")
def approve_item(
    item_id: int,
    payload: ReviewActionRequest,
    db: Session = Depends(get_db),
):
    item = db.query(ManagementItem).filter(ManagementItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"ManagementItem with id {item_id} not found.")

    item.review_status = "approved"
    item.reviewed_by = payload.reviewer_name
    item.reviewed_on = datetime.utcnow()
    # Approved items get 1-year agronomist validity
    item.valid_until = datetime.utcnow() + timedelta(days=365)
    db.commit()
    db.refresh(item)

    return {
        "status": "success",
        "message": f"Management item #{item.id} approved by {payload.reviewer_name}. Promoted to Tier A (Reviewed).",
        "id": item.id,
        "review_status": item.review_status,
        "evidence_tier": "A",
        "reviewed_by": item.reviewed_by,
        "reviewed_on": item.reviewed_on.isoformat(),
        "valid_until": item.valid_until.isoformat(),
    }


@router.post("/{item_id}/reject", summary="Reject an item from knowledge base")
def reject_item(
    item_id: int,
    payload: ReviewActionRequest,
    db: Session = Depends(get_db),
):
    item = db.query(ManagementItem).filter(ManagementItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"ManagementItem with id {item_id} not found.")

    item.review_status = "rejected"
    item.reviewed_by = payload.reviewer_name
    item.reviewed_on = datetime.utcnow()
    db.commit()

    return {
        "status": "success",
        "message": f"Management item #{item.id} rejected.",
        "id": item.id,
        "review_status": "rejected",
        "reviewed_by": item.reviewed_by,
    }


@router.post("/{item_id}/edit", summary="Edit management item text/quote and log reviewer")
def edit_item(
    item_id: int,
    payload: EditManagementItemRequest,
    db: Session = Depends(get_db),
):
    item = db.query(ManagementItem).filter(ManagementItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"ManagementItem with id {item_id} not found.")

    # Validate quote length constraint (max 25 words)
    words = payload.quote.strip().split()
    if len(words) > 25:
        raise HTTPException(
            status_code=400,
            detail=f"Quote exceeds maximum allowed 25 words ({len(words)} words provided)."
        )

    item.text = payload.text
    item.quote = payload.quote
    if payload.page is not None:
        item.page = payload.page
    item.reviewed_by = payload.reviewer_name
    item.reviewed_on = datetime.utcnow()
    item.review_status = "approved"  # Edited by reviewer directly promotes to Tier A
    item.valid_until = datetime.utcnow() + timedelta(days=365)

    db.commit()
    db.refresh(item)

    return {
        "status": "success",
        "message": f"Management item #{item.id} updated and signed off by {payload.reviewer_name}.",
        "id": item.id,
        "text": item.text,
        "quote": item.quote,
        "review_status": item.review_status,
        "evidence_tier": "A",
    }


@router.get("/export-csv", summary="Export review queue to CSV")
def export_review_queue_csv(
    status_filter: Literal["needs_review", "approved", "rejected", "all"] = Query("needs_review"),
    db: Session = Depends(get_db),
):
    query = db.query(ManagementItem).join(Problem).join(Crop)
    if status_filter != "all":
        query = query.filter(ManagementItem.review_status == status_filter)

    items = query.order_by(Crop.name.asc(), Problem.name_en.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Crop", "Problem", "Category", "Item Type", "Stage",
        "Advice Text", "Exact Quote", "Source ID", "Page",
        "Review Status", "Reviewed By", "Reviewed On", "Evidence Tier"
    ])

    for it in items:
        writer.writerow([
            it.id,
            it.problem.crop.name if it.problem and it.problem.crop else "",
            it.problem.name_en if it.problem else "",
            it.problem.category if it.problem else "",
            it.type,
            it.stage or "",
            it.text,
            it.quote,
            it.source_id,
            it.page or "",
            it.review_status,
            it.reviewed_by or "",
            it.reviewed_on.strftime("%Y-%m-%d %H:%M") if it.reviewed_on else "",
            "Tier A" if it.review_status == "approved" else "Tier B"
        ])

    csv_data = output.getvalue()
    filename = f"treatment_kb_review_queue_{status_filter}_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/expiry-report", summary="Check expiring and expired CIB&RC and management rows")
def expiry_report(
    days_threshold: int = Query(30, ge=1, le=180, description="Days to expiry threshold"),
    db: Session = Depends(get_db),
):
    now = datetime.utcnow()
    cutoff = now + timedelta(days=days_threshold)

    # 1. Expired or expiring chemical rows
    chem_rows = (
        db.query(ChemicalRegistryRow)
        .filter(ChemicalRegistryRow.valid_until.isnot(None))
        .filter(ChemicalRegistryRow.valid_until <= cutoff)
        .all()
    )

    # 2. Expired or expiring management items
    mgmt_rows = (
        db.query(ManagementItem)
        .filter(ManagementItem.valid_until.isnot(None))
        .filter(ManagementItem.valid_until <= cutoff)
        .all()
    )

    chem_expired = [r for r in chem_rows if r.valid_until <= now]
    chem_expiring_soon = [r for r in chem_rows if r.valid_until > now]

    return {
        "audit_timestamp": now.isoformat(),
        "days_threshold": days_threshold,
        "summary": {
            "chemical_rows_expired": len(chem_expired),
            "chemical_rows_expiring_soon": len(chem_expiring_soon),
            "management_items_expired": len([m for m in mgmt_rows if m.valid_until <= now]),
            "management_items_expiring_soon": len([m for m in mgmt_rows if m.valid_until > now]),
            "recheck_due_flag": len(chem_expired) > 0 or len(chem_expiring_soon) > 0,
        },
        "expired_chemicals_sample": [
            {
                "id": c.id,
                "crop": c.crop,
                "pest": c.target_pest,
                "chemical": c.active_ingredient,
                "valid_until": c.valid_until.strftime("%Y-%m-%d"),
                "status": "EXPIRED - Re-check due",
            }
            for c in chem_expired[:20]
        ]
    }

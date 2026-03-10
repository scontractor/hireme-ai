import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.agent.apply_agent import run_agent
from app.models.models import Application
from app.models.schemas import (
    ApplicationResponse,
    ApplicationListItem,
    ApplicationStatusUpdate,
    GenerateApplicationRequest,
)
from app.services.storage import StorageService

router = APIRouter()


def get_storage() -> StorageService:
    return StorageService()


@router.post("/generate")
async def generate_application(
    payload: GenerateApplicationRequest,
    db: AsyncSession = Depends(get_db),
    storage: StorageService = Depends(get_storage),
):
    """
    Run the ApplyAI agent for a job input.
    Streams Server-Sent Events (SSE) — event types:
      step | tool_call | tool_result | output | error
    """
    job = payload.job_input
    if not job.url and not job.raw_text:
        raise HTTPException(status_code=422, detail="Provide 'url' or 'raw_text'.")

    # Build the user message for the agent
    if job.url:
        user_msg = f"Please apply for this job: {job.url}"
    else:
        user_msg = f"Please apply for this job:\n\n{job.raw_text}"

    if payload.instructions:
        user_msg += f"\n\nAdditional instructions: {payload.instructions}"

    async def event_stream():
        async for event in run_agent(user_msg, db_session=db, storage=storage):
            yield f"data: {json.dumps(event)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",   # Disable nginx buffering
        },
    )


@router.get("", response_model=list[ApplicationListItem])
async def list_applications(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """List all applications, newest first."""
    result = await db.execute(
        select(Application).order_by(desc(Application.created_at)).offset(skip).limit(limit)
    )
    return result.scalars().all()


@router.get("/{application_id}", response_model=ApplicationResponse)
async def get_application(application_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Application).where(Application.id == application_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    return app


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
async def update_application_status(
    application_id: str,
    payload: ApplicationStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update the status of an application (e.g. submitted, interview, offer)."""
    valid_statuses = {"draft", "submitted", "interview", "rejected", "offer"}
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=422, detail=f"Status must be one of: {valid_statuses}")

    result = await db.execute(select(Application).where(Application.id == application_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")

    app.status = payload.status
    if payload.notes:
        app.notes = payload.notes
    await db.commit()
    await db.refresh(app)
    return app


@router.delete("/{application_id}", status_code=204)
async def delete_application(application_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Application).where(Application.id == application_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    await db.delete(app)
    await db.commit()

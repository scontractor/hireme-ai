from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.models import MasterCV
from app.models.schemas import MasterCVUpload, MasterCVResponse
from app.services.latex_compiler import compile_latex
from app.services.storage import StorageService

router = APIRouter()


def get_storage() -> StorageService:
    return StorageService()


@router.get("/master", response_model=MasterCVResponse)
async def get_master_cv(db: AsyncSession = Depends(get_db)):
    """Retrieve the current master CV."""
    result = await db.execute(select(MasterCV).order_by(desc(MasterCV.updated_at)).limit(1))
    cv = result.scalar_one_or_none()
    if not cv:
        raise HTTPException(status_code=404, detail="No master CV found. Upload one first.")
    return cv


@router.put("/master", response_model=MasterCVResponse)
async def upsert_master_cv(
    payload: MasterCVUpload,
    db: AsyncSession = Depends(get_db),
    storage: StorageService = Depends(get_storage),
):
    """Upload or replace the master CV (LaTeX source). Compiles and stores PDF."""
    # Compile to validate LaTeX
    pdf_bytes, error = await compile_latex(payload.latex_source)
    if error:
        raise HTTPException(status_code=422, detail=f"LaTeX compilation failed: {error}")

    # Upload PDF
    pdf_url = await storage.upload_pdf(pdf_bytes, "master_cv.pdf")

    # Check for existing master
    result = await db.execute(select(MasterCV).order_by(desc(MasterCV.updated_at)).limit(1))
    existing = result.scalar_one_or_none()

    if existing:
        existing.latex_source = payload.latex_source
        existing.pdf_url = pdf_url
        if payload.candidate_name:
            existing.candidate_name = payload.candidate_name
        await db.commit()
        await db.refresh(existing)
        return existing
    else:
        cv = MasterCV(
            latex_source=payload.latex_source,
            pdf_url=pdf_url,
            candidate_name=payload.candidate_name,
        )
        db.add(cv)
        await db.commit()
        await db.refresh(cv)
        return cv


@router.post("/master/compile", response_model=dict)
async def compile_master_cv(
    db: AsyncSession = Depends(get_db),
    storage: StorageService = Depends(get_storage),
):
    """Re-compile the stored master CV and refresh the PDF URL."""
    result = await db.execute(select(MasterCV).order_by(desc(MasterCV.updated_at)).limit(1))
    cv = result.scalar_one_or_none()
    if not cv:
        raise HTTPException(status_code=404, detail="No master CV found.")

    pdf_bytes, error = await compile_latex(cv.latex_source)
    if error:
        raise HTTPException(status_code=422, detail=f"Compilation failed: {error}")

    pdf_url = await storage.upload_pdf(pdf_bytes, "master_cv.pdf")
    cv.pdf_url = pdf_url
    await db.commit()

    return {"pdf_url": pdf_url}

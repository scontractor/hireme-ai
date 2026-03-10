from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agent.tools import fetch_job_description

router = APIRouter()


class FetchRequest(BaseModel):
    url: str


class FetchResponse(BaseModel):
    url: str
    text: str


@router.post("/fetch", response_model=FetchResponse)
async def fetch_job(payload: FetchRequest):
    """Fetch a job description from a URL (preview before running the agent)."""
    text = await fetch_job_description(payload.url)
    if text.startswith("ERROR:"):
        raise HTTPException(status_code=422, detail=text)
    return FetchResponse(url=payload.url, text=text)

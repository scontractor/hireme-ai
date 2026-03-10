from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl


# ── Master CV ─────────────────────────────────────────────────────────────────

class MasterCVUpload(BaseModel):
    latex_source: str
    candidate_name: Optional[str] = None


class MasterCVResponse(BaseModel):
    id: str
    latex_source: str
    pdf_url: Optional[str]
    candidate_name: Optional[str]
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Job Analysis ──────────────────────────────────────────────────────────────

class JobInput(BaseModel):
    """Either a URL or raw text — at least one must be provided."""
    url: Optional[str] = None
    raw_text: Optional[str] = None

    def validate_input(self):
        if not self.url and not self.raw_text:
            raise ValueError("Provide either 'url' or 'raw_text'.")


class JobAnalysis(BaseModel):
    role_title: str
    company: str
    seniority: str
    ats_keywords: list[str]
    hard_requirements: list[str]
    soft_requirements: list[str]
    success_metrics: list[str]
    company_tone: str
    company_summary: str
    recent_news: list[str]
    gap_analysis: list[dict]       # [{requirement, covered, evidence, severity}]
    narrative_hook: str
    cover_letter_strategy: str


# ── Application ───────────────────────────────────────────────────────────────

class GenerateApplicationRequest(BaseModel):
    job_input: JobInput
    instructions: Optional[str] = None   # Optional user overrides


class ApplicationResponse(BaseModel):
    id: str
    company: str
    role_title: str
    job_url: Optional[str]
    tailored_cv_latex: Optional[str]
    tailored_cv_pdf_url: Optional[str]
    cover_letter: Optional[str]
    ats_keywords_targeted: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ApplicationListItem(BaseModel):
    id: str
    company: str
    role_title: str
    status: str
    tailored_cv_pdf_url: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None


# ── Agent streaming ───────────────────────────────────────────────────────────

class AgentStreamEvent(BaseModel):
    event: str     # "step" | "tool_call" | "tool_result" | "output" | "error"
    step: Optional[str] = None
    data: Optional[str] = None

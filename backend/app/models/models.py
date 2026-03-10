import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MasterCV(Base):
    """The candidate's master CV — stored as LaTeX source."""

    __tablename__ = "master_cvs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    latex_source: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_url: Mapped[str | None] = mapped_column(String, nullable=True)
    candidate_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class Application(Base):
    """A job application — links to the generated CV and cover letter."""

    __tablename__ = "applications"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    company: Mapped[str] = mapped_column(String(255), nullable=False)
    role_title: Mapped[str] = mapped_column(String(255), nullable=False)
    job_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    job_description_raw: Mapped[str] = mapped_column(Text, nullable=False)

    # Agent analysis outputs (stored as JSON strings)
    analysis_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Generated outputs
    tailored_cv_latex: Mapped[str | None] = mapped_column(Text, nullable=True)
    tailored_cv_pdf_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    cover_letter: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Metadata
    ats_keywords_targeted: Mapped[str | None] = mapped_column(Text, nullable=True)  # comma-sep
    status: Mapped[str] = mapped_column(String(50), default="draft")  # draft | submitted | interview | rejected | offer
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

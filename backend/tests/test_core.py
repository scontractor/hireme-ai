"""
Basic backend tests — covers config loading, LaTeX compilation stub, and agent tools.
"""

import pytest
from unittest.mock import AsyncMock, patch


# ── Config ────────────────────────────────────────────────────────────────────

def test_settings_load():
    from app.core.config import get_settings
    settings = get_settings()
    assert settings.app_name == "ApplyAI"


# ── Tool: fetch_job_description ───────────────────────────────────────────────

@pytest.mark.asyncio
async def test_fetch_job_description_error_on_bad_url():
    from app.agent.tools import fetch_job_description
    result = await fetch_job_description("https://this-domain-definitely-does-not-exist.xyz/job")
    assert "ERROR" in result


@pytest.mark.asyncio
async def test_fetch_job_description_success():
    from app.agent.tools import fetch_job_description
    html = "<html><body><h1>Senior PM</h1><p>We are looking for a PM.</p></body></html>"

    with patch("httpx.AsyncClient") as mock_client:
        mock_response = AsyncMock()
        mock_response.text = html
        mock_response.raise_for_status = AsyncMock()
        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )
        result = await fetch_job_description("https://example.com/job")

    assert "Senior PM" in result
    assert "looking for a PM" in result


# ── LaTeX Compiler ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_compile_latex_missing_binary():
    from app.services.latex_compiler import compile_latex
    from app.core.config import get_settings

    settings = get_settings()
    original = settings.pdflatex_path

    # Point to a non-existent binary
    settings.__dict__["pdflatex_path"] = "/nonexistent/pdflatex"

    pdf, error = await compile_latex(r"\documentclass{article}\begin{document}Hi\end{document}")
    assert error is not None
    assert "not found" in error.lower() or "error" in error.lower()

    settings.__dict__["pdflatex_path"] = original


# ── Schemas ───────────────────────────────────────────────────────────────────

def test_job_input_validation():
    from app.models.schemas import JobInput
    from pydantic import ValidationError

    job = JobInput(url="https://example.com/job")
    assert job.url == "https://example.com/job"

    job2 = JobInput(raw_text="Senior PM role...")
    assert job2.raw_text == "Senior PM role..."


# ── Agent prompts ─────────────────────────────────────────────────────────────

def test_system_prompt_contains_guardrails():
    from app.agent.prompts import SYSTEM_PROMPT
    assert "FORBIDDEN" in SYSTEM_PROMPT
    assert "fabricat" in SYSTEM_PROMPT.lower()
    assert "ATS" in SYSTEM_PROMPT

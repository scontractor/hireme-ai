"""
Agent tools — each is both a definition (for Claude's tool spec) and an
async implementation that does the real work.
"""

import json
import httpx
from bs4 import BeautifulSoup

from app.core.config import get_settings
from app.services.latex_compiler import compile_latex
from app.services.storage import StorageService

settings = get_settings()

# ── Tool definitions (passed to Anthropic API) ────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "name": "fetch_job_description",
        "description": (
            "Fetch and parse the raw text of a job posting from a URL. "
            "Returns the cleaned plain-text content of the page."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full URL of the job posting.",
                }
            },
            "required": ["url"],
        },
    },
    {
        "name": "google_search",
        "description": (
            "Search the web using Google Custom Search. Use for company research, "
            "tone analysis, and finding recent news about the hiring company. "
            "Returns a list of result snippets with titles and URLs."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query string.",
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (1–10).",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_master_cv",
        "description": "Retrieve the candidate's master CV as a LaTeX string.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "compile_latex_to_pdf",
        "description": (
            "Compile a LaTeX string to PDF. Returns the public URL of the compiled PDF."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "latex_source": {
                    "type": "string",
                    "description": "The complete LaTeX source to compile.",
                },
                "filename": {
                    "type": "string",
                    "description": "Base filename for the PDF (no extension).",
                    "default": "output",
                },
            },
            "required": ["latex_source"],
        },
    },
    {
        "name": "store_application",
        "description": (
            "Persist the completed application (tailored CV LaTeX, PDF URL, cover letter) "
            "to the database. Returns the application ID."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string"},
                "role_title": {"type": "string"},
                "job_description_raw": {"type": "string"},
                "job_url": {"type": "string"},
                "tailored_cv_latex": {"type": "string"},
                "tailored_cv_pdf_url": {"type": "string"},
                "cover_letter": {"type": "string"},
                "ats_keywords_targeted": {
                    "type": "string",
                    "description": "Comma-separated list of ATS keywords targeted.",
                },
            },
            "required": [
                "company",
                "role_title",
                "job_description_raw",
                "tailored_cv_latex",
                "cover_letter",
            ],
        },
    },
]


# ── Tool implementations ──────────────────────────────────────────────────────

async def fetch_job_description(url: str) -> str:
    """Fetch and clean job description text from a URL."""
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            }
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")

        # Remove nav, footer, scripts, styles
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        # Collapse excessive blank lines
        lines = [line for line in text.splitlines() if line.strip()]
        return "\n".join(lines)[:15_000]   # cap at 15k chars

    except Exception as e:
        return f"ERROR: Could not fetch URL. {str(e)}. Ask the user to paste the job description directly."


async def google_search(query: str, num_results: int = 5) -> str:
    """
    Call Google Custom Search API.
    Requires GOOGLE_API_KEY and GOOGLE_CSE_ID in environment.
    """
    if not settings.google_api_key or settings.google_api_key == "YOUR_GOOGLE_API_KEY_HERE":
        return "Google Search is not configured. Set GOOGLE_API_KEY and GOOGLE_CSE_ID in .env."

    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": settings.google_api_key,
        "cx": settings.google_cse_id,
        "q": query,
        "num": min(num_results, 10),
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        results = []
        for item in data.get("items", []):
            results.append({
                "title": item.get("title"),
                "snippet": item.get("snippet"),
                "url": item.get("link"),
            })

        return json.dumps(results, indent=2)

    except Exception as e:
        return f"Search error: {str(e)}"


async def get_master_cv(db_session) -> str:
    """Retrieve the latest master CV LaTeX from the database."""
    from sqlalchemy import select, desc
    from app.models.models import MasterCV

    result = await db_session.execute(
        select(MasterCV).order_by(desc(MasterCV.updated_at)).limit(1)
    )
    cv = result.scalar_one_or_none()

    if not cv:
        return "ERROR: No master CV found. Please upload your master CV first at /cv."

    return cv.latex_source


async def compile_latex_to_pdf_tool(
    latex_source: str,
    filename: str = "output",
    storage: StorageService = None,
) -> str:
    """Compile LaTeX and upload PDF to storage. Returns PDF URL."""
    pdf_bytes, error = await compile_latex(latex_source)

    if error:
        return f"LaTeX compilation failed: {error}"

    if storage is None:
        return "Storage not available — PDF compilation succeeded but could not be saved."

    url = await storage.upload_pdf(pdf_bytes, f"{filename}.pdf")
    return url


async def execute_tool(
    tool_name: str,
    tool_input: dict,
    db_session=None,
    storage: StorageService = None,
) -> str:
    """Dispatch a tool call to the correct implementation."""

    if tool_name == "fetch_job_description":
        return await fetch_job_description(tool_input["url"])

    elif tool_name == "google_search":
        return await google_search(
            tool_input["query"],
            tool_input.get("num_results", 5),
        )

    elif tool_name == "get_master_cv":
        return await get_master_cv(db_session)

    elif tool_name == "compile_latex_to_pdf":
        return await compile_latex_to_pdf_tool(
            tool_input["latex_source"],
            tool_input.get("filename", "tailored_cv"),
            storage,
        )

    elif tool_name == "store_application":
        return await _store_application(tool_input, db_session)

    else:
        return f"Unknown tool: {tool_name}"


async def _store_application(data: dict, db_session) -> str:
    """Persist the application record."""
    from app.models.models import Application
    import uuid

    app = Application(
        id=str(uuid.uuid4()),
        company=data.get("company", ""),
        role_title=data.get("role_title", ""),
        job_description_raw=data.get("job_description_raw", ""),
        job_url=data.get("job_url"),
        tailored_cv_latex=data.get("tailored_cv_latex"),
        tailored_cv_pdf_url=data.get("tailored_cv_pdf_url"),
        cover_letter=data.get("cover_letter"),
        ats_keywords_targeted=data.get("ats_keywords_targeted"),
        status="draft",
    )
    db_session.add(app)
    await db_session.commit()
    await db_session.refresh(app)
    return app.id

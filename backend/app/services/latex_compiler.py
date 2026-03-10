"""
LaTeX → PDF compiler service.
Runs pdflatex in a temp directory and returns PDF bytes.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from app.core.config import get_settings

settings = get_settings()


async def compile_latex(latex_source: str) -> tuple[bytes | None, str | None]:
    """
    Compile a LaTeX string to PDF.

    Returns:
        (pdf_bytes, None)  on success
        (None, error_msg)  on failure
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        tex_file = tmp / "document.tex"
        tex_file.write_text(latex_source, encoding="utf-8")

        try:
            proc = await asyncio.create_subprocess_exec(
                settings.pdflatex_path,
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-output-directory", str(tmp),
                str(tex_file),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(tmp),
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=settings.latex_compile_timeout,
                )
            except asyncio.TimeoutError:
                proc.kill()
                return None, f"LaTeX compilation timed out after {settings.latex_compile_timeout}s"

            if proc.returncode != 0:
                log = (stdout + stderr).decode("utf-8", errors="replace")
                # Extract the first error line for a concise message
                error_line = next(
                    (l for l in log.splitlines() if l.startswith("!")), log[-500:]
                )
                return None, f"pdflatex error: {error_line}"

            # Run twice to resolve cross-references
            proc2 = await asyncio.create_subprocess_exec(
                settings.pdflatex_path,
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-output-directory", str(tmp),
                str(tex_file),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
                cwd=str(tmp),
            )
            await asyncio.wait_for(proc2.communicate(), timeout=settings.latex_compile_timeout)

            pdf_path = tmp / "document.pdf"
            if not pdf_path.exists():
                return None, "PDF not found after compilation."

            return pdf_path.read_bytes(), None

        except FileNotFoundError:
            return None, (
                f"pdflatex not found at '{settings.pdflatex_path}'. "
                "Ensure TeX Live is installed or the Docker image includes it."
            )

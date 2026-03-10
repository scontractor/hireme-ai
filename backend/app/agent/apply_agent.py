"""
ApplyAI Agent — agentic loop using Anthropic's tool use API.
Streams progress events via an async generator.
"""

import json
from typing import AsyncGenerator

import anthropic

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import TOOL_DEFINITIONS, execute_tool
from app.core.config import get_settings
from app.services.storage import StorageService

settings = get_settings()

MAX_ITERATIONS = 20   # Safety limit on the agentic loop


async def run_agent(
    user_message: str,
    db_session,
    storage: StorageService,
) -> AsyncGenerator[dict, None]:
    """
    Run the ApplyAI agent loop. Yields progress events as dicts:
      {"event": "step", "data": "..."}
      {"event": "tool_call", "data": "tool_name(args)"}
      {"event": "tool_result", "data": "..."}
      {"event": "output", "data": {"cv_latex": "...", "pdf_url": "...", "cover_letter": "..."}}
      {"event": "error", "data": "..."}
    """
    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    messages = [{"role": "user", "content": user_message}]
    iterations = 0

    yield {"event": "step", "data": "Agent started. Analysing job input…"}

    while iterations < MAX_ITERATIONS:
        iterations += 1

        try:
            response = await client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8192,
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFINITIONS,
                messages=messages,
            )
        except anthropic.APIError as e:
            yield {"event": "error", "data": f"Anthropic API error: {str(e)}"}
            return

        # Append assistant response to conversation history
        messages.append({"role": "assistant", "content": response.content})

        # Check stop reason
        if response.stop_reason == "end_turn":
            # Extract final text response
            final_text = _extract_text(response.content)
            yield {"event": "output", "data": _parse_final_output(final_text)}
            return

        if response.stop_reason != "tool_use":
            yield {"event": "error", "data": f"Unexpected stop_reason: {response.stop_reason}"}
            return

        # Process tool calls
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            tool_name = block.name
            tool_input = block.input

            yield {
                "event": "tool_call",
                "data": f"{tool_name}({json.dumps(tool_input, ensure_ascii=False)[:200]}…)",
            }

            try:
                result = await execute_tool(
                    tool_name=tool_name,
                    tool_input=tool_input,
                    db_session=db_session,
                    storage=storage,
                )
            except Exception as e:
                result = f"Tool execution error: {str(e)}"

            yield {
                "event": "tool_result",
                "data": str(result)[:500] + ("…" if len(str(result)) > 500 else ""),
            }

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": str(result),
            })

        # Feed tool results back into the conversation
        messages.append({"role": "user", "content": tool_results})

    yield {"event": "error", "data": "Agent exceeded maximum iterations. Please try again."}


def _extract_text(content: list) -> str:
    parts = []
    for block in content:
        if hasattr(block, "text"):
            parts.append(block.text)
    return "\n".join(parts)


def _parse_final_output(text: str) -> dict:
    """
    Extract structured outputs from the agent's final message.
    Looks for fenced code blocks and sections.
    """
    import re

    result = {
        "cv_latex": None,
        "pdf_url": None,
        "cover_letter": None,
        "summary": text,
    }

    # Extract LaTeX block
    latex_match = re.search(r"```latex\n(.*?)```", text, re.DOTALL)
    if latex_match:
        result["cv_latex"] = latex_match.group(1).strip()

    # Extract cover letter block
    cl_match = re.search(r"```(?:text|cover.letter)?\n(.*?)```", text, re.DOTALL)
    if cl_match:
        result["cover_letter"] = cl_match.group(1).strip()

    # Extract PDF URL (simple heuristic)
    url_match = re.search(r"https?://\S+\.pdf", text)
    if url_match:
        result["pdf_url"] = url_match.group(0)

    return result

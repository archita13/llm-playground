from dotenv import load_dotenv
load_dotenv()

import asyncio
import re
import anthropic
from pydantic import BaseModel
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class ServerAnalysis(BaseModel):
    root_cause: str
    severity: str
    suggested_fix: str
    estimated_fix_minutes: int


SYSTEM_PROMPT = """
You are a senior SRE. Analyze the incident and respond with
raw JSON only. No markdown. No code fences. No explanation.
Example output:
{"root_cause": "...", "severity": "low|medium|high|critical", "suggested_fix": "...", "estimated_fix_minutes": 15}
"""


def extract_json(text: str) -> str:
    """Strip markdown fences and extract raw JSON."""
    text = text.strip()
    # Remove ```json ... ``` or ``` ... ```
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


@retry(
    retry=retry_if_exception_type(
        (anthropic.RateLimitError, anthropic.APIConnectionError)
    ),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    stop=stop_after_attempt(3),
)
async def analyze_incident(description: str) -> ServerAnalysis:
    client = anthropic.AsyncAnthropic()
    msg = await client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": description}],
    )
    raw = extract_json(msg.content[0].text)
    print(f"Raw response: {raw}")   # temporary — lets you see exactly what came back
    return ServerAnalysis.model_validate_json(raw)


async def main():
    incident = (
        "Production DB at 100% CPU. Queries timing out after 30s. "
        "Started 14 mins ago after deploy of v2.3.1. "
        "Seeing N+1 query pattern in slow query log."
    )
    print("Analyzing incident...")
    result = await analyze_incident(incident)
    print(f"Root cause:  {result.root_cause}")
    print(f"Severity:    {result.severity}")
    print(f"Fix:         {result.suggested_fix}")
    print(f"ETA:         {result.estimated_fix_minutes} min")


asyncio.run(main())
import os
import json
import time
from typing import List, Optional
import requests
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel, Field

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "openai/gpt-oss-120b"

app = FastAPI(title="AI Code Evaluator API")


class CodeData(BaseModel):
    code: str
    language: str = "python"
    feedback_language: str = "en"


class CodeAnalysisResponse(BaseModel):
    language: str
    feedback_language: str
    execution_time_sec: float
    summary: str
    complexity: str
    improvements: List[str] = Field(default_factory=list)


def _parse_analysis(raw_text: str) -> tuple[str, str, list[str]]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 2:
            cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:]).strip()
    try:
        data = json.loads(cleaned)
        summary = str(data.get("summary") or "Code analyzed successfully.")
        complexity = str(data.get("complexity") or "Not specified.")
        raw_imps = data.get("improvements") or []
        if isinstance(raw_imps, list):
            improvements = [str(item).strip() for item in raw_imps if str(item).strip()]
        else:
            improvements = [str(raw_imps).strip()] if str(raw_imps).strip() else []
        return summary, complexity, improvements
    except Exception:
        return cleaned or "Code analyzed successfully.", "See review details.", []


@app.post("/analyze")
def analyze_code(data: CodeData):
    start_time = time.time()
    lang = (data.feedback_language or "en").strip() or "en"
    system_prompt = (
        "You are a senior code reviewer. Respond strictly in English unless explicitly instructed otherwise. "
        "Return ONLY valid JSON with keys: \"summary\" (string), \"complexity\" (string for time/space complexity), "
        "and \"improvements\" (list of concise improvement strings)."
    )
    user_prompt = (
        f"Review this {data.language} code (feedback_language={lang}):\n\n"
        f"```{data.language}\n{data.code}\n```"
    )
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }
    try:
        response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result_json = response.json()
        raw_feedback = result_json["choices"][0]["message"]["content"]
        summary, complexity, improvements = _parse_analysis(raw_feedback)
        elapsed = round(time.time() - start_time, 2)
        return CodeAnalysisResponse(
            language=data.language,
            feedback_language=lang,
            execution_time_sec=elapsed,
            summary=summary,
            complexity=complexity,
            improvements=improvements,
        )
    except requests.RequestException as e:
        return {"error": f"Groq API request failed: {str(e)}"}
    except (KeyError, IndexError, ValueError, TypeError) as e:
        return {"error": f"Unexpected response format from Groq API: {str(e)}"}

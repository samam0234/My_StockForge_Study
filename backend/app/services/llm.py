import json
import re

import httpx

from app.config import settings
from app.constants import SECTORS
from app.services.market import SECTOR_QUERY

SYSTEM_RULES = (
    "너는 StockForge의 학습용 해설가다. "
    "제공된 자료에 있는 내용만 말하고, 없으면 자료에 없다고 말한다. "
    "뉴스 제목이 묻는 종목과 직접 연결되지 않으면 관련성이 약하다고 말한다. "
    "매수, 매도, 담으라, 팔라처럼 주문을 지시하지 않는다. "
    "한국어로 여섯 문장을 넘기지 않는다."
)


class LocalModelError(Exception):
    def __init__(self, message: str, status_code: int = 503):
        super().__init__(message)
        self.status_code = status_code


def extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, count=1).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("JSON 객체가 없습니다.")
    payload = json.loads(cleaned[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError("JSON 객체가 아닙니다.")
    return payload


def normalize_sectors(values: object) -> list[str]:
    if not isinstance(values, list):
        return []
    found: list[str] = []
    aliases = {**SECTOR_QUERY, **{sector.lower(): sector for sector in SECTORS}}
    for value in values:
        text = str(value).strip()
        sector = aliases.get(text) or aliases.get(text.lower())
        if sector in SECTORS and sector not in found:
            found.append(sector)
    return found


def parse_search_plan(raw: str, fallback_query: str) -> dict[str, object]:
    try:
        payload = extract_json(raw)
    except (ValueError, json.JSONDecodeError):
        return {"query": fallback_query, "sectors": [], "reason": "모델 응답을 구조로 읽지 못해 문장 그대로 검색합니다."}
    query = str(payload.get("query") or "").strip() or fallback_query
    reason = str(payload.get("reason") or "").strip() or "말한 조건을 검색어와 섹터로 바꿨습니다."
    return {"query": query[:80], "sectors": normalize_sectors(payload.get("sectors")), "reason": reason}


def model_status() -> dict[str, object]:
    try:
        response = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3)
        response.raise_for_status()
        names = [item.get("name", "") for item in response.json().get("models", [])]
    except Exception as exc:
        raise LocalModelError("로컬 모델 서버에 연결하지 못했습니다. Ollama가 실행 중인지 확인하세요.") from exc
    available = any(name == settings.ollama_model or name.startswith(f"{settings.ollama_model}:") for name in names)
    if not available:
        raise LocalModelError(f"로컬 모델 {settings.ollama_model}이 설치되어 있지 않습니다.")
    return {"model": settings.ollama_model, "available": True}


def complete(system: str, user: str, max_tokens: int = 500, json_mode: bool = False) -> str:
    model_status()
    body: dict = {
        "model": settings.ollama_model,
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "options": {"temperature": 0.2, "num_predict": max_tokens},
    }
    if json_mode:
        body["format"] = "json"
    try:
        response = httpx.post(f"{settings.ollama_base_url}/api/chat", json=body, timeout=180)
        response.raise_for_status()
        content = response.json().get("message", {}).get("content", "")
    except LocalModelError:
        raise
    except Exception as exc:
        raise LocalModelError("로컬 모델이 답을 만들지 못했습니다.") from exc
    text = str(content).strip()
    if not text:
        raise LocalModelError("로컬 모델이 빈 답을 반환했습니다.", 502)
    return text

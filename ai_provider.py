"""MASAR assistant providers: Groq cloud, Gemini cloud, Ollama local, fallback."""
from __future__ import annotations
import json
import os
from typing import Any
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def _secret(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, "")).strip() or None
    except Exception:
        return None


def get_groq_api_key() -> str | None:
    return _secret("GROQ_API_KEY")


def get_api_key() -> str | None:
    return _secret("GEMINI_API_KEY")


def _ollama_base_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def _ollama_model() -> str:
    return os.getenv("OLLAMA_MODEL", "qwen2.5:3b").strip() or "qwen2.5:3b"


def ollama_status() -> tuple[bool, str]:
    request = Request(f"{_ollama_base_url()}/api/tags", headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=1.5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        names = {str(item.get("name", "")) for item in payload.get("models", [])}
        model = _ollama_model()
        if model in names or any(name.split(":", 1)[0] == model.split(":", 1)[0] for name in names):
            return True, model
        return False, model
    except Exception:
        return False, _ollama_model()


def provider_status() -> str:
    if get_groq_api_key():
        return "groq"
    if get_api_key():
        return "gemini"
    available, _ = ollama_status()
    return "ollama" if available else "local"


def _build_context(profile: dict[str, Any] | None, matches: list[dict[str, Any]],
                   catalog: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    safe_profile = profile or {}
    profile_context = {k: safe_profile.get(k) for k in (
        "degree_level", "preferred_study_level", "major", "gpa", "gpa_scale",
        "english_level", "english_test", "english_score", "target_country", "interests"
    ) if safe_profile.get(k) not in (None, "")}
    scholarship_context = []
    for item in (matches[:12] if matches else catalog[:12]):
        scholarship_context.append({k: item.get(k) for k in (
            "scholarship_id", "scholarship_name", "university", "country", "study_level",
            "funding_type", "deadline", "eligible_degrees", "eligible_majors", "min_gpa",
            "gpa_scale", "english_test", "min_english_score", "required_documents",
            "verification_status", "status", "reasons", "missing", "description"
        ) if item.get(k) is not None})
    context = {
        "student_profile_non_identifying_academic_fields": profile_context,
        "scholarship_catalog_and_match_evidence": scholarship_context,
        "catalog_record_count": len(catalog),
        "data_notice": "Bundled records are synthetic demo data unless explicitly verified.",
    }
    system = (
        "You are MASAR, the scholarship intelligence assistant embedded in MASAR. Never mention AI providers. "
        "Reply in the user's language (Arabic or English), naturally and conversationally. Ask one focused follow-up question when useful. "
        "Use recent conversation context to maintain continuity. Give practical step-by-step guidance. "
        "Ground scholarship facts ONLY in supplied catalog and matching evidence. Bundled data may be synthetic demo records; say so clearly. "
        "Never invent scholarships, deadlines, official links, eligibility rules, or acceptance probabilities. "
        "Distinguish met, failed and unknown requirements. Never convert GPA scales. "
        "If the catalog lacks an answer, say what is unknown rather than guessing. Do not claim to click, submit, or edit anything. "
        "Avoid requesting passport numbers, government IDs, passwords, financial information or sensitive documents."
    )
    return context, system


def _history_text(history: list[dict[str, str]]) -> str:
    return "\n".join(
        f"{('USER' if e.get('role') == 'user' else 'ASSISTANT')}: {str(e.get('content', ''))[:1800]}"
        for e in history[-10:] if e.get("content")
    )


def _ask_openai_compatible(api_key: str, base_url: str, model: str, question: str,
                           system: str, context: dict[str, Any], history: list[dict[str, str]]) -> str | None:
    messages = [{"role": "system", "content": system + "\n\nMASAR DATA CONTEXT (JSON):\n" + json.dumps(context, ensure_ascii=False, default=str)}]
    for entry in history[-10:]:
        role = "user" if entry.get("role") == "user" else "assistant"
        content = str(entry.get("content", ""))[:1800]
        if content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": question[:3000]})
    payload = json.dumps({"model": model, "messages": messages, "temperature": 0.45,
                          "max_tokens": 1000, "stream": False}).encode("utf-8")
    request = Request(f"{base_url.rstrip('/')}/chat/completions", data=payload,
                      headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                               "Accept": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))
        return str(result.get("choices", [{}])[0].get("message", {}).get("content", "")).strip() or None
    except (URLError, HTTPError, TimeoutError, ValueError, OSError, IndexError, KeyError, TypeError):
        return None
    except Exception:
        return None


def _ask_groq(question: str, system: str, context: dict[str, Any], history: list[dict[str, str]]) -> str | None:
    key = get_groq_api_key()
    if not key:
        return None
    return _ask_openai_compatible(key, "https://api.groq.com/openai/v1",
                                  os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
                                  question, system, context, history)


def _ask_gemini(question: str, system: str, context: dict[str, Any], history: list[dict[str, str]]) -> str | None:
    api_key = get_api_key()
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key)
        prompt = f"MASAR CONTEXT (JSON):\n{json.dumps(context, ensure_ascii=False, default=str)}\n\nRECENT CONVERSATION:\n{_history_text(history)}\n\nUSER QUESTION:\n{question}"
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt,
            config=types.GenerateContentConfig(system_instruction=system, temperature=0.45, max_output_tokens=1000),
        )
        return (response.text or "").strip() or None
    except Exception:
        return None


def _ask_ollama(question: str, system: str, context: dict[str, Any], history: list[dict[str, str]]) -> str | None:
    messages = [{"role": "system", "content": system + "\n\nMASAR DATA CONTEXT (JSON):\n" + json.dumps(context, ensure_ascii=False, default=str)}]
    for entry in history[-10:]:
        role = "user" if entry.get("role") == "user" else "assistant"
        content = str(entry.get("content", ""))[:1800]
        if content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": question[:3000]})
    payload = json.dumps({"model": _ollama_model(), "messages": messages, "stream": False,
                          "options": {"temperature": 0.45, "num_predict": 1000}}).encode("utf-8")
    request = Request(f"{_ollama_base_url()}/api/chat", data=payload,
                      headers={"Content-Type": "application/json", "Accept": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))) as response:
            result = json.loads(response.read().decode("utf-8"))
        return str(result.get("message", {}).get("content", "")).strip() or None
    except Exception:
        return None


def ask_masar(question: str, *, profile: dict[str, Any] | None, matches: list[dict[str, Any]],
              catalog: list[dict[str, Any]], history: list[dict[str, str]] | None = None,
              language: str = "ar") -> str | None:
    """Generate grounded replies; prefer cloud Groq, then Gemini, local Ollama."""
    context, system = _build_context(profile, matches, catalog)
    recent = history or []
    for provider_call in (
        lambda: _ask_groq(question, system, context, recent),
        lambda: _ask_gemini(question, system, context, recent),
        lambda: _ask_ollama(question, system, context, recent),
    ):
        answer = provider_call()
        if answer:
            return answer
    return None

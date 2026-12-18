"""
3-Agent Pipeline for CivicLens AI (UN SDG 11: Sustainable Cities & Communities):
  1. Hazard Triage Agent   -> Classifies hazard, severity (1-10), safety risk, SDG 11 target.
  2. Municipal Routing Agent -> Maps to exact Indian civic authority, department & SLA.
  3. Citizen Action Agent  -> Drafts formal grievance email + escalation brief.
"""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import re
import time
from typing import Any
import httpx

from civic_data import HAZARD_CATEGORIES, MUNICIPAL_DIRECTORY, SAMPLE_SCENARIOS

STATIC_DIR = Path(__file__).resolve().parent / "static"


def _classify_deterministic(note: str, filename: str = "", sample_id: str = "") -> tuple[str, int, str]:
    """Deterministic fallback classifier for sample scenarios or offline mode."""
    if sample_id:
        for s in SAMPLE_SCENARIOS:
            if s["id"] == sample_id:
                cat = s["category"]
                info = HAZARD_CATEGORIES[cat]
                return cat, s["severity"], f"Detected {info['label']} from reported scene: {s['note']}"

    blob = f"{note} {filename}".lower()
    best_cat = "waste_dumping"
    best_hits = 0
    for cat, info in HAZARD_CATEGORIES.items():
        hits = sum(1 for kw in info["keywords"] if kw in blob)
        if hits > best_hits:
            best_hits = hits
            best_cat = cat

    info = HAZARD_CATEGORIES[best_cat]
    sev = info["default_severity"]
    if any(w in blob for w in ("urgent", "school", "hospital", "accident", "toxic", "children")):
        sev = min(10, sev + 1)
    summary = f"Classified as {info['label']} based on uploaded evidence and citizen description."
    return best_cat, sev, summary


def _parse_triage_response(raw: str) -> tuple[str, int, str]:
    """Parse JSON (or near-JSON) model output safely."""
    cleaned = raw.strip().strip("`").replace("json\n", "", 1).strip()
    try:
        parsed = json.loads(cleaned)
        cat = str(parsed.get("category", "waste_dumping"))
        sev = int(parsed.get("severity", 8))
        obs = str(parsed.get("observation", ""))
    except Exception:
        cat_m = re.search(r'"category"\s*:\s*"([^"]+)"', cleaned)
        sev_m = re.search(r'"severity"\s*:\s*(\d+)', cleaned)
        obs_m = re.search(r'"observation"\s*:\s*"?(.+?)"?\s*[,}]', cleaned, re.DOTALL)
        cat = cat_m.group(1) if cat_m else "waste_dumping"
        sev = int(sev_m.group(1)) if sev_m else 8
        obs = obs_m.group(1).strip() if obs_m else cleaned[:200]

    if cat not in HAZARD_CATEGORIES:
        cat = "waste_dumping"
    sev = max(1, min(10, sev))
    if not obs:
        obs = HAZARD_CATEGORIES[cat]["label"]
    return cat, sev, obs


async def _triage_with_vision_llm(
    image_bytes: bytes | None,
    mime_type: str,
    note: str,
    api_key: str | None,
) -> tuple[str, int, str, str] | None:
    """Optional multimodal Vision LLM triage (OpenRouter free-model fallback chain or OpenAI)."""
    or_key = (api_key or os.getenv("OPENROUTER_API_KEY", "")).strip()
    oai_key = os.getenv("OPENAI_API_KEY", "").strip()
    primary_model = os.getenv("LLM_MODEL", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free").strip()

    if not (or_key or oai_key):
        return None

    categories = ", ".join(HAZARD_CATEGORIES.keys())
    prompt = (
        f"Classify this urban civic hazard into exactly one category from [{categories}], "
        f"rate severity 1-10, and write a 1-sentence factual observation. "
        f"Citizen note: '{note or 'None'}'. "
        f'Respond strictly as valid JSON: {{"category":"...", "severity": 8, "observation": "..."}}'
    )

    content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        content.append({"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}})

    if or_key:
        candidates = []
        for m in [primary_model, "nvidia/nemotron-3.5-super-vl:free", "openrouter/free"]:
            if m and m not in candidates:
                candidates.append(m)
        async with httpx.AsyncClient(timeout=10.0) as client:
            for model_id in candidates:
                try:
                    r = await client.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers={"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"},
                        json={"model": model_id, "messages": [{"role": "user", "content": content}], "max_tokens": 700},
                    )
                    r.raise_for_status()
                    data = r.json()
                    raw = (data["choices"][0]["message"].get("content") or "").strip()
                    if not raw:
                        continue
                    cat, sev, obs = _parse_triage_response(raw)
                    used = data.get("model") or model_id
                    return cat, sev, obs, f"Vision LLM ({used})"
                except Exception:
                    continue
        return None

    if oai_key:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {oai_key}", "Content-Type": "application/json"},
                    json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": content}], "max_tokens": 300},
                )
                r.raise_for_status()
                raw = (r.json()["choices"][0]["message"].get("content") or "").strip()
                cat, sev, obs = _parse_triage_response(raw)
                return cat, sev, obs, "Vision LLM (gpt-4o-mini)"
        except Exception:
            return None

    return None


def route_to_municipality(city: str, category: str) -> dict[str, Any]:
    """Agent 2: Map hazard category + city to exact municipal department and SLA."""
    city_data = MUNICIPAL_DIRECTORY.get(city) or MUNICIPAL_DIRECTORY["Navi Mumbai"]
    dept, sla = city_data["departments"].get(category, ("General Grievance Cell", "48 Hours"))
    return {
        "city": city if city in MUNICIPAL_DIRECTORY else "Navi Mumbai",
        "authority": city_data["authority"],
        "department": dept,
        "sla": sla,
        "portal": city_data["portal"],
        "email": city_data["email"],
    }


def draft_citizen_complaint(
    triage: dict[str, Any],
    routing: dict[str, Any],
    location_detail: str,
    note: str,
) -> dict[str, str]:
    """Agent 3: Draft a formal, ready-to-send municipal grievance email."""
    loc = location_detail.strip() or f"{routing['city']} Municipal Limits"
    subject = f"Urgent Civic Grievance [{triage['sdg_target'].split('—')[0].strip()}]: {triage['category_label']} at {loc}"
    body = (
        f"To,\n"
        f"The Nodal Officer, {routing['department']},\n"
        f"{routing['authority']}\n\n"
        f"Subject: {subject}\n\n"
        f"Respected Sir/Madam,\n\n"
        f"I am writing to report a {triage['category_label'].lower()} issue at {loc} "
        f"(Assessed Severity: {triage['severity']}/10 — {triage['priority_label']}).\n\n"
        f"Observation: {triage['observation']}\n"
        f"{f'Additional Citizen Note: {note.strip()}' if note.strip() else ''}\n"
        f"Public Safety Risk: {triage['safety_risk']}\n\n"
        f"In alignment with {triage['sdg_target']}, I kindly request immediate inspection and "
        f"remediation within the standard SLA window ({routing['sla']}). Please share a grievance "
        f"tracking number upon registration.\n\n"
        f"Thank you,\n"
        f"Concerned Citizen ({routing['city']})"
    ).replace("\n\n\n", "\n\n")
    return {"subject": subject, "body": body}


async def run_civiclens_pipeline(
    city: str,
    location_detail: str = "",
    note: str = "",
    sample_id: str = "",
    image_bytes: bytes | None = None,
    filename: str = "",
    mime_type: str = "image/jpeg",
    api_key: str | None = None,
) -> dict[str, Any]:
    """Execute the 3-agent CivicLens AI pipeline and return structured output + trace."""
    trace: list[dict[str, Any]] = []

    # If a sample scenario is active and no custom file was uploaded, load its local image
    if image_bytes is None and sample_id:
        for s in SAMPLE_SCENARIOS:
            if s["id"] == sample_id and s.get("image_url"):
                rel = s["image_url"].lstrip("/").replace("static/", "", 1)
                sample_path = STATIC_DIR / rel
                if sample_path.exists():
                    image_bytes = sample_path.read_bytes()
                    mime_type = "image/jpeg"
                break

    # Agent 1: Hazard Triage
    t0 = time.perf_counter()
    vision_res = await _triage_with_vision_llm(image_bytes, mime_type, note, api_key)
    if vision_res:
        cat, sev, obs, mode = vision_res
    else:
        cat, sev, obs = _classify_deterministic(note, filename, sample_id)
        mode = "Deterministic Triage Mode"

    cat_info = HAZARD_CATEGORIES[cat]
    priority = "Critical" if sev >= 9 else "High" if sev >= 7 else "Moderate"
    triage = {
        "category": cat,
        "category_label": cat_info["label"],
        "severity": sev,
        "priority_label": priority,
        "sdg_target": cat_info["sdg_target"],
        "safety_risk": cat_info["safety_risk"],
        "observation": obs,
    }
    trace.append({
        "step": 1,
        "agent": "HazardTriageAgent",
        "output_summary": f"{cat_info['label']} · Severity {sev}/10 ({priority}) · {mode}",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
    })

    # Agent 2: Municipal Routing
    t0 = time.perf_counter()
    routing = route_to_municipality(city, cat)
    trace.append({
        "step": 2,
        "agent": "MunicipalRoutingAgent",
        "output_summary": f"{routing['authority']} → {routing['department']} (SLA: {routing['sla']})",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
    })

    # Agent 3: Citizen Action
    t0 = time.perf_counter()
    complaint = draft_citizen_complaint(triage, routing, location_detail, note)
    trace.append({
        "step": 3,
        "agent": "CitizenActionAgent",
        "output_summary": f"Drafted formal grievance ({len(complaint['body'])} chars) for {routing['email']}",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
    })

    return {
        "triage": triage,
        "routing": routing,
        "complaint": complaint,
        "mode": mode,
        "trace": trace,
    }

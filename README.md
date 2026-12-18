# CivicLens AI — Urban Hazard Triage & Municipal Action Agent

**Lenovo LEAP NextGen Scholar Program (AICTE × BharatCares) — AI & Generative AI Capstone Project**  
**UN Sustainable Development Goal:** **SDG 11 (Sustainable Cities & Communities)**

---

## 1. Problem Statement
Citizens encounter daily urban hazards—overflowing garbage, open waste burning, deep potholes, blocked storm drains, and broken streetlights—but rarely know **which exact municipal department** owns the issue, what the **SLA window** is, or how to write a formal grievance that gets acted on.

## 2. Project Objective
Build a fast, zero-clutter **3-Agent AI System** that converts any street hazard photo (or description) into an immediate, formally routed municipal grievance aligned with UN SDG 11 targets.

## 3. Solution Architecture
```text
Photo Upload / Scenario + City
   │
   ▼
1. HazardTriageAgent      ──► Classifies hazard, Severity (1–10), Safety Risk & UN SDG 11 Target
2. MunicipalRoutingAgent  ──► Maps to exact City Authority (NMMC / BMC / PMC / BBMP / MCD) & SLA
3. CitizenActionAgent     ──► Drafts formal Grievance Letter + 1-click Copy / Email / Portal Link
```

- Supports **Multimodal Vision LLM** (OpenRouter / OpenAI) when an API key is provided.
- Includes a **Deterministic Triage Mode** so demos and tests run reliably with zero external keys.

## 4. Quick Start

```bash
git clone https://github.com/CaptainSanskar4U/civiclens-ai.git
cd civiclens-ai
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:8000** in your browser.

### Run Automated Tests
```bash
pytest -v
```

## 5. Future Scope
- Automatic GPS EXIF extraction from uploaded mobile photos to pin exact ward boundaries.
- Multi-language grievance drafts (Marathi, Hindi, Kannada) alongside English.
- Live status tracking via municipal 311/grievance APIs.

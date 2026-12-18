"""
CivicLens AI — FastAPI Server (UN SDG 11: Sustainable Cities & Communities).
Includes 3-Agent Triage Pipeline + SQLite Grievance Tracker CRUD API.
"""

from __future__ import annotations

from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent_engine import run_civiclens_pipeline
from civic_data import MUNICIPAL_DIRECTORY, SAMPLE_SCENARIOS
from db import (
    create_grievance,
    delete_grievance,
    init_db,
    list_grievances,
    update_grievance_status,
)

load_dotenv()
init_db()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="CivicLens AI — UN SDG 11 Urban Hazard & Action Platform",
    version="2.0.0",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class GrievanceCreate(BaseModel):
    city: str = Field(min_length=1)
    location_detail: str = Field(min_length=1)
    category: str
    category_label: str
    severity: int = Field(ge=1, le=10)
    sdg_target: str
    authority: str
    department: str
    sla: str
    subject: str
    body: str


class StatusUpdate(BaseModel):
    status: str


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "sdg": "SDG 11 - Sustainable Cities & Communities"}


@app.get("/api/scenarios")
async def scenarios() -> dict:
    return {
        "cities": list(MUNICIPAL_DIRECTORY.keys()),
        "scenarios": SAMPLE_SCENARIOS,
    }


@app.post("/api/analyze-hazard")
async def analyze_hazard(
    city: str = Form(default="Navi Mumbai"),
    location_detail: str = Form(default=""),
    note: str = Form(default=""),
    sample_id: str = Form(default=""),
    api_key: str = Form(default=""),
    image: UploadFile | None = File(default=None),
) -> dict:
    if not city.strip():
        raise HTTPException(status_code=400, detail="City is required.")

    img_bytes: bytes | None = None
    filename = ""
    mime_type = "image/jpeg"
    if image is not None and image.filename:
        img_bytes = await image.read()
        if len(img_bytes) > 8 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image must be under 8 MB.")
        filename = image.filename
        mime_type = image.content_type or "image/jpeg"

    return await run_civiclens_pipeline(
        city=city.strip(),
        location_detail=location_detail,
        note=note,
        sample_id=sample_id,
        image_bytes=img_bytes,
        filename=filename,
        mime_type=mime_type,
        api_key=api_key.strip() or None,
    )


@app.get("/api/grievances")
async def get_grievances(city: str = "", status: str = "") -> dict:
    items = list_grievances(city=city, status=status)
    return {"items": items, "total": len(items)}


@app.post("/api/grievances")
async def post_grievance(payload: GrievanceCreate) -> dict:
    return create_grievance(payload.model_dump())


@app.patch("/api/grievances/{grievance_id}")
async def patch_grievance(grievance_id: int, payload: StatusUpdate) -> dict:
    try:
        updated = update_grievance_status(grievance_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not updated:
        raise HTTPException(status_code=404, detail="Grievance not found.")
    return updated


@app.delete("/api/grievances/{grievance_id}")
async def remove_grievance(grievance_id: int) -> dict:
    if not delete_grievance(grievance_id):
        raise HTTPException(status_code=404, detail="Grievance not found.")
    return {"deleted": True, "id": grievance_id}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)

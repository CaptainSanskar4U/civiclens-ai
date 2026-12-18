"""
SQLite persistence layer for CivicLens AI.
Stores submitted civic grievances, municipal routing, and live resolution status.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "civiclens.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS grievances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tracking_id TEXT UNIQUE NOT NULL,
                city TEXT NOT NULL,
                location_detail TEXT NOT NULL,
                category TEXT NOT NULL,
                category_label TEXT NOT NULL,
                severity INTEGER NOT NULL,
                sdg_target TEXT NOT NULL,
                authority TEXT NOT NULL,
                department TEXT NOT NULL,
                sla TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Reported',
                created_at TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM grievances").fetchone()[0]
        if count == 0:
            seed = [
                (
                    "CL-2026-1001",
                    "Navi Mumbai",
                    "Sector 4, Ghansoli Station Road",
                    "waste_dumping",
                    "Overflowing Garbage / Illegal Dumping",
                    8,
                    "UN SDG 11.6 — Urban Waste Management",
                    "Navi Mumbai Municipal Corporation (NMMC)",
                    "Solid Waste Management Department",
                    "24–48 Hours",
                    "Urgent Civic Grievance [UN SDG 11.6]: Overflowing Garbage at Sector 4, Ghansoli",
                    "Uncollected mixed waste overflowing onto footpath near bus stop for 3 days.",
                    "Dispatched",
                    "2026-12-18T09:15:00Z",
                ),
                (
                    "CL-2026-1002",
                    "Mumbai",
                    "Sion-Panvel Highway Service Lane",
                    "road_pothole",
                    "Severe Pothole / Road Damage",
                    8,
                    "UN SDG 11.2 — Safe Urban Transport",
                    "Brihanmumbai Municipal Corporation (BMC)",
                    "Roads & Traffic Department (MyBMC PotholeFix)",
                    "48 Hours",
                    "Urgent Civic Grievance [UN SDG 11.2]: Deep Pothole at Sion-Panvel Service Lane",
                    "Water-filled deep pothole causing two-wheeler skids during rush hour.",
                    "Reported",
                    "2026-12-18T10:30:00Z",
                ),
                (
                    "CL-2026-1003",
                    "Delhi",
                    "Okhla Industrial Phase II Boundary",
                    "open_burning",
                    "Open Waste / Plastic Burning",
                    9,
                    "UN SDG 11.6 & 13.2 — Urban Air Quality",
                    "Municipal Corporation of Delhi (MCD)",
                    "DPCC & MCD Anti-Burning Squad",
                    "6–12 Hours (Urgent)",
                    "Urgent Civic Grievance [UN SDG 11.6]: Open Plastic Burning at Okhla Phase II",
                    "Thick black smoke from open plastic waste burning near residential lane.",
                    "Resolved",
                    "2026-12-17T16:40:00Z",
                ),
            ]
            conn.executemany(
                """
                INSERT INTO grievances (
                    tracking_id, city, location_detail, category, category_label,
                    severity, sdg_target, authority, department, sla,
                    subject, body, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seed,
            )


def create_grievance(data: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with _connect() as conn:
        max_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM grievances").fetchone()[0]
        tracking_id = f"CL-2026-{1001 + max_id}"
        cur = conn.execute(
            """
            INSERT INTO grievances (
                tracking_id, city, location_detail, category, category_label,
                severity, sdg_target, authority, department, sla,
                subject, body, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Reported', ?)
            """,
            (
                tracking_id,
                data["city"],
                data["location_detail"],
                data["category"],
                data["category_label"],
                int(data["severity"]),
                data["sdg_target"],
                data["authority"],
                data["department"],
                data["sla"],
                data["subject"],
                data["body"],
                now,
            ),
        )
        row = conn.execute("SELECT * FROM grievances WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def list_grievances(city: str = "", status: str = "") -> list[dict[str, Any]]:
    query = "SELECT * FROM grievances WHERE 1=1"
    params: list[Any] = []
    if city:
        query += " AND city = ?"
        params.append(city)
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def update_grievance_status(grievance_id: int, status: str) -> dict[str, Any] | None:
    if status not in ("Reported", "Dispatched", "Resolved"):
        raise ValueError("Invalid status. Must be Reported, Dispatched, or Resolved.")
    with _connect() as conn:
        conn.execute("UPDATE grievances SET status = ? WHERE id = ?", (status, grievance_id))
        row = conn.execute("SELECT * FROM grievances WHERE id = ?", (grievance_id,)).fetchone()
        return dict(row) if row else None


def delete_grievance(grievance_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM grievances WHERE id = ?", (grievance_id,))
        return cur.rowcount > 0

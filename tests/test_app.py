from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_scenarios():
    res = client.get("/api/scenarios")
    assert res.status_code == 200
    data = res.json()
    assert "Navi Mumbai" in data["cities"]
    assert len(data["scenarios"]) >= 4


def test_analyze_sample_scenario():
    res = client.post(
        "/api/analyze-hazard",
        data={
            "city": "Navi Mumbai",
            "location_detail": "Sector 4, Ghansoli",
            "sample_id": "garbage_ghansoli",
        },
    )
    assert res.status_code == 200
    d = res.json()
    assert d["triage"]["category"] == "waste_dumping"
    assert d["triage"]["severity"] == 8
    assert "NMMC" in d["routing"]["authority"]
    assert "Sector 4, Ghansoli" in d["complaint"]["body"]
    assert len(d["trace"]) == 3


def test_analyze_uploaded_image_with_note():
    res = client.post(
        "/api/analyze-hazard",
        data={
            "city": "Delhi",
            "location_detail": "Okhla Phase II",
            "note": "Thick black smoke from open plastic burning near school",
        },
        files={"image": ("smoke.jpg", b"fake-jpeg-bytes", "image/jpeg")},
    )
    assert res.status_code == 200
    d = res.json()
    assert d["triage"]["category"] == "open_burning"
    assert d["triage"]["severity"] == 10
    assert "MCD" in d["routing"]["authority"]


def test_grievance_crud_and_status_flow():
    # Create
    res = client.post(
        "/api/grievances",
        json={
            "city": "Navi Mumbai",
            "location_detail": "Vashi Sector 17",
            "category": "road_pothole",
            "category_label": "Severe Pothole / Road Damage",
            "severity": 8,
            "sdg_target": "UN SDG 11.2 — Safe Urban Transport",
            "authority": "Navi Mumbai Municipal Corporation (NMMC)",
            "department": "Civil Engineering / Road Maintenance Dept",
            "sla": "48–72 Hours",
            "subject": "Test Pothole",
            "body": "Test body",
        },
    )
    assert res.status_code == 200
    created = res.json()
    gid = created["id"]
    assert created["status"] == "Reported"
    assert created["tracking_id"].startswith("CL-2026-")

    # Update status
    patch = client.patch(f"/api/grievances/{gid}", json={"status": "Dispatched"})
    assert patch.status_code == 200
    assert patch.json()["status"] == "Dispatched"

    # List filtered
    lst = client.get("/api/grievances?city=Navi+Mumbai&status=Dispatched")
    assert lst.status_code == 200
    assert any(x["id"] == gid for x in lst.json()["items"])

    # Delete cleanup
    dele = client.delete(f"/api/grievances/{gid}")
    assert dele.status_code == 200
    assert dele.json()["deleted"] is True

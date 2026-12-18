"""
Verified UN SDG 11 target mappings, Indian municipal routing directory,
and built-in sample scenarios for CivicLens AI.
"""

from __future__ import annotations

from typing import Any

HAZARD_CATEGORIES: dict[str, dict[str, Any]] = {
    "waste_dumping": {
        "label": "Overflowing Garbage / Illegal Dumping",
        "sdg_target": "UN SDG 11.6 — Urban Waste Management",
        "default_severity": 8,
        "safety_risk": "Vector-borne disease risk, leachate runoff, and blocked pedestrian access.",
        "keywords": ["garbage", "trash", "waste", "dump", "litter", "bin", "rubbish", "plastic"],
    },
    "open_burning": {
        "label": "Open Waste / Plastic Burning",
        "sdg_target": "UN SDG 11.6 & 13.2 — Urban Air Quality",
        "default_severity": 9,
        "safety_risk": "Acute toxic PM2.5/dioxin inhalation hazard for nearby residents and commuters.",
        "keywords": ["smoke", "fire", "burn", "burning", "fumes", "ash", "smog"],
    },
    "road_pothole": {
        "label": "Severe Pothole / Road Damage",
        "sdg_target": "UN SDG 11.2 — Safe Urban Transport",
        "default_severity": 8,
        "safety_risk": "High risk of two-wheeler skids, vehicular damage, and traffic bottlenecks.",
        "keywords": ["pothole", "road", "crater", "asphalt", "broken road", "tar", "pavement"],
    },
    "waterlogging": {
        "label": "Blocked Drain / Urban Waterlogging",
        "sdg_target": "UN SDG 11.5 — Urban Flood Resilience",
        "default_severity": 8,
        "safety_risk": "Stagnant water breeding grounds, electrical hazard, and commuter disruption.",
        "keywords": ["water", "flood", "drain", "sewage", "clog", "waterlogging", "puddle", "overflow"],
    },
    "broken_streetlight": {
        "label": "Non-Functional Streetlight / Dark Zone",
        "sdg_target": "UN SDG 11.7 — Safe & Inclusive Public Spaces",
        "default_severity": 7,
        "safety_risk": "Reduced nighttime visibility for pedestrians, women, and cyclists.",
        "keywords": ["light", "streetlight", "dark", "lamp", "pole", "outage"],
    },
}

MUNICIPAL_DIRECTORY: dict[str, dict[str, Any]] = {
    "Navi Mumbai": {
        "authority": "Navi Mumbai Municipal Corporation (NMMC)",
        "portal": "https://www.nmmc.gov.in/",
        "email": "grievance@nmmc.gov.in",
        "departments": {
            "waste_dumping": ("Solid Waste Management Department", "24–48 Hours"),
            "open_burning": ("Environment & Solid Waste Cell", "12–24 Hours (Urgent)"),
            "road_pothole": ("Civil Engineering / Road Maintenance Dept", "48–72 Hours"),
            "waterlogging": ("Stormwater & Drainage Engineering Dept", "24 Hours"),
            "broken_streetlight": ("Electrical / Street Lighting Dept", "48 Hours"),
        },
    },
    "Mumbai": {
        "authority": "Brihanmumbai Municipal Corporation (BMC)",
        "portal": "https://portal.mcgm.gov.in/",
        "email": "mcgm.grievance@mcgm.gov.in",
        "departments": {
            "waste_dumping": ("Solid Waste Management (SWM) Ward Office", "24–48 Hours"),
            "open_burning": ("Environment & SWM Enforcement Squad", "12–24 Hours (Urgent)"),
            "road_pothole": ("Roads & Traffic Department (MyBMC PotholeFix)", "48 Hours"),
            "waterlogging": ("Storm Water Drains (SWD) Department", "12–24 Hours"),
            "broken_streetlight": ("BEST / Mechanical & Electrical Dept", "48 Hours"),
        },
    },
    "Pune": {
        "authority": "Pune Municipal Corporation (PMC)",
        "portal": "https://pmc.gov.in/",
        "email": "pmc.care@punecorporation.org",
        "departments": {
            "waste_dumping": ("Solid Waste Management Dept (PMC Care)", "24–48 Hours"),
            "open_burning": ("Environment & Air Quality Cell", "12–24 Hours (Urgent)"),
            "road_pothole": ("Road Department (PMC)", "48–72 Hours"),
            "waterlogging": ("Drainage & Stormwater Dept", "24 Hours"),
            "broken_streetlight": ("Electrical Department", "48 Hours"),
        },
    },
    "Bengaluru": {
        "authority": "Bruhat Bengaluru Mahanagara Palike (BBMP)",
        "portal": "https://bbmp.gov.in/",
        "email": "comm@bbmp.gov.in",
        "departments": {
            "waste_dumping": ("BBMP Solid Waste Management (SWM)", "24–48 Hours"),
            "open_burning": ("BBMP Forest & Environment Cell", "12–24 Hours (Urgent)"),
            "road_pothole": ("Road Infrastructure & Major Roads Dept", "48–72 Hours"),
            "waterlogging": ("Storm Water Drain (SWD) Division", "24 Hours"),
            "broken_streetlight": ("BBMP Electrical Division", "48 Hours"),
        },
    },
    "Delhi": {
        "authority": "Municipal Corporation of Delhi (MCD)",
        "portal": "https://mcdonline.nic.in/",
        "email": "mcd-ithelpdesk@mcd.nic.in",
        "departments": {
            "waste_dumping": ("DEMS / Sanitation Department (MCD 311)", "24–48 Hours"),
            "open_burning": ("DPCC & MCD Anti-Burning Squad", "6–12 Hours (Urgent)"),
            "road_pothole": ("Engineering / PWD Road Maintenance", "48–72 Hours"),
            "waterlogging": ("Drainage & Flood Control Cell", "12–24 Hours"),
            "broken_streetlight": ("Electrical Maintenance Division", "48 Hours"),
        },
    },
}

SAMPLE_SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "garbage_ghansoli",
        "title": "Overflowing Waste Bin",
        "city": "Navi Mumbai",
        "location_detail": "Sector 4, Ghansoli Station Road, Navi Mumbai",
        "category": "waste_dumping",
        "note": "Uncollected mixed waste overflowing onto footpath near bus stop for 3 days.",
        "severity": 8,
        "image_url": "/static/samples/garbage_ghansoli.jpg",
    },
    {
        "id": "pothole_sion",
        "title": "Deep Road Crater",
        "city": "Mumbai",
        "location_detail": "Sion-Panvel Highway Service Lane, Mumbai",
        "category": "road_pothole",
        "note": "Water-filled deep pothole causing two-wheeler skids during evening rush hour.",
        "severity": 8,
        "image_url": "/static/samples/pothole_sion.jpg",
    },
    {
        "id": "burning_okhla",
        "title": "Open Plastic Burning",
        "city": "Delhi",
        "location_detail": "Okhla Industrial Phase II Boundary, New Delhi",
        "category": "open_burning",
        "note": "Thick black smoke from open plastic and packaging waste burning near residential lane.",
        "severity": 9,
        "image_url": "/static/samples/burning_okhla.jpg",
    },
    {
        "id": "drain_kothrud",
        "title": "Blocked Storm Drain",
        "city": "Pune",
        "location_detail": "Paud Road Junction, Kothrud, Pune",
        "category": "waterlogging",
        "note": "Clogged stormwater grate causing knee-deep waterlogging after light rain.",
        "severity": 8,
        "image_url": "/static/samples/drain_kothrud.jpg",
    },
]

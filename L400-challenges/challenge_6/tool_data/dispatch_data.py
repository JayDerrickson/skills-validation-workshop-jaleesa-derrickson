"""Alaska DOT&PF Field Dispatch & Equipment Tracking Database."""

from typing import Any

DISPATCH_UNITS_DB: dict[str, dict[str, Any]] = {
    "PLOW-ALPHA-1": {
        "call_sign": "Plow-Alpha-1",
        "station": "Palmer Maintenance Station",
        "region": "Mat-Su Valley / Glenn Highway",
        "equipment_type": "Tandem Axle Snowplow with Wing Blade & Salt/Sand Spreader",
        "crew_size": 2,
        "lead_operator": "Dale Vance",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "95%",
        "traction_gear": "Full heavy chains installed",
        "eta": "Immediate deployment ready",
    },
    "BLOWER-BRAVO-4": {
        "call_sign": "Blower-Bravo-4",
        "station": "Valdez DOT Maintenance Depot",
        "region": "Valdez / Thompson Pass",
        "equipment_type": "Kodiak High-Capacity Rotary Snow Blower (3000 tons/hr)",
        "crew_size": 2,
        "lead_operator": "Soren Lindqvist",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "88%",
        "traction_gear": "Articulated dual chains & severe cold kit",
        "eta": "Immediate deployment ready",
    },
    "AVALANCHE-TEAM-2": {
        "call_sign": "Avalanche-Team-2",
        "station": "Anchorage Staging (Bird Creek Satellite)",
        "region": "Turnagain Arm / Seward Highway",
        "equipment_type": "105mm Recoilless Rifle Artillery & Avalauncher Unit",
        "crew_size": 4,
        "lead_operator": "Erika Holm (Avalanche Forecaster)",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "90%",
        "traction_gear": "Tracked BV206 all-terrain carrier",
        "eta": "Immediate deployment ready",
    },
    "WRECKER-HEAVY-7": {
        "call_sign": "Wrecker-Heavy-7",
        "station": "Cantwell Maintenance Station",
        "region": "Mat-Su / Denali Corridor (Broad Pass)",
        "equipment_type": "50-Ton Heavy Recovery Rotator Wrecker & Winch Rig",
        "crew_size": 2,
        "lead_operator": "Markus O'Reilly",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "82%",
        "traction_gear": "Triple-rail studded traction chains",
        "eta": "Immediate deployment ready",
    },
    "GRADER-DELTA-3": {
        "call_sign": "Grader-Delta-3",
        "station": "Coldfoot Maintenance Station (MP 175)",
        "region": "Dalton Highway / Brooks Range",
        "equipment_type": "Cat 16M Motor Grader with V-Plow & Serrated Cutting Edges",
        "crew_size": 2,
        "lead_operator": "Chester Nukapigak",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "91%",
        "traction_gear": "Heavy-duty steel cleat tracks",
        "eta": "Immediate deployment ready",
    },
    "SANDER-ECHO-5": {
        "call_sign": "Sander-Echo-5",
        "station": "Soldotna Maintenance Station",
        "region": "Kenai Peninsula / Sterling Highway",
        "equipment_type": "High-Volume Winter Sanding & Magnesium Chloride De-icer",
        "crew_size": 2,
        "lead_operator": "Kenai Johnson",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "85%",
        "traction_gear": "Studded tire chain sets",
        "eta": "Immediate deployment ready",
    },
    "RESCUE-ARCTIC-1": {
        "call_sign": "Rescue-Arctic-1",
        "station": "Deadhorse Prudhoe Bay Ops Station",
        "region": "North Slope / Dalton Highway Corridor",
        "equipment_type": "Tracked Hagglunds BV206 Extreme Blizzard Evac & Medical Carrier",
        "crew_size": 3,
        "lead_operator": "Elena Morozov",
        "status": "AVAILABLE",
        "assigned_incident": None,
        "fuel_level": "96%",
        "traction_gear": "Full rubber tracks & Arctic cold-start block heaters",
        "eta": "Immediate deployment ready",
    },
}


def list_available_crews(equipment_type: str = "", region: str = "") -> dict[str, Any]:
    """Lists field response units and crews currently stationed in Alaska.

    Args:
        equipment_type: Optional filter by equipment category (e.g. 'plow', 'blower', 'avalanche', 'wrecker', 'grader', 'sander', 'rescue').
        region: Optional filter by Alaska corridor or region (e.g. 'Mat-Su', 'Valdez', 'Seward', 'Dalton', 'Kenai').

    Returns:
        A dictionary containing a list of matched field units with their current readiness, station, and equipment specs.
    """
    equipment_filter = equipment_type.strip().lower()
    region_filter = region.strip().lower()

    results = []
    for unit_id, info in DISPATCH_UNITS_DB.items():
        match_eq = not equipment_filter or (equipment_filter in info["equipment_type"].lower()) or (equipment_filter in unit_id.lower())
        match_reg = not region_filter or (region_filter in info["region"].lower()) or (region_filter in info["station"].lower())

        if match_eq and match_reg:
            results.append({
                "unit_id": unit_id,
                "call_sign": info["call_sign"],
                "station": info["station"],
                "region": info["region"],
                "equipment_type": info["equipment_type"],
                "lead_operator": info["lead_operator"],
                "status": info["status"],
                "fuel_level": info["fuel_level"],
                "traction_gear": info["traction_gear"],
                "current_eta": info["eta"],
            })

    return {
        "total_units_found": len(results),
        "filter_applied": {"equipment_type": equipment_type or "ALL", "region": region or "ALL"},
        "units": results,
    }


def get_crew_status(unit_id: str) -> dict[str, Any]:
    """Retrieves detailed status, equipment specs, and assignment details for a specific Alaska field dispatch unit.

    Args:
        unit_id: Unique unit identifier or call sign (e.g., 'PLOW-ALPHA-1', 'BLOWER-BRAVO-4', 'AVALANCHE-TEAM-2', 'WRECKER-HEAVY-7').

    Returns:
        A dictionary with the current status, assignment, fuel, and location of the unit.
    """
    normalized_id = unit_id.strip().upper()
    unit = DISPATCH_UNITS_DB.get(normalized_id)

    if not unit:
        # Search by partial match or callsign
        for k, v in DISPATCH_UNITS_DB.items():
            if normalized_id in k or normalized_id in v["call_sign"].upper():
                unit = v
                normalized_id = k
                break

    if not unit:
        return {
            "status": "NOT_FOUND",
            "message": f"Unit '{unit_id}' not found in Alaska DOT&PF dispatch database.",
            "available_units": list(DISPATCH_UNITS_DB.keys()),
        }

    return {
        "unit_id": normalized_id,
        **unit,
    }


def dispatch_crew(
    unit_id: str,
    incident_location: str,
    mission_objective: str,
    priority: str = "HIGH",
) -> dict[str, Any]:
    """Dispatches an Alaska DOT&PF crew or heavy machinery unit to a road storm incident or pass clearance.

    Args:
        unit_id: The ID of the unit to dispatch (e.g., 'PLOW-ALPHA-1', 'BLOWER-BRAVO-4', 'AVALANCHE-TEAM-2', 'WRECKER-HEAVY-7').
        incident_location: The specific Alaska location or highway milepost (e.g., 'Thompson Pass MP 25', 'Parks Highway MP 190 Broad Pass', 'Seward Highway MP 108 Bird Creek').
        mission_objective: Description of the task (e.g., 'Clear avalanche slide', 'Clear jackknifed semi and recover shoulder', 'Continuous rotary snow blowing').
        priority: Emergency priority level ('CRITICAL', 'HIGH', 'STANDARD'). Defaults to 'HIGH'.

    Returns:
        A dispatch authorization record containing ticket number, assigned unit, departure ETA, and route notes.
    """
    normalized_id = unit_id.strip().upper()
    unit = DISPATCH_UNITS_DB.get(normalized_id)

    if not unit:
        # Search by partial match
        for k, v in DISPATCH_UNITS_DB.items():
            if normalized_id in k or normalized_id in v["call_sign"].upper():
                unit = v
                normalized_id = k
                break

    if not unit:
        return {
            "dispatch_status": "FAILED",
            "error": f"Unit '{unit_id}' not found in dispatch database.",
            "available_units": [k for k, v in DISPATCH_UNITS_DB.items() if v["status"] == "AVAILABLE"],
        }

    # Generate dispatch ticket
    import random
    ticket_number = f"AK-DISPATCH-{random.randint(10400, 99999)}"

    # Update state
    unit["status"] = "DISPATCHED"
    unit["assigned_incident"] = {
        "ticket": ticket_number,
        "location": incident_location,
        "objective": mission_objective,
        "priority": priority,
    }
    unit["eta"] = "En route - Estimated travel time 25-45 minutes"

    return {
        "dispatch_status": "CONFIRMED",
        "ticket_number": ticket_number,
        "unit_id": normalized_id,
        "call_sign": unit["call_sign"],
        "assigned_station": unit["station"],
        "assigned_incident_location": incident_location,
        "mission_objective": mission_objective,
        "priority": priority,
        "operator_in_charge": unit["lead_operator"],
        "equipment": unit["equipment_type"],
        "traction_gear": unit["traction_gear"],
        "estimated_en_route_time": unit["eta"],
        "radio_channel": "AK-DOT-EMERGENCY-CH-4",
    }

"""Alaska DOT&PF Road Network & Closure Data."""

from typing import Any

ALASKA_ROAD_CONDITIONS_DB: dict[str, dict[str, Any]] = {
    "SEWARD HIGHWAY": {
        "route_number": "AK-1",
        "region": "Kenai Peninsula / Turnagain Arm",
        "status": "RESTRICTED",
        "hazard": "Active avalanche mitigation and rockfall between MP 104 and MP 112 (Indian to Bird Creek). Glare ice on roadway.",
        "passable_lanes": "Single lane with pilot car escort; expect 45-minute delays.",
        "tire_requirements": "Chains or traction tires required for all commercial and response vehicles.",
        "last_updated": "12 minutes ago",
        "recommended_detour": "No direct alternate highway south of Anchorage. Hold non-emergency response units at Anchorage staging.",
        "priority_level": "HIGH",
    },
    "PARKS HIGHWAY": {
        "route_number": "AK-3",
        "region": "Mat-Su / Denali Corridor",
        "status": "RESTRICTED",
        "hazard": "Severe ground blizzard and drifting snow between MP 180 and MP 210 (Broad Pass). Visibility under 100 feet.",
        "passable_lanes": "Both lanes open but severe whiteout conditions; snowplow convoy active.",
        "tire_requirements": "High-clearance 4WD/AWD with studded snow tires or chains recommended.",
        "last_updated": "8 minutes ago",
        "recommended_detour": "Avoid Broad Pass transit until morning DOT plow operations complete.",
        "priority_level": "HIGH",
    },
    "GLENN HIGHWAY": {
        "route_number": "AK-1",
        "region": "Mat-Su Valley / Palmer",
        "status": "OPEN",
        "hazard": "Slick packed snow and black ice near MP 42 to MP 60. Crosswinds gusting up to 45 mph through Matanuska River valley.",
        "passable_lanes": "All lanes open; reduced speed advisory 45 mph.",
        "tire_requirements": "Winter traction tires recommended.",
        "last_updated": "5 minutes ago",
        "recommended_detour": "None required. Maintain extreme caution on bridges and overpasses.",
        "priority_level": "MODERATE",
    },
    "RICHARDSON HIGHWAY": {
        "route_number": "AK-4",
        "region": "Valdez / Thompson Pass",
        "status": "CLOSED",
        "hazard": "Thompson Pass (MP 22 to MP 45) closed due to massive avalanche debris across both lanes and zero visibility.",
        "passable_lanes": "0 lanes open. Road blocked in both directions.",
        "tire_requirements": "Roadway closed to all traffic.",
        "last_updated": "20 minutes ago",
        "recommended_detour": "No detour available into Valdez by road. Coordinate critical supplies via marine or air charter if weather allows.",
        "priority_level": "CRITICAL",
    },
    "DALTON HIGHWAY": {
        "route_number": "AK-11",
        "region": "North Slope / Brooks Range",
        "status": "CLOSED",
        "hazard": "Atigun Pass (MP 244 to MP 250) closed due to blizzard, -45°F windchill, and jackknifed tractor-trailer on 12% grade.",
        "passable_lanes": "0 lanes open. Northbound and Southbound staging at Coldfoot.",
        "tire_requirements": "Commercial transport shutdown in effect.",
        "last_updated": "15 minutes ago",
        "recommended_detour": "Staging all Arctic logistics at MP 175 (Coldfoot). Awaiting heavy tow recovery and plow support.",
        "priority_level": "CRITICAL",
    },
    "STERLING HIGHWAY": {
        "route_number": "AK-1",
        "region": "Kenai Peninsula",
        "status": "OPEN",
        "hazard": "Compacted snow and freezing rain near Cooper Landing (MP 45 to MP 55). Sanding trucks active.",
        "passable_lanes": "All lanes open.",
        "tire_requirements": "Studded tires or traction tires advised.",
        "last_updated": "10 minutes ago",
        "recommended_detour": "None required.",
        "priority_level": "MODERATE",
    },
}


def get_road_status(route_name: str) -> dict[str, Any]:
    """Retrieves operational status, avalanche hazards, road closures, and detours for Alaska highways."""
    query = route_name.upper().strip()
    for highway, data in ALASKA_ROAD_CONDITIONS_DB.items():
        if query in highway or highway in query or query == data.get("route_number"):
            return {"highway": highway, **data}

    for highway, data in ALASKA_ROAD_CONDITIONS_DB.items():
        name_part = highway.split()[0]
        if name_part in query:
            return {"highway": highway, **data}

    return {
        "highway": route_name,
        "status": "STATUS UNKNOWN",
        "message": f"No active Alaska DOT&PF incident report found for '{route_name}'. General Alaska winter storm advisory applies.",
        "recommendation": "Check Alaska 511 system or contact Regional DOT Dispatch for remote route clearance.",
    }


def list_active_road_hazards(region: str = "") -> dict[str, Any]:
    """Lists all active Alaska highway closures, avalanche restrictions, and major hazards."""
    results = []
    filter_region = region.lower().strip() if region else None

    for highway, details in ALASKA_ROAD_CONDITIONS_DB.items():
        if filter_region and filter_region not in details["region"].lower():
            continue
        results.append({"highway": highway, **details})

    return {"total_incidents": len(results), "incidents": results}
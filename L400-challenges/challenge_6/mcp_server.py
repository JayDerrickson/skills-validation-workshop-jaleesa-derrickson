import sys
from typing import Any
from mcp.server.mcpserver import MCPServer

# Initialize MCP Server
server = MCPServer("alaska-storm-telemetry")

# Mock Live Backend Telemetry Databases
RWIS_STATIONS_DATA: dict[str, dict[str, Any]] = {
    "THOMPSON PASS": {
        "station_id": "RWIS-VALDEZ-04",
        "station_name": "Thompson Pass Summit (MP 26 Richardson Hwy)",
        "elevation_ft": 2805,
        "pavement_surface_temp_f": 11.2,
        "subsurface_temp_f": 18.4,
        "surface_condition": "SNOW_ICE_PACKED",
        "chemical_factor": "Trace residual brine",
        "friction_coefficient": 0.18,  # Below 0.30 indicates extreme slickness
        "freeze_point_f": 26.5,
        "ambient_temp_f": 7.8,
        "wind_speed_mph": 48.0,
        "wind_gust_mph": 66.0,
        "precipitation_type": "HEAVY_BLOWING_SNOW",
        "status": "ALERT_CRITICAL",
        "timestamp": "2 minutes ago",
    },
    "TURNAGAIN ARM": {
        "station_id": "RWIS-SEWARD-02",
        "station_name": "Bird Point / Turnagain Arm (MP 96 Seward Hwy)",
        "elevation_ft": 45,
        "pavement_surface_temp_f": 29.1,
        "subsurface_temp_f": 31.0,
        "surface_condition": "GLARE_ICE",
        "chemical_factor": "Diluted by sea spray and sleet",
        "friction_coefficient": 0.22,
        "freeze_point_f": 30.0,
        "ambient_temp_f": 28.5,
        "wind_speed_mph": 34.0,
        "wind_gust_mph": 52.0,
        "precipitation_type": "FREEZING_RAIN_SLEET",
        "status": "ALERT_RESTRICTED",
        "timestamp": "4 minutes ago",
    },
    "BROAD PASS": {
        "station_id": "RWIS-PARKS-08",
        "station_name": "Broad Pass Summit (MP 201 Parks Hwy)",
        "elevation_ft": 2360,
        "pavement_surface_temp_f": -4.2,
        "subsurface_temp_f": 8.0,
        "surface_condition": "DRY_COMPACTED_SNOW",
        "chemical_factor": "Dry sand applied",
        "friction_coefficient": 0.35,
        "freeze_point_f": 24.0,
        "ambient_temp_f": -8.0,
        "wind_speed_mph": 29.0,
        "wind_gust_mph": 44.0,
        "precipitation_type": "GROUND_BLIZZARD",
        "status": "CAUTION_WHITEOUT",
        "timestamp": "1 minute ago",
    },
    "ATIGUN PASS": {
        "station_id": "RWIS-DALTON-12",
        "station_name": "Atigun Pass Continental Divide (MP 244 Dalton Hwy)",
        "elevation_ft": 4739,
        "pavement_surface_temp_f": -22.5,
        "subsurface_temp_f": -15.0,
        "surface_condition": "GLARE_ICE_BERMS",
        "chemical_factor": "Chemicals ineffective (< 15F); aggregate sand only",
        "friction_coefficient": 0.16,
        "freeze_point_f": 28.0,
        "ambient_temp_f": -28.0,
        "wind_speed_mph": 41.0,
        "wind_gust_mph": 58.0,
        "precipitation_type": "ARCTIC_DRIFTING_SNOW",
        "status": "ALERT_HAZARDOUS",
        "timestamp": "Just now",
    },
}

CCTV_CAMERAS_DATA: dict[str, dict[str, Any]] = {
    "THOMPSON PASS": {
        "camera_id": "CAM-RICH-26",
        "location": "Richardson Hwy MP 26 - Thompson Pass Runout",
        "camera_status": "ONLINE",
        "optical_visibility_ft": 80,
        "visual_condition": "Zero visibility whiteout; snow drift across both lanes exceeding 4 ft; heavy snow berms along guardrail.",
        "wiper_status": "LENS_HEATER_ACTIVE",
        "last_image_captured": "1 minute ago",
    },
    "TURNAGAIN ARM": {
        "camera_id": "CAM-SEW-104",
        "location": "Seward Hwy MP 104 - Indian to Bird Point",
        "camera_status": "ONLINE",
        "optical_visibility_ft": 450,
        "visual_condition": "Single lane open; DOT pilot car queue visible with 12 vehicles; slide chute debris cleared to shoulder.",
        "wiper_status": "CLEAR",
        "last_image_captured": "3 minutes ago",
    },
    "BROAD PASS": {
        "camera_id": "CAM-PARK-201",
        "location": "Parks Hwy MP 201 - Broad Pass Vista",
        "camera_status": "ONLINE",
        "optical_visibility_ft": 150,
        "visual_condition": "Severe ground drifting; plow plume visible in northbound lane; roadway centerline obscured.",
        "wiper_status": "CLEAR",
        "last_image_captured": "2 minutes ago",
    },
}

FLEET_AVL_DATA: dict[str, dict[str, Any]] = {
    "PLOW-ALPHA-1": {
        "call_sign": "Plow-Alpha-1",
        "current_gps": "61.5997° N, 149.1128° W (Glenn Hwy MP 44)",
        "speed_mph": 24,
        "blade_position": "DOWN (Active Plowing)",
        "wing_blade": "DEPLOYED_RIGHT",
        "spreader_active": True,
        "material_rate": "250 lbs/lane-mile (Pre-wet Salt & Sand)",
        "engine_coolant_temp_f": 192,
        "engine_hours": 1420,
        "heading": "NORTHEAST",
    },
    "BLOWER-BRAVO-4": {
        "call_sign": "Blower-Bravo-4",
        "current_gps": "61.1308° N, 146.3483° W (Valdez Staging MP 4)",
        "speed_mph": 0,
        "blade_position": "IDLE / WARMED_UP",
        "wing_blade": "N/A",
        "spreader_active": False,
        "material_rate": "N/A",
        "engine_coolant_temp_f": 185,
        "engine_hours": 2105,
        "heading": "STATIONARY",
    },
    "WRECKER-HEAVY-7": {
        "call_sign": "Wrecker-Heavy-7",
        "current_gps": "63.3853° N, 148.9511° W (Cantwell Station MP 210)",
        "speed_mph": 0,
        "blade_position": "STAGED",
        "wing_blade": "N/A",
        "spreader_active": False,
        "material_rate": "N/A",
        "engine_coolant_temp_f": 180,
        "engine_hours": 940,
        "heading": "STATIONARY",
    },
}

CAD_INCIDENTS_DATA: list[dict[str, Any]] = [
    {
        "incident_id": "CAD-AK-9921",
        "timestamp": "18 minutes ago",
        "highway": "Richardson Highway (AK-4)",
        "milepost": "MP 25.5",
        "type": "NATURAL_HAZARD_AVALANCHE",
        "severity": "CRITICAL",
        "reporting_agency": "Alaska State Troopers / Valdez Post",
        "description": "Massive slab avalanche released across both lanes. Snow depth 6-8 ft. No civilian vehicles trapped. Highway completely blocked.",
    },
    {
        "incident_id": "CAD-AK-9918",
        "timestamp": "32 minutes ago",
        "highway": "Parks Highway (AK-3)",
        "milepost": "MP 194.0",
        "type": "COMMERCIAL_VEHICLE_SLIDE_OFF",
        "severity": "HIGH",
        "reporting_agency": "Alaska State Troopers / Cantwell Post",
        "description": "Commercial tractor-trailer jackknifed on glare ice on southbound shoulder. Lane partially obstructed. Heavy wrecker requested.",
    },
]


# ===========================================================================
# MCP Server Tools
# ===========================================================================
@server.tool()
def get_rwis_telemetry(corridor_or_pass: str) -> dict[str, Any]:
    """Retrieves live Road Weather Information System (RWIS) environmental and pavement sensor data.

    Args:
        corridor_or_pass: Alaska mountain pass or highway corridor (e.g., 'Thompson Pass', 'Turnagain Arm', 'Broad Pass', 'Atigun Pass').

    Returns:
        Real-time sensor telemetry including pavement surface temp, freeze point, road condition, chemical friction coefficient, and wind gusts.
    """
    clean_query = corridor_or_pass.strip().upper()
    for key, data in RWIS_STATIONS_DATA.items():
        if key in clean_query or clean_query in key:
            return {"status": "SUCCESS", "telemetry": data}

    return {
        "status": "NOT_FOUND",
        "message": f"No active RWIS station matching '{corridor_or_pass}'.",
        "available_stations": list(RWIS_STATIONS_DATA.keys()),
    }


@server.tool()
def get_cctv_feed(corridor_or_pass: str) -> dict[str, Any]:
    """Retrieves live roadside CCTV optical camera feed data and visibility analysis from Alaska 511.

    Args:
        corridor_or_pass: Location or highway pass (e.g., 'Thompson Pass', 'Turnagain Arm', 'Broad Pass').

    Returns:
        Live camera snapshot description, optical visibility distance in feet, and lens heater status.
    """
    clean_query = corridor_or_pass.strip().upper()
    for key, data in CCTV_CAMERAS_DATA.items():
        if key in clean_query or clean_query in key:
            return {"status": "SUCCESS", "cctv": data}

    return {
        "status": "NOT_FOUND",
        "message": f"No CCTV camera matching '{corridor_or_pass}'.",
        "available_cameras": list(CCTV_CAMERAS_DATA.keys()),
    }


@server.tool()
def get_fleet_avl_telemetry(unit_callsign: str) -> dict[str, Any]:
    """Retrieves real-time GPS coordinates, vehicle speed, blade position, and spreader discharge rate from vehicle AVL modems.

    Args:
        unit_callsign: Unit ID or callsign (e.g., 'PLOW-ALPHA-1', 'BLOWER-BRAVO-4', 'WRECKER-HEAVY-7').

    Returns:
        Live telemetry record containing GPS location, blade status, spreader material output, and engine stats.
    """
    clean_id = unit_callsign.strip().upper()
    for key, data in FLEET_AVL_DATA.items():
        if clean_id in key or key in clean_id:
            return {"status": "SUCCESS", "unit_avl": data}

    return {
        "status": "NOT_FOUND",
        "message": f"No active AVL modem for unit '{unit_callsign}'.",
        "active_avl_units": list(FLEET_AVL_DATA.keys()),
    }


@server.tool()
def get_cad_active_incidents(highway_or_corridor: str = "") -> dict[str, Any]:
    """Queries live Computer-Aided Dispatch (CAD) emergency incident logs from Alaska State Troopers and 511.

    Args:
        highway_or_corridor: Optional filter for highway (e.g., 'Richardson', 'Parks', 'Seward', 'Dalton').

    Returns:
        List of active CAD emergency incidents with milepost, hazard type, and severity.
    """
    filter_val = highway_or_corridor.strip().lower()
    if not filter_val:
        return {"total_incidents": len(CAD_INCIDENTS_DATA), "incidents": CAD_INCIDENTS_DATA}

    matched = [
        inc for inc in CAD_INCIDENTS_DATA
        if filter_val in inc["highway"].lower() or filter_val in inc["description"].lower()
    ]
    return {
        "total_incidents": len(matched),
        "filter": highway_or_corridor,
        "incidents": matched,
    }


if __name__ == "__main__":
    # Runs the MCP Server over stdio
    server.run(transport="stdio")

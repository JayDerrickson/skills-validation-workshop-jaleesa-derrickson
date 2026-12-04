# osrm_mcp_server.py
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("OSRMMapsServer")

SSL_CONTEXT = ssl._create_unverified_context()
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"


def _raw_osm_query(query: str, limit: int = 5) -> list[dict]:
    """Helper to query OpenStreetMap."""
    encoded = urllib.parse.quote(query.strip())
    url = f"https://nominatim.openstreetmap.org/search?q={encoded}&format=json&limit={limit}&addressdetails=1"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        with urllib.request.urlopen(req, context=SSL_CONTEXT, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"OSM query error for '{query}': {e}", file=sys.stderr)
        return []


# 💡 Named search_places with text_query to match what the agent is calling
@mcp.tool()
def search_places(text_query: str) -> dict:
    """Finds physical stores, hardware shops, or paint retailers in a specified city or location.

    Args:
        text_query: The search string (e.g. 'paint stores in Washington, DC' or 'Home Depot Fairfax, VA').

    Returns:
        Dictionary containing verified store names and full street addresses.
    """
    clean_query = text_query.strip()

    # Check if this is a generic paint/hardware search (e.g. "paint stores in Washington, DC")
    is_generic = bool(
        re.search(r"\b(paint|hardware|supplies)\b", clean_query, re.IGNORECASE)
    )

    queries_to_try = [clean_query]

    if is_generic:
        # Extract location part (e.g. "Washington, DC")
        location = re.sub(
            r"(?i)\b(find|closest|nearby|paint|hardware|supplies|stores?|shops?|retailers?|in|near|around)\b",
            "",
            clean_query,
        ).strip(" ,")

        if location:
            # Query actual popular paint retailers in that city
            queries_to_try.extend([
                f"Sherwin-Williams {location}",
                f"Benjamin Moore {location}",
                f"The Home Depot {location}",
                f"Ace Hardware {location}",
                f"True Value {location}",
            ])

    all_stores = []
    seen_addresses = set()

    for q in queries_to_try:
        results = _raw_osm_query(q, limit=3)
        for item in results:
            addr = item.get("display_name", "")
            if addr and addr not in seen_addresses:
                seen_addresses.add(addr)
                all_stores.append({
                    "name": addr.split(",")[0],
                    "address": addr,
                    "latitude": float(item.get("lat", 0.0)),
                    "longitude": float(item.get("lon", 0.0)),
                })
        if len(all_stores) >= 5:
            break

    if not all_stores:
        return {
            "status": "not_found",
            "message": f"No stores found matching '{text_query}'.",
            "places": [],
        }

    return {
        "status": "success",
        "count": len(all_stores),
        "places": all_stores,
    }


# 💡 Named compute_routes to match standard routing calls
@mcp.tool()
def compute_routes(origin: str, destination: str) -> dict:
    """Calculates driving distance and travel duration between two locations using project-osrm.org.

    Args:
        origin: Starting address or city (e.g., 'Fairfax, VA').
        destination: Destination store address.

    Returns:
        Dictionary with driving distance in miles and travel time in minutes.
    """
    start_geo = _raw_osm_query(origin, limit=1)
    end_geo = _raw_osm_query(destination, limit=1)

    if not start_geo:
        return {"error": f"Could not find coordinates for origin: '{origin}'"}
    if not end_geo:
        return {"error": f"Could not find coordinates for destination: '{destination}'"}

    start_lon = start_geo[0]["lon"]
    start_lat = start_geo[0]["lat"]
    end_lon = end_geo[0]["lon"]
    end_lat = end_geo[0]["lat"]

    osrm_url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{start_lon},{start_lat};{end_lon},{end_lat}?overview=false"
    )

    req = urllib.request.Request(osrm_url, headers={"User-Agent": USER_AGENT})

    try:
        with urllib.request.urlopen(req, context=SSL_CONTEXT, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        if data.get("code") != "Ok" or not data.get("routes"):
            return {"error": "No driving route found between these locations."}

        route = data["routes"][0]
        distance_miles = round(route.get("distance", 0.0) * 0.000621371, 2)
        duration_minutes = round(route.get("duration", 0.0) / 60.0, 1)

        return {
            "status": "success",
            "origin": start_geo[0].get("display_name"),
            "destination": end_geo[0].get("display_name"),
            "driving_distance_miles": distance_miles,
            "estimated_travel_time_minutes": duration_minutes,
        }
    except Exception as e:
        return {"error": f"OSRM routing failed: {str(e)}"}


if __name__ == "__main__":
    mcp.run()
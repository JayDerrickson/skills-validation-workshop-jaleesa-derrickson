from mcp.server.fastmcp import FastMCP

# Initialize the MCP Server
mcp = FastMCP("CustomPaintingTools")

#Calculates paint quantity needed and estimated cost based on square footage 
@mcp.tool()
def calculate_paint_and_cost(room_area_sqft: float, price_per_gallon: float = 45.0) -> dict:
    """Calculates paint quantity needed and estimated cost based on square footage.

    Args:
        room_area_sqft: Total square footage of the room.
        price_per_gallon: Cost per gallon in USD (default is $45.00).

    Returns:
        Dictionary containing gallons needed, cans to buy, and total cost.
    """
    coverage_per_gallon = 380.0  # standard coverage
    exact_gallons = round(room_area_sqft / coverage_per_gallon, 2)
    cans_to_buy = max(1, int(-(-room_area_sqft // coverage_per_gallon)))  # ceiling division
    total_cost = round(cans_to_buy * price_per_gallon, 2)

    return {
        "room_area_sqft": room_area_sqft,
        "exact_gallons_needed": exact_gallons,
        "whole_cans_to_purchase": cans_to_buy,
        "estimated_cost_usd": total_cost,
    }
  
#Provides recommendations for rollers and brush types for painting    
@mcp.tool()
def recommend_roller_and_brush(surface_type: str, paint_gloss: str) -> dict:
    """Recommends the proper roller nap thickness, brush type, and technique.
    Args:
        surface_type: Type of surface, e.g. 'smooth', 'light_texture', or 'rough_stippled'.
        paint_gloss: Paint finish, e.g. 'flat', 'eggshell', 'semi_gloss', or 'high_gloss'.
    Returns:
        Dictionary with recommended roller nap, brush width, bristle type, and rolling pattern.
    """
    surface = surface_type.lower()
    gloss = paint_gloss.lower()
    # Determine roller nap based on Cloverdale specifications
    if "rough" in surface or "stipple" in surface:
        nap = "1/2 inch to 1-1/4 inch (15mm - 30mm)"
    elif "semi" in gloss or "high" in gloss:
        nap = "1/4 inch (5mm) for smooth finish and minimal texture"
    else:
        nap = "3/8 inch (10mm) for flat/eggshell on smooth surfaces"
    return {
        "surface_evaluated": surface_type,
        "paint_gloss": paint_gloss,
        "recommended_roller_nap": nap,
        "recommended_trim_brush": "2 inch to 2.5 inch (50mm-63mm) angled sash brush",
        "recommended_bristles": "Synthetic for latex/water-borne paint; Pure natural bristle for alkyd/oil paint",
        "recommended_technique": "Ceilings: 'W' pattern 3-foot square; Walls: 'M' pattern followed by backrolling in one direction",
    }
    
#Provides the estimated time it will take paint to dry and cure    
@mcp.tool()
def estimate_drying_and_cure_time(paint_type: str, number_of_coats: int = 2) -> dict:
    """Estimates drying times, wait interval between coats, and full cure times.
    Args:
        paint_type: 'latex' (water-based) or 'alkyd' (oil-based).
        number_of_coats: Number of coats being applied (typically 1 or 2).
    Returns:
        Dictionary with recoat wait time, cleanup instructions, and cure timeline.
    """
    ptype = paint_type.lower()
    if "alkyd" in ptype or "oil" in ptype:
        recoat_hours = 24
        cleanup = "Mineral spirits / paint thinner (store solvent away from radiators)"
        cure_days = 14
        notes = "Requires maximum ventilation. Allow overnight drying between coats."
    else:  # default to latex
        recoat_hours = 12
        cleanup = "Warm soapy water"
        cure_days = 30
        notes = "Dries quickly. Once cured for 30 days, surface is fully washable and durable."
    total_project_hours = (number_of_coats - 1) * recoat_hours
    return {
        "paint_type": paint_type,
        "coats": number_of_coats,
        "wait_between_coats_hours": recoat_hours,
        "minimum_time_before_final_coat_ready": f"{total_project_hours} hours minimum wait between coats",
        "full_cure_time_days": f"{cure_days} days before heavy scrubbing/washing",
        "cleanup_method": cleanup,
        "handling_notes": notes,
    }

if __name__ == "__main__":
    # Runs the MCP server communicating via stdio
    mcp.run()
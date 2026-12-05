import re
from typing import Any

# ===========================================================================
# Policy Documents Repository
# ===========================================================================
POLICY_DOCUMENTS: list[dict[str, Any]] = [
    {
        "policy_id": "AK-DOT-SOP-301",
        "title": "Winter Highway Maintenance & Level of Service (LOS) Priority Standards",
        "category": "Snow and Ice Control",
        "effective_date": "2024-10-15",
        "sections": [
            {
                "section_id": "301.1",
                "section_title": "Priority 1 Corridors (High Volume Arterials)",
                "content": (
                    "Priority 1 highways (Seward Hwy AK-1, Parks Hwy AK-3, Glenn Hwy AK-1, Richardson Hwy AK-4) "
                    "require continuous 24-hour maintenance during active winter storm events. Standard: Keep at least "
                    "one lane passable in each direction at all times. Plow convoys must cycle every 2 hours on mountain passes. "
                    "Chemical de-icer application (magnesium chloride / brine) is mandatory when pavement temperature is above 15°F (-9°C). "
                    "Below 15°F, sand with 5% salt mixture must be applied for traction."
                ),
            },
            {
                "section_id": "301.2",
                "section_title": "Priority 2 & 3 Corridors (Secondary Routes & Rural Connectors)",
                "content": (
                    "Priority 2 routes (Sterling Hwy AK-1, Tok Cut-Off AK-1) receive maintenance 16 hours daily (05:00 to 21:00). "
                    "Priority 3 routes (Dalton Hwy north of Coldfoot, local connector spurs) receive clearance only after Priority 1 and 2 "
                    "routes achieve acceptable traction benchmarks. Dalton Highway requires motor grader winging to prevent snowdrift berming."
                ),
            },
            {
                "section_id": "301.3",
                "section_title": "Rotary Snow Blower Deployment Criteria",
                "content": (
                    "High-capacity rotary snow blowers (Kodiak units) are deployed only when snowpack depth exceeds 36 inches, "
                    "when drift berms exceed tandem plow push capacity, or during avalanche debris clearance operations. "
                    "Rotary blowers must operate with a lead escort vehicle and safety strobe perimeter."
                ),
            },
        ],
    },
    {
        "policy_id": "AK-DOT-SOP-405",
        "title": "Avalanche Hazard Mitigation & Mountain Pass Highway Closure Protocol",
        "category": "Avalanche Safety & Roadway Closures",
        "effective_date": "2024-11-01",
        "sections": [
            {
                "section_id": "405.1",
                "section_title": "Mandatory Pass Closure Triggers",
                "content": (
                    "Mountain passes (including Thompson Pass, Atigun Pass, and Turnagain Arm corridors) must be CLOSED to all civilian traffic "
                    "immediately upon: (1) Avalanche Hazard Rating reaches 'HIGH' or 'EXTREME', (2) In-path slide accumulation covers roadway, "
                    "or (3) Sustained crosswinds exceed 55 mph with zero visibility (whiteout). Only designated DOT clearance crews and emergency "
                    "first responders with escort are permitted past closure checkpoints."
                ),
            },
            {
                "section_id": "405.2",
                "section_title": "Active Explosive Avalanche Mitigation Procedures",
                "content": (
                    "When active avalanche mitigation is initiated using 105mm recoilless artillery, Avalauncher compressed-gas delivery, or helicopter "
                    "bombing, a strict 2-mile exclusion buffer zone must be established. All maintenance personnel must withdraw to designated safe "
                    "shelter zones. The highway corridor must remain CLOSED for a minimum of 30 minutes following the final detonation to allow post-artillery "
                    "settling and geotechnical inspection before plow crews enter."
                ),
            },
            {
                "section_id": "405.3",
                "section_title": "Post-Avalanche Clearance Safety Protocols",
                "content": (
                    "Snowplow and rotary blower operators clearing avalanche debris must work in pairs. Each machine must be equipped with avalanche "
                    "beacons (transceivers) set to transmit mode, RECCO reflectors, and probe poles. Spotters must be stationed outside runout zones "
                    "with clear VHF line-of-sight communications."
                ),
            },
        ],
    },
    {
        "policy_id": "AK-DOT-SOP-510",
        "title": "Severe Arctic Weather, Wind Chill & Field Operator Safety Regulations",
        "category": "Personnel Safety & Occupational Health",
        "effective_date": "2024-09-15",
        "sections": [
            {
                "section_id": "510.1",
                "section_title": "Wind Chill Hazard Thresholds & Mandatory Operations Controls",
                "content": (
                    "Extreme Cold Working Limits:\n"
                    "- Wind Chill 0°F to -25°F: Standard winter operational gear required. Continuous monitoring of operator cab heaters.\n"
                    "- Wind Chill -26°F to -45°F: Mandatory two-person crew rule for all field equipment. Solo dispatches strictly prohibited. "
                    "Operators must check in via dispatch radio every 30 minutes.\n"
                    "- Wind Chill colder than -45°F: Non-essential maintenance suspended. Only life-safety emergency rescue and critical pass "
                    "clearing permitted. Outside cabin exposure strictly limited to 15-minute intervals."
                ),
            },
            {
                "section_id": "510.2",
                "section_title": "Survival Equipment & Arctic Survival Kits",
                "content": (
                    "Every DOT&PF response vehicle operating outside urban municipalities must carry: -40°F rated sleeping bags (2 per cab), "
                    "emergency camp stove, 72-hour Arctic calorie ration bricks, satellite emergency beacon (InReach or PLB), secondary VHF radio, "
                    "and thermal engine blankets with block heater generator cords."
                ),
            },
        ],
    },
    {
        "policy_id": "AK-DOT-SOP-220",
        "title": "Commercial Vehicle Traction, Tire Chain & Escort Regulations",
        "category": "Traffic Operations & Public Safety",
        "effective_date": "2024-10-01",
        "sections": [
            {
                "section_id": "220.1",
                "section_title": "Chain-Up Emergency Orders",
                "content": (
                    "When an emergency Chain Order is declared by the District Maintenance Superintendent, all commercial motor vehicles exceeding "
                    "10,000 lbs GVWR must mount steel traction chains on all drive axles before entering designated passes (Thompson Pass, Turnagain Arm, "
                    "Broad Pass, Atigun Pass). Failure to comply will result in vehicle impoundment and state citation under AS 28.35.155."
                ),
            },
            {
                "section_id": "220.2",
                "section_title": "Pilot Car Escort Operations",
                "content": (
                    "Pilot car operations are mandated when roadway is restricted to single-lane clearance with alternating traffic. Convoys must not "
                    "exceed 20 civilian vehicles per lead pilot car. A tail safety escort truck with rear-facing high-intensity arrow board is required "
                    "during blizzard or reduced visibility conditions."
                ),
            },
        ],
    },
    {
        "policy_id": "AK-DOT-SOP-115",
        "title": "Field Operator Duty Hours, Mandatory Rest & Fatigue Mitigation",
        "category": "Personnel & Workforce Logistics",
        "effective_date": "2024-10-01",
        "sections": [
            {
                "section_id": "115.1",
                "section_title": "Maximum Shift Limits During Emergency Storm Declaration",
                "content": (
                    "During an active Storm Emergency Declaration: Heavy equipment operators may not exceed 12 consecutive hours of behind-the-wheel "
                    "operating time. Total shift length including pre-trip inspection and maintenance must not exceed 16 hours. Operators must receive a "
                    "mandatory minimum of 8 consecutive hours of off-duty rest before redeployment. Relief crews must be mobilized when operations extend "
                    "beyond 24 continuous hours."
                ),
            },
        ],
    },
    {
        "policy_id": "AK-DOT-SOP-602",
        "title": "Inter-Agency Mutual Aid & National Guard Heavy Transport Coordination",
        "category": "Emergency Management & Mutual Aid",
        "effective_date": "2024-11-15",
        "sections": [
            {
                "section_id": "602.1",
                "section_title": "Escalation to Alaska State Emergency Operations Center (SEOC)",
                "content": (
                    "When regional equipment capacity falls below 60% due to breakdowns or when critical communities (e.g., Valdez, Whittier, Cordova) "
                    "are isolated for more than 48 hours, the ADS Command Center Director shall request State Emergency Operations Center (SEOC) activation. "
                    "This authorizes deployment of Alaska Army National Guard CH-47 Chinook heavy-lift helicopters and SUSV tracked snow vehicles."
                ),
            },
        ],
    },
]


# ===========================================================================
# RAG Retrieval Engine (BM25 / Keyword Scoring Pipeline)
# ===========================================================================
def _tokenize(text: str) -> list[str]:
    """Extract lowercase alphanumeric tokens."""
    return re.findall(r"\b[a-z0-9]+\b", text.lower())


def search_policy_documents(query: str, top_k: int = 3) -> dict[str, Any]:
    """Searches Alaska DOT&PF standard operating procedures and agency policy documents.

    Uses keyword similarity and relevance scoring across all policy documents and sections.

    Args:
        query: The search inquiry (e.g., 'avalanche closure rules', 'operator shift rest limits', 'wind chill threshold for two person crew', 'chain requirements for commercial trucks').
        top_k: Number of most relevant sections to retrieve (default is 3).

    Returns:
        A dictionary containing matched policy documents, section excerpts, citations, and relevance scores.
    """
    query_tokens = set(_tokenize(query))
    if not query_tokens:
        return {"total_matches": 0, "results": []}

    scored_sections = []

    for doc in POLICY_DOCUMENTS:
        doc_tokens = set(_tokenize(doc["title"] + " " + doc["category"]))
        for sec in doc["sections"]:
            sec_text = sec["section_title"] + " " + sec["content"]
            sec_tokens = _tokenize(sec_text)
            
            # Compute score based on token frequency and title overlap
            token_matches = [t for t in sec_tokens if t in query_tokens]
            doc_overlap = len(query_tokens.intersection(doc_tokens))
            
            if token_matches or doc_overlap > 0:
                raw_score = len(token_matches) + (doc_overlap * 2.5)
                # Boost if phrase or key terms match
                if any(phrase in sec_text.lower() for phrase in query.lower().split(" and ")):
                    raw_score += 3.0

                scored_sections.append({
                    "score": round(raw_score, 2),
                    "policy_id": doc["policy_id"],
                    "policy_title": doc["title"],
                    "category": doc["category"],
                    "section_id": sec["section_id"],
                    "section_title": sec["section_title"],
                    "content": sec["content"],
                })

    # Sort descending by score
    scored_sections.sort(key=lambda x: x["score"], reverse=True)
    top_results = scored_sections[:top_k]

    return {
        "query": query,
        "total_matches_found": len(scored_sections),
        "results_returned": len(top_results),
        "results": top_results,
    }


def get_policy_by_id(policy_id: str) -> dict[str, Any]:
    """Retrieves full text and sections of a specific Alaska DOT&PF policy by document ID.

    Args:
        policy_id: The SOP ID (e.g., 'AK-DOT-SOP-301', 'AK-DOT-SOP-405', 'AK-DOT-SOP-510', 'AK-DOT-SOP-220', 'AK-DOT-SOP-115', 'AK-DOT-SOP-602').

    Returns:
        Dictionary containing full policy text and all sub-sections.
    """
    clean_id = policy_id.strip().upper()
    for doc in POLICY_DOCUMENTS:
        if clean_id in doc["policy_id"] or doc["policy_id"] in clean_id:
            return {
                "status": "FOUND",
                "policy_id": doc["policy_id"],
                "title": doc["title"],
                "category": doc["category"],
                "effective_date": doc["effective_date"],
                "sections": doc["sections"],
            }

    return {
        "status": "NOT_FOUND",
        "message": f"Policy '{policy_id}' not found.",
        "available_policy_ids": [d["policy_id"] for d in POLICY_DOCUMENTS],
    }


def list_all_policies() -> dict[str, Any]:
    """Lists all available Alaska DOT&PF policy documents and standard operating procedures.

    Returns:
        Dictionary listing all SOP IDs, titles, categories, and section counts.
    """
    return {
        "total_policies": len(POLICY_DOCUMENTS),
        "policies": [
            {
                "policy_id": doc["policy_id"],
                "title": doc["title"],
                "category": doc["category"],
                "effective_date": doc["effective_date"],
                "section_count": len(doc["sections"]),
            }
            for doc in POLICY_DOCUMENTS
        ],
    }

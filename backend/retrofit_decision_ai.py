# Retrofit Decision AI Module
# Pattern-based retrofit recommendations from intelligence database
# Analyzes stored project data to generate smart recommendations

from typing import Dict, List, Any, Optional
from datetime import datetime, timezone


# Building archetype patterns for recommendation matching
ARCHETYPE_PATTERNS = {
    "victorian_solid": {
        "year_range": (1837, 1910),
        "wall_types": ["solid_brick_9inch", "solid_brick_13inch"],
        "typical_issues": ["high_heat_loss", "damp_issues", "thermal_bridges", "poor_airtightness"],
        "recommended_measures": ["internal_wall_insulation", "airtightness_improvement", "mvhr", "window_upgrade"],
        "avoid_measures": ["cavity_wall_insulation"],  # No cavity
        "expected_savings": (50, 65),
        "typical_cost_range": (30000, 55000),
        "payback_range": (12, 20)
    },
    "edwardian_solid": {
        "year_range": (1901, 1919),
        "wall_types": ["solid_brick_9inch", "solid_brick_13inch"],
        "typical_issues": ["high_heat_loss", "cold_rooms", "draughts"],
        "recommended_measures": ["internal_wall_insulation", "loft_insulation", "airtightness_improvement", "window_upgrade"],
        "avoid_measures": ["cavity_wall_insulation"],
        "expected_savings": (45, 60),
        "typical_cost_range": (25000, 50000),
        "payback_range": (12, 18)
    },
    "interwar_cavity": {
        "year_range": (1919, 1944),
        "wall_types": ["cavity_unfilled", "cavity_filled"],
        "typical_issues": ["unfilled_cavity", "poor_loft_insulation", "single_glazing"],
        "recommended_measures": ["cavity_wall_insulation", "loft_insulation", "window_upgrade", "boiler_upgrade"],
        "avoid_measures": [],
        "expected_savings": (35, 50),
        "typical_cost_range": (8000, 25000),
        "payback_range": (6, 12)
    },
    "postwar_1950s": {
        "year_range": (1945, 1964),
        "wall_types": ["cavity_unfilled", "cavity_filled", "concrete_block"],
        "typical_issues": ["unfilled_cavity", "cold_bridge_concrete", "single_glazing"],
        "recommended_measures": ["cavity_wall_insulation", "loft_insulation", "window_upgrade", "floor_insulation"],
        "avoid_measures": [],
        "expected_savings": (35, 50),
        "typical_cost_range": (10000, 30000),
        "payback_range": (8, 14)
    },
    "1960s_70s": {
        "year_range": (1965, 1979),
        "wall_types": ["cavity_unfilled", "cavity_filled", "system_build"],
        "typical_issues": ["unfilled_cavity", "poor_airtightness", "old_boiler"],
        "recommended_measures": ["cavity_wall_insulation", "loft_top_up", "airtightness_improvement", "boiler_upgrade"],
        "avoid_measures": [],
        "expected_savings": (30, 45),
        "typical_cost_range": (8000, 22000),
        "payback_range": (7, 12)
    },
    "1980s_90s": {
        "year_range": (1980, 1999),
        "wall_types": ["cavity_filled", "timber_frame"],
        "typical_issues": ["partial_insulation", "old_glazing", "inefficient_heating"],
        "recommended_measures": ["loft_top_up", "window_upgrade", "heat_pump", "smart_controls"],
        "avoid_measures": [],
        "expected_savings": (25, 40),
        "typical_cost_range": (12000, 35000),
        "payback_range": (8, 15)
    },
    "modern_2000s": {
        "year_range": (2000, 2012),
        "wall_types": ["cavity_filled", "timber_frame"],
        "typical_issues": ["suboptimal_controls", "ventilation_issues"],
        "recommended_measures": ["smart_controls", "heat_pump", "solar_pv"],
        "avoid_measures": [],
        "expected_savings": (15, 30),
        "typical_cost_range": (10000, 25000),
        "payback_range": (8, 14)
    }
}

# Climate zone adjustments
CLIMATE_ADJUSTMENTS = {
    "mild": {
        "savings_multiplier": 0.85,
        "cost_multiplier": 0.95,
        "priority_shift": ["solar_pv", "smart_controls"]
    },
    "moderate": {
        "savings_multiplier": 1.0,
        "cost_multiplier": 1.0,
        "priority_shift": []
    },
    "cold": {
        "savings_multiplier": 1.15,
        "cost_multiplier": 1.05,
        "priority_shift": ["wall_insulation", "triple_glazing"]
    },
    "very_cold": {
        "savings_multiplier": 1.25,
        "cost_multiplier": 1.10,
        "priority_shift": ["wall_insulation", "floor_insulation", "mvhr"]
    }
}

# Airtightness thresholds for recommendations
AIRTIGHTNESS_THRESHOLDS = {
    "excellent": (0, 3),
    "good": (3, 5),
    "average": (5, 10),
    "poor": (10, 15),
    "very_poor": (15, 100)
}

# Measure descriptions for output
MEASURE_DESCRIPTIONS = {
    "internal_wall_insulation": "Internal wall insulation (IWI)",
    "external_wall_insulation": "External wall insulation (EWI)",
    "cavity_wall_insulation": "Cavity wall insulation",
    "loft_insulation": "Loft insulation (300mm+)",
    "loft_top_up": "Loft insulation top-up",
    "floor_insulation": "Floor insulation",
    "window_upgrade": "Window upgrade (triple glazing)",
    "door_upgrade": "Door upgrade",
    "airtightness_improvement": "Airtightness improvement",
    "mvhr": "MVHR (Mechanical Ventilation with Heat Recovery)",
    "mev": "Mechanical extract ventilation",
    "heat_pump": "Air source heat pump",
    "boiler_upgrade": "High-efficiency boiler",
    "solar_pv": "Solar PV installation",
    "smart_controls": "Smart heating controls",
    "triple_glazing": "Triple glazing upgrade"
}


def identify_archetype(year_built: int, wall_type: str = None) -> str:
    """Identify building archetype from year and wall type"""
    for archetype_id, pattern in ARCHETYPE_PATTERNS.items():
        year_min, year_max = pattern["year_range"]
        if year_min <= year_built <= year_max:
            if wall_type and wall_type in pattern.get("wall_types", []):
                return archetype_id
            return archetype_id
    
    # Default based on year
    if year_built < 1919:
        return "victorian_solid"
    elif year_built < 1945:
        return "interwar_cavity"
    elif year_built < 1965:
        return "postwar_1950s"
    elif year_built < 1980:
        return "1960s_70s"
    elif year_built < 2000:
        return "1980s_90s"
    else:
        return "modern_2000s"


def get_airtightness_category(ach50: float) -> str:
    """Categorize airtightness level"""
    for category, (min_val, max_val) in AIRTIGHTNESS_THRESHOLDS.items():
        if min_val <= ach50 < max_val:
            return category
    return "very_poor"


def adjust_recommendations_for_airtightness(
    measures: List[str],
    ach50: float
) -> List[str]:
    """Adjust recommendations based on measured airtightness"""
    category = get_airtightness_category(ach50)
    
    if category in ["very_poor", "poor"]:
        # Prioritize airtightness work
        if "airtightness_improvement" not in measures:
            measures.insert(0, "airtightness_improvement")
        # MVHR only makes sense with good airtightness - add warning
        if "mvhr" in measures:
            # Keep MVHR but it should come after airtightness work
            measures.remove("mvhr")
            measures.append("mvhr")
    
    elif category in ["excellent", "good"]:
        # Good airtightness - MVHR is highly effective
        if "mvhr" not in measures and "mev" not in measures:
            measures.append("mvhr")
        # Remove basic airtightness if already excellent
        if category == "excellent" and "airtightness_improvement" in measures:
            measures.remove("airtightness_improvement")
    
    return measures


def generate_retrofit_recommendation(
    building_data: Dict[str, Any],
    climate_zone: str = "moderate",
    measured_ach50: float = None,
    existing_insulation: Dict[str, bool] = None,
    budget_constraint: float = None,
    intelligence_patterns: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate AI-powered retrofit recommendation based on building characteristics
    and patterns from the intelligence database.
    """
    
    year_built = building_data.get("year_built", 1970)
    wall_type = building_data.get("wall_type")
    floor_area = building_data.get("floor_area_m2", 100)
    
    # Identify archetype
    archetype_id = identify_archetype(year_built, wall_type)
    pattern = ARCHETYPE_PATTERNS.get(archetype_id, ARCHETYPE_PATTERNS["1960s_70s"])
    
    # Get base recommendations
    recommended_measures = list(pattern["recommended_measures"])
    avoid_measures = pattern.get("avoid_measures", [])
    
    # Adjust for existing insulation
    if existing_insulation:
        if existing_insulation.get("walls") and "cavity_wall_insulation" in recommended_measures:
            recommended_measures.remove("cavity_wall_insulation")
        if existing_insulation.get("loft") and "loft_insulation" in recommended_measures:
            recommended_measures.remove("loft_insulation")
            if "loft_top_up" not in recommended_measures:
                recommended_measures.append("loft_top_up")
    
    # Adjust for measured airtightness
    if measured_ach50:
        recommended_measures = adjust_recommendations_for_airtightness(
            recommended_measures, measured_ach50
        )
    
    # Apply climate adjustments
    climate_adj = CLIMATE_ADJUSTMENTS.get(climate_zone, CLIMATE_ADJUSTMENTS["moderate"])
    for priority_measure in climate_adj.get("priority_shift", []):
        if priority_measure in recommended_measures:
            recommended_measures.remove(priority_measure)
            recommended_measures.insert(0, priority_measure)
    
    # Calculate expected outcomes
    savings_min, savings_max = pattern["expected_savings"]
    savings_min = int(savings_min * climate_adj["savings_multiplier"])
    savings_max = int(savings_max * climate_adj["savings_multiplier"])
    
    cost_min, cost_max = pattern["typical_cost_range"]
    cost_min = int(cost_min * climate_adj["cost_multiplier"] * (floor_area / 100))
    cost_max = int(cost_max * climate_adj["cost_multiplier"] * (floor_area / 100))
    
    payback_min, payback_max = pattern["payback_range"]
    
    # Adjust for budget constraint
    if budget_constraint and budget_constraint < cost_min:
        # Filter to lower-cost measures only
        low_cost_measures = ["cavity_wall_insulation", "loft_insulation", "loft_top_up", 
                           "airtightness_improvement", "smart_controls", "boiler_upgrade"]
        recommended_measures = [m for m in recommended_measures if m in low_cost_measures]
        savings_max = min(savings_max, 40)  # Cap savings for budget option
        cost_max = budget_constraint
    
    # Learn from intelligence patterns if available
    pattern_insights = None
    if intelligence_patterns:
        pattern_insights = analyze_intelligence_patterns(
            intelligence_patterns, archetype_id, climate_zone
        )
        if pattern_insights:
            # Adjust based on successful patterns
            if pattern_insights.get("successful_measures"):
                for measure in pattern_insights["successful_measures"]:
                    if measure not in recommended_measures and measure not in avoid_measures:
                        recommended_measures.append(measure)
            
            # Update savings estimate if we have real data
            if pattern_insights.get("average_savings"):
                real_savings = pattern_insights["average_savings"]
                savings_min = int(real_savings * 0.85)
                savings_max = int(real_savings * 1.15)
    
    # Format output
    formatted_measures = []
    for measure in recommended_measures[:6]:  # Top 6 measures
        formatted_measures.append({
            "id": measure,
            "name": MEASURE_DESCRIPTIONS.get(measure, measure.replace("_", " ").title()),
            "priority": "high" if recommended_measures.index(measure) < 3 else "medium"
        })
    
    # Generate archetype description
    archetype_descriptions = {
        "victorian_solid": "Victorian solid-wall property",
        "edwardian_solid": "Edwardian solid-wall property",
        "interwar_cavity": "Inter-war cavity wall property",
        "postwar_1950s": "Post-war 1950s property",
        "1960s_70s": "1960s-70s property",
        "1980s_90s": "1980s-90s property",
        "modern_2000s": "Modern (2000s) property"
    }
    
    # Get climate zone description
    climate_descriptions = {
        "mild": "mild climate zone",
        "moderate": "moderate climate zone (UK typical)",
        "cold": "cold climate zone",
        "very_cold": "very cold climate zone"
    }
    
    return {
        "recommendation_id": f"REC-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        
        # Building classification
        "building_classification": {
            "archetype": archetype_id,
            "archetype_description": archetype_descriptions.get(archetype_id, "Property"),
            "year_built": year_built,
            "climate_zone": climate_zone,
            "climate_description": climate_descriptions.get(climate_zone, climate_zone),
            "floor_area_m2": floor_area
        },
        
        # Airtightness assessment
        "airtightness_assessment": {
            "measured_ach50": measured_ach50,
            "category": get_airtightness_category(measured_ach50) if measured_ach50 else None,
            "recommendation": get_airtightness_recommendation(measured_ach50) if measured_ach50 else None
        } if measured_ach50 else None,
        
        # Recommended package
        "recommended_package": {
            "measures": formatted_measures,
            "total_measures": len(formatted_measures),
            "avoid": [MEASURE_DESCRIPTIONS.get(m, m) for m in avoid_measures]
        },
        
        # Expected outcomes
        "expected_outcomes": {
            "energy_reduction_percent": {
                "min": savings_min,
                "max": savings_max,
                "display": f"{savings_min}-{savings_max}%"
            },
            "estimated_cost_range": {
                "min": cost_min,
                "max": cost_max,
                "currency": "GBP",
                "display": f"£{cost_min:,}-£{cost_max:,}"
            },
            "payback_estimate_years": {
                "min": payback_min,
                "max": payback_max,
                "display": f"{payback_min}-{payback_max} years"
            }
        },
        
        # Intelligence insights
        "intelligence_insights": pattern_insights,
        
        # Confidence level
        "confidence": {
            "level": "high" if measured_ach50 and intelligence_patterns else "medium" if measured_ach50 or intelligence_patterns else "low",
            "factors": get_confidence_factors(measured_ach50, intelligence_patterns, existing_insulation)
        },
        
        # Typical issues for this archetype
        "typical_issues": pattern.get("typical_issues", []),
        
        # Summary text for display
        "summary_text": generate_summary_text(
            archetype_descriptions.get(archetype_id, "Property"),
            climate_descriptions.get(climate_zone, climate_zone),
            formatted_measures,
            savings_min, savings_max,
            cost_min, cost_max,
            payback_min, payback_max
        )
    }


def get_airtightness_recommendation(ach50: float) -> str:
    """Get specific recommendation based on airtightness level"""
    category = get_airtightness_category(ach50)
    
    recommendations = {
        "excellent": "Airtightness is excellent. Focus on other improvements.",
        "good": "Airtightness is good. Minor improvements may still be beneficial.",
        "average": "Airtightness is average. Draught-proofing and sealing recommended.",
        "poor": "Airtightness is poor. Significant air sealing work recommended before other measures.",
        "very_poor": "Airtightness is very poor. Major air sealing work essential. MVHR should only be installed after airtightness is improved."
    }
    
    return recommendations.get(category, "Assessment needed")


def get_confidence_factors(
    measured_ach50: float,
    intelligence_patterns: List[Dict],
    existing_insulation: Dict
) -> List[str]:
    """List factors contributing to confidence level"""
    factors = []
    
    if measured_ach50:
        factors.append("Measured airtightness data available")
    else:
        factors.append("No measured airtightness data (using estimates)")
    
    if intelligence_patterns and len(intelligence_patterns) >= 5:
        factors.append(f"Based on {len(intelligence_patterns)} similar projects")
    elif intelligence_patterns:
        factors.append("Limited similar project data available")
    else:
        factors.append("No similar project data (using archetype defaults)")
    
    if existing_insulation:
        factors.append("Existing insulation levels known")
    
    return factors


def analyze_intelligence_patterns(
    patterns: List[Dict[str, Any]],
    archetype: str,
    climate_zone: str
) -> Optional[Dict[str, Any]]:
    """Analyze patterns from intelligence database"""
    if not patterns:
        return None
    
    # Filter to matching patterns
    matching = [p for p in patterns if p.get("data", {}).get("building_archetype", "").startswith(archetype.split("_")[0])]
    
    if not matching:
        return None
    
    # Analyze successful measures
    measure_success = {}
    savings_values = []
    
    for p in matching:
        data = p.get("data", {})
        savings = data.get("actual_energy_savings_percent")
        measures = data.get("measures_applied", [])
        
        if savings and savings > 20:
            savings_values.append(savings)
            for m in measures:
                measure_success[m] = measure_success.get(m, 0) + 1
    
    if not savings_values:
        return None
    
    # Get top successful measures
    sorted_measures = sorted(measure_success.items(), key=lambda x: x[1], reverse=True)
    top_measures = [m for m, count in sorted_measures[:5] if count >= 2]
    
    return {
        "similar_projects_analyzed": len(matching),
        "projects_with_outcomes": len(savings_values),
        "average_savings": round(sum(savings_values) / len(savings_values), 1),
        "successful_measures": top_measures,
        "confidence_boost": len(matching) >= 5
    }


def generate_summary_text(
    archetype_desc: str,
    climate_desc: str,
    measures: List[Dict],
    savings_min: int, savings_max: int,
    cost_min: int, cost_max: int,
    payback_min: int, payback_max: int
) -> str:
    """Generate human-readable summary"""
    
    measure_names = [m["name"] for m in measures[:4]]
    measures_text = ", ".join(measure_names[:-1]) + f" and {measure_names[-1]}" if len(measure_names) > 1 else measure_names[0]
    
    return f"""{archetype_desc} – {climate_desc}

Recommended retrofit package:
• {chr(10).join('• ' + m['name'] for m in measures)}

Expected energy reduction: {savings_min}-{savings_max}%
Estimated cost range: £{cost_min:,}-£{cost_max:,}
Estimated payback: {payback_min}-{payback_max} years"""

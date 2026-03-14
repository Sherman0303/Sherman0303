# Retrofit Priority Scoring System for RetrofitIQ
# Ranks retrofit measures by cost-benefit analysis

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math

# Scoring weights (can be adjusted)
DEFAULT_WEIGHTS = {
    "energy_savings": 0.35,      # Weight for energy/cost savings
    "risk_reduction": 0.25,      # Weight for moisture/condensation risk reduction
    "installation_cost": 0.25,   # Weight for affordability (inverse)
    "payback_time": 0.15         # Weight for quick payback (inverse)
}

# Retrofit measure database with impact factors
RETROFIT_MEASURES = {
    "external_wall_insulation": {
        "name": "External Wall Insulation",
        "category": "fabric",
        "typical_u_before": 1.5,
        "typical_u_after": 0.22,
        "energy_savings_percent": 25,  # Typical % reduction in heat demand
        "moisture_risk_change": -0.3,  # Negative = reduces risk
        "comfort_improvement": 0.8,    # 0-1 scale
        "typical_cost_per_m2": 145,
        "typical_lifespan_years": 30,
        "disruption_level": "high",
        "planning_required": True,
        "suitable_for": ["solid_brick", "cavity_uninsulated", "system_build"],
        "warnings": []
    },
    "internal_wall_insulation": {
        "name": "Internal Wall Insulation",
        "category": "fabric",
        "typical_u_before": 1.5,
        "typical_u_after": 0.30,
        "energy_savings_percent": 20,
        "moisture_risk_change": 0.4,   # Positive = increases risk
        "comfort_improvement": 0.6,
        "typical_cost_per_m2": 100,
        "typical_lifespan_years": 25,
        "disruption_level": "high",
        "planning_required": False,
        "suitable_for": ["solid_brick", "solid_stone", "system_build"],
        "warnings": ["Increases condensation risk - requires Glaser analysis", "Reduces internal floor area"]
    },
    "cavity_wall_insulation": {
        "name": "Cavity Wall Insulation",
        "category": "fabric",
        "typical_u_before": 1.5,
        "typical_u_after": 0.50,
        "energy_savings_percent": 15,
        "moisture_risk_change": 0.1,
        "comfort_improvement": 0.5,
        "typical_cost_per_m2": 25,
        "typical_lifespan_years": 25,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["cavity_uninsulated"],
        "warnings": ["Not suitable for exposed locations", "Check for existing moisture issues"]
    },
    "loft_insulation": {
        "name": "Loft Insulation (300mm)",
        "category": "fabric",
        "typical_u_before": 1.0,
        "typical_u_after": 0.14,
        "energy_savings_percent": 20,
        "moisture_risk_change": -0.1,
        "comfort_improvement": 0.4,
        "typical_cost_per_m2": 27,
        "typical_lifespan_years": 40,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": []
    },
    "roof_insulation_between_rafters": {
        "name": "Roof Insulation (Between Rafters)",
        "category": "fabric",
        "typical_u_before": 1.2,
        "typical_u_after": 0.20,
        "energy_savings_percent": 18,
        "moisture_risk_change": 0.2,
        "comfort_improvement": 0.5,
        "typical_cost_per_m2": 80,
        "typical_lifespan_years": 30,
        "disruption_level": "medium",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": ["Requires vapour control layer", "May reduce headroom"]
    },
    "floor_insulation": {
        "name": "Floor Insulation",
        "category": "fabric",
        "typical_u_before": 0.8,
        "typical_u_after": 0.20,
        "energy_savings_percent": 8,
        "moisture_risk_change": 0,
        "comfort_improvement": 0.4,
        "typical_cost_per_m2": 65,
        "typical_lifespan_years": 40,
        "disruption_level": "high",
        "planning_required": False,
        "suitable_for": ["suspended_floor", "solid_floor"],
        "warnings": ["High disruption for solid floors"]
    },
    "double_glazing_upgrade": {
        "name": "Double Glazing (from single)",
        "category": "fabric",
        "typical_u_before": 5.0,
        "typical_u_after": 1.4,
        "energy_savings_percent": 12,
        "moisture_risk_change": -0.2,
        "comfort_improvement": 0.7,
        "typical_cost_per_m2": 400,
        "typical_lifespan_years": 25,
        "disruption_level": "medium",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": []
    },
    "triple_glazing": {
        "name": "Triple Glazing",
        "category": "fabric",
        "typical_u_before": 2.8,
        "typical_u_after": 0.8,
        "energy_savings_percent": 8,
        "moisture_risk_change": -0.3,
        "comfort_improvement": 0.8,
        "typical_cost_per_m2": 600,
        "typical_lifespan_years": 30,
        "disruption_level": "medium",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": ["High cost - best for deep retrofits"]
    },
    "airtightness_improvements": {
        "name": "Airtightness Improvements",
        "category": "airtightness",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 10,
        "moisture_risk_change": 0.3,  # Increases risk without ventilation
        "comfort_improvement": 0.5,
        "typical_cost_per_m2": 10,
        "typical_lifespan_years": 20,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": ["Must be combined with adequate ventilation"]
    },
    "mvhr_system": {
        "name": "MVHR System",
        "category": "ventilation",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 15,
        "moisture_risk_change": -0.5,  # Significantly reduces moisture risk
        "comfort_improvement": 0.7,
        "typical_cost_per_m2": 50,  # Per m² floor area
        "typical_lifespan_years": 15,
        "disruption_level": "medium",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": ["Requires good airtightness to be effective"]
    },
    "mev_system": {
        "name": "MEV System",
        "category": "ventilation",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 5,
        "moisture_risk_change": -0.3,
        "comfort_improvement": 0.4,
        "typical_cost_per_m2": 15,
        "typical_lifespan_years": 15,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": []
    },
    "heat_pump_ashp": {
        "name": "Air Source Heat Pump",
        "category": "heating",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 30,  # vs gas boiler (running cost)
        "moisture_risk_change": 0,
        "comfort_improvement": 0.3,
        "typical_cost_per_m2": 80,
        "typical_lifespan_years": 20,
        "disruption_level": "medium",
        "planning_required": True,
        "suitable_for": ["all"],
        "warnings": ["Requires fabric improvements first", "Works best with low flow temps"]
    },
    "heating_controls": {
        "name": "Smart Heating Controls",
        "category": "heating",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 10,
        "moisture_risk_change": 0,
        "comfort_improvement": 0.3,
        "typical_cost_per_m2": 5,
        "typical_lifespan_years": 10,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": []
    },
    "solar_pv": {
        "name": "Solar PV System",
        "category": "renewables",
        "typical_u_before": None,
        "typical_u_after": None,
        "energy_savings_percent": 20,
        "moisture_risk_change": 0,
        "comfort_improvement": 0,
        "typical_cost_per_m2": 200,
        "typical_lifespan_years": 25,
        "disruption_level": "low",
        "planning_required": False,
        "suitable_for": ["all"],
        "warnings": ["Savings depend on self-consumption rate"]
    }
}


def calculate_measure_score(
    measure_id: str,
    building_data: Dict[str, Any],
    weights: Dict[str, float] = None,
    energy_price_kwh: float = 0.28,  # £/kWh (UK average 2024)
    discount_rate: float = 0.035     # 3.5% for NPV calculations
) -> Dict[str, Any]:
    """
    Calculate priority score for a single retrofit measure.
    
    Returns score breakdown and payback analysis.
    """
    
    if weights is None:
        weights = DEFAULT_WEIGHTS
    
    measure = RETROFIT_MEASURES.get(measure_id)
    if not measure:
        return {"error": f"Unknown measure: {measure_id}"}
    
    # Get building parameters
    floor_area = building_data.get("total_floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2", 150)
    roof_area = building_data.get("roof_area_m2", 50)
    current_heat_demand = building_data.get("annual_heat_demand_kwh", 15000)
    current_moisture_risk = building_data.get("moisture_risk_score", 0.5)  # 0-1
    
    # Determine applicable area
    if "wall" in measure_id:
        applicable_area = wall_area
    elif "roof" in measure_id or "loft" in measure_id:
        applicable_area = roof_area
    elif "floor" in measure_id:
        applicable_area = floor_area / 2  # Assume half is ground floor
    elif "window" in measure_id or "glazing" in measure_id:
        applicable_area = floor_area * 0.15  # Typical glazing ratio
    else:
        applicable_area = floor_area
    
    # Calculate energy savings
    energy_savings_kwh = current_heat_demand * (measure["energy_savings_percent"] / 100)
    annual_cost_savings = energy_savings_kwh * energy_price_kwh
    
    # Calculate installation cost
    installation_cost = applicable_area * measure["typical_cost_per_m2"]
    
    # Calculate simple payback
    if annual_cost_savings > 0:
        simple_payback_years = installation_cost / annual_cost_savings
    else:
        simple_payback_years = 999
    
    # Calculate NPV over measure lifespan
    lifespan = measure["typical_lifespan_years"]
    npv = -installation_cost
    for year in range(1, lifespan + 1):
        npv += annual_cost_savings / ((1 + discount_rate) ** year)
    
    # Calculate new moisture risk
    new_moisture_risk = max(0, min(1, current_moisture_risk + measure["moisture_risk_change"]))
    moisture_risk_reduction = current_moisture_risk - new_moisture_risk
    
    # Normalize scores (0-100)
    # Energy savings score: based on % of demand saved
    energy_score = min(100, measure["energy_savings_percent"] * 4)
    
    # Risk reduction score: based on risk change
    risk_score = 50 + (moisture_risk_reduction * 100)  # Centered at 50, +/- for change
    risk_score = max(0, min(100, risk_score))
    
    # Cost score: inverse of cost per m² savings
    cost_per_kwh_saved = installation_cost / max(1, energy_savings_kwh * lifespan)
    cost_score = max(0, min(100, 100 - (cost_per_kwh_saved * 200)))
    
    # Payback score: based on payback years
    if simple_payback_years <= 5:
        payback_score = 100
    elif simple_payback_years <= 10:
        payback_score = 80
    elif simple_payback_years <= 15:
        payback_score = 60
    elif simple_payback_years <= 20:
        payback_score = 40
    elif simple_payback_years <= 30:
        payback_score = 20
    else:
        payback_score = 0
    
    # Calculate weighted total score
    total_score = (
        energy_score * weights["energy_savings"] +
        risk_score * weights["risk_reduction"] +
        cost_score * weights["installation_cost"] +
        payback_score * weights["payback_time"]
    )
    
    return {
        "measure_id": measure_id,
        "name": measure["name"],
        "category": measure["category"],
        "applicable_area_m2": round(applicable_area, 1),
        "scores": {
            "energy_savings": round(energy_score, 1),
            "risk_reduction": round(risk_score, 1),
            "cost_effectiveness": round(cost_score, 1),
            "payback_time": round(payback_score, 1),
            "total_weighted": round(total_score, 1)
        },
        "financial_analysis": {
            "installation_cost": round(installation_cost),
            "annual_energy_savings_kwh": round(energy_savings_kwh),
            "annual_cost_savings": round(annual_cost_savings),
            "simple_payback_years": round(simple_payback_years, 1),
            "npv_over_lifespan": round(npv),
            "lifespan_years": lifespan
        },
        "impact": {
            "energy_savings_percent": measure["energy_savings_percent"],
            "moisture_risk_change": measure["moisture_risk_change"],
            "comfort_improvement": measure["comfort_improvement"],
            "disruption_level": measure["disruption_level"]
        },
        "warnings": measure["warnings"],
        "planning_required": measure["planning_required"]
    }


def rank_retrofit_measures(
    building_data: Dict[str, Any],
    measures_to_consider: Optional[List[str]] = None,
    weights: Dict[str, float] = None,
    exclude_measures: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Rank all applicable retrofit measures for a building.
    
    Returns prioritized list with scores and recommendations.
    """
    
    if measures_to_consider is None:
        measures_to_consider = list(RETROFIT_MEASURES.keys())
    
    if exclude_measures:
        measures_to_consider = [m for m in measures_to_consider if m not in exclude_measures]
    
    # Score all measures
    scored_measures = []
    for measure_id in measures_to_consider:
        score = calculate_measure_score(measure_id, building_data, weights)
        if "error" not in score:
            scored_measures.append(score)
    
    # Sort by total score (descending)
    scored_measures.sort(key=lambda x: x["scores"]["total_weighted"], reverse=True)
    
    # Assign ranks
    for i, measure in enumerate(scored_measures, 1):
        measure["rank"] = i
        
        # Assign priority tier
        if measure["scores"]["total_weighted"] >= 70:
            measure["priority_tier"] = "high"
        elif measure["scores"]["total_weighted"] >= 50:
            measure["priority_tier"] = "medium"
        else:
            measure["priority_tier"] = "low"
    
    # Generate summary statistics
    high_priority = [m for m in scored_measures if m["priority_tier"] == "high"]
    medium_priority = [m for m in scored_measures if m["priority_tier"] == "medium"]
    low_priority = [m for m in scored_measures if m["priority_tier"] == "low"]
    
    total_cost_high = sum(m["financial_analysis"]["installation_cost"] for m in high_priority)
    total_savings_high = sum(m["financial_analysis"]["annual_cost_savings"] for m in high_priority)
    
    return {
        "ranked_measures": scored_measures,
        "summary": {
            "total_measures_analyzed": len(scored_measures),
            "high_priority_count": len(high_priority),
            "medium_priority_count": len(medium_priority),
            "low_priority_count": len(low_priority),
            "high_priority_total_cost": round(total_cost_high),
            "high_priority_annual_savings": round(total_savings_high)
        },
        "recommendations": generate_recommendations(scored_measures, building_data),
        "weights_used": weights or DEFAULT_WEIGHTS
    }


def generate_recommendations(
    scored_measures: List[Dict[str, Any]],
    building_data: Dict[str, Any]
) -> List[Dict[str, str]]:
    """Generate strategic recommendations based on scored measures"""
    
    recommendations = []
    
    # Find quick wins (low cost, good payback)
    quick_wins = [
        m for m in scored_measures 
        if m["financial_analysis"]["simple_payback_years"] < 10 
        and m["impact"]["disruption_level"] == "low"
    ]
    if quick_wins:
        recommendations.append({
            "type": "quick_win",
            "title": "Quick Wins",
            "description": f"Start with low-disruption measures: {', '.join(m['name'] for m in quick_wins[:3])}",
            "priority": "high"
        })
    
    # Check for ventilation requirement
    airtightness_measures = [m for m in scored_measures if m["category"] == "airtightness"]
    ventilation_measures = [m for m in scored_measures if m["category"] == "ventilation"]
    if airtightness_measures and not ventilation_measures:
        recommendations.append({
            "type": "warning",
            "title": "Ventilation Required",
            "description": "Airtightness improvements should be combined with adequate ventilation (MVHR or MEV)",
            "priority": "high"
        })
    
    # Check moisture risk
    high_moisture_risk = [m for m in scored_measures if m["impact"]["moisture_risk_change"] > 0.2]
    if high_moisture_risk:
        recommendations.append({
            "type": "warning",
            "title": "Moisture Risk",
            "description": f"Some measures increase moisture risk: {', '.join(m['name'] for m in high_moisture_risk)}. Consider Glaser analysis.",
            "priority": "medium"
        })
    
    # Fabric first
    fabric_measures = [m for m in scored_measures if m["category"] == "fabric" and m["priority_tier"] == "high"]
    heating_measures = [m for m in scored_measures if m["category"] == "heating"]
    if fabric_measures and heating_measures:
        recommendations.append({
            "type": "sequence",
            "title": "Fabric First",
            "description": "Complete fabric improvements before upgrading heating system for optimal sizing and efficiency",
            "priority": "medium"
        })
    
    return recommendations


def get_available_measures_list() -> List[Dict[str, Any]]:
    """Return list of all available measures for selection"""
    return [
        {
            "id": k,
            "name": v["name"],
            "category": v["category"],
            "typical_savings_percent": v["energy_savings_percent"],
            "typical_cost_per_m2": v["typical_cost_per_m2"],
            "disruption_level": v["disruption_level"]
        }
        for k, v in RETROFIT_MEASURES.items()
    ]

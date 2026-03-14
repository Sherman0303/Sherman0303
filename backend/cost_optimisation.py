# Retrofit Simulation & Cost Optimisation Engine
# Simulates multiple retrofit scenarios and calculates cost-benefit analysis
# Goal: Guide decisions, not just perform calculations

from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel
import math


class RetrofitMeasure(BaseModel):
    """Individual retrofit measure with costs and impacts"""
    id: str
    name: str
    category: str
    investment_cost: float  # EUR per unit or lump sum
    unit: str  # m2, unit, lump
    energy_saving_percent: float  # Direct energy saving percentage
    lifespan_years: int
    installation_disruption: str  # low, medium, high
    carbon_saving_percent: float  # Embodied vs operational tradeoff


class RetrofitScenario(BaseModel):
    """Complete retrofit scenario with measures and outcomes"""
    scenario_id: str
    name: str
    description: str
    measures: List[str]
    total_investment: float
    annual_energy_saving: float
    annual_cost_saving: float
    payback_years: float
    npv_20_years: float
    roi_percent: float
    carbon_reduction_percent: float
    post_retrofit_energy_kwh_m2: float
    post_retrofit_epc: str
    risk_level: str
    buildability_score: int


# Default cost database (EUR, 2024 prices)
MEASURE_COSTS = {
    "external_wall_insulation": {
        "name": "External Wall Insulation (EWI)",
        "category": "insulation",
        "cost_per_m2": 150,
        "energy_saving_factor": 0.25,
        "lifespan": 40,
        "disruption": "medium",
        "carbon_saving": 0.20
    },
    "internal_wall_insulation": {
        "name": "Internal Wall Insulation (IWI)",
        "category": "insulation",
        "cost_per_m2": 80,
        "energy_saving_factor": 0.18,
        "lifespan": 30,
        "disruption": "high",
        "carbon_saving": 0.15
    },
    "cavity_wall_insulation": {
        "name": "Cavity Wall Insulation",
        "category": "insulation",
        "cost_per_m2": 25,
        "energy_saving_factor": 0.15,
        "lifespan": 40,
        "disruption": "low",
        "carbon_saving": 0.12
    },
    "roof_insulation": {
        "name": "Roof/Loft Insulation",
        "category": "insulation",
        "cost_per_m2": 35,
        "energy_saving_factor": 0.15,
        "lifespan": 40,
        "disruption": "low",
        "carbon_saving": 0.12
    },
    "floor_insulation": {
        "name": "Floor Insulation",
        "category": "insulation",
        "cost_per_m2": 60,
        "energy_saving_factor": 0.08,
        "lifespan": 40,
        "disruption": "high",
        "carbon_saving": 0.05
    },
    "triple_glazing": {
        "name": "Triple Glazed Windows",
        "category": "glazing",
        "cost_per_m2": 500,
        "energy_saving_factor": 0.12,
        "lifespan": 30,
        "disruption": "medium",
        "carbon_saving": 0.08
    },
    "double_glazing": {
        "name": "Double Glazed Windows (upgrade)",
        "category": "glazing",
        "cost_per_m2": 350,
        "energy_saving_factor": 0.08,
        "lifespan": 25,
        "disruption": "medium",
        "carbon_saving": 0.05
    },
    "airtightness_upgrade": {
        "name": "Airtightness Improvement",
        "category": "airtightness",
        "cost_lump": 2500,
        "energy_saving_factor": 0.10,
        "lifespan": 30,
        "disruption": "medium",
        "carbon_saving": 0.08
    },
    "mvhr": {
        "name": "MVHR System",
        "category": "ventilation",
        "cost_lump": 6000,
        "energy_saving_factor": 0.15,
        "lifespan": 20,
        "disruption": "high",
        "carbon_saving": 0.10
    },
    "mev": {
        "name": "Mechanical Extract Ventilation",
        "category": "ventilation",
        "cost_lump": 1500,
        "energy_saving_factor": 0.05,
        "lifespan": 15,
        "disruption": "low",
        "carbon_saving": 0.03
    },
    "heat_pump_ashp": {
        "name": "Air Source Heat Pump",
        "category": "heating",
        "cost_lump": 12000,
        "energy_saving_factor": 0.45,
        "lifespan": 20,
        "disruption": "medium",
        "carbon_saving": 0.50
    },
    "heat_pump_gshp": {
        "name": "Ground Source Heat Pump",
        "category": "heating",
        "cost_lump": 25000,
        "energy_saving_factor": 0.55,
        "lifespan": 25,
        "disruption": "high",
        "carbon_saving": 0.55
    },
    "boiler_upgrade": {
        "name": "High-Efficiency Boiler",
        "category": "heating",
        "cost_lump": 3500,
        "energy_saving_factor": 0.15,
        "lifespan": 15,
        "disruption": "low",
        "carbon_saving": 0.10
    },
    "solar_pv": {
        "name": "Solar PV (4kWp)",
        "category": "renewables",
        "cost_lump": 7000,
        "energy_saving_factor": 0.25,
        "lifespan": 25,
        "disruption": "low",
        "carbon_saving": 0.20
    },
    "solar_thermal": {
        "name": "Solar Thermal",
        "category": "renewables",
        "cost_lump": 5000,
        "energy_saving_factor": 0.10,
        "lifespan": 20,
        "disruption": "low",
        "carbon_saving": 0.08
    },
    "led_lighting": {
        "name": "LED Lighting Upgrade",
        "category": "lighting",
        "cost_lump": 500,
        "energy_saving_factor": 0.03,
        "lifespan": 15,
        "disruption": "low",
        "carbon_saving": 0.02
    },
    "smart_controls": {
        "name": "Smart Heating Controls",
        "category": "controls",
        "cost_lump": 800,
        "energy_saving_factor": 0.08,
        "lifespan": 10,
        "disruption": "low",
        "carbon_saving": 0.05
    }
}

# Predefined scenario templates
SCENARIO_TEMPLATES = {
    "quick_wins": {
        "name": "Quick Wins Package",
        "description": "Low-cost, low-disruption measures with fast payback",
        "measures": ["cavity_wall_insulation", "roof_insulation", "led_lighting", "smart_controls"],
        "target_saving": 0.25
    },
    "standard_retrofit": {
        "name": "Standard Retrofit",
        "description": "Comprehensive upgrade to modern standards",
        "measures": ["external_wall_insulation", "roof_insulation", "double_glazing", "boiler_upgrade", "airtightness_upgrade"],
        "target_saving": 0.45
    },
    "deep_retrofit": {
        "name": "Deep Retrofit",
        "description": "Major renovation achieving near-Passivhaus performance",
        "measures": ["external_wall_insulation", "floor_insulation", "roof_insulation", "triple_glazing", "mvhr", "heat_pump_ashp", "solar_pv"],
        "target_saving": 0.70
    },
    "net_zero_pathway": {
        "name": "Net Zero Pathway",
        "description": "Maximum decarbonisation with renewable generation",
        "measures": ["external_wall_insulation", "floor_insulation", "roof_insulation", "triple_glazing", "mvhr", "heat_pump_gshp", "solar_pv", "airtightness_upgrade"],
        "target_saving": 0.85
    },
    "fabric_first": {
        "name": "Fabric First",
        "description": "Focus on building envelope before systems",
        "measures": ["external_wall_insulation", "roof_insulation", "floor_insulation", "triple_glazing", "airtightness_upgrade"],
        "target_saving": 0.50
    },
    "heating_focus": {
        "name": "Heating System Focus",
        "description": "Prioritise heating decarbonisation",
        "measures": ["heat_pump_ashp", "smart_controls", "roof_insulation"],
        "target_saving": 0.55
    }
}


def calculate_measure_cost(
    measure_id: str,
    floor_area_m2: float,
    wall_area_m2: float = None,
    window_area_m2: float = None,
    roof_area_m2: float = None
) -> float:
    """Calculate total cost for a measure based on building dimensions"""
    measure = MEASURE_COSTS.get(measure_id)
    if not measure:
        return 0
    
    if "cost_lump" in measure:
        return measure["cost_lump"]
    
    cost_per_m2 = measure.get("cost_per_m2", 0)
    
    # Determine applicable area
    if measure["category"] == "insulation" and "wall" in measure_id:
        area = wall_area_m2 or (floor_area_m2 * 0.8)  # Estimate wall area
    elif measure["category"] == "glazing":
        area = window_area_m2 or (floor_area_m2 * 0.15)  # Estimate window area
    elif "roof" in measure_id or "loft" in measure_id:
        area = roof_area_m2 or (floor_area_m2 * 0.5)  # Estimate roof area
    elif "floor" in measure_id:
        area = floor_area_m2
    else:
        area = floor_area_m2
    
    return cost_per_m2 * area


def calculate_energy_saving(
    measures: List[str],
    baseline_energy_kwh: float,
    interaction_factor: float = 0.85
) -> float:
    """
    Calculate combined energy saving from multiple measures.
    Uses interaction factor to account for diminishing returns.
    """
    if not measures:
        return 0
    
    # Get individual savings
    savings = []
    for m in measures:
        measure = MEASURE_COSTS.get(m)
        if measure:
            savings.append(measure.get("energy_saving_factor", 0))
    
    if not savings:
        return 0
    
    # Combined savings with interaction (not simply additive)
    # Formula: 1 - (1-s1) * (1-s2) * ... * interaction_factor
    combined = 1
    for s in savings:
        combined *= (1 - s)
    
    total_saving = (1 - combined) * interaction_factor
    
    # Cap at realistic maximum
    return min(total_saving, 0.85)


def estimate_epc_rating(energy_kwh_m2: float) -> str:
    """Estimate EPC rating from energy intensity"""
    if energy_kwh_m2 <= 50:
        return "A"
    elif energy_kwh_m2 <= 90:
        return "B"
    elif energy_kwh_m2 <= 130:
        return "C"
    elif energy_kwh_m2 <= 170:
        return "D"
    elif energy_kwh_m2 <= 230:
        return "E"
    elif energy_kwh_m2 <= 300:
        return "F"
    else:
        return "G"


def calculate_npv(
    investment: float,
    annual_saving: float,
    years: int = 20,
    discount_rate: float = 0.035
) -> float:
    """Calculate Net Present Value over specified period"""
    npv = -investment
    for year in range(1, years + 1):
        npv += annual_saving / ((1 + discount_rate) ** year)
    return round(npv, 2)


def calculate_payback(investment: float, annual_saving: float) -> float:
    """Calculate simple payback period in years"""
    if annual_saving <= 0:
        return float('inf')
    return round(investment / annual_saving, 1)


def assess_scenario_risk(measures: List[str], building_age: int) -> str:
    """Assess overall risk level of scenario"""
    high_risk_measures = ["internal_wall_insulation", "floor_insulation", "mvhr"]
    
    risk_score = 0
    for m in measures:
        if m in high_risk_measures:
            risk_score += 2
        measure = MEASURE_COSTS.get(m)
        if measure and measure.get("disruption") == "high":
            risk_score += 1
    
    # Older buildings have higher risk
    if building_age > 100:
        risk_score += 2
    elif building_age > 50:
        risk_score += 1
    
    if risk_score >= 5:
        return "high"
    elif risk_score >= 2:
        return "medium"
    return "low"


def calculate_buildability_score(measures: List[str]) -> int:
    """Calculate buildability score (0-100)"""
    score = 100
    
    for m in measures:
        measure = MEASURE_COSTS.get(m)
        if not measure:
            continue
        
        disruption = measure.get("disruption", "low")
        if disruption == "high":
            score -= 15
        elif disruption == "medium":
            score -= 8
        else:
            score -= 2
    
    return max(score, 10)


def simulate_retrofit_scenario(
    scenario_template: str,
    building_data: Dict[str, Any],
    energy_price_kwh: float = 0.15,
    currency: str = "EUR"
) -> Dict[str, Any]:
    """
    Simulate a predefined retrofit scenario for a building.
    """
    template = SCENARIO_TEMPLATES.get(scenario_template)
    if not template:
        return {"error": f"Unknown scenario: {scenario_template}"}
    
    floor_area = building_data.get("floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2")
    window_area = building_data.get("window_area_m2")
    roof_area = building_data.get("roof_area_m2")
    baseline_energy = building_data.get("baseline_energy_kwh_m2", 200) * floor_area
    building_age = 2025 - building_data.get("year_built", 1970)
    
    measures = template["measures"]
    
    # Calculate costs
    total_investment = sum([
        calculate_measure_cost(m, floor_area, wall_area, window_area, roof_area)
        for m in measures
    ])
    
    # Calculate savings
    energy_saving_percent = calculate_energy_saving(measures, baseline_energy)
    annual_energy_saving_kwh = baseline_energy * energy_saving_percent
    annual_cost_saving = annual_energy_saving_kwh * energy_price_kwh
    
    # Calculate carbon
    carbon_factors = [MEASURE_COSTS.get(m, {}).get("carbon_saving", 0) for m in measures]
    carbon_reduction = min(sum(carbon_factors) * 0.7, 0.85)  # Cap and apply interaction
    
    # Financial metrics
    payback = calculate_payback(total_investment, annual_cost_saving)
    npv = calculate_npv(total_investment, annual_cost_saving)
    roi = ((annual_cost_saving * 20 - total_investment) / total_investment * 100) if total_investment > 0 else 0
    
    # Post-retrofit performance
    post_energy_kwh_m2 = building_data.get("baseline_energy_kwh_m2", 200) * (1 - energy_saving_percent)
    
    return {
        "scenario_id": f"SIM-{scenario_template.upper()}",
        "name": template["name"],
        "description": template["description"],
        "measures": measures,
        "measure_details": [
            {
                "id": m,
                "name": MEASURE_COSTS.get(m, {}).get("name", m),
                "cost": calculate_measure_cost(m, floor_area, wall_area, window_area, roof_area),
                "lifespan": MEASURE_COSTS.get(m, {}).get("lifespan", 20)
            }
            for m in measures
        ],
        "total_investment": round(total_investment, 2),
        "currency": currency,
        "annual_energy_saving_kwh": round(annual_energy_saving_kwh, 0),
        "annual_cost_saving": round(annual_cost_saving, 2),
        "energy_saving_percent": round(energy_saving_percent * 100, 1),
        "payback_years": payback,
        "npv_20_years": npv,
        "roi_percent": round(roi, 1),
        "carbon_reduction_percent": round(carbon_reduction * 100, 1),
        "post_retrofit_energy_kwh_m2": round(post_energy_kwh_m2, 1),
        "post_retrofit_epc": estimate_epc_rating(post_energy_kwh_m2),
        "risk_level": assess_scenario_risk(measures, building_age),
        "buildability_score": calculate_buildability_score(measures)
    }


def simulate_custom_scenario(
    measures: List[str],
    building_data: Dict[str, Any],
    scenario_name: str = "Custom Scenario",
    energy_price_kwh: float = 0.15,
    currency: str = "EUR"
) -> Dict[str, Any]:
    """
    Simulate a custom combination of measures.
    """
    floor_area = building_data.get("floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2")
    window_area = building_data.get("window_area_m2")
    roof_area = building_data.get("roof_area_m2")
    baseline_energy = building_data.get("baseline_energy_kwh_m2", 200) * floor_area
    building_age = 2025 - building_data.get("year_built", 1970)
    
    # Calculate costs
    total_investment = sum([
        calculate_measure_cost(m, floor_area, wall_area, window_area, roof_area)
        for m in measures
    ])
    
    # Calculate savings
    energy_saving_percent = calculate_energy_saving(measures, baseline_energy)
    annual_energy_saving_kwh = baseline_energy * energy_saving_percent
    annual_cost_saving = annual_energy_saving_kwh * energy_price_kwh
    
    # Calculate carbon
    carbon_factors = [MEASURE_COSTS.get(m, {}).get("carbon_saving", 0) for m in measures]
    carbon_reduction = min(sum(carbon_factors) * 0.7, 0.85)
    
    # Financial metrics
    payback = calculate_payback(total_investment, annual_cost_saving)
    npv = calculate_npv(total_investment, annual_cost_saving)
    roi = ((annual_cost_saving * 20 - total_investment) / total_investment * 100) if total_investment > 0 else 0
    
    # Post-retrofit performance
    post_energy_kwh_m2 = building_data.get("baseline_energy_kwh_m2", 200) * (1 - energy_saving_percent)
    
    return {
        "scenario_id": f"CUSTOM-{datetime.now(timezone.utc).strftime('%H%M%S')}",
        "name": scenario_name,
        "description": f"Custom scenario with {len(measures)} measures",
        "measures": measures,
        "measure_details": [
            {
                "id": m,
                "name": MEASURE_COSTS.get(m, {}).get("name", m),
                "cost": calculate_measure_cost(m, floor_area, wall_area, window_area, roof_area),
                "lifespan": MEASURE_COSTS.get(m, {}).get("lifespan", 20)
            }
            for m in measures
        ],
        "total_investment": round(total_investment, 2),
        "currency": currency,
        "annual_energy_saving_kwh": round(annual_energy_saving_kwh, 0),
        "annual_cost_saving": round(annual_cost_saving, 2),
        "energy_saving_percent": round(energy_saving_percent * 100, 1),
        "payback_years": payback,
        "npv_20_years": npv,
        "roi_percent": round(roi, 1),
        "carbon_reduction_percent": round(carbon_reduction * 100, 1),
        "post_retrofit_energy_kwh_m2": round(post_energy_kwh_m2, 1),
        "post_retrofit_epc": estimate_epc_rating(post_energy_kwh_m2),
        "risk_level": assess_scenario_risk(measures, building_age),
        "buildability_score": calculate_buildability_score(measures)
    }


def compare_scenarios(
    building_data: Dict[str, Any],
    scenarios: List[str] = None,
    energy_price_kwh: float = 0.15,
    currency: str = "EUR"
) -> Dict[str, Any]:
    """
    Compare multiple predefined scenarios side by side.
    """
    if scenarios is None:
        scenarios = ["quick_wins", "standard_retrofit", "deep_retrofit"]
    
    results = []
    for scenario in scenarios:
        sim = simulate_retrofit_scenario(scenario, building_data, energy_price_kwh, currency)
        if "error" not in sim:
            results.append(sim)
    
    # Rank by different criteria
    by_payback = sorted(results, key=lambda x: x.get("payback_years", 999))
    by_npv = sorted(results, key=lambda x: x.get("npv_20_years", -999999), reverse=True)
    by_carbon = sorted(results, key=lambda x: x.get("carbon_reduction_percent", 0), reverse=True)
    by_cost = sorted(results, key=lambda x: x.get("total_investment", 999999))
    
    # Determine recommended scenario
    # Weight: 30% payback, 30% NPV, 20% carbon, 20% risk
    scores = {}
    for i, s in enumerate(by_payback):
        scores[s["scenario_id"]] = scores.get(s["scenario_id"], 0) + (len(results) - i) * 0.3
    for i, s in enumerate(by_npv):
        scores[s["scenario_id"]] = scores.get(s["scenario_id"], 0) + (len(results) - i) * 0.3
    for i, s in enumerate(by_carbon):
        scores[s["scenario_id"]] = scores.get(s["scenario_id"], 0) + (len(results) - i) * 0.2
    for s in results:
        risk_bonus = 3 if s["risk_level"] == "low" else 2 if s["risk_level"] == "medium" else 1
        scores[s["scenario_id"]] = scores.get(s["scenario_id"], 0) + risk_bonus * 0.2
    
    best_id = max(scores, key=scores.get) if scores else None
    recommended = next((r for r in results if r["scenario_id"] == best_id), None)
    
    return {
        "building_summary": {
            "floor_area_m2": building_data.get("floor_area_m2"),
            "baseline_energy_kwh_m2": building_data.get("baseline_energy_kwh_m2"),
            "year_built": building_data.get("year_built")
        },
        "scenarios": results,
        "rankings": {
            "by_payback": [s["scenario_id"] for s in by_payback],
            "by_npv": [s["scenario_id"] for s in by_npv],
            "by_carbon_reduction": [s["scenario_id"] for s in by_carbon],
            "by_lowest_cost": [s["scenario_id"] for s in by_cost]
        },
        "recommended": recommended,
        "recommendation_reason": "Best balance of payback, NPV, carbon reduction, and risk" if recommended else None
    }


def get_available_measures() -> List[Dict[str, Any]]:
    """Get all available retrofit measures"""
    return [
        {
            "id": mid,
            "name": data["name"],
            "category": data["category"],
            "disruption": data.get("disruption", "medium"),
            "lifespan_years": data.get("lifespan", 20)
        }
        for mid, data in MEASURE_COSTS.items()
    ]


def get_scenario_templates() -> List[Dict[str, Any]]:
    """Get all predefined scenario templates"""
    return [
        {
            "id": tid,
            "name": data["name"],
            "description": data["description"],
            "measures": data["measures"],
            "target_saving": data["target_saving"]
        }
        for tid, data in SCENARIO_TEMPLATES.items()
    ]

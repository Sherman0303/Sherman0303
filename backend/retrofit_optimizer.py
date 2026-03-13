# Dynamic Retrofit Optimisation Engine for RetrofitIQ
# Analyzes retrofit combinations to find optimal strategies

from typing import Dict, Any, List, Optional
from itertools import combinations
import copy

# Retrofit measure options with costs and impacts
RETROFIT_MEASURES_LIBRARY = {
    # Wall Insulation Options
    "wall_none": {"name": "No wall improvement", "u_value": None, "cost_m2": 0, "carbon_kg_m2": 0},
    "wall_cavity": {"name": "Cavity wall insulation", "u_value": 0.50, "cost_m2": 15, "carbon_kg_m2": 5},
    "wall_iwi_50": {"name": "Internal insulation 50mm", "u_value": 0.40, "cost_m2": 45, "carbon_kg_m2": 8},
    "wall_iwi_100": {"name": "Internal insulation 100mm", "u_value": 0.25, "cost_m2": 60, "carbon_kg_m2": 12},
    "wall_ewi_100": {"name": "External insulation 100mm", "u_value": 0.25, "cost_m2": 85, "carbon_kg_m2": 15},
    "wall_ewi_150": {"name": "External insulation 150mm", "u_value": 0.18, "cost_m2": 100, "carbon_kg_m2": 20},
    "wall_ewi_200": {"name": "External insulation 200mm", "u_value": 0.14, "cost_m2": 120, "carbon_kg_m2": 25},
    
    # Roof Insulation Options
    "roof_none": {"name": "No roof improvement", "u_value": None, "cost_m2": 0, "carbon_kg_m2": 0},
    "roof_loft_270": {"name": "Loft insulation 270mm", "u_value": 0.16, "cost_m2": 10, "carbon_kg_m2": 3},
    "roof_loft_400": {"name": "Loft insulation 400mm", "u_value": 0.10, "cost_m2": 15, "carbon_kg_m2": 5},
    "roof_rafter_150": {"name": "Rafter insulation 150mm", "u_value": 0.20, "cost_m2": 45, "carbon_kg_m2": 12},
    "roof_rafter_200": {"name": "Rafter insulation 200mm", "u_value": 0.14, "cost_m2": 55, "carbon_kg_m2": 16},
    
    # Floor Insulation Options
    "floor_none": {"name": "No floor improvement", "u_value": None, "cost_m2": 0, "carbon_kg_m2": 0},
    "floor_suspended": {"name": "Suspended floor insulation", "u_value": 0.20, "cost_m2": 28, "carbon_kg_m2": 6},
    "floor_solid": {"name": "Solid floor insulation", "u_value": 0.18, "cost_m2": 50, "carbon_kg_m2": 10},
    
    # Window Options
    "window_none": {"name": "No window improvement", "u_value": None, "cost_m2": 0, "carbon_kg_m2": 0},
    "window_secondary": {"name": "Secondary glazing", "u_value": 2.0, "cost_m2": 150, "carbon_kg_m2": 20},
    "window_double": {"name": "Double glazing replacement", "u_value": 1.4, "cost_m2": 350, "carbon_kg_m2": 60},
    "window_triple": {"name": "Triple glazing replacement", "u_value": 0.80, "cost_m2": 550, "carbon_kg_m2": 90},
    
    # Airtightness Options
    "air_none": {"name": "No airtightness work", "ach50": None, "cost_fixed": 0, "carbon_kg": 0},
    "air_basic": {"name": "Basic draft proofing", "ach50": 8.0, "cost_fixed": 500, "carbon_kg": 10},
    "air_standard": {"name": "Standard airtightness", "ach50": 5.0, "cost_fixed": 1500, "carbon_kg": 30},
    "air_good": {"name": "Good airtightness", "ach50": 3.0, "cost_fixed": 3000, "carbon_kg": 60},
    "air_excellent": {"name": "Excellent airtightness", "ach50": 1.0, "cost_fixed": 5000, "carbon_kg": 100},
    
    # Ventilation Options
    "vent_none": {"name": "Natural ventilation", "mvhr_efficiency": 0, "cost_fixed": 0, "carbon_kg": 0},
    "vent_mev": {"name": "Mechanical extract", "mvhr_efficiency": 0, "cost_fixed": 1200, "carbon_kg": 80},
    "vent_mvhr_basic": {"name": "Basic MVHR", "mvhr_efficiency": 85, "cost_fixed": 3500, "carbon_kg": 200},
    "vent_mvhr_premium": {"name": "Premium MVHR", "mvhr_efficiency": 93, "cost_fixed": 5500, "carbon_kg": 250},
    
    # Heating Options
    "heat_none": {"name": "Keep existing", "efficiency": None, "cost_fixed": 0, "carbon_kg": 0},
    "heat_condensing": {"name": "Condensing boiler", "efficiency": 0.92, "cost_fixed": 3000, "carbon_kg": 150},
    "heat_ashp_basic": {"name": "Basic ASHP", "efficiency": 3.0, "cost_fixed": 8000, "carbon_kg": 400},
    "heat_ashp_premium": {"name": "Premium ASHP", "efficiency": 4.0, "cost_fixed": 12000, "carbon_kg": 500},
    
    # Renewables
    "solar_none": {"name": "No solar", "generation_kwh": 0, "cost_fixed": 0, "carbon_kg": 0},
    "solar_3kw": {"name": "3kW solar PV", "generation_kwh": 2700, "cost_fixed": 4500, "carbon_kg": 1800},
    "solar_4kw": {"name": "4kW solar PV", "generation_kwh": 3600, "cost_fixed": 5500, "carbon_kg": 2400},
}

# Measure categories for optimization
MEASURE_CATEGORIES = {
    "wall": ["wall_none", "wall_cavity", "wall_iwi_50", "wall_iwi_100", "wall_ewi_100", "wall_ewi_150", "wall_ewi_200"],
    "roof": ["roof_none", "roof_loft_270", "roof_loft_400", "roof_rafter_150", "roof_rafter_200"],
    "floor": ["floor_none", "floor_suspended", "floor_solid"],
    "window": ["window_none", "window_secondary", "window_double", "window_triple"],
    "airtightness": ["air_none", "air_basic", "air_standard", "air_good", "air_excellent"],
    "ventilation": ["vent_none", "vent_mev", "vent_mvhr_basic", "vent_mvhr_premium"],
    "heating": ["heat_none", "heat_condensing", "heat_ashp_basic", "heat_ashp_premium"],
    "solar": ["solar_none", "solar_3kw", "solar_4kw"]
}


def calculate_retrofit_impact(
    building: Dict[str, Any],
    measures: Dict[str, str]
) -> Dict[str, Any]:
    """Calculate the impact of a set of retrofit measures"""
    
    # Use 'or' to handle None values from request
    floor_area = building.get("floor_area_m2") or 100
    wall_area = building.get("wall_area_m2") or (floor_area * 0.8)
    roof_area = building.get("roof_area_m2") or (floor_area / 2)
    floor_exposed = building.get("floor_exposed_m2") or (floor_area / 2 * 0.5)
    window_area = building.get("window_area_m2") or (floor_area * 0.15)
    volume = floor_area * 2.7
    
    # Current values - use 'or' to handle None values
    current_u_wall = building.get("u_wall") or 1.5
    current_u_roof = building.get("u_roof") or 2.0
    current_u_floor = building.get("u_floor") or 0.7
    current_u_window = building.get("u_window") or 2.8
    current_ach50 = building.get("airtightness_ach50") or 12
    current_mvhr = building.get("mvhr_efficiency") if building.get("mvhr_efficiency") is not None else 0
    current_heating_eff = building.get("heating_efficiency") or 0.85
    current_energy_kwh = building.get("current_energy_kwh") or (floor_area * 150)
    energy_price = building.get("energy_price_eur") or 0.15
    
    # Apply measures
    new_u_wall = RETROFIT_MEASURES_LIBRARY.get(measures.get("wall", "wall_none"), {}).get("u_value") or current_u_wall
    new_u_roof = RETROFIT_MEASURES_LIBRARY.get(measures.get("roof", "roof_none"), {}).get("u_value") or current_u_roof
    new_u_floor = RETROFIT_MEASURES_LIBRARY.get(measures.get("floor", "floor_none"), {}).get("u_value") or current_u_floor
    new_u_window = RETROFIT_MEASURES_LIBRARY.get(measures.get("window", "window_none"), {}).get("u_value") or current_u_window
    new_ach50 = RETROFIT_MEASURES_LIBRARY.get(measures.get("airtightness", "air_none"), {}).get("ach50") or current_ach50
    new_mvhr = RETROFIT_MEASURES_LIBRARY.get(measures.get("ventilation", "vent_none"), {}).get("mvhr_efficiency", 0)
    new_heating_eff = RETROFIT_MEASURES_LIBRARY.get(measures.get("heating", "heat_none"), {}).get("efficiency") or current_heating_eff
    solar_gen = RETROFIT_MEASURES_LIBRARY.get(measures.get("solar", "solar_none"), {}).get("generation_kwh", 0)
    
    # Calculate heat loss reduction
    delta_t = 20 - 0  # Assume design conditions
    
    old_fabric_loss = (current_u_wall * wall_area + current_u_roof * roof_area + 
                       current_u_floor * floor_exposed + current_u_window * window_area) * delta_t
    new_fabric_loss = (new_u_wall * wall_area + new_u_roof * roof_area + 
                       new_u_floor * floor_exposed + new_u_window * window_area) * delta_t
    
    # Ventilation loss
    old_vent_loss = 0.33 * volume * (current_ach50 / 20 + 0.5 * (1 - current_mvhr/100)) * delta_t
    new_vent_loss = 0.33 * volume * (new_ach50 / 20 + 0.5 * (1 - new_mvhr/100)) * delta_t
    
    # Total reduction
    old_total_loss = old_fabric_loss + old_vent_loss
    new_total_loss = new_fabric_loss + new_vent_loss
    loss_reduction_percent = (1 - new_total_loss / old_total_loss) * 100 if old_total_loss > 0 else 0
    
    # Energy calculation
    heating_demand_reduction = loss_reduction_percent / 100
    efficiency_improvement = new_heating_eff / current_heating_eff - 1
    
    new_energy_kwh = current_energy_kwh * (1 - heating_demand_reduction) / (1 + efficiency_improvement)
    new_energy_kwh = max(0, new_energy_kwh - solar_gen)
    energy_saving_kwh = current_energy_kwh - new_energy_kwh
    
    # Cost calculation
    total_cost = 0
    cost_breakdown = {}
    
    wall_measure = RETROFIT_MEASURES_LIBRARY.get(measures.get("wall", "wall_none"), {})
    if wall_measure.get("cost_m2", 0) > 0:
        cost = wall_measure["cost_m2"] * wall_area
        total_cost += cost
        cost_breakdown["wall"] = cost
    
    roof_measure = RETROFIT_MEASURES_LIBRARY.get(measures.get("roof", "roof_none"), {})
    if roof_measure.get("cost_m2", 0) > 0:
        cost = roof_measure["cost_m2"] * roof_area
        total_cost += cost
        cost_breakdown["roof"] = cost
    
    floor_measure = RETROFIT_MEASURES_LIBRARY.get(measures.get("floor", "floor_none"), {})
    if floor_measure.get("cost_m2", 0) > 0:
        cost = floor_measure["cost_m2"] * floor_exposed
        total_cost += cost
        cost_breakdown["floor"] = cost
    
    window_measure = RETROFIT_MEASURES_LIBRARY.get(measures.get("window", "window_none"), {})
    if window_measure.get("cost_m2", 0) > 0:
        cost = window_measure["cost_m2"] * window_area
        total_cost += cost
        cost_breakdown["windows"] = cost
    
    for cat in ["airtightness", "ventilation", "heating", "solar"]:
        measure = RETROFIT_MEASURES_LIBRARY.get(measures.get(cat, f"{cat}_none"), {})
        if measure.get("cost_fixed", 0) > 0:
            total_cost += measure["cost_fixed"]
            cost_breakdown[cat] = measure["cost_fixed"]
    
    # Carbon calculation
    total_embodied_carbon = 0
    
    for cat in ["wall", "roof", "floor"]:
        measure = RETROFIT_MEASURES_LIBRARY.get(measures.get(cat, f"{cat}_none"), {})
        area = wall_area if cat == "wall" else roof_area if cat == "roof" else floor_exposed
        total_embodied_carbon += measure.get("carbon_kg_m2", 0) * area
    
    window_measure = RETROFIT_MEASURES_LIBRARY.get(measures.get("window", "window_none"), {})
    total_embodied_carbon += window_measure.get("carbon_kg_m2", 0) * window_area
    
    for cat in ["airtightness", "ventilation", "heating", "solar"]:
        measure = RETROFIT_MEASURES_LIBRARY.get(measures.get(cat, f"{cat}_none"), {})
        total_embodied_carbon += measure.get("carbon_kg", 0)
    
    # Operational carbon savings
    operational_carbon_saving = energy_saving_kwh * 0.2  # 0.2 kg CO2/kWh average
    
    # Payback and ROI
    annual_saving_eur = energy_saving_kwh * energy_price
    payback_years = total_cost / annual_saving_eur if annual_saving_eur > 0 else 999
    
    return {
        "measures": measures,
        "cost": {
            "total_eur": round(total_cost),
            "breakdown": {k: round(v) for k, v in cost_breakdown.items()},
            "cost_per_m2": round(total_cost / floor_area, 2)
        },
        "energy": {
            "before_kwh": round(current_energy_kwh),
            "after_kwh": round(new_energy_kwh),
            "saving_kwh": round(energy_saving_kwh),
            "saving_percent": round(energy_saving_kwh / current_energy_kwh * 100, 1) if current_energy_kwh > 0 else 0
        },
        "carbon": {
            "embodied_kg": round(total_embodied_carbon),
            "operational_saving_kg_year": round(operational_carbon_saving),
            "carbon_payback_years": round(total_embodied_carbon / operational_carbon_saving, 1) if operational_carbon_saving > 0 else 999
        },
        "financial": {
            "annual_saving_eur": round(annual_saving_eur),
            "payback_years": round(payback_years, 1),
            "npv_25yr": round(annual_saving_eur * 17.4 - total_cost)  # Simple NPV at 3%
        },
        "performance": {
            "u_wall": new_u_wall,
            "u_roof": new_u_roof,
            "u_floor": new_u_floor,
            "u_window": new_u_window,
            "airtightness_ach50": new_ach50,
            "mvhr_efficiency": new_mvhr
        }
    }


def optimize_retrofit(
    building: Dict[str, Any],
    optimization_goal: str = "balanced",
    max_budget: float = None,
    constraints: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Find optimal retrofit strategy based on goals.
    
    optimization_goal options:
    - "cost": Minimize payback period
    - "energy": Maximize energy savings
    - "carbon": Minimize lifecycle carbon
    - "balanced": Balance all factors
    """
    
    constraints = constraints or {}
    
    # Generate all reasonable combinations
    candidate_measures = []
    
    # Use simplified set of options for each category
    wall_options = ["wall_none", "wall_cavity", "wall_ewi_100", "wall_ewi_200"]
    roof_options = ["roof_none", "roof_loft_270", "roof_rafter_200"]
    floor_options = ["floor_none", "floor_suspended"]
    window_options = ["window_none", "window_double", "window_triple"]
    air_options = ["air_none", "air_standard", "air_excellent"]
    vent_options = ["vent_none", "vent_mvhr_basic"]
    heat_options = ["heat_none", "heat_ashp_basic"]
    solar_options = ["solar_none", "solar_4kw"]
    
    # Generate combinations
    all_candidates = []
    
    for wall in wall_options:
        for roof in roof_options:
            for floor in floor_options:
                for window in window_options:
                    for air in air_options:
                        for vent in vent_options:
                            for heat in heat_options:
                                for solar in solar_options:
                                    measures = {
                                        "wall": wall,
                                        "roof": roof,
                                        "floor": floor,
                                        "window": window,
                                        "airtightness": air,
                                        "ventilation": vent,
                                        "heating": heat,
                                        "solar": solar
                                    }
                                    
                                    # Skip if doing nothing
                                    if all(m.endswith("_none") for m in measures.values()):
                                        continue
                                    
                                    impact = calculate_retrofit_impact(building, measures)
                                    
                                    # Apply budget constraint
                                    if max_budget and impact["cost"]["total_eur"] > max_budget:
                                        continue
                                    
                                    # Calculate score based on goal
                                    if optimization_goal == "cost":
                                        score = -impact["financial"]["payback_years"]
                                    elif optimization_goal == "energy":
                                        score = impact["energy"]["saving_percent"]
                                    elif optimization_goal == "carbon":
                                        # Lifecycle carbon (embodied - 25yr savings)
                                        lifecycle_carbon = impact["carbon"]["embodied_kg"] - impact["carbon"]["operational_saving_kg_year"] * 25
                                        score = -lifecycle_carbon
                                    else:  # balanced
                                        # Weighted score
                                        score = (
                                            impact["energy"]["saving_percent"] * 0.3 +
                                            (100 - min(impact["financial"]["payback_years"], 30) * 3.33) * 0.3 +
                                            impact["financial"]["npv_25yr"] / 1000 * 0.2 +
                                            (100 - impact["carbon"]["carbon_payback_years"] * 10) * 0.2
                                        )
                                    
                                    impact["optimization_score"] = round(score, 2)
                                    all_candidates.append(impact)
    
    # Sort by score
    all_candidates.sort(key=lambda x: x["optimization_score"], reverse=True)
    
    # Get top recommendations
    optimal = all_candidates[0] if all_candidates else None
    alternatives = all_candidates[1:4] if len(all_candidates) > 1 else []
    
    # Generate human-readable measure names
    def get_measure_names(measures: Dict[str, str]) -> List[str]:
        names = []
        for cat, measure_id in measures.items():
            measure = RETROFIT_MEASURES_LIBRARY.get(measure_id, {})
            if not measure_id.endswith("_none") and measure.get("name"):
                names.append(measure["name"])
        return names
    
    if optimal:
        optimal["measure_names"] = get_measure_names(optimal["measures"])
    
    for alt in alternatives:
        alt["measure_names"] = get_measure_names(alt["measures"])
    
    return {
        "optimization_goal": optimization_goal,
        "budget_constraint": max_budget,
        "candidates_evaluated": len(all_candidates),
        "optimal_solution": optimal,
        "alternatives": alternatives,
        "recommendation": {
            "summary": f"Optimal {optimization_goal} strategy with {optimal['energy']['saving_percent']}% energy saving" if optimal else "No viable solution found",
            "investment": optimal["cost"]["total_eur"] if optimal else 0,
            "payback": optimal["financial"]["payback_years"] if optimal else 0
        }
    }


def get_optimization_presets() -> List[Dict[str, Any]]:
    """Get predefined optimization presets"""
    return [
        {
            "id": "quick_wins",
            "name": "Quick Wins",
            "description": "Measures with shortest payback period",
            "optimization_goal": "cost",
            "typical_payback": "3-5 years"
        },
        {
            "id": "max_savings",
            "name": "Maximum Savings",
            "description": "Maximize energy and cost savings",
            "optimization_goal": "energy",
            "typical_saving": "60-80%"
        },
        {
            "id": "low_carbon",
            "name": "Low Carbon",
            "description": "Minimize lifecycle carbon impact",
            "optimization_goal": "carbon",
            "focus": "Embodied + operational carbon"
        },
        {
            "id": "balanced",
            "name": "Balanced Approach",
            "description": "Optimal balance of cost, energy, and carbon",
            "optimization_goal": "balanced",
            "typical_saving": "50-70%"
        }
    ]

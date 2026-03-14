# Retrofit Scenario Comparison Engine
# Compare multiple retrofit scenarios side by side

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import copy

class ScenarioType(str, Enum):
    BASELINE = "baseline"
    MINIMAL = "minimal"
    STANDARD = "standard"
    ENHANCED = "enhanced"
    DEEP_RETROFIT = "deep_retrofit"
    PASSIVE_HOUSE = "passive_house"
    CUSTOM = "custom"

# Preset scenarios
SCENARIO_PRESETS = {
    ScenarioType.BASELINE.value: {
        "name": "Baseline (As-Is)",
        "description": "Current building condition with no improvements",
        "measures": []
    },
    ScenarioType.MINIMAL.value: {
        "name": "Minimal Intervention",
        "description": "Low-cost, quick-win measures only",
        "target_u_wall": None,  # No change
        "target_u_roof": 0.16,  # Top up loft insulation
        "target_u_window": None,
        "target_n50": None,
        "measures": ["loft_insulation_mineral_wool", "draught_proofing"]
    },
    ScenarioType.STANDARD.value: {
        "name": "Standard Retrofit",
        "description": "Common retrofit package meeting current building regulations",
        "target_u_wall": 0.30,
        "target_u_roof": 0.16,
        "target_u_window": 1.4,
        "target_n50": 5,
        "measures": ["cavity_wall_insulation", "loft_insulation_mineral_wool", "double_glazing_upgrade", "mev_system"]
    },
    ScenarioType.ENHANCED.value: {
        "name": "Enhanced Retrofit",
        "description": "Above-regulation performance with improved comfort",
        "target_u_wall": 0.22,
        "target_u_roof": 0.13,
        "target_u_window": 1.2,
        "target_n50": 3,
        "measures": ["external_wall_insulation_eps", "loft_insulation_mineral_wool", "double_glazing_upgrade", "mvhr_system", "thermal_break_window_reveal"]
    },
    ScenarioType.DEEP_RETROFIT.value: {
        "name": "Deep Retrofit",
        "description": "Comprehensive upgrade targeting high performance",
        "target_u_wall": 0.18,
        "target_u_roof": 0.10,
        "target_u_window": 0.8,
        "target_n50": 1.5,
        "measures": ["external_wall_insulation_mineral_wool", "rafter_insulation", "triple_glazing", "mvhr_system", "thermal_break_window_reveal", "balcony_thermal_break"]
    },
    ScenarioType.PASSIVE_HOUSE.value: {
        "name": "EnerPHit / Passive House Retrofit",
        "description": "Meeting Passive House retrofit standards",
        "target_u_wall": 0.15,
        "target_u_roof": 0.10,
        "target_u_window": 0.8,
        "target_n50": 1.0,
        "target_heating_demand": 25,  # kWh/m²/year
        "measures": ["external_wall_insulation_mineral_wool", "rafter_insulation", "triple_glazing", "mvhr_system", "thermal_break_window_reveal", "balcony_thermal_break", "floor_insulation"]
    }
}


def create_baseline_scenario(building_data: Dict) -> Dict[str, Any]:
    """
    Create baseline scenario from current building data
    """
    # Calculate current heat loss
    heat_loss = calculate_heat_loss(building_data)
    energy_demand = calculate_energy_demand(building_data, heat_loss)
    
    return {
        "id": "scenario_baseline",
        "type": ScenarioType.BASELINE.value,
        "name": "Current Building",
        "description": "Existing building without any retrofit measures",
        "measures": [],
        "building_performance": {
            "wall_u_value": building_data.get("wall_u_value", 1.5),
            "roof_u_value": building_data.get("roof_u_value", 0.5),
            "floor_u_value": building_data.get("floor_u_value", 0.8),
            "window_u_value": building_data.get("window_u_value", 2.8),
            "n50": building_data.get("n50", 10),
            "ventilation_type": building_data.get("ventilation_type", "natural")
        },
        "results": {
            "total_heat_loss_w_k": round(heat_loss["total"], 1),
            "annual_heating_demand_kwh": round(energy_demand, 0),
            "heating_demand_kwh_m2": round(energy_demand / building_data.get("floor_area", 100), 1),
            "annual_heating_cost": round(energy_demand * building_data.get("energy_price", 0.10), 0),
            "annual_co2_kg": round(energy_demand * building_data.get("co2_factor", 0.21), 0),
            "epc_rating": estimate_epc_rating(energy_demand / building_data.get("floor_area", 100)),
            "condensation_risk": assess_condensation_risk_simple(building_data),
            "comfort_score": calculate_comfort_score(building_data)
        },
        "costs": {
            "retrofit_cost": 0,
            "annual_running_cost": round(energy_demand * building_data.get("energy_price", 0.10), 0)
        }
    }


def create_retrofit_scenario(
    building_data: Dict,
    scenario_type: str,
    custom_measures: List[str] = None,
    custom_targets: Dict = None
) -> Dict[str, Any]:
    """
    Create a retrofit scenario based on preset or custom configuration
    """
    # Get preset or use custom
    if scenario_type == ScenarioType.CUSTOM.value:
        preset = {
            "name": "Custom Scenario",
            "description": "Custom retrofit configuration",
            "measures": custom_measures or [],
            **(custom_targets or {})
        }
    else:
        preset = SCENARIO_PRESETS.get(scenario_type, SCENARIO_PRESETS[ScenarioType.STANDARD.value])
    
    # Calculate improved building performance
    improved_data = apply_scenario_improvements(building_data, preset)
    
    # Calculate new heat loss and energy demand
    heat_loss = calculate_heat_loss(improved_data)
    energy_demand = calculate_energy_demand(improved_data, heat_loss)
    
    # Calculate costs
    retrofit_cost = estimate_retrofit_cost(building_data, preset)
    
    # Calculate savings compared to baseline
    baseline_demand = calculate_energy_demand(
        building_data, 
        calculate_heat_loss(building_data)
    )
    annual_savings = baseline_demand - energy_demand
    energy_price = building_data.get("energy_price", 0.10)
    
    return {
        "id": f"scenario_{scenario_type}",
        "type": scenario_type,
        "name": preset.get("name", scenario_type.replace("_", " ").title()),
        "description": preset.get("description", ""),
        "measures": preset.get("measures", []),
        "building_performance": {
            "wall_u_value": improved_data.get("wall_u_value"),
            "roof_u_value": improved_data.get("roof_u_value"),
            "floor_u_value": improved_data.get("floor_u_value"),
            "window_u_value": improved_data.get("window_u_value"),
            "n50": improved_data.get("n50"),
            "ventilation_type": improved_data.get("ventilation_type")
        },
        "results": {
            "total_heat_loss_w_k": round(heat_loss["total"], 1),
            "annual_heating_demand_kwh": round(energy_demand, 0),
            "heating_demand_kwh_m2": round(energy_demand / building_data.get("floor_area", 100), 1),
            "annual_heating_cost": round(energy_demand * energy_price, 0),
            "annual_co2_kg": round(energy_demand * building_data.get("co2_factor", 0.21), 0),
            "epc_rating": estimate_epc_rating(energy_demand / building_data.get("floor_area", 100)),
            "condensation_risk": assess_condensation_risk_simple(improved_data),
            "comfort_score": calculate_comfort_score(improved_data)
        },
        "costs": {
            "retrofit_cost": round(retrofit_cost, 0),
            "annual_running_cost": round(energy_demand * energy_price, 0),
            "annual_savings": round(annual_savings * energy_price, 0),
            "payback_years": round(retrofit_cost / (annual_savings * energy_price), 1) if annual_savings > 0 else 999
        },
        "improvements": {
            "energy_reduction_percent": round((1 - energy_demand / baseline_demand) * 100, 1) if baseline_demand > 0 else 0,
            "co2_reduction_percent": round((1 - energy_demand / baseline_demand) * 100, 1) if baseline_demand > 0 else 0,
            "comfort_improvement": "significant" if calculate_comfort_score(improved_data) > calculate_comfort_score(building_data) + 20 else "moderate"
        }
    }


def compare_scenarios(building_data: Dict, scenario_types: List[str] = None) -> Dict[str, Any]:
    """
    Compare multiple retrofit scenarios for a building
    
    Args:
        building_data: Current building data
        scenario_types: List of scenario types to compare (default: all presets)
    
    Returns:
        Comparison data with all scenarios and metrics
    """
    if not scenario_types:
        scenario_types = [ScenarioType.BASELINE.value, ScenarioType.MINIMAL.value, 
                        ScenarioType.STANDARD.value, ScenarioType.ENHANCED.value]
    
    scenarios = []
    
    # Always include baseline
    baseline = create_baseline_scenario(building_data)
    scenarios.append(baseline)
    
    # Create other scenarios
    for stype in scenario_types:
        if stype != ScenarioType.BASELINE.value:
            scenario = create_retrofit_scenario(building_data, stype)
            scenarios.append(scenario)
    
    # Generate comparison metrics
    comparison = generate_comparison_metrics(scenarios, baseline)
    
    # Generate recommendations
    recommendations = generate_scenario_recommendations(scenarios, building_data)
    
    return {
        "building_summary": {
            "floor_area": building_data.get("floor_area", 100),
            "building_type": building_data.get("building_type", "residential"),
            "year_built": building_data.get("year_built", 1970),
            "location": building_data.get("location", "Unknown")
        },
        "scenarios": scenarios,
        "comparison": comparison,
        "recommendations": recommendations,
        "optimal_scenario": find_optimal_scenario(scenarios)
    }


def generate_comparison_metrics(scenarios: List[Dict], baseline: Dict) -> Dict[str, Any]:
    """Generate comparison metrics table"""
    metrics = {
        "energy_demand": [],
        "heating_cost": [],
        "co2_emissions": [],
        "comfort_score": [],
        "retrofit_cost": [],
        "payback_years": [],
        "epc_rating": []
    }
    
    baseline_demand = baseline["results"]["annual_heating_demand_kwh"]
    
    for scenario in scenarios:
        name = scenario["name"]
        results = scenario["results"]
        costs = scenario["costs"]
        
        metrics["energy_demand"].append({
            "scenario": name,
            "value": results["annual_heating_demand_kwh"],
            "unit": "kWh/year",
            "reduction_percent": round((1 - results["annual_heating_demand_kwh"] / baseline_demand) * 100, 1) if baseline_demand > 0 else 0
        })
        
        metrics["heating_cost"].append({
            "scenario": name,
            "value": results["annual_heating_cost"],
            "unit": "€/year"
        })
        
        metrics["co2_emissions"].append({
            "scenario": name,
            "value": results["annual_co2_kg"],
            "unit": "kg CO₂/year"
        })
        
        metrics["comfort_score"].append({
            "scenario": name,
            "value": results["comfort_score"],
            "unit": "/100"
        })
        
        metrics["retrofit_cost"].append({
            "scenario": name,
            "value": costs["retrofit_cost"],
            "unit": "€"
        })
        
        metrics["payback_years"].append({
            "scenario": name,
            "value": costs.get("payback_years", 0),
            "unit": "years"
        })
        
        metrics["epc_rating"].append({
            "scenario": name,
            "value": results["epc_rating"],
            "unit": ""
        })
    
    return metrics


def generate_scenario_recommendations(scenarios: List[Dict], building_data: Dict) -> List[Dict]:
    """Generate recommendations based on scenario comparison"""
    recommendations = []
    
    # Find best value scenario
    valid_scenarios = [s for s in scenarios if s["costs"]["retrofit_cost"] > 0]
    if valid_scenarios:
        best_value = min(valid_scenarios, key=lambda x: x["costs"].get("payback_years", 999))
        recommendations.append({
            "type": "best_value",
            "scenario": best_value["name"],
            "reason": f"Best payback period of {best_value['costs'].get('payback_years', 'N/A')} years"
        })
    
    # Find highest energy savings
    if valid_scenarios:
        best_savings = max(valid_scenarios, key=lambda x: x.get("improvements", {}).get("energy_reduction_percent", 0))
        recommendations.append({
            "type": "highest_savings",
            "scenario": best_savings["name"],
            "reason": f"Achieves {best_savings.get('improvements', {}).get('energy_reduction_percent', 0)}% energy reduction"
        })
    
    # EPC improvement recommendation
    baseline_epc = scenarios[0]["results"]["epc_rating"] if scenarios else "G"
    for scenario in scenarios[1:]:
        if scenario["results"]["epc_rating"] < baseline_epc:
            recommendations.append({
                "type": "epc_improvement",
                "scenario": scenario["name"],
                "reason": f"Improves EPC from {baseline_epc} to {scenario['results']['epc_rating']}"
            })
            break
    
    return recommendations


def find_optimal_scenario(scenarios: List[Dict]) -> Dict[str, Any]:
    """Find the optimal scenario based on multiple criteria"""
    valid_scenarios = [s for s in scenarios if s["costs"]["retrofit_cost"] > 0]
    
    if not valid_scenarios:
        return {"scenario": None, "reason": "No retrofit scenarios to compare"}
    
    # Score each scenario
    for scenario in valid_scenarios:
        score = 0
        
        # Energy reduction (max 30 points)
        reduction = scenario.get("improvements", {}).get("energy_reduction_percent", 0)
        score += min(30, reduction * 0.5)
        
        # Payback period (max 30 points, better if shorter)
        payback = scenario["costs"].get("payback_years", 50)
        score += max(0, 30 - payback * 2)
        
        # Comfort improvement (max 20 points)
        comfort = scenario["results"].get("comfort_score", 50)
        score += comfort * 0.2
        
        # Low condensation risk (max 20 points)
        cond_risk = scenario["results"].get("condensation_risk", "medium")
        risk_scores = {"low": 20, "medium": 10, "high": 0}
        score += risk_scores.get(cond_risk, 10)
        
        scenario["_optimization_score"] = score
    
    optimal = max(valid_scenarios, key=lambda x: x.get("_optimization_score", 0))
    
    return {
        "scenario": optimal["name"],
        "type": optimal["type"],
        "score": round(optimal.get("_optimization_score", 0), 1),
        "reason": f"Best balance of cost ({optimal['costs']['retrofit_cost']}€), savings ({optimal.get('improvements', {}).get('energy_reduction_percent', 0)}%), and comfort"
    }


# Helper functions
def calculate_heat_loss(building_data: Dict) -> Dict[str, float]:
    """Calculate heat loss through building elements"""
    wall_u = building_data.get("wall_u_value", 1.5)
    roof_u = building_data.get("roof_u_value", 0.5)
    floor_u = building_data.get("floor_u_value", 0.8)
    window_u = building_data.get("window_u_value", 2.8)
    
    wall_area = building_data.get("wall_area", 150)
    roof_area = building_data.get("roof_area", 75)
    floor_area = building_data.get("floor_area", 100)
    window_area = building_data.get("window_area", 20)
    
    volume = building_data.get("volume", floor_area * 2.5)
    n50 = building_data.get("n50", 10)
    
    wall_loss = wall_u * wall_area
    roof_loss = roof_u * roof_area
    floor_loss = floor_u * floor_area * 0.7  # Reduced for ground contact
    window_loss = window_u * window_area
    
    # Infiltration loss (n50/20 gives approximate natural ACH)
    ach = n50 / 20
    ventilation_loss = 0.33 * volume * ach
    
    return {
        "walls": wall_loss,
        "roof": roof_loss,
        "floor": floor_loss,
        "windows": window_loss,
        "ventilation": ventilation_loss,
        "total": wall_loss + roof_loss + floor_loss + window_loss + ventilation_loss
    }


def calculate_energy_demand(building_data: Dict, heat_loss: Dict) -> float:
    """Calculate annual heating energy demand"""
    hdd = building_data.get("heating_degree_days", 2500)
    total_hlc = heat_loss["total"]  # W/K
    
    # Annual heating demand = HLC * HDD * 24 / 1000 (to get kWh)
    # With efficiency factor
    efficiency = building_data.get("heating_efficiency", 0.90)
    demand = (total_hlc * hdd * 24) / (1000 * efficiency)
    
    return demand


def apply_scenario_improvements(building_data: Dict, preset: Dict) -> Dict:
    """Apply scenario improvements to building data"""
    improved = copy.deepcopy(building_data)
    
    if preset.get("target_u_wall"):
        improved["wall_u_value"] = min(improved.get("wall_u_value", 1.5), preset["target_u_wall"])
    
    if preset.get("target_u_roof"):
        improved["roof_u_value"] = min(improved.get("roof_u_value", 0.5), preset["target_u_roof"])
    
    if preset.get("target_u_window"):
        improved["window_u_value"] = min(improved.get("window_u_value", 2.8), preset["target_u_window"])
    
    if preset.get("target_n50"):
        improved["n50"] = min(improved.get("n50", 10), preset["target_n50"])
    
    # Update ventilation type if MVHR is included
    if "mvhr_system" in preset.get("measures", []):
        improved["ventilation_type"] = "mvhr"
    elif "mev_system" in preset.get("measures", []):
        improved["ventilation_type"] = "mev"
    
    return improved


def estimate_retrofit_cost(building_data: Dict, preset: Dict) -> float:
    """Estimate total retrofit cost for a scenario"""
    cost = 0
    floor_area = building_data.get("floor_area", 100)
    wall_area = building_data.get("wall_area", 150)
    window_area = building_data.get("window_area", 20)
    
    # Cost estimates per measure
    measure_costs = {
        "cavity_wall_insulation": wall_area * 15,
        "external_wall_insulation_eps": wall_area * 120,
        "external_wall_insulation_mineral_wool": wall_area * 140,
        "internal_wall_insulation_rigid": wall_area * 60,
        "loft_insulation_mineral_wool": floor_area * 15,
        "rafter_insulation": floor_area * 80,
        "double_glazing_upgrade": window_area * 450,
        "triple_glazing": window_area * 600,
        "secondary_glazing": window_area * 180,
        "mvhr_system": 5000,
        "mev_system": 1500,
        "thermal_break_window_reveal": 40 * 20,  # 20m of reveals
        "balcony_thermal_break": 2000,
        "draught_proofing": 500,
        "floor_insulation": floor_area * 40
    }
    
    for measure in preset.get("measures", []):
        cost += measure_costs.get(measure, 0)
    
    return cost


def estimate_epc_rating(kwh_m2: float) -> str:
    """Estimate EPC rating from energy demand per m²"""
    if kwh_m2 <= 25:
        return "A"
    elif kwh_m2 <= 50:
        return "B"
    elif kwh_m2 <= 75:
        return "C"
    elif kwh_m2 <= 100:
        return "D"
    elif kwh_m2 <= 125:
        return "E"
    elif kwh_m2 <= 150:
        return "F"
    else:
        return "G"


def assess_condensation_risk_simple(building_data: Dict) -> str:
    """Simple condensation risk assessment"""
    wall_u = building_data.get("wall_u_value", 1.5)
    n50 = building_data.get("n50", 10)
    vent_type = building_data.get("ventilation_type", "natural")
    
    if wall_u > 1.2 and vent_type == "natural":
        return "high"
    elif wall_u > 0.5 and n50 < 5 and vent_type == "natural":
        return "high"
    elif wall_u > 0.8 or (n50 < 5 and vent_type not in ["mvhr", "mev"]):
        return "medium"
    else:
        return "low"


def calculate_comfort_score(building_data: Dict) -> int:
    """Calculate comfort score 0-100"""
    score = 50  # Base score
    
    # Wall U-value impact
    wall_u = building_data.get("wall_u_value", 1.5)
    if wall_u < 0.3:
        score += 20
    elif wall_u < 0.5:
        score += 15
    elif wall_u < 1.0:
        score += 5
    elif wall_u > 1.5:
        score -= 10
    
    # Window U-value impact
    window_u = building_data.get("window_u_value", 2.8)
    if window_u < 1.0:
        score += 15
    elif window_u < 1.5:
        score += 10
    elif window_u > 3.0:
        score -= 10
    
    # Airtightness and ventilation
    n50 = building_data.get("n50", 10)
    vent_type = building_data.get("ventilation_type", "natural")
    
    if n50 < 3 and vent_type == "mvhr":
        score += 15
    elif n50 > 10:
        score -= 5
    
    return max(0, min(100, score))


def get_scenario_presets() -> List[Dict]:
    """Return all scenario presets for frontend"""
    return [
        {"id": k, "name": v["name"], "description": v["description"]}
        for k, v in SCENARIO_PRESETS.items()
    ]

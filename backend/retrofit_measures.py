# Retrofit Measure Library + Smart Recommendation Engine
# Library of retrofit measures with automatic recommendations

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class MeasureCategory(str, Enum):
    WALL_INSULATION = "wall_insulation"
    ROOF_INSULATION = "roof_insulation"
    FLOOR_INSULATION = "floor_insulation"
    WINDOWS = "windows"
    DOORS = "doors"
    AIRTIGHTNESS = "airtightness"
    VENTILATION = "ventilation"
    HEATING = "heating"
    THERMAL_BRIDGE = "thermal_bridge"
    RENEWABLE = "renewable"

class InsulationPosition(str, Enum):
    EXTERNAL = "external"
    INTERNAL = "internal"
    CAVITY = "cavity"

# Comprehensive Retrofit Measure Database
RETROFIT_MEASURES = {
    # WALL INSULATION
    "external_wall_insulation_eps": {
        "id": "external_wall_insulation_eps",
        "name": "External Wall Insulation (EPS)",
        "category": MeasureCategory.WALL_INSULATION.value,
        "position": InsulationPosition.EXTERNAL.value,
        "description": "External wall insulation using expanded polystyrene with render finish",
        "u_value_achievable": 0.22,
        "typical_thickness_mm": 100,
        "lambda_value": 0.038,
        "cost_per_m2": {"low": 80, "mid": 120, "high": 160},
        "lifespan_years": 30,
        "energy_savings_percent": {"poor_wall": 45, "average_wall": 35, "good_wall": 20},
        "comfort_improvement": "high",
        "condensation_risk": "low",
        "disruption_level": "medium",
        "pros": ["Continuous insulation", "Eliminates thermal bridges", "Protects existing wall", "No internal space loss"],
        "cons": ["Changes external appearance", "May require planning permission", "Higher cost than internal"],
        "suitable_for": ["solid_wall", "cavity_wall", "concrete", "timber_frame"],
        "not_suitable_for": ["listed_building", "conservation_area"]
    },
    "external_wall_insulation_mineral_wool": {
        "id": "external_wall_insulation_mineral_wool",
        "name": "External Wall Insulation (Mineral Wool)",
        "category": MeasureCategory.WALL_INSULATION.value,
        "position": InsulationPosition.EXTERNAL.value,
        "description": "External wall insulation using mineral wool with breathable render",
        "u_value_achievable": 0.20,
        "typical_thickness_mm": 120,
        "lambda_value": 0.035,
        "cost_per_m2": {"low": 100, "mid": 140, "high": 180},
        "lifespan_years": 40,
        "energy_savings_percent": {"poor_wall": 50, "average_wall": 40, "good_wall": 25},
        "comfort_improvement": "high",
        "condensation_risk": "low",
        "disruption_level": "medium",
        "pros": ["Breathable system", "Fire resistant", "Good for traditional buildings", "Acoustic benefits"],
        "cons": ["Thicker than EPS", "Higher material cost"],
        "suitable_for": ["solid_wall", "stone_wall", "traditional_construction"],
        "not_suitable_for": ["very_exposed_locations"]
    },
    "internal_wall_insulation_rigid": {
        "id": "internal_wall_insulation_rigid",
        "name": "Internal Wall Insulation (Rigid Board)",
        "category": MeasureCategory.WALL_INSULATION.value,
        "position": InsulationPosition.INTERNAL.value,
        "description": "Internal insulation using PIR/PUR rigid boards with plasterboard finish",
        "u_value_achievable": 0.30,
        "typical_thickness_mm": 60,
        "lambda_value": 0.022,
        "cost_per_m2": {"low": 40, "mid": 60, "high": 90},
        "lifespan_years": 25,
        "energy_savings_percent": {"poor_wall": 35, "average_wall": 25, "good_wall": 15},
        "comfort_improvement": "medium",
        "condensation_risk": "medium",
        "disruption_level": "high",
        "pros": ["No planning issues", "Lower cost", "Room-by-room installation"],
        "cons": ["Reduces room size", "Requires moving radiators/sockets", "Thermal bridge at junctions", "Condensation risk"],
        "suitable_for": ["solid_wall", "single_room_upgrade", "listed_building"],
        "not_suitable_for": ["small_rooms", "high_humidity_spaces"]
    },
    "cavity_wall_insulation": {
        "id": "cavity_wall_insulation",
        "name": "Cavity Wall Insulation",
        "category": MeasureCategory.WALL_INSULATION.value,
        "position": InsulationPosition.CAVITY.value,
        "description": "Blown insulation into existing cavity (mineral wool, EPS beads, or foam)",
        "u_value_achievable": 0.50,
        "typical_thickness_mm": 50,
        "lambda_value": 0.040,
        "cost_per_m2": {"low": 8, "mid": 15, "high": 25},
        "lifespan_years": 25,
        "energy_savings_percent": {"poor_wall": 25, "average_wall": 20, "good_wall": 10},
        "comfort_improvement": "medium",
        "condensation_risk": "low",
        "disruption_level": "low",
        "pros": ["Quick installation", "Low cost", "No space loss", "Minimal disruption"],
        "cons": ["Limited U-value improvement", "Moisture bridging in exposed areas", "Not suitable for narrow cavities"],
        "suitable_for": ["cavity_wall_50mm_plus", "post_1920_construction"],
        "not_suitable_for": ["narrow_cavity", "exposed_location", "pre_1920"]
    },
    
    # ROOF INSULATION
    "loft_insulation_mineral_wool": {
        "id": "loft_insulation_mineral_wool",
        "name": "Loft Insulation (Mineral Wool)",
        "category": MeasureCategory.ROOF_INSULATION.value,
        "description": "Mineral wool quilt insulation laid between and over ceiling joists",
        "u_value_achievable": 0.13,
        "typical_thickness_mm": 300,
        "lambda_value": 0.044,
        "cost_per_m2": {"low": 8, "mid": 15, "high": 25},
        "lifespan_years": 40,
        "energy_savings_percent": {"no_insulation": 45, "100mm": 25, "200mm": 10},
        "comfort_improvement": "high",
        "condensation_risk": "low",
        "disruption_level": "low",
        "pros": ["Very cost effective", "DIY possible", "Quick installation"],
        "cons": ["Loft becomes cold space", "May block eaves ventilation"],
        "suitable_for": ["accessible_loft", "cold_roof"],
        "not_suitable_for": ["room_in_roof", "flat_roof"]
    },
    "rafter_insulation": {
        "id": "rafter_insulation",
        "name": "Rafter-Level Insulation",
        "category": MeasureCategory.ROOF_INSULATION.value,
        "description": "Insulation at rafter level for habitable loft space",
        "u_value_achievable": 0.18,
        "typical_thickness_mm": 150,
        "lambda_value": 0.022,
        "cost_per_m2": {"low": 50, "mid": 80, "high": 120},
        "lifespan_years": 30,
        "energy_savings_percent": {"uninsulated": 40, "partial": 25},
        "comfort_improvement": "high",
        "condensation_risk": "medium",
        "disruption_level": "high",
        "pros": ["Maintains usable loft space", "Warm roof construction"],
        "cons": ["More complex installation", "Ventilation requirements", "Higher cost"],
        "suitable_for": ["room_in_roof", "loft_conversion"],
        "not_suitable_for": ["shallow_rafters"]
    },
    
    # WINDOWS
    "double_glazing_upgrade": {
        "id": "double_glazing_upgrade",
        "name": "Double Glazing Replacement",
        "category": MeasureCategory.WINDOWS.value,
        "description": "Replace existing windows with modern A-rated double glazing",
        "u_value_achievable": 1.4,
        "cost_per_m2": {"low": 300, "mid": 450, "high": 650},
        "lifespan_years": 25,
        "energy_savings_percent": {"single_glazed": 35, "old_double": 15},
        "comfort_improvement": "high",
        "condensation_risk": "low",
        "disruption_level": "medium",
        "pros": ["Improved comfort", "Reduced noise", "Reduced condensation", "Better security"],
        "cons": ["High cost", "May not suit historic buildings"],
        "suitable_for": ["any_building"],
        "not_suitable_for": []
    },
    "triple_glazing": {
        "id": "triple_glazing",
        "name": "Triple Glazing",
        "category": MeasureCategory.WINDOWS.value,
        "description": "High-performance triple glazed windows with warm edge spacer",
        "u_value_achievable": 0.8,
        "cost_per_m2": {"low": 450, "mid": 600, "high": 850},
        "lifespan_years": 30,
        "energy_savings_percent": {"single_glazed": 50, "double_glazed": 20},
        "comfort_improvement": "very_high",
        "condensation_risk": "very_low",
        "disruption_level": "medium",
        "pros": ["Excellent thermal performance", "Superior comfort", "Best acoustic performance"],
        "cons": ["High cost", "Heavier frames", "May not suit all buildings"],
        "suitable_for": ["new_build", "deep_retrofit", "passive_house"],
        "not_suitable_for": ["budget_retrofit"]
    },
    "secondary_glazing": {
        "id": "secondary_glazing",
        "name": "Secondary Glazing",
        "category": MeasureCategory.WINDOWS.value,
        "description": "Add secondary glazing unit inside existing windows",
        "u_value_achievable": 1.8,
        "cost_per_m2": {"low": 100, "mid": 180, "high": 300},
        "lifespan_years": 20,
        "energy_savings_percent": {"single_glazed": 25},
        "comfort_improvement": "medium",
        "condensation_risk": "medium",
        "disruption_level": "low",
        "pros": ["Preserves existing windows", "Good for listed buildings", "Good acoustic improvement"],
        "cons": ["Reduces openable area", "Needs cleaning between panes", "Condensation between panes possible"],
        "suitable_for": ["listed_building", "conservation_area", "sash_windows"],
        "not_suitable_for": ["modern_buildings"]
    },
    
    # VENTILATION
    "mvhr_system": {
        "id": "mvhr_system",
        "name": "MVHR (Mechanical Ventilation with Heat Recovery)",
        "category": MeasureCategory.VENTILATION.value,
        "description": "Whole-house mechanical ventilation with 90%+ heat recovery",
        "cost_per_unit": {"low": 3000, "mid": 5000, "high": 8000},
        "running_cost_per_year": 50,
        "heat_recovery_efficiency": 0.90,
        "lifespan_years": 20,
        "energy_savings_percent": {"natural_vent": 25, "extract_only": 15},
        "comfort_improvement": "very_high",
        "iaq_improvement": "very_high",
        "disruption_level": "high",
        "pros": ["Excellent IAQ", "Heat recovery", "Filtered air", "Constant fresh air"],
        "cons": ["High upfront cost", "Ductwork required", "Filter maintenance", "Noise if poorly installed"],
        "suitable_for": ["airtight_building", "new_build", "whole_house_retrofit"],
        "not_suitable_for": ["leaky_building", "single_room"]
    },
    "mev_system": {
        "id": "mev_system",
        "name": "MEV (Mechanical Extract Ventilation)",
        "category": MeasureCategory.VENTILATION.value,
        "description": "Centralised extract system with continuous low-level extraction",
        "cost_per_unit": {"low": 800, "mid": 1500, "high": 2500},
        "running_cost_per_year": 30,
        "lifespan_years": 15,
        "energy_savings_percent": {"natural_vent": 5},
        "comfort_improvement": "medium",
        "iaq_improvement": "high",
        "disruption_level": "medium",
        "pros": ["Good IAQ", "Simpler than MVHR", "Lower cost", "Quieter operation"],
        "cons": ["No heat recovery", "Requires background ventilators"],
        "suitable_for": ["moderate_airtightness", "retrofit"],
        "not_suitable_for": ["very_airtight_building"]
    },
    
    # THERMAL BRIDGE
    "thermal_break_window_reveal": {
        "id": "thermal_break_window_reveal",
        "name": "Insulated Window Reveals",
        "category": MeasureCategory.THERMAL_BRIDGE.value,
        "description": "Insulated reveals and returns around windows to reduce thermal bridging",
        "psi_improvement": 0.10,
        "cost_per_linear_m": {"low": 30, "mid": 50, "high": 80},
        "lifespan_years": 25,
        "pros": ["Reduces cold spots", "Prevents condensation at windows", "Improves comfort"],
        "cons": ["Reduces light opening slightly", "Requires careful installation"],
        "suitable_for": ["any_window"],
        "not_suitable_for": []
    },
    "balcony_thermal_break": {
        "id": "balcony_thermal_break",
        "name": "Balcony Thermal Break Connector",
        "category": MeasureCategory.THERMAL_BRIDGE.value,
        "description": "Structural thermal break connectors for cantilevered balconies (e.g., Schöck Isokorb)",
        "psi_improvement": 0.60,
        "cost_per_unit": {"low": 200, "mid": 350, "high": 500},
        "lifespan_years": 50,
        "pros": ["Dramatically reduces balcony thermal bridge", "Prevents condensation", "Structural solution"],
        "cons": ["High cost", "Requires structural integration", "Best for new construction"],
        "suitable_for": ["new_build", "major_renovation", "balcony_replacement"],
        "not_suitable_for": ["minor_retrofit"]
    }
}


def get_all_measures() -> List[Dict]:
    """Return all retrofit measures"""
    return list(RETROFIT_MEASURES.values())


def get_measures_by_category(category: str) -> List[Dict]:
    """Return measures filtered by category"""
    return [m for m in RETROFIT_MEASURES.values() if m.get("category") == category]


def get_measure_by_id(measure_id: str) -> Optional[Dict]:
    """Return a specific measure by ID"""
    return RETROFIT_MEASURES.get(measure_id)


def get_all_categories() -> List[Dict]:
    """Return all measure categories"""
    return [
        {"id": mc.value, "name": mc.value.replace("_", " ").title()}
        for mc in MeasureCategory
    ]


def calculate_measure_impact(
    measure: Dict,
    building_data: Dict,
    regional_costs: Dict = None
) -> Dict[str, Any]:
    """
    Calculate the impact of a retrofit measure for a specific building
    """
    # Get cost estimates
    cost_level = regional_costs.get("cost_level", "mid") if regional_costs else "mid"
    currency_factor = regional_costs.get("currency_factor", 1.0) if regional_costs else 1.0
    
    # Calculate costs based on measure type
    if "cost_per_m2" in measure:
        area = building_data.get("applicable_area", 100)
        unit_cost = measure["cost_per_m2"].get(cost_level, measure["cost_per_m2"]["mid"])
        total_cost = unit_cost * area * currency_factor
    elif "cost_per_unit" in measure:
        unit_cost = measure["cost_per_unit"].get(cost_level, measure["cost_per_unit"]["mid"])
        total_cost = unit_cost * currency_factor
    elif "cost_per_linear_m" in measure:
        length = building_data.get("applicable_length", 20)
        unit_cost = measure["cost_per_linear_m"].get(cost_level, measure["cost_per_linear_m"]["mid"])
        total_cost = unit_cost * length * currency_factor
    else:
        total_cost = 0
    
    # Calculate energy savings
    current_demand = building_data.get("current_energy_demand_kwh", 15000)
    wall_condition = building_data.get("wall_condition", "average_wall")
    savings_percent = measure.get("energy_savings_percent", {}).get(wall_condition, 20)
    annual_savings_kwh = current_demand * (savings_percent / 100)
    
    # Calculate cost savings
    energy_price = building_data.get("energy_price_kwh", 0.15)
    annual_cost_savings = annual_savings_kwh * energy_price
    
    # Calculate payback
    payback_years = total_cost / annual_cost_savings if annual_cost_savings > 0 else 999
    
    # Calculate CO2 savings
    co2_factor = building_data.get("co2_factor", 0.21)  # kgCO2/kWh
    annual_co2_savings = annual_savings_kwh * co2_factor
    
    return {
        "measure_id": measure["id"],
        "measure_name": measure["name"],
        "estimated_cost": round(total_cost, 0),
        "annual_energy_savings_kwh": round(annual_savings_kwh, 0),
        "annual_cost_savings": round(annual_cost_savings, 0),
        "annual_co2_savings_kg": round(annual_co2_savings, 0),
        "payback_years": round(min(payback_years, 50), 1),
        "comfort_improvement": measure.get("comfort_improvement", "medium"),
        "lifespan_years": measure.get("lifespan_years", 25),
        "disruption_level": measure.get("disruption_level", "medium")
    }


def recommend_measures(building_data: Dict) -> Dict[str, Any]:
    """
    Automatically recommend retrofit measures based on building analysis
    
    Args:
        building_data: Building characteristics and current performance
    
    Returns:
        Prioritized list of recommended measures with estimated impacts
    """
    recommendations = []
    
    # Analyze building to determine priorities
    wall_u_value = building_data.get("wall_u_value", 1.5)
    roof_u_value = building_data.get("roof_u_value", 0.5)
    window_u_value = building_data.get("window_u_value", 2.8)
    n50 = building_data.get("n50", 10)
    ventilation_type = building_data.get("ventilation_type", "natural")
    wall_type = building_data.get("wall_type", "cavity")
    is_listed = building_data.get("is_listed", False)
    
    # WALL INSULATION recommendations
    if wall_u_value > 1.0:
        if wall_type == "cavity" and wall_u_value > 1.2:
            recommendations.append({
                "measure": get_measure_by_id("cavity_wall_insulation"),
                "priority": "high",
                "reason": "Unfilled cavity wall - quick win with high impact"
            })
        
        if wall_type == "solid" and not is_listed:
            recommendations.append({
                "measure": get_measure_by_id("external_wall_insulation_mineral_wool"),
                "priority": "high",
                "reason": "Solid wall with high heat loss - external insulation recommended"
            })
        elif wall_type == "solid" and is_listed:
            recommendations.append({
                "measure": get_measure_by_id("internal_wall_insulation_rigid"),
                "priority": "medium",
                "reason": "Listed building - internal insulation to preserve appearance"
            })
    
    # ROOF INSULATION recommendations
    if roof_u_value > 0.25:
        loft_type = building_data.get("loft_type", "accessible")
        if loft_type == "accessible":
            recommendations.append({
                "measure": get_measure_by_id("loft_insulation_mineral_wool"),
                "priority": "high",
                "reason": "Insufficient loft insulation - most cost-effective improvement"
            })
        else:
            recommendations.append({
                "measure": get_measure_by_id("rafter_insulation"),
                "priority": "medium",
                "reason": "Room-in-roof requires rafter-level insulation"
            })
    
    # WINDOW recommendations
    if window_u_value > 2.0:
        if is_listed:
            recommendations.append({
                "measure": get_measure_by_id("secondary_glazing"),
                "priority": "medium",
                "reason": "Listed building - secondary glazing preserves original windows"
            })
        elif window_u_value > 3.0:
            recommendations.append({
                "measure": get_measure_by_id("triple_glazing"),
                "priority": "high" if n50 < 5 else "medium",
                "reason": "Poor windows - triple glazing for deep retrofit"
            })
        else:
            recommendations.append({
                "measure": get_measure_by_id("double_glazing_upgrade"),
                "priority": "medium",
                "reason": "Window upgrade will improve comfort and reduce condensation"
            })
    
    # VENTILATION recommendations
    if n50 < 5 and ventilation_type == "natural":
        recommendations.append({
            "measure": get_measure_by_id("mvhr_system"),
            "priority": "critical",
            "reason": "Airtight building requires mechanical ventilation with heat recovery"
        })
    elif n50 < 8 and ventilation_type == "natural":
        recommendations.append({
            "measure": get_measure_by_id("mev_system"),
            "priority": "high",
            "reason": "Moderately airtight - mechanical extract ventilation recommended"
        })
    
    # THERMAL BRIDGE recommendations
    if building_data.get("has_thermal_bridge_issues", False):
        recommendations.append({
            "measure": get_measure_by_id("thermal_break_window_reveal"),
            "priority": "medium",
            "reason": "Address thermal bridging at window reveals"
        })
    
    # Calculate impacts and sort by priority
    results = []
    for rec in recommendations:
        if rec["measure"]:
            impact = calculate_measure_impact(rec["measure"], building_data)
            results.append({
                **rec["measure"],
                "recommendation": {
                    "priority": rec["priority"],
                    "reason": rec["reason"]
                },
                "impact": impact
            })
    
    # Sort by priority then payback
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    results.sort(key=lambda x: (
        priority_order.get(x["recommendation"]["priority"], 3),
        x["impact"]["payback_years"]
    ))
    
    # Calculate totals
    total_cost = sum(r["impact"]["estimated_cost"] for r in results)
    total_savings = sum(r["impact"]["annual_energy_savings_kwh"] for r in results)
    total_co2 = sum(r["impact"]["annual_co2_savings_kg"] for r in results)
    
    return {
        "recommendations": results,
        "summary": {
            "total_measures": len(results),
            "total_estimated_cost": round(total_cost, 0),
            "total_annual_savings_kwh": round(total_savings, 0),
            "total_annual_co2_savings_kg": round(total_co2, 0),
            "critical_measures": len([r for r in results if r["recommendation"]["priority"] == "critical"]),
            "high_priority_measures": len([r for r in results if r["recommendation"]["priority"] == "high"])
        },
        "building_assessment": {
            "wall_condition": "poor" if wall_u_value > 1.5 else "average" if wall_u_value > 0.5 else "good",
            "roof_condition": "poor" if roof_u_value > 0.4 else "average" if roof_u_value > 0.2 else "good",
            "window_condition": "poor" if window_u_value > 3.0 else "average" if window_u_value > 2.0 else "good",
            "airtightness": "leaky" if n50 > 10 else "average" if n50 > 5 else "tight",
            "ventilation_adequate": ventilation_type != "natural" or n50 > 8
        }
    }


def get_measure_compatibility(measure_id: str, building_data: Dict) -> Dict[str, Any]:
    """
    Check if a measure is compatible with a building
    """
    measure = get_measure_by_id(measure_id)
    if not measure:
        return {"compatible": False, "reason": "Measure not found"}
    
    issues = []
    warnings = []
    
    # Check suitable_for
    wall_type = building_data.get("wall_type", "unknown")
    if measure.get("suitable_for") and wall_type not in measure["suitable_for"]:
        if "any_building" not in measure["suitable_for"]:
            issues.append(f"Not suitable for {wall_type} construction")
    
    # Check not_suitable_for
    if building_data.get("is_listed") and "listed_building" in measure.get("not_suitable_for", []):
        issues.append("Not suitable for listed buildings")
    
    if building_data.get("conservation_area") and "conservation_area" in measure.get("not_suitable_for", []):
        issues.append("May require planning permission in conservation area")
        warnings.append("Check with local planning authority")
    
    # Check condensation risk
    if measure.get("condensation_risk") == "medium":
        warnings.append("Condensation risk - ensure adequate ventilation")
    elif measure.get("condensation_risk") == "high":
        issues.append("High condensation risk - vapour control required")
    
    return {
        "compatible": len(issues) == 0,
        "measure_id": measure_id,
        "issues": issues,
        "warnings": warnings
    }

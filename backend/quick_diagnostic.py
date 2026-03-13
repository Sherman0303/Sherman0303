# Quick Building Diagnostic Engine
# Fast building assessment based on minimal input

from typing import Dict, Any, Optional
from datetime import datetime
import math

# Quick diagnostic wall type defaults
WALL_TYPE_DEFAULTS = {
    "solid_brick": {
        "u_value": 2.1,
        "description": "Solid brick wall (225mm+)",
        "typical_issues": ["High heat loss", "Potential cold bridging", "Risk of condensation on cold surfaces"],
        "retrofit_options": ["External wall insulation", "Internal wall insulation", "Cavity insulation (if present)"]
    },
    "cavity_uninsulated": {
        "u_value": 1.5,
        "description": "Cavity wall without insulation",
        "typical_issues": ["Moderate heat loss through cavity", "Potential cold bridging at reveals"],
        "retrofit_options": ["Cavity fill insulation", "External wall insulation for enhanced performance"]
    },
    "cavity_insulated": {
        "u_value": 0.5,
        "description": "Cavity wall with existing insulation",
        "typical_issues": ["May have settlement or gaps in insulation", "Possible thermal bridging at edges"],
        "retrofit_options": ["Check existing insulation condition", "External overcladding if needed"]
    },
    "timber_frame": {
        "u_value": 0.8,
        "description": "Timber frame construction",
        "typical_issues": ["Variable insulation quality", "Airtightness concerns", "Potential thermal bridging at studs"],
        "retrofit_options": ["Internal insulation upgrade", "External insulation wrap", "Airtightness improvements"]
    },
    "concrete_panel": {
        "u_value": 1.8,
        "description": "Concrete panel or precast construction",
        "typical_issues": ["High heat loss", "Cold surfaces", "Condensation risk"],
        "retrofit_options": ["External wall insulation", "Internal insulation with vapour control"]
    },
    "stone": {
        "u_value": 2.5,
        "description": "Stone wall construction",
        "typical_issues": ["Very high heat loss", "Cold surfaces", "Heritage constraints possible"],
        "retrofit_options": ["Internal insulation (breathable)", "External insulation if permitted"]
    }
}

# Building type factors
BUILDING_TYPE_FACTORS = {
    "detached_house": {"shape_factor": 1.2, "typical_ach50": 12, "window_ratio": 0.15},
    "semi_detached": {"shape_factor": 1.0, "typical_ach50": 10, "window_ratio": 0.15},
    "terraced": {"shape_factor": 0.8, "typical_ach50": 10, "window_ratio": 0.12},
    "flat_low_rise": {"shape_factor": 0.7, "typical_ach50": 8, "window_ratio": 0.18},
    "flat_high_rise": {"shape_factor": 0.6, "typical_ach50": 6, "window_ratio": 0.20},
    "bungalow": {"shape_factor": 1.4, "typical_ach50": 14, "window_ratio": 0.12},
    "commercial": {"shape_factor": 0.9, "typical_ach50": 8, "window_ratio": 0.25}
}

# Year-based performance estimates
def get_age_factor(year_built: int) -> Dict[str, Any]:
    """Get performance factors based on construction year"""
    if year_built < 1920:
        return {"roof_u": 2.5, "floor_u": 1.2, "window_u": 4.8, "ventilation_type": "natural", "quality": "poor"}
    elif year_built < 1945:
        return {"roof_u": 2.0, "floor_u": 1.0, "window_u": 4.8, "ventilation_type": "natural", "quality": "poor"}
    elif year_built < 1965:
        return {"roof_u": 1.5, "floor_u": 0.8, "window_u": 4.8, "ventilation_type": "natural", "quality": "moderate"}
    elif year_built < 1980:
        return {"roof_u": 0.8, "floor_u": 0.7, "window_u": 3.0, "ventilation_type": "natural", "quality": "moderate"}
    elif year_built < 1995:
        return {"roof_u": 0.45, "floor_u": 0.45, "window_u": 2.8, "ventilation_type": "natural", "quality": "fair"}
    elif year_built < 2010:
        return {"roof_u": 0.25, "floor_u": 0.25, "window_u": 2.0, "ventilation_type": "mechanical", "quality": "good"}
    elif year_built < 2020:
        return {"roof_u": 0.15, "floor_u": 0.18, "window_u": 1.4, "ventilation_type": "MVHR", "quality": "good"}
    else:
        return {"roof_u": 0.11, "floor_u": 0.13, "window_u": 0.8, "ventilation_type": "MVHR", "quality": "excellent"}


def quick_diagnostic(
    city: str,
    country: str,
    building_type: str,
    year_built: int,
    floor_area_m2: float,
    wall_type: str,
    heating_degree_days: Optional[float] = None
) -> Dict[str, Any]:
    """
    Perform quick building diagnostic based on minimal inputs.
    Returns estimated performance and improvement recommendations.
    """
    
    # Default HDD if not provided
    if not heating_degree_days:
        heating_degree_days = 2500  # Default moderate climate
    
    # Get defaults based on inputs
    wall_data = WALL_TYPE_DEFAULTS.get(wall_type, WALL_TYPE_DEFAULTS["solid_brick"])
    building_factors = BUILDING_TYPE_FACTORS.get(building_type, BUILDING_TYPE_FACTORS["detached_house"])
    age_data = get_age_factor(year_built)
    
    # Estimate geometry from floor area
    storeys = 2 if building_type in ["detached_house", "semi_detached", "terraced"] else 1
    if building_type in ["flat_low_rise", "flat_high_rise"]:
        storeys = 1
    
    floor_per_storey = floor_area_m2 / storeys
    perimeter = math.sqrt(floor_per_storey) * 4 * 1.2  # Approximate perimeter
    storey_height = 2.5
    
    # Calculate areas
    wall_area = perimeter * storey_height * storeys * 0.85  # 85% allowing for openings
    roof_area = floor_per_storey if building_type == "bungalow" or building_type.startswith("flat") else floor_per_storey * 0.3
    ground_floor_area = floor_per_storey
    window_area = floor_area_m2 * building_factors["window_ratio"]
    heated_volume = floor_area_m2 * storey_height
    
    # Calculate U-values
    wall_u = wall_data["u_value"]
    roof_u = age_data["roof_u"]
    floor_u = age_data["floor_u"]
    window_u = age_data["window_u"]
    
    # Design temperature difference (assume 20°C internal, 0°C design external)
    delta_t = 20
    
    # Calculate heat losses (W)
    wall_loss = wall_area * wall_u * delta_t
    roof_loss = roof_area * roof_u * delta_t
    floor_loss = ground_floor_area * floor_u * delta_t
    window_loss = window_area * window_u * delta_t
    
    # Ventilation and infiltration
    ach50 = building_factors["typical_ach50"]
    natural_ach = ach50 / 20  # Simplified conversion
    ventilation_loss = 0.34 * heated_volume * 0.5 * delta_t  # 0.5 ACH design ventilation
    infiltration_loss = 0.34 * heated_volume * natural_ach * delta_t
    
    total_heat_loss = wall_loss + roof_loss + floor_loss + window_loss + ventilation_loss + infiltration_loss
    
    # Annual energy demand
    annual_energy_kwh = total_heat_loss * 24 * heating_degree_days / (delta_t * 1000)
    energy_intensity = annual_energy_kwh / floor_area_m2
    
    # CO2 emissions (gas heating assumed)
    co2_emissions = annual_energy_kwh * 0.203
    
    # Energy cost estimate (€0.10/kWh assumed)
    annual_cost = annual_energy_kwh * 0.10
    
    # Identify main issues
    issues = []
    heat_loss_breakdown = {
        "walls": wall_loss / total_heat_loss * 100,
        "roof": roof_loss / total_heat_loss * 100,
        "floor": floor_loss / total_heat_loss * 100,
        "windows": window_loss / total_heat_loss * 100,
        "ventilation": ventilation_loss / total_heat_loss * 100,
        "infiltration": infiltration_loss / total_heat_loss * 100
    }
    
    # Find biggest heat loss source
    main_loss = max(heat_loss_breakdown.items(), key=lambda x: x[1])
    issues.append(f"Primary heat loss through {main_loss[0]} ({main_loss[1]:.0f}%)")
    
    if wall_u > 1.0:
        issues.append(f"Poor wall insulation (U-value: {wall_u} W/m²K)")
    if roof_u > 0.5:
        issues.append(f"Insufficient roof insulation (U-value: {roof_u} W/m²K)")
    if window_u > 2.5:
        issues.append("Single or old double glazing")
    if ach50 > 10:
        issues.append("Poor airtightness - significant air leakage")
    if age_data["ventilation_type"] == "natural":
        issues.append("No controlled ventilation system")
    
    # Generate retrofit recommendations
    recommendations = []
    estimated_savings = []
    
    if wall_u > 0.3:
        savings_pct = min(40, (wall_u - 0.18) / wall_u * 50)
        recommendations.append({
            "measure": "Wall Insulation",
            "description": wall_data["retrofit_options"][0] if wall_data["retrofit_options"] else "Add wall insulation",
            "estimated_saving_percent": round(savings_pct, 0),
            "priority": "high" if wall_u > 1.0 else "medium"
        })
        estimated_savings.append(savings_pct)
    
    if roof_u > 0.2:
        savings_pct = min(20, (roof_u - 0.13) / roof_u * 25)
        recommendations.append({
            "measure": "Roof Insulation",
            "description": "Increase loft or roof insulation to 300mm+",
            "estimated_saving_percent": round(savings_pct, 0),
            "priority": "high" if roof_u > 0.5 else "medium"
        })
        estimated_savings.append(savings_pct)
    
    if window_u > 1.5:
        savings_pct = min(15, (window_u - 0.8) / window_u * 20)
        recommendations.append({
            "measure": "Window Upgrade",
            "description": "Install double or triple glazed windows",
            "estimated_saving_percent": round(savings_pct, 0),
            "priority": "high" if window_u > 3.0 else "medium"
        })
        estimated_savings.append(savings_pct)
    
    if ach50 > 5:
        savings_pct = min(15, (ach50 - 3) / ach50 * 20)
        recommendations.append({
            "measure": "Airtightness",
            "description": "Seal gaps around windows, doors, and service penetrations",
            "estimated_saving_percent": round(savings_pct, 0),
            "priority": "medium"
        })
        estimated_savings.append(savings_pct)
    
    if age_data["ventilation_type"] == "natural" and ach50 < 10:
        recommendations.append({
            "measure": "Mechanical Ventilation",
            "description": "Install MVHR system for controlled ventilation with heat recovery",
            "estimated_saving_percent": 15,
            "priority": "medium"
        })
        estimated_savings.append(15)
    
    # Calculate potential savings
    total_potential_savings = min(85, sum(estimated_savings) * 0.7)  # Apply overlap factor
    potential_energy_after = annual_energy_kwh * (1 - total_potential_savings / 100)
    potential_cost_savings = (annual_energy_kwh - potential_energy_after) * 0.10
    
    # Rough cost estimate
    base_cost_per_m2 = 300 if wall_u > 1.5 else 200 if wall_u > 0.5 else 100
    estimated_cost_low = floor_area_m2 * base_cost_per_m2 * 0.7
    estimated_cost_high = floor_area_m2 * base_cost_per_m2 * 1.5
    
    # Get EPC rating estimate
    def get_epc(intensity):
        if intensity <= 25: return "A+"
        if intensity <= 50: return "A"
        if intensity <= 75: return "B"
        if intensity <= 100: return "C"
        if intensity <= 125: return "D"
        if intensity <= 150: return "E"
        if intensity <= 200: return "F"
        return "G"
    
    current_epc = get_epc(energy_intensity)
    potential_epc = get_epc(potential_energy_after / floor_area_m2)
    
    return {
        "diagnostic_summary": {
            "building_description": f"{building_type.replace('_', ' ').title()}, built {year_built}, {wall_data['description']}",
            "floor_area_m2": floor_area_m2,
            "location": f"{city}, {country}",
            "construction_quality": age_data["quality"]
        },
        "current_performance": {
            "estimated_annual_energy_kwh": round(annual_energy_kwh, 0),
            "energy_intensity_kwh_m2": round(energy_intensity, 0),
            "estimated_annual_cost_eur": round(annual_cost, 0),
            "co2_emissions_kg": round(co2_emissions, 0),
            "epc_rating_estimate": current_epc
        },
        "heat_loss_breakdown": {
            k: round(v, 1) for k, v in heat_loss_breakdown.items()
        },
        "identified_issues": issues,
        "retrofit_recommendations": recommendations,
        "potential_after_retrofit": {
            "estimated_energy_kwh": round(potential_energy_after, 0),
            "energy_intensity_kwh_m2": round(potential_energy_after / floor_area_m2, 0),
            "potential_savings_percent": round(total_potential_savings, 0),
            "annual_cost_savings_eur": round(potential_cost_savings, 0),
            "epc_rating_potential": potential_epc
        },
        "cost_estimate": {
            "low_eur": round(estimated_cost_low, -3),
            "high_eur": round(estimated_cost_high, -3),
            "note": "Rough estimate only - detailed assessment required"
        },
        "next_steps": [
            "Perform detailed building survey",
            "Conduct blower door test for airtightness",
            "Consider thermal imaging survey",
            "Get detailed retrofit quotations"
        ]
    }

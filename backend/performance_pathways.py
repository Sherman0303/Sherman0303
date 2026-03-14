# Performance Pathway Engine for RetrofitIQ
# Generates different performance pathways for building retrofit

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math

class PerformanceLevel(str, Enum):
    STANDARD = "standard"
    DEEP = "deep"
    HIGH_PERFORMANCE = "high_performance"
    ENERPHIT = "enerphit"

# Performance pathway targets and requirements
PERFORMANCE_PATHWAYS = {
    PerformanceLevel.STANDARD: {
        "name": "Standard Energy Improvement",
        "description": "Cost-effective improvements meeting typical building regulations",
        "targets": {
            "heating_demand_kwh_m2": 100,  # kWh/m²a
            "ach50": 7,
            "u_wall": 0.30,
            "u_roof": 0.20,
            "u_floor": 0.25,
            "u_window": 1.6
        },
        "typical_measures": [
            "Cavity wall insulation or partial external insulation",
            "Loft insulation upgrade to 300mm",
            "Double glazing upgrade",
            "Draught-proofing",
            "Heating controls upgrade"
        ],
        "investment_range_per_m2": {"low": 150, "high": 300},
        "energy_savings_percent": {"low": 20, "high": 35},
        "difficulty": "low",
        "disruption": "low"
    },
    PerformanceLevel.DEEP: {
        "name": "Deep Energy Retrofit",
        "description": "Comprehensive retrofit achieving significant energy reduction",
        "targets": {
            "heating_demand_kwh_m2": 50,
            "ach50": 3,
            "u_wall": 0.18,
            "u_roof": 0.13,
            "u_floor": 0.18,
            "u_window": 1.2
        },
        "typical_measures": [
            "External wall insulation (100-150mm)",
            "Roof insulation upgrade (300mm+)",
            "Floor insulation",
            "Triple glazing or high-performance double",
            "Airtightness improvements",
            "MVHR installation",
            "Low-carbon heating system"
        ],
        "investment_range_per_m2": {"low": 400, "high": 800},
        "energy_savings_percent": {"low": 50, "high": 70},
        "difficulty": "medium",
        "disruption": "high"
    },
    PerformanceLevel.HIGH_PERFORMANCE: {
        "name": "High Performance Retrofit",
        "description": "Retrofit targeting near-Passive House performance levels",
        "targets": {
            "heating_demand_kwh_m2": 30,
            "ach50": 1.5,
            "u_wall": 0.12,
            "u_roof": 0.10,
            "u_floor": 0.12,
            "u_window": 0.85
        },
        "typical_measures": [
            "External wall insulation (150-200mm)",
            "Roof insulation (400mm+ equivalent)",
            "Floor insulation with thermal breaks",
            "Triple glazing (certified)",
            "Comprehensive airtightness strategy",
            "MVHR with 85%+ heat recovery",
            "Heat pump heating system",
            "Thermal bridge-free construction details"
        ],
        "investment_range_per_m2": {"low": 800, "high": 1400},
        "energy_savings_percent": {"low": 70, "high": 85},
        "difficulty": "high",
        "disruption": "high"
    },
    PerformanceLevel.ENERPHIT: {
        "name": "EnerPHit Retrofit Pathway",
        "description": "Performance targets inspired by Passive House Institute EnerPHit standard",
        "targets": {
            "heating_demand_kwh_m2": 25,  # EnerPHit target
            "ach50": 1.0,  # EnerPHit requirement
            "u_wall": 0.10,
            "u_roof": 0.10,
            "u_floor": 0.10,
            "u_window": 0.80
        },
        "typical_measures": [
            "External wall insulation (200mm+) with certified system",
            "Roof insulation to Passive House level",
            "Floor insulation with full thermal breaks",
            "Certified Passive House windows",
            "Airtight membrane system with tested details",
            "Certified MVHR with 90%+ efficiency",
            "Heat pump or district heating",
            "All thermal bridges eliminated or minimised",
            "Quality assurance and blower door verification"
        ],
        "investment_range_per_m2": {"low": 1200, "high": 2000},
        "energy_savings_percent": {"low": 80, "high": 90},
        "difficulty": "very_high",
        "disruption": "very_high",
        "note": "These are performance guidance targets inspired by Passive House design principles, not official certification criteria."
    }
}

# Measures required to achieve each pathway
PATHWAY_MEASURES = {
    PerformanceLevel.STANDARD: [
        {"id": "cavity_wall_insulation", "required": False, "alternative": "external_wall_insulation_partial"},
        {"id": "loft_insulation", "required": True},
        {"id": "double_glazing", "required": True},
        {"id": "draught_proofing", "required": True},
        {"id": "heating_controls", "required": True}
    ],
    PerformanceLevel.DEEP: [
        {"id": "external_wall_insulation", "required": True},
        {"id": "roof_insulation_full", "required": True},
        {"id": "floor_insulation", "required": True},
        {"id": "triple_glazing", "required": False, "alternative": "high_performance_double"},
        {"id": "airtightness_improvements", "required": True},
        {"id": "mvhr_installation", "required": True},
        {"id": "heat_pump_ashp", "required": False}
    ],
    PerformanceLevel.HIGH_PERFORMANCE: [
        {"id": "external_wall_insulation_thick", "required": True},
        {"id": "roof_insulation_passive", "required": True},
        {"id": "floor_insulation_thermal_break", "required": True},
        {"id": "triple_glazing_certified", "required": True},
        {"id": "airtightness_comprehensive", "required": True},
        {"id": "mvhr_high_efficiency", "required": True},
        {"id": "heat_pump_ashp", "required": True},
        {"id": "thermal_bridge_details", "required": True}
    ],
    PerformanceLevel.ENERPHIT: [
        {"id": "external_wall_insulation_enerphit", "required": True},
        {"id": "roof_insulation_enerphit", "required": True},
        {"id": "floor_insulation_enerphit", "required": True},
        {"id": "windows_passive_house_certified", "required": True},
        {"id": "airtight_membrane_system", "required": True},
        {"id": "mvhr_certified", "required": True},
        {"id": "heat_pump_or_district", "required": True},
        {"id": "thermal_bridge_elimination", "required": True},
        {"id": "quality_assurance", "required": True}
    ]
}


def calculate_current_performance(building_data: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate current building performance metrics"""
    
    floor_area = building_data.get("total_floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2") or floor_area * 1.5  # Estimate if missing
    roof_area = building_data.get("roof_area_m2") or floor_area * 0.5
    window_area = floor_area * 0.15  # Typical
    
    # Get current U-values
    u_wall = building_data.get("estimated_u_wall") or 1.5
    u_roof = building_data.get("estimated_u_roof") or 1.0
    u_floor = building_data.get("estimated_u_floor") or 0.8
    u_window = building_data.get("estimated_u_window") or 2.8
    
    # Get current airtightness
    ach50 = building_data.get("airtightness_ach50") or building_data.get("estimated_ach50") or 12
    
    # Calculate fabric heat loss
    fabric_loss = (
        wall_area * u_wall +
        roof_area * u_roof +
        floor_area * u_floor +
        window_area * u_window
    )
    
    # Calculate ventilation heat loss
    volume = building_data.get("heated_volume_m3") or floor_area * 2.5
    ach_natural = ach50 / 20  # Rule of 20
    ventilation_loss = 0.33 * ach_natural * volume
    
    # Total heat loss coefficient
    total_hlc = fabric_loss + ventilation_loss
    
    # Estimate annual heating demand (degree days method)
    hdd = building_data.get("heating_degree_days", 2800)
    annual_demand = total_hlc * hdd * 24 / 1000  # kWh
    heating_demand_per_m2 = annual_demand / floor_area
    
    return {
        "floor_area_m2": floor_area,
        "current_u_values": {
            "wall": u_wall,
            "roof": u_roof,
            "floor": u_floor,
            "window": u_window
        },
        "current_ach50": ach50,
        "fabric_heat_loss_w_k": round(fabric_loss, 1),
        "ventilation_heat_loss_w_k": round(ventilation_loss, 1),
        "total_heat_loss_w_k": round(total_hlc, 1),
        "annual_heating_demand_kwh": round(annual_demand),
        "heating_demand_kwh_m2": round(heating_demand_per_m2, 1)
    }


def calculate_pathway_performance(
    building_data: Dict[str, Any],
    pathway: PerformanceLevel
) -> Dict[str, Any]:
    """Calculate expected performance for a specific pathway"""
    
    pathway_data = PERFORMANCE_PATHWAYS[pathway]
    targets = pathway_data["targets"]
    
    floor_area = building_data.get("total_floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2") or floor_area * 1.5
    roof_area = building_data.get("roof_area_m2") or floor_area * 0.5
    window_area = floor_area * 0.15
    volume = building_data.get("heated_volume_m3") or floor_area * 2.5
    
    # Calculate post-retrofit fabric heat loss
    fabric_loss = (
        wall_area * targets["u_wall"] +
        roof_area * targets["u_roof"] +
        floor_area * targets["u_floor"] +
        window_area * targets["u_window"]
    )
    
    # Calculate post-retrofit ventilation heat loss
    ach_natural = targets["ach50"] / 20
    ventilation_loss = 0.33 * ach_natural * volume
    
    # With MVHR, reduce ventilation losses
    if pathway in [PerformanceLevel.DEEP, PerformanceLevel.HIGH_PERFORMANCE, PerformanceLevel.ENERPHIT]:
        mvhr_efficiency = 0.85 if pathway == PerformanceLevel.DEEP else 0.90
        ventilation_loss *= (1 - mvhr_efficiency)
    
    total_hlc = fabric_loss + ventilation_loss
    
    # Calculate annual demand
    hdd = building_data.get("heating_degree_days", 2800)
    annual_demand = total_hlc * hdd * 24 / 1000
    heating_demand_per_m2 = annual_demand / floor_area
    
    return {
        "target_heating_demand_kwh_m2": targets["heating_demand_kwh_m2"],
        "calculated_heating_demand_kwh_m2": round(heating_demand_per_m2, 1),
        "target_ach50": targets["ach50"],
        "target_u_values": {
            "wall": targets["u_wall"],
            "roof": targets["u_roof"],
            "floor": targets["u_floor"],
            "window": targets["u_window"]
        },
        "fabric_heat_loss_w_k": round(fabric_loss, 1),
        "ventilation_heat_loss_w_k": round(ventilation_loss, 1),
        "total_heat_loss_w_k": round(total_hlc, 1),
        "annual_heating_demand_kwh": round(annual_demand)
    }


def generate_performance_pathways(building_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate all performance pathways for a building.
    
    Returns comparison of current state vs each pathway with
    investment estimates and savings projections.
    """
    
    floor_area = building_data.get("total_floor_area_m2", 100)
    
    # Calculate current performance
    current = calculate_current_performance(building_data)
    
    # Generate each pathway
    pathways = []
    
    for level in PerformanceLevel:
        pathway_data = PERFORMANCE_PATHWAYS[level]
        pathway_perf = calculate_pathway_performance(building_data, level)
        
        # Calculate energy savings
        current_demand = current["annual_heating_demand_kwh"]
        pathway_demand = pathway_perf["annual_heating_demand_kwh"]
        energy_savings_kwh = current_demand - pathway_demand
        energy_savings_percent = (energy_savings_kwh / current_demand * 100) if current_demand > 0 else 0
        
        # Calculate investment
        investment_low = floor_area * pathway_data["investment_range_per_m2"]["low"]
        investment_high = floor_area * pathway_data["investment_range_per_m2"]["high"]
        
        # Calculate annual cost savings (assume £0.28/kWh)
        energy_price = 0.28
        annual_savings = energy_savings_kwh * energy_price
        
        # Calculate simple payback
        avg_investment = (investment_low + investment_high) / 2
        payback_years = avg_investment / annual_savings if annual_savings > 0 else 999
        
        # Calculate gap from target
        demand_gap = pathway_perf["calculated_heating_demand_kwh_m2"] - pathway_data["targets"]["heating_demand_kwh_m2"]
        meets_target = demand_gap <= 5  # Allow 5 kWh/m² tolerance
        
        pathways.append({
            "level": level.value,
            "name": pathway_data["name"],
            "description": pathway_data["description"],
            "targets": {
                "heating_demand_kwh_m2": pathway_data["targets"]["heating_demand_kwh_m2"],
                "ach50": pathway_data["targets"]["ach50"],
                "u_values": pathway_perf["target_u_values"]
            },
            "expected_performance": {
                "heating_demand_kwh_m2": pathway_perf["calculated_heating_demand_kwh_m2"],
                "total_heat_loss_w_k": pathway_perf["total_heat_loss_w_k"],
                "meets_target": meets_target,
                "demand_gap": round(demand_gap, 1)
            },
            "energy_analysis": {
                "current_demand_kwh": current_demand,
                "pathway_demand_kwh": pathway_demand,
                "savings_kwh": round(energy_savings_kwh),
                "savings_percent": round(energy_savings_percent, 1)
            },
            "financial_analysis": {
                "investment_low": round(investment_low),
                "investment_high": round(investment_high),
                "investment_per_m2": pathway_data["investment_range_per_m2"],
                "annual_cost_savings": round(annual_savings),
                "simple_payback_years": round(payback_years, 1)
            },
            "implementation": {
                "difficulty": pathway_data["difficulty"],
                "disruption": pathway_data["disruption"],
                "typical_measures": pathway_data["typical_measures"]
            },
            "note": pathway_data.get("note", "")
        })
    
    # Generate recommendations
    recommendations = []
    
    current_demand_m2 = current["heating_demand_kwh_m2"]
    
    if current_demand_m2 > 150:
        recommendations.append({
            "type": "high_demand",
            "message": f"Current heating demand ({current_demand_m2} kWh/m²a) is very high. Standard retrofit would provide significant savings.",
            "suggested_pathway": "standard"
        })
    
    if current_demand_m2 > 80 and current_demand_m2 <= 150:
        recommendations.append({
            "type": "moderate_demand",
            "message": "Building has moderate energy demand. Consider Deep Retrofit for meaningful improvements.",
            "suggested_pathway": "deep"
        })
    
    if (building_data.get("year_built") or 1970) < 1930:
        recommendations.append({
            "type": "heritage",
            "message": "For pre-1930 buildings, internal insulation strategies may be needed. Consider moisture analysis.",
            "suggested_pathway": "deep"
        })
    
    return {
        "building_summary": {
            "floor_area_m2": floor_area,
            "year_built": building_data.get("year_built", "Unknown"),
            "building_form": building_data.get("building_form", "Unknown")
        },
        "current_performance": current,
        "pathways": pathways,
        "recommendations": recommendations,
        "disclaimer": "Performance estimates are indicative and based on typical assumptions. Actual performance will depend on construction quality, occupant behaviour, and local climate conditions. EnerPHit targets are inspired by Passive House principles and do not represent official certification criteria."
    }


def get_pathway_details(pathway_level: str) -> Dict[str, Any]:
    """Get detailed information about a specific pathway"""
    try:
        level = PerformanceLevel(pathway_level)
        pathway_data = PERFORMANCE_PATHWAYS[level]
        measures = PATHWAY_MEASURES[level]
        
        return {
            "level": level.value,
            "name": pathway_data["name"],
            "description": pathway_data["description"],
            "targets": pathway_data["targets"],
            "typical_measures": pathway_data["typical_measures"],
            "required_measures": measures,
            "investment_range_per_m2": pathway_data["investment_range_per_m2"],
            "energy_savings_percent": pathway_data["energy_savings_percent"],
            "difficulty": pathway_data["difficulty"],
            "disruption": pathway_data["disruption"],
            "note": pathway_data.get("note", "")
        }
    except ValueError:
        return {"error": f"Unknown pathway level: {pathway_level}"}


def get_all_pathways_summary() -> List[Dict[str, Any]]:
    """Get summary of all available pathways"""
    return [
        {
            "level": level.value,
            "name": data["name"],
            "target_heating_demand": data["targets"]["heating_demand_kwh_m2"],
            "target_ach50": data["targets"]["ach50"],
            "investment_range": f"£{data['investment_range_per_m2']['low']}-{data['investment_range_per_m2']['high']}/m²",
            "difficulty": data["difficulty"]
        }
        for level, data in PERFORMANCE_PATHWAYS.items()
    ]

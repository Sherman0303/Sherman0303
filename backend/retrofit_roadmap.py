# Retrofit Roadmap Generator for RetrofitIQ
# Generates phased retrofit plans with costs, savings, and comfort improvements

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import math

# Retrofit measure definitions
RETROFIT_MEASURES = {
    # Stage 1: Low cost / High impact
    "draught_proofing": {
        "name": "Draught Proofing",
        "description": "Seal gaps around windows, doors, and service penetrations",
        "stage": 1,
        "cost_low_per_m2": 5,
        "cost_high_per_m2": 15,
        "fixed_cost_low": 200,
        "fixed_cost_high": 500,
        "energy_saving_percent": 5,
        "comfort_improvement": "Reduced draughts, warmer rooms",
        "diy_possible": True,
        "disruption": "minimal",
        "payback_years": 1,
        "prerequisites": []
    },
    "loft_insulation_topup": {
        "name": "Loft Insulation Top-up",
        "description": "Increase loft insulation to 270mm+",
        "stage": 1,
        "cost_low_per_m2": 10,
        "cost_high_per_m2": 25,
        "fixed_cost_low": 0,
        "fixed_cost_high": 0,
        "energy_saving_percent": 10,
        "comfort_improvement": "Warmer upstairs rooms",
        "diy_possible": True,
        "disruption": "minimal",
        "payback_years": 2,
        "prerequisites": [],
        "applies_to": ["house", "bungalow"]
    },
    "hot_water_cylinder_insulation": {
        "name": "Hot Water Cylinder Jacket",
        "description": "Insulate hot water cylinder with 80mm+ jacket",
        "stage": 1,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 20,
        "fixed_cost_high": 40,
        "energy_saving_percent": 2,
        "comfort_improvement": "Hotter water for longer",
        "diy_possible": True,
        "disruption": "none",
        "payback_years": 0.5,
        "prerequisites": []
    },
    "heating_controls": {
        "name": "Heating Controls Upgrade",
        "description": "Install smart thermostat and TRVs",
        "stage": 1,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 150,
        "fixed_cost_high": 400,
        "energy_saving_percent": 8,
        "comfort_improvement": "Better temperature control, zoning",
        "diy_possible": False,
        "disruption": "minimal",
        "payback_years": 2,
        "prerequisites": []
    },
    "led_lighting": {
        "name": "LED Lighting Upgrade",
        "description": "Replace all bulbs with LEDs",
        "stage": 1,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 100,
        "fixed_cost_high": 300,
        "energy_saving_percent": 3,
        "comfort_improvement": "Better lighting quality",
        "diy_possible": True,
        "disruption": "none",
        "payback_years": 1,
        "prerequisites": []
    },
    
    # Stage 2: Major insulation upgrades
    "cavity_wall_insulation": {
        "name": "Cavity Wall Insulation",
        "description": "Fill cavity with blown insulation",
        "stage": 2,
        "cost_low_per_m2": 15,
        "cost_high_per_m2": 30,
        "fixed_cost_low": 300,
        "fixed_cost_high": 500,
        "energy_saving_percent": 15,
        "comfort_improvement": "Significantly warmer walls, fewer draughts",
        "diy_possible": False,
        "disruption": "low",
        "payback_years": 4,
        "prerequisites": [],
        "wall_type": ["cavity_uninsulated"]
    },
    "solid_wall_insulation_internal": {
        "name": "Internal Wall Insulation (IWI)",
        "description": "Add insulation to inside of external walls",
        "stage": 2,
        "cost_low_per_m2": 80,
        "cost_high_per_m2": 150,
        "fixed_cost_low": 0,
        "fixed_cost_high": 0,
        "energy_saving_percent": 20,
        "comfort_improvement": "Much warmer walls, higher surface temperatures",
        "diy_possible": False,
        "disruption": "high",
        "payback_years": 12,
        "prerequisites": ["draught_proofing"],
        "wall_type": ["solid", "solid_brick", "stone"],
        "notes": "Requires VCL, may reduce room size"
    },
    "solid_wall_insulation_external": {
        "name": "External Wall Insulation (EWI)",
        "description": "Add insulation to outside of external walls",
        "stage": 2,
        "cost_low_per_m2": 100,
        "cost_high_per_m2": 200,
        "fixed_cost_low": 2000,
        "fixed_cost_high": 5000,
        "energy_saving_percent": 25,
        "comfort_improvement": "Warmer walls, reduced thermal bridging, maintains room size",
        "diy_possible": False,
        "disruption": "medium",
        "payback_years": 15,
        "prerequisites": [],
        "wall_type": ["solid", "solid_brick", "stone", "concrete"],
        "notes": "Planning permission may be required"
    },
    "floor_insulation": {
        "name": "Floor Insulation",
        "description": "Insulate suspended timber or solid floor",
        "stage": 2,
        "cost_low_per_m2": 30,
        "cost_high_per_m2": 80,
        "fixed_cost_low": 0,
        "fixed_cost_high": 0,
        "energy_saving_percent": 8,
        "comfort_improvement": "Warmer floors, fewer draughts from below",
        "diy_possible": False,
        "disruption": "medium",
        "payback_years": 10,
        "prerequisites": []
    },
    "window_upgrade_double": {
        "name": "Double Glazing Upgrade",
        "description": "Replace single glazing with double glazed windows",
        "stage": 2,
        "cost_low_per_m2": 300,
        "cost_high_per_m2": 600,
        "fixed_cost_low": 0,
        "fixed_cost_high": 0,
        "energy_saving_percent": 10,
        "comfort_improvement": "Warmer window surfaces, less condensation, reduced noise",
        "diy_possible": False,
        "disruption": "low",
        "payback_years": 20,
        "prerequisites": [],
        "glazing_type": ["single"]
    },
    "window_upgrade_triple": {
        "name": "Triple Glazing Upgrade",
        "description": "Install high-performance triple glazed windows",
        "stage": 2,
        "cost_low_per_m2": 450,
        "cost_high_per_m2": 800,
        "fixed_cost_low": 0,
        "fixed_cost_high": 0,
        "energy_saving_percent": 12,
        "comfort_improvement": "Excellent thermal comfort near windows, minimal condensation",
        "diy_possible": False,
        "disruption": "low",
        "payback_years": 25,
        "prerequisites": []
    },
    
    # Stage 3: Advanced performance upgrades
    "heat_pump_air_source": {
        "name": "Air Source Heat Pump",
        "description": "Replace boiler with ASHP",
        "stage": 3,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 8000,
        "fixed_cost_high": 15000,
        "energy_saving_percent": 40,
        "comfort_improvement": "Consistent heating, cooling capability, lower carbon",
        "diy_possible": False,
        "disruption": "medium",
        "payback_years": 8,
        "prerequisites": ["loft_insulation_topup"],
        "notes": "Best with improved insulation. May need radiator upgrades."
    },
    "heat_pump_ground_source": {
        "name": "Ground Source Heat Pump",
        "description": "Install GSHP with ground loop",
        "stage": 3,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 15000,
        "fixed_cost_high": 30000,
        "energy_saving_percent": 45,
        "comfort_improvement": "Very consistent heating and cooling, lowest running costs",
        "diy_possible": False,
        "disruption": "high",
        "payback_years": 12,
        "prerequisites": ["solid_wall_insulation_external", "solid_wall_insulation_internal"],
        "notes": "Requires garden space for ground loop"
    },
    "mvhr_system": {
        "name": "MVHR (Mechanical Ventilation)",
        "description": "Install whole-house heat recovery ventilation",
        "stage": 3,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 4000,
        "fixed_cost_high": 8000,
        "energy_saving_percent": 10,
        "comfort_improvement": "Fresh air without heat loss, improved air quality, reduced humidity",
        "diy_possible": False,
        "disruption": "medium",
        "payback_years": 10,
        "prerequisites": ["draught_proofing"],
        "notes": "Best in airtight buildings (<3 ACH50)"
    },
    "solar_pv": {
        "name": "Solar PV Installation",
        "description": "Install rooftop solar panels",
        "stage": 3,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 5000,
        "fixed_cost_high": 10000,
        "energy_saving_percent": 25,
        "comfort_improvement": "Reduced electricity bills, green energy",
        "diy_possible": False,
        "disruption": "low",
        "payback_years": 8,
        "prerequisites": [],
        "notes": "Best with south-facing roof"
    },
    "battery_storage": {
        "name": "Battery Storage",
        "description": "Install home battery for solar storage",
        "stage": 3,
        "cost_low_per_m2": 0,
        "cost_high_per_m2": 0,
        "fixed_cost_low": 4000,
        "fixed_cost_high": 8000,
        "energy_saving_percent": 5,
        "comfort_improvement": "Energy independence, backup power",
        "diy_possible": False,
        "disruption": "low",
        "payback_years": 12,
        "prerequisites": ["solar_pv"]
    }
}


def calculate_measure_cost(
    measure: Dict[str, Any],
    floor_area: float,
    wall_area: float = 0,
    window_area: float = 0
) -> Dict[str, float]:
    """Calculate cost range for a measure"""
    
    # Determine which area to use
    if "wall" in measure.get("name", "").lower() or measure.get("wall_type"):
        area = wall_area
    elif "window" in measure.get("name", "").lower() or measure.get("glazing_type"):
        area = window_area
    elif "floor" in measure.get("name", "").lower():
        area = floor_area
    elif "loft" in measure.get("name", "").lower():
        area = floor_area * 0.5  # Approximate loft area
    else:
        area = 0
    
    # Calculate area-based cost
    area_cost_low = measure["cost_low_per_m2"] * area if area > 0 else 0
    area_cost_high = measure["cost_high_per_m2"] * area if area > 0 else 0
    
    # Add fixed costs
    total_low = area_cost_low + measure["fixed_cost_low"]
    total_high = area_cost_high + measure["fixed_cost_high"]
    
    return {
        "low": round(total_low),
        "high": round(total_high),
        "mid": round((total_low + total_high) / 2)
    }


def generate_retrofit_roadmap(
    building_data: Dict[str, Any],
    current_performance: Dict[str, Any],
    priorities: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Generate a phased retrofit roadmap for a building.
    
    Args:
        building_data: Dict with floor_area, wall_area, window_area, wall_type, etc.
        current_performance: Dict with epc_rating, annual_cost, heat_loss, etc.
        priorities: Optional list of priorities (cost, comfort, carbon, speed)
    """
    floor_area = building_data.get("floor_area_m2", 100)
    wall_area = building_data.get("wall_area_m2", floor_area * 0.8)
    window_area = building_data.get("window_area_m2", floor_area * 0.15)
    wall_type = building_data.get("wall_type", "cavity_uninsulated")
    glazing_type = building_data.get("glazing_type", "double")
    building_type = building_data.get("building_type", "house")
    has_loft = building_data.get("has_loft", True)
    
    annual_energy_cost = current_performance.get("annual_cost_eur", 2000)
    current_epc = current_performance.get("epc_rating", "D")
    
    stages = {
        1: {"name": "Quick Wins", "description": "Low cost, high impact improvements", "measures": []},
        2: {"name": "Major Upgrades", "description": "Significant insulation and glazing improvements", "measures": []},
        3: {"name": "Advanced Systems", "description": "Renewable energy and high-performance systems", "measures": []}
    }
    
    total_savings_percent = 0
    cumulative_comfort = []
    
    for measure_id, measure in RETROFIT_MEASURES.items():
        # Check if measure applies to this building
        applies = True
        
        # Check wall type requirements
        if "wall_type" in measure:
            if wall_type not in measure["wall_type"]:
                applies = False
        
        # Check glazing type requirements
        if "glazing_type" in measure:
            if glazing_type not in measure["glazing_type"]:
                applies = False
        
        # Check building type requirements
        if "applies_to" in measure:
            if building_type not in measure["applies_to"]:
                applies = False
        
        # Check loft requirement
        if "loft" in measure_id.lower() and not has_loft:
            applies = False
        
        if not applies:
            continue
        
        # Calculate costs
        costs = calculate_measure_cost(measure, floor_area, wall_area, window_area)
        
        # Calculate annual savings
        annual_saving = annual_energy_cost * (measure["energy_saving_percent"] / 100)
        
        # Calculate payback
        payback = costs["mid"] / annual_saving if annual_saving > 0 else 999
        
        measure_entry = {
            "id": measure_id,
            "name": measure["name"],
            "description": measure["description"],
            "cost_range": costs,
            "energy_saving_percent": measure["energy_saving_percent"],
            "annual_saving_eur": round(annual_saving),
            "payback_years": round(payback, 1),
            "comfort_improvement": measure["comfort_improvement"],
            "disruption": measure["disruption"],
            "diy_possible": measure["diy_possible"],
            "prerequisites": measure.get("prerequisites", []),
            "notes": measure.get("notes")
        }
        
        stages[measure["stage"]]["measures"].append(measure_entry)
        total_savings_percent += measure["energy_saving_percent"]
    
    # Sort measures within each stage by payback period
    for stage_num in stages:
        stages[stage_num]["measures"].sort(key=lambda x: x["payback_years"])
    
    # Calculate stage summaries
    roadmap_stages = []
    running_savings = 0
    running_cost_low = 0
    running_cost_high = 0
    
    for stage_num in [1, 2, 3]:
        stage = stages[stage_num]
        if not stage["measures"]:
            continue
        
        stage_cost_low = sum(m["cost_range"]["low"] for m in stage["measures"])
        stage_cost_high = sum(m["cost_range"]["high"] for m in stage["measures"])
        stage_savings = sum(m["energy_saving_percent"] for m in stage["measures"])
        stage_annual_saving = sum(m["annual_saving_eur"] for m in stage["measures"])
        
        running_savings += stage_savings
        running_cost_low += stage_cost_low
        running_cost_high += stage_cost_high
        
        # Estimate EPC after this stage
        epc_improvement = estimate_epc_after_savings(current_epc, running_savings)
        
        roadmap_stages.append({
            "stage": stage_num,
            "name": stage["name"],
            "description": stage["description"],
            "measures": stage["measures"],
            "summary": {
                "cost_range_eur": {"low": stage_cost_low, "high": stage_cost_high},
                "cumulative_cost_eur": {"low": running_cost_low, "high": running_cost_high},
                "energy_saving_percent": stage_savings,
                "cumulative_saving_percent": running_savings,
                "annual_cost_saving_eur": stage_annual_saving,
                "estimated_epc_after": epc_improvement,
                "measure_count": len(stage["measures"])
            }
        })
    
    # Generate overall summary
    return {
        "building_summary": {
            "floor_area_m2": floor_area,
            "wall_type": wall_type,
            "current_epc": current_epc,
            "current_annual_cost_eur": annual_energy_cost
        },
        "roadmap_stages": roadmap_stages,
        "overall_summary": {
            "total_measures": sum(len(s["measures"]) for s in stages.values()),
            "total_investment_range_eur": {"low": running_cost_low, "high": running_cost_high},
            "total_energy_saving_percent": min(80, running_savings),  # Cap at 80%
            "potential_annual_saving_eur": round(annual_energy_cost * min(0.8, running_savings / 100)),
            "potential_epc_rating": estimate_epc_after_savings(current_epc, running_savings),
            "carbon_reduction_percent": round(running_savings * 0.9, 1)  # Rough correlation
        },
        "recommendations": generate_roadmap_recommendations(stages, building_data, current_performance)
    }


def estimate_epc_after_savings(current_epc: str, savings_percent: float) -> str:
    """Estimate EPC rating after energy savings"""
    epc_scale = ['G', 'F', 'E', 'D', 'C', 'B', 'A', 'A+']
    
    try:
        current_index = epc_scale.index(current_epc)
    except ValueError:
        current_index = 3  # Default to D
    
    # Rough mapping: every 15% saving = 1 EPC band improvement
    improvement = int(savings_percent / 15)
    new_index = min(len(epc_scale) - 1, current_index + improvement)
    
    return epc_scale[new_index]


def generate_roadmap_recommendations(
    stages: Dict[int, Dict],
    building_data: Dict,
    performance: Dict
) -> List[str]:
    """Generate personalized recommendations"""
    recommendations = []
    
    # Stage 1 recommendations
    stage1_measures = stages[1]["measures"]
    if stage1_measures:
        quick_wins_cost = sum(m["cost_range"]["mid"] for m in stage1_measures)
        quick_wins_saving = sum(m["annual_saving_eur"] for m in stage1_measures)
        recommendations.append(
            f"Start with Stage 1 'Quick Wins' - invest approximately €{quick_wins_cost:,} "
            f"to save around €{quick_wins_saving:,} per year"
        )
    
    # Wall type specific
    wall_type = building_data.get("wall_type", "")
    if "solid" in wall_type:
        recommendations.append(
            "Your solid walls are a major source of heat loss. "
            "External wall insulation (EWI) provides best performance without losing internal space"
        )
    elif "cavity" in wall_type and "uninsulated" in wall_type:
        recommendations.append(
            "Cavity wall insulation is highly cost-effective for your wall type - "
            "consider prioritizing this in Stage 2"
        )
    
    # Heat pump readiness
    if any(m["id"] == "heat_pump_air_source" for m in stages[3]["measures"]):
        recommendations.append(
            "Before installing a heat pump, ensure good insulation is in place - "
            "heat pumps work best in well-insulated buildings"
        )
    
    # Funding
    recommendations.append(
        "Check the Grant Checker tool to find available funding for your retrofit measures"
    )
    
    return recommendations


def get_priority_measures(
    roadmap: Dict[str, Any],
    budget_eur: float,
    priority: str = "payback"  # payback, comfort, savings
) -> List[Dict[str, Any]]:
    """
    Get prioritized list of measures within a budget.
    """
    all_measures = []
    for stage in roadmap["roadmap_stages"]:
        all_measures.extend(stage["measures"])
    
    # Sort by priority
    if priority == "payback":
        all_measures.sort(key=lambda x: x["payback_years"])
    elif priority == "savings":
        all_measures.sort(key=lambda x: -x["energy_saving_percent"])
    elif priority == "comfort":
        # Simple comfort scoring
        comfort_order = {"minimal": 1, "low": 2, "medium": 3, "high": 4}
        all_measures.sort(key=lambda x: comfort_order.get(x["disruption"], 2))
    
    # Select within budget
    selected = []
    total_cost = 0
    
    for measure in all_measures:
        avg_cost = measure["cost_range"]["mid"]
        if total_cost + avg_cost <= budget_eur:
            selected.append(measure)
            total_cost += avg_cost
    
    return {
        "selected_measures": selected,
        "total_cost_eur": total_cost,
        "total_saving_percent": sum(m["energy_saving_percent"] for m in selected),
        "total_annual_saving_eur": sum(m["annual_saving_eur"] for m in selected),
        "remaining_budget_eur": budget_eur - total_cost
    }

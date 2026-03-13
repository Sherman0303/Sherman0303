# Airtightness and Ventilation Advisor for RetrofitIQ
# Analyzes infiltration heat loss and recommends ventilation strategies

from typing import Dict, Any, List, Optional
import math

# Airtightness benchmarks
AIRTIGHTNESS_BENCHMARKS = {
    "very_leaky": {"ach50_min": 15, "ach50_max": 999, "description": "Very leaky - typical older building"},
    "leaky": {"ach50_min": 10, "ach50_max": 15, "description": "Leaky - average older building"},
    "average": {"ach50_min": 5, "ach50_max": 10, "description": "Average - typical post-2000 construction"},
    "good": {"ach50_min": 3, "ach50_max": 5, "description": "Good - modern well-sealed building"},
    "excellent": {"ach50_min": 1, "ach50_max": 3, "description": "Excellent - high-performance building"},
    "passive_house": {"ach50_min": 0, "ach50_max": 0.6, "description": "Passive House standard"}
}

# Ventilation strategies
VENTILATION_STRATEGIES = {
    "natural": {
        "name": "Natural Ventilation",
        "description": "Relies on windows, trickle vents and background infiltration",
        "suitable_ach50_min": 5,
        "advantages": ["No running costs", "Simple maintenance", "No mechanical failure"],
        "disadvantages": ["Uncontrolled heat loss", "Dependent on weather", "No heat recovery"],
        "cost_range": {"min": 0, "max": 500}
    },
    "extract_fans": {
        "name": "Intermittent Extract Fans",
        "description": "Extract fans in kitchen and bathrooms with trickle vents for air supply",
        "suitable_ach50_min": 5,
        "advantages": ["Low cost", "Simple to install", "Removes moisture at source"],
        "disadvantages": ["No heat recovery", "Can depressurize building", "Noise"],
        "cost_range": {"min": 200, "max": 800}
    },
    "mev": {
        "name": "Mechanical Extract Ventilation (MEV)",
        "description": "Central extract system with continuous low-rate ventilation",
        "suitable_ach50_min": 3,
        "advantages": ["Consistent ventilation", "Low running costs", "Removes moisture"],
        "disadvantages": ["No heat recovery", "Requires good airtightness", "Ductwork needed"],
        "cost_range": {"min": 1000, "max": 2500}
    },
    "mvhr": {
        "name": "Mechanical Ventilation with Heat Recovery (MVHR)",
        "description": "Balanced supply and extract with 80-95% heat recovery",
        "suitable_ach50_min": 0,
        "advantages": ["Heat recovery", "Filtered air", "Controlled humidity", "Best for tight buildings"],
        "disadvantages": ["Higher cost", "Maintenance required", "Space for unit and ducts"],
        "cost_range": {"min": 3000, "max": 8000}
    },
    "piv": {
        "name": "Positive Input Ventilation (PIV)",
        "description": "Pressurizes house with filtered air from loft space",
        "suitable_ach50_min": 5,
        "advantages": ["Reduces condensation", "Low cost", "Easy retrofit"],
        "disadvantages": ["No heat recovery", "Increases heat loss in tight buildings", "Limited effectiveness"],
        "cost_range": {"min": 500, "max": 1500}
    }
}

# Building regulation minimum ventilation rates (l/s per person or per room)
VENTILATION_REQUIREMENTS = {
    "whole_house": 0.5,  # ACH for background ventilation
    "living_room": 8,    # l/s per person
    "bedroom": 8,        # l/s per person
    "kitchen": 30,       # l/s intermittent
    "bathroom": 15,      # l/s intermittent
    "utility": 30        # l/s intermittent
}


def calculate_building_volume(floor_area_m2: float, floor_height_m: float = 2.7) -> float:
    """Calculate building volume"""
    return floor_area_m2 * floor_height_m


def calculate_infiltration_rate(ach50: float, building_type: str = "house") -> float:
    """
    Convert ACH50 to natural infiltration rate.
    Uses the divide-by-20 rule of thumb (more accurate: divide-by-n where n depends on exposure)
    """
    # Shielded/urban: n=25, Normal: n=20, Exposed: n=15
    n_factor = 20
    return ach50 / n_factor


def calculate_infiltration_heat_loss(
    volume_m3: float,
    ach50: float,
    indoor_temp: float = 20,
    outdoor_temp: float = 0
) -> Dict[str, Any]:
    """
    Calculate heat loss due to air infiltration.
    
    Q = 0.33 * V * n * ΔT
    Where:
        Q = heat loss (W)
        V = volume (m³)
        n = air changes per hour at natural pressure
        ΔT = temperature difference (K)
    """
    infiltration_ach = calculate_infiltration_rate(ach50)
    delta_t = indoor_temp - outdoor_temp
    
    # Heat loss calculation (0.33 = volumetric heat capacity of air in Wh/m³K)
    heat_loss_w = 0.33 * volume_m3 * infiltration_ach * delta_t
    
    # Annual energy loss (assuming heating season of 6 months, average ΔT = 12K)
    heating_hours = 4380  # 6 months
    average_delta_t = 12
    annual_loss_kwh = (0.33 * volume_m3 * infiltration_ach * average_delta_t * heating_hours) / 1000
    
    return {
        "ach50": ach50,
        "natural_infiltration_ach": round(infiltration_ach, 2),
        "design_heat_loss_w": round(heat_loss_w, 0),
        "annual_heat_loss_kwh": round(annual_loss_kwh, 0),
        "volume_m3": round(volume_m3, 0),
        "delta_t": delta_t
    }


def assess_airtightness(ach50: float) -> Dict[str, Any]:
    """Assess airtightness level and compare to benchmarks"""
    
    category = "unknown"
    for cat, benchmark in AIRTIGHTNESS_BENCHMARKS.items():
        if benchmark["ach50_min"] <= ach50 <= benchmark["ach50_max"]:
            category = cat
            break
    
    # Target for improvement
    if ach50 > 10:
        target_ach50 = 5
        improvement_potential = "high"
    elif ach50 > 5:
        target_ach50 = 3
        improvement_potential = "moderate"
    elif ach50 > 3:
        target_ach50 = 1.5
        improvement_potential = "some"
    else:
        target_ach50 = ach50
        improvement_potential = "limited"
    
    # Estimate improvement cost
    if ach50 > 10:
        cost_estimate = {"min": 2000, "max": 5000, "description": "Major airtightness works"}
    elif ach50 > 5:
        cost_estimate = {"min": 1000, "max": 3000, "description": "Moderate airtightness improvements"}
    elif ach50 > 3:
        cost_estimate = {"min": 500, "max": 2000, "description": "Minor sealing works"}
    else:
        cost_estimate = {"min": 0, "max": 500, "description": "Minor refinements"}
    
    return {
        "measured_ach50": ach50,
        "category": category,
        "description": AIRTIGHTNESS_BENCHMARKS.get(category, {}).get("description", "Unknown"),
        "improvement_potential": improvement_potential,
        "target_ach50": target_ach50,
        "estimated_cost": cost_estimate,
        "meets_building_regs": ach50 <= 10,
        "meets_good_practice": ach50 <= 5,
        "meets_passive_house": ach50 <= 0.6
    }


def recommend_ventilation_strategy(
    ach50: float,
    floor_area_m2: float,
    num_occupants: int = 4,
    budget: str = "medium",
    priorities: List[str] = None
) -> Dict[str, Any]:
    """
    Recommend appropriate ventilation strategy based on airtightness and requirements.
    
    priorities can include: "energy_efficiency", "low_cost", "air_quality", "moisture_control"
    """
    
    priorities = priorities or ["energy_efficiency", "air_quality"]
    volume = calculate_building_volume(floor_area_m2)
    
    # Calculate required ventilation rate
    required_ach = max(0.5, num_occupants * 8 * 3.6 / volume)  # Convert l/s/person to ACH
    
    recommendations = []
    
    # Score each strategy
    for strategy_id, strategy in VENTILATION_STRATEGIES.items():
        score = 0
        suitable = True
        
        # Check if suitable for airtightness level
        if ach50 < strategy["suitable_ach50_min"]:
            # Only MVHR is suitable for very tight buildings
            if strategy_id != "mvhr":
                suitable = False
        
        # Score based on priorities
        if "energy_efficiency" in priorities:
            if strategy_id == "mvhr":
                score += 30
            elif strategy_id == "mev":
                score += 15
            else:
                score += 5
        
        if "low_cost" in priorities:
            if strategy["cost_range"]["max"] < 1500:
                score += 20
            elif strategy["cost_range"]["max"] < 3000:
                score += 10
        
        if "air_quality" in priorities:
            if strategy_id == "mvhr":
                score += 25
            elif strategy_id in ["mev", "piv"]:
                score += 15
        
        if "moisture_control" in priorities:
            if strategy_id in ["mvhr", "mev"]:
                score += 20
            elif strategy_id == "piv":
                score += 15
        
        # Bonus for airtightness match
        if ach50 <= 3 and strategy_id == "mvhr":
            score += 20
        elif ach50 > 5 and strategy_id in ["natural", "extract_fans"]:
            score += 10
        
        if suitable:
            recommendations.append({
                "strategy_id": strategy_id,
                "name": strategy["name"],
                "score": score,
                "description": strategy["description"],
                "advantages": strategy["advantages"],
                "disadvantages": strategy["disadvantages"],
                "cost_range": strategy["cost_range"],
                "suitable_for_airtightness": True
            })
    
    # Sort by score
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    
    # Primary recommendation
    primary = recommendations[0] if recommendations else None
    
    return {
        "airtightness_ach50": ach50,
        "building_volume_m3": round(volume, 0),
        "occupants": num_occupants,
        "required_ventilation_ach": round(required_ach, 2),
        "primary_recommendation": primary,
        "alternative_options": recommendations[1:3] if len(recommendations) > 1 else [],
        "critical_note": "Tight buildings (ACH50 < 3) REQUIRE mechanical ventilation for healthy indoor air quality" if ach50 < 3 else None
    }


def calculate_ventilation_heat_loss_comparison(
    volume_m3: float,
    ach50: float,
    indoor_temp: float = 20,
    outdoor_temp: float = 0
) -> Dict[str, Any]:
    """Compare heat loss with different ventilation strategies"""
    
    delta_t = indoor_temp - outdoor_temp
    heating_hours = 4380
    average_delta_t = 12
    
    scenarios = {}
    
    # Current infiltration
    current_ach = calculate_infiltration_rate(ach50)
    current_loss = 0.33 * volume_m3 * current_ach * average_delta_t * heating_hours / 1000
    scenarios["current_infiltration"] = {
        "ach": current_ach,
        "annual_loss_kwh": round(current_loss, 0),
        "description": f"Current state ({ach50} ACH50)"
    }
    
    # Natural ventilation (assuming 0.5 ACH)
    natural_ach = 0.5
    natural_loss = 0.33 * volume_m3 * natural_ach * average_delta_t * heating_hours / 1000
    scenarios["natural_ventilation"] = {
        "ach": natural_ach,
        "annual_loss_kwh": round(natural_loss, 0),
        "description": "Natural ventilation only"
    }
    
    # MEV (0.5 ACH, no heat recovery)
    mev_ach = 0.5
    mev_loss = 0.33 * volume_m3 * mev_ach * average_delta_t * heating_hours / 1000
    scenarios["mev"] = {
        "ach": mev_ach,
        "annual_loss_kwh": round(mev_loss, 0),
        "description": "MEV (no heat recovery)"
    }
    
    # MVHR with 85% heat recovery
    mvhr_ach = 0.5
    mvhr_efficiency = 0.85
    mvhr_effective_loss = 0.33 * volume_m3 * mvhr_ach * (1 - mvhr_efficiency) * average_delta_t * heating_hours / 1000
    scenarios["mvhr_85"] = {
        "ach": mvhr_ach,
        "heat_recovery": f"{mvhr_efficiency*100:.0f}%",
        "annual_loss_kwh": round(mvhr_effective_loss, 0),
        "description": "MVHR with 85% heat recovery"
    }
    
    # MVHR with 93% heat recovery (premium unit)
    mvhr_efficiency_premium = 0.93
    mvhr_premium_loss = 0.33 * volume_m3 * mvhr_ach * (1 - mvhr_efficiency_premium) * average_delta_t * heating_hours / 1000
    scenarios["mvhr_93"] = {
        "ach": mvhr_ach,
        "heat_recovery": f"{mvhr_efficiency_premium*100:.0f}%",
        "annual_loss_kwh": round(mvhr_premium_loss, 0),
        "description": "MVHR with 93% heat recovery"
    }
    
    # Calculate savings
    best_scenario = min(scenarios.items(), key=lambda x: x[1]["annual_loss_kwh"])
    max_saving = current_loss - best_scenario[1]["annual_loss_kwh"]
    
    return {
        "volume_m3": round(volume_m3, 0),
        "current_ach50": ach50,
        "scenarios": scenarios,
        "maximum_saving_kwh": round(max_saving, 0),
        "best_strategy": best_scenario[0],
        "recommendation": f"MVHR can save up to {max_saving:.0f} kWh/year compared to current state"
    }


def analyze_blower_door_result(
    ach50: float,
    volume_m3: float,
    indoor_temp: float,
    outdoor_temp: float,
    wind_speed: str = "calm"
) -> Dict[str, Any]:
    """
    Comprehensive analysis of blower door test results.
    
    wind_speed: "calm", "light", "moderate", "strong"
    """
    
    # Assess airtightness
    assessment = assess_airtightness(ach50)
    
    # Calculate infiltration heat loss
    infiltration = calculate_infiltration_heat_loss(
        volume_m3, ach50, indoor_temp, outdoor_temp
    )
    
    # Recommend ventilation
    ventilation = recommend_ventilation_strategy(
        ach50, volume_m3 / 2.7,  # Approximate floor area
        priorities=["energy_efficiency", "air_quality"]
    )
    
    # Compare scenarios
    comparison = calculate_ventilation_heat_loss_comparison(
        volume_m3, ach50, indoor_temp, outdoor_temp
    )
    
    # Calculate improvement potential
    if assessment["target_ach50"] < ach50:
        improved_infiltration = calculate_infiltration_heat_loss(
            volume_m3, assessment["target_ach50"], indoor_temp, outdoor_temp
        )
        saving_from_improvement = infiltration["annual_heat_loss_kwh"] - improved_infiltration["annual_heat_loss_kwh"]
    else:
        saving_from_improvement = 0
    
    return {
        "test_conditions": {
            "ach50_measured": ach50,
            "volume_m3": volume_m3,
            "indoor_temp_c": indoor_temp,
            "outdoor_temp_c": outdoor_temp,
            "wind_conditions": wind_speed
        },
        "airtightness_assessment": assessment,
        "infiltration_analysis": infiltration,
        "ventilation_recommendation": ventilation,
        "scenario_comparison": comparison,
        "improvement_potential": {
            "achievable_ach50": assessment["target_ach50"],
            "annual_saving_kwh": round(saving_from_improvement, 0),
            "estimated_cost": assessment["estimated_cost"]
        }
    }

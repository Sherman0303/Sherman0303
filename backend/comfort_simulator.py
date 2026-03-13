# Retrofit Impact Simulator (Comfort and Health) for RetrofitIQ
# Simulates the impact of retrofit measures on occupant comfort and health

from typing import Dict, Any, List, Optional
import math

# Comfort thresholds
COMFORT_THRESHOLDS = {
    "operative_temp_min_winter": 18.0,  # °C
    "operative_temp_max_summer": 26.0,  # °C
    "operative_temp_optimal": 21.0,  # °C
    "surface_temp_min": 17.0,  # °C - Below this condensation risk
    "surface_temp_mould_risk": 12.7,  # °C - High mould risk below this
    "relative_humidity_min": 30.0,  # %
    "relative_humidity_max": 60.0,  # %
    "co2_outdoor": 420,  # ppm
    "co2_acceptable": 1000,  # ppm
    "co2_poor": 1500,  # ppm
    "draught_rate_max": 15.0,  # %
    "mean_radiant_asymmetry_max": 5.0  # K
}

# Health impact factors
HEALTH_FACTORS = {
    "cold_exposure": {
        "threshold_temp": 18.0,
        "health_risks": [
            "Increased risk of cardiovascular events",
            "Exacerbation of respiratory conditions",
            "Increased blood pressure",
            "Joint and muscle stiffness"
        ],
        "vulnerable_groups": ["elderly", "young_children", "chronic_illness"]
    },
    "dampness_and_mould": {
        "threshold_rh": 70.0,
        "threshold_surface_temp": 12.7,
        "health_risks": [
            "Respiratory infections",
            "Asthma triggers and exacerbation",
            "Allergic reactions",
            "Mycotoxin exposure"
        ]
    },
    "overheating": {
        "threshold_temp": 26.0,
        "health_risks": [
            "Heat stress",
            "Dehydration",
            "Sleep disruption",
            "Cardiovascular strain"
        ]
    },
    "poor_air_quality": {
        "threshold_co2": 1500,
        "health_risks": [
            "Headaches and fatigue",
            "Reduced cognitive function",
            "Increased sick building syndrome symptoms"
        ]
    }
}


def calculate_surface_temperature(
    internal_temp: float,
    external_temp: float,
    u_value: float,
    rsi: float = 0.13  # Internal surface resistance
) -> float:
    """
    Calculate internal surface temperature based on U-value.
    Uses simplified steady-state calculation.
    """
    # Total thermal resistance
    r_total = 1 / u_value if u_value > 0 else float('inf')
    
    # Temperature at internal surface
    # T_surface = T_internal - (T_internal - T_external) * (Rsi / R_total)
    if r_total > 0:
        temp_drop = (internal_temp - external_temp) * (rsi / r_total)
        surface_temp = internal_temp - temp_drop
    else:
        surface_temp = internal_temp
    
    return round(surface_temp, 1)


def calculate_mould_risk_factor(
    surface_temp: float,
    relative_humidity: float
) -> Dict[str, Any]:
    """
    Calculate mould growth risk based on surface temperature and humidity.
    Uses simplified model based on critical humidity curve.
    """
    # Critical humidity for mould growth (approximately)
    # At 20°C surface temp, RH > 80% is critical
    # At lower temps, lower RH can cause problems
    
    if surface_temp < 0:
        critical_rh = 100  # No liquid water
    elif surface_temp < 12.7:
        critical_rh = 65 + (surface_temp / 12.7) * 15  # 65-80%
    else:
        critical_rh = 80  # Standard critical RH
    
    risk_margin = critical_rh - relative_humidity
    
    if risk_margin < 0:
        risk_level = "high"
        risk_score = min(100, abs(risk_margin) * 5)
    elif risk_margin < 10:
        risk_level = "medium"
        risk_score = 50 - (risk_margin * 5)
    else:
        risk_level = "low"
        risk_score = max(0, 20 - risk_margin)
    
    return {
        "risk_level": risk_level,
        "risk_score": round(risk_score),
        "surface_temp": surface_temp,
        "critical_rh": round(critical_rh, 1),
        "current_rh": relative_humidity,
        "margin": round(risk_margin, 1)
    }


def calculate_operative_temperature(
    air_temp: float,
    mean_radiant_temp: float,
    air_velocity: float = 0.1
) -> float:
    """
    Calculate operative temperature (combined effect of air and radiant temps).
    """
    # Simplified calculation for low air velocities
    if air_velocity < 0.2:
        # Equal weighting
        operative_temp = (air_temp + mean_radiant_temp) / 2
    else:
        # Increased air temp weighting with higher velocity
        a = 0.5 + 0.25 * math.sqrt(air_velocity)
        a = min(0.75, a)
        operative_temp = a * air_temp + (1 - a) * mean_radiant_temp
    
    return round(operative_temp, 1)


def calculate_draught_risk(
    air_velocity: float,
    air_temp: float,
    turbulence_intensity: float = 0.4
) -> Dict[str, Any]:
    """
    Calculate draught risk (Percentage Dissatisfied).
    Based on ISO 7730 / ASHRAE 55.
    """
    # Draught Rating (DR) formula
    # DR = (34 - ta) * (v - 0.05)^0.62 * (0.37 * v * Tu + 3.14)
    
    if air_velocity < 0.05:
        dr = 0
    else:
        v = air_velocity
        ta = min(34, air_temp)  # Cap at 34°C
        tu = turbulence_intensity * 100  # As percentage
        
        dr = (34 - ta) * pow(v - 0.05, 0.62) * (0.37 * v * tu + 3.14)
        dr = max(0, min(100, dr))
    
    if dr > 25:
        risk_level = "high"
    elif dr > 15:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    return {
        "draught_rating": round(dr, 1),
        "risk_level": risk_level,
        "air_velocity": air_velocity,
        "recommendation": "Improve airtightness and seal gaps" if dr > 15 else "Acceptable draught conditions"
    }


def estimate_indoor_co2(
    occupants: int,
    floor_area: float,
    ceiling_height: float,
    ach: float,  # Air changes per hour
    outdoor_co2: float = 420
) -> Dict[str, Any]:
    """
    Estimate steady-state indoor CO2 concentration.
    """
    # CO2 generation rate per person (approximately 18 L/hr at rest, 36 L/hr active)
    co2_generation_rate = 0.020  # m³/hr per person (average)
    
    # Room volume
    volume = floor_area * ceiling_height
    
    # Ventilation rate
    ventilation_rate = volume * ach  # m³/hr
    
    if ventilation_rate > 0:
        # Steady-state CO2 concentration
        # C = C_outdoor + (G * n) / Q
        co2_addition = (co2_generation_rate * occupants * 1e6) / ventilation_rate
        indoor_co2 = outdoor_co2 + co2_addition
    else:
        indoor_co2 = 5000  # Cap for no ventilation
    
    if indoor_co2 > COMFORT_THRESHOLDS["co2_poor"]:
        quality = "poor"
    elif indoor_co2 > COMFORT_THRESHOLDS["co2_acceptable"]:
        quality = "moderate"
    else:
        quality = "good"
    
    return {
        "estimated_co2_ppm": round(indoor_co2),
        "air_quality": quality,
        "ventilation_rate_m3h": round(ventilation_rate, 1),
        "ach": ach,
        "recommendation": "Increase ventilation" if quality != "good" else "Adequate ventilation"
    }


def simulate_retrofit_impact(
    current_wall_u: float,
    current_roof_u: float,
    current_window_u: float,
    current_ach50: float,
    retrofit_wall_u: float,
    retrofit_roof_u: float,
    retrofit_window_u: float,
    retrofit_ach50: float,
    floor_area: float,
    external_temp_winter: float = 0.0,
    external_temp_summer: float = 28.0,
    internal_temp: float = 21.0,
    relative_humidity: float = 50.0,
    occupants: int = 3,
    ceiling_height: float = 2.5,
    install_mvhr: bool = False
) -> Dict[str, Any]:
    """
    Simulate comfort and health impacts of retrofit measures.
    """
    
    # Calculate CURRENT conditions
    current_wall_surface = calculate_surface_temperature(
        internal_temp, external_temp_winter, current_wall_u
    )
    current_window_surface = calculate_surface_temperature(
        internal_temp, external_temp_winter, current_window_u
    )
    
    # ACH at 4Pa (roughly natural infiltration)
    current_natural_ach = current_ach50 / 20
    current_co2 = estimate_indoor_co2(occupants, floor_area, ceiling_height, current_natural_ach)
    current_mould_risk = calculate_mould_risk_factor(current_wall_surface, relative_humidity)
    
    # Mean radiant temp (simplified - average of surfaces)
    current_mrt = (current_wall_surface * 0.4 + current_window_surface * 0.2 + internal_temp * 0.4)
    current_operative = calculate_operative_temperature(internal_temp, current_mrt)
    
    current_draught = calculate_draught_risk(
        air_velocity=0.05 + (current_ach50 / 100) * 0.1,  # Rough estimate
        air_temp=internal_temp
    )
    
    # Calculate RETROFIT conditions
    retrofit_wall_surface = calculate_surface_temperature(
        internal_temp, external_temp_winter, retrofit_wall_u
    )
    retrofit_window_surface = calculate_surface_temperature(
        internal_temp, external_temp_winter, retrofit_window_u
    )
    
    retrofit_natural_ach = retrofit_ach50 / 20
    if install_mvhr:
        retrofit_effective_ach = 0.5  # Controlled ventilation
    else:
        retrofit_effective_ach = max(0.3, retrofit_natural_ach)  # May need trickle vents
    
    retrofit_co2 = estimate_indoor_co2(occupants, floor_area, ceiling_height, retrofit_effective_ach)
    retrofit_mould_risk = calculate_mould_risk_factor(retrofit_wall_surface, relative_humidity)
    
    retrofit_mrt = (retrofit_wall_surface * 0.4 + retrofit_window_surface * 0.2 + internal_temp * 0.4)
    retrofit_operative = calculate_operative_temperature(internal_temp, retrofit_mrt)
    
    retrofit_draught = calculate_draught_risk(
        air_velocity=0.05 if retrofit_ach50 < 3 else 0.03,
        air_temp=internal_temp
    )
    
    # Calculate improvements
    surface_temp_improvement = retrofit_wall_surface - current_wall_surface
    operative_temp_improvement = retrofit_operative - current_operative
    mould_risk_reduction = current_mould_risk["risk_score"] - retrofit_mould_risk["risk_score"]
    
    # Health impact assessment
    health_improvements = []
    health_concerns = []
    
    if current_wall_surface < 17 and retrofit_wall_surface >= 17:
        health_improvements.append("Eliminated cold surface condensation risk")
    if current_wall_surface < 12.7 and retrofit_wall_surface >= 12.7:
        health_improvements.append("Significantly reduced mould growth risk")
    if current_operative < 18 and retrofit_operative >= 18:
        health_improvements.append("Reduced cold-related health risks")
    if surface_temp_improvement > 2:
        health_improvements.append("Improved thermal comfort")
    
    # Check for potential issues
    if retrofit_ach50 < 3 and not install_mvhr:
        health_concerns.append("Very airtight building may need mechanical ventilation to maintain air quality")
    if retrofit_co2["air_quality"] != "good":
        health_concerns.append("Indoor air quality may be compromised without adequate ventilation strategy")
    
    # Summer overheating check (simplified)
    summer_operative = calculate_operative_temperature(
        internal_temp + 3,  # Assume some internal gains
        retrofit_wall_surface + (external_temp_summer - external_temp_winter)
    )
    if summer_operative > 26:
        health_concerns.append("Risk of summer overheating - consider shading and night ventilation")
    
    # Comfort score (0-100)
    comfort_score_before = calculate_comfort_score(
        current_operative, current_mould_risk["risk_score"], current_draught["draught_rating"]
    )
    comfort_score_after = calculate_comfort_score(
        retrofit_operative, retrofit_mould_risk["risk_score"], retrofit_draught["draught_rating"]
    )
    
    return {
        "summary": {
            "comfort_score_before": comfort_score_before,
            "comfort_score_after": comfort_score_after,
            "comfort_improvement": comfort_score_after - comfort_score_before,
            "health_improvements": health_improvements,
            "health_concerns": health_concerns
        },
        "surface_temperatures": {
            "before": {
                "wall": current_wall_surface,
                "window": current_window_surface
            },
            "after": {
                "wall": retrofit_wall_surface,
                "window": retrofit_window_surface
            },
            "improvement_celsius": surface_temp_improvement
        },
        "operative_temperature": {
            "before": current_operative,
            "after": retrofit_operative,
            "target": 21.0,
            "improvement_celsius": operative_temp_improvement
        },
        "mould_risk": {
            "before": current_mould_risk,
            "after": retrofit_mould_risk,
            "risk_reduction_percent": mould_risk_reduction
        },
        "air_quality": {
            "before": current_co2,
            "after": retrofit_co2,
            "mvhr_installed": install_mvhr
        },
        "draught": {
            "before": current_draught,
            "after": retrofit_draught
        },
        "recommendations": generate_comfort_recommendations(
            retrofit_mould_risk,
            retrofit_co2,
            retrofit_ach50,
            install_mvhr,
            summer_operative
        )
    }


def calculate_comfort_score(
    operative_temp: float,
    mould_risk_score: float,
    draught_rating: float
) -> int:
    """Calculate overall comfort score (0-100)"""
    # Temperature score (optimal at 21°C)
    temp_deviation = abs(operative_temp - 21)
    temp_score = max(0, 100 - (temp_deviation * 10))
    
    # Mould score (inverse of risk)
    mould_score = 100 - mould_risk_score
    
    # Draught score
    draught_score = max(0, 100 - (draught_rating * 4))
    
    # Weighted average
    total_score = (temp_score * 0.4 + mould_score * 0.35 + draught_score * 0.25)
    
    return round(total_score)


def generate_comfort_recommendations(
    mould_risk: Dict,
    air_quality: Dict,
    ach50: float,
    has_mvhr: bool,
    summer_operative: float
) -> List[str]:
    """Generate comfort and health recommendations"""
    recommendations = []
    
    if mould_risk["risk_level"] != "low":
        recommendations.append("Monitor humidity levels and ensure adequate ventilation in bathrooms and kitchens")
    
    if air_quality["air_quality"] != "good":
        if not has_mvhr:
            recommendations.append("Consider installing MVHR (Mechanical Ventilation with Heat Recovery) for controlled ventilation")
        recommendations.append("Ensure trickle vents are open when windows are closed")
    
    if ach50 < 3 and not has_mvhr:
        recommendations.append("Very airtight building requires mechanical ventilation - install MVHR or dMEV system")
    
    if summer_operative > 26:
        recommendations.append("Install external shading on south and west facing windows")
        recommendations.append("Plan for night-time purge ventilation strategy in summer")
    
    if not recommendations:
        recommendations.append("Good comfort conditions expected post-retrofit")
    
    return recommendations

# Building Risk & Failure Prediction Module
# Evaluates risks related to retrofit interventions

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math

class RiskCategory(str, Enum):
    CONDENSATION = "condensation"
    MOULD = "mould"
    THERMAL_BRIDGE = "thermal_bridge"
    AIRTIGHTNESS = "airtightness"
    OVERHEATING = "overheating"
    MOISTURE = "moisture"
    STRUCTURAL = "structural"
    VENTILATION = "ventilation"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Risk weighting factors
RISK_WEIGHTS = {
    RiskCategory.CONDENSATION: 1.2,
    RiskCategory.MOULD: 1.3,
    RiskCategory.THERMAL_BRIDGE: 1.0,
    RiskCategory.AIRTIGHTNESS: 0.9,
    RiskCategory.OVERHEATING: 0.8,
    RiskCategory.MOISTURE: 1.1,
    RiskCategory.STRUCTURAL: 1.4,
    RiskCategory.VENTILATION: 1.0
}


def assess_condensation_risk(
    wall_u_value: float,
    internal_temp: float = 20,
    external_temp: float = 5,
    internal_rh: float = 50,
    insulation_position: str = "external"  # external, internal, cavity
) -> Dict[str, Any]:
    """
    Assess condensation risk based on building envelope properties
    
    Internal insulation increases condensation risk significantly
    """
    # Calculate dew point
    dew_point = calculate_dew_point(internal_temp, internal_rh)
    
    # Calculate surface temperature (simplified)
    delta_t = internal_temp - external_temp
    surface_temp = internal_temp - (wall_u_value * 0.13 * delta_t)  # 0.13 = internal surface resistance
    
    # Risk factors
    risk_score = 0
    risk_factors = []
    
    # Surface temperature vs dew point
    temp_margin = surface_temp - dew_point
    if temp_margin < 0:
        risk_score += 40
        risk_factors.append("Surface temperature below dew point - condensation will occur")
    elif temp_margin < 3:
        risk_score += 25
        risk_factors.append("Surface temperature close to dew point - high condensation risk")
    elif temp_margin < 5:
        risk_score += 10
        risk_factors.append("Moderate condensation risk during cold spells")
    
    # Internal insulation penalty
    if insulation_position == "internal":
        risk_score += 20
        risk_factors.append("Internal insulation traps moisture in wall - interstitial condensation risk")
    
    # High humidity
    if internal_rh > 60:
        risk_score += 15
        risk_factors.append("High indoor humidity increases condensation risk")
    
    # High U-value
    if wall_u_value > 1.5:
        risk_score += 10
        risk_factors.append("Poor wall insulation leads to cold surfaces")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.CONDENSATION.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "surface_temp_c": round(surface_temp, 1),
        "dew_point_c": round(dew_point, 1),
        "temp_margin_c": round(temp_margin, 1),
        "risk_factors": risk_factors,
        "recommendations": get_condensation_recommendations(risk_score, insulation_position)
    }


def assess_mould_risk(
    temperature_factor: float = 0.75,
    ventilation_rate: float = 0.5,  # ACH
    moisture_sources: List[str] = None
) -> Dict[str, Any]:
    """
    Assess mould growth risk based on surface conditions and ventilation
    """
    risk_score = 0
    risk_factors = []
    
    # Temperature factor (f_Rsi)
    if temperature_factor < 0.75:
        risk_score += 35
        risk_factors.append("Temperature factor below 0.75 - mould growth likely")
    elif temperature_factor < 0.80:
        risk_score += 20
        risk_factors.append("Temperature factor below 0.80 - elevated mould risk")
    elif temperature_factor < 0.85:
        risk_score += 10
        risk_factors.append("Temperature factor marginal - monitor for mould")
    
    # Ventilation rate
    if ventilation_rate < 0.3:
        risk_score += 25
        risk_factors.append("Insufficient ventilation - moisture cannot escape")
    elif ventilation_rate < 0.5:
        risk_score += 15
        risk_factors.append("Low ventilation rate - humidity may accumulate")
    
    # Moisture sources
    if moisture_sources:
        for source in moisture_sources:
            if source in ["bathroom_no_extract", "kitchen_no_extract"]:
                risk_score += 15
                risk_factors.append(f"No extraction fan in {source.split('_')[0]}")
            elif source in ["drying_clothes_indoors"]:
                risk_score += 10
                risk_factors.append("Indoor clothes drying adds moisture")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.MOULD.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "temperature_factor": temperature_factor,
        "ventilation_rate_ach": ventilation_rate,
        "risk_factors": risk_factors,
        "recommendations": get_mould_recommendations(risk_score, ventilation_rate)
    }


def assess_thermal_bridge_risk(
    junction_psi_values: List[Dict] = None,
    building_age: int = 1970,
    has_retrofit_insulation: bool = False
) -> Dict[str, Any]:
    """
    Assess thermal bridge risk based on junction details
    """
    risk_score = 0
    risk_factors = []
    
    # Building age factor
    if building_age < 1985:
        risk_score += 15
        risk_factors.append("Pre-1985 building - likely minimal thermal break details")
    elif building_age < 2000:
        risk_score += 10
        risk_factors.append("Pre-2000 building - thermal bridges may not be fully addressed")
    
    # Retrofit without thermal bridge treatment
    if has_retrofit_insulation:
        risk_score += 10
        risk_factors.append("Retrofitted insulation may create proportionally worse thermal bridges")
    
    # Analyze junction psi-values if provided
    if junction_psi_values:
        high_psi_count = sum(1 for j in junction_psi_values if j.get("psi_value", 0) > 0.3)
        critical_psi_count = sum(1 for j in junction_psi_values if j.get("psi_value", 0) > 0.5)
        
        if critical_psi_count > 0:
            risk_score += 20
            risk_factors.append(f"{critical_psi_count} critical thermal bridges detected")
        if high_psi_count > 3:
            risk_score += 15
            risk_factors.append(f"{high_psi_count} significant thermal bridges")
        
        # Calculate y-value contribution
        avg_psi = sum(j.get("psi_value", 0) for j in junction_psi_values) / len(junction_psi_values)
        if avg_psi > 0.15:
            risk_score += 10
            risk_factors.append(f"High average psi-value ({avg_psi:.2f} W/mK)")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.THERMAL_BRIDGE.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "building_age": building_age,
        "risk_factors": risk_factors,
        "recommendations": get_thermal_bridge_recommendations(risk_score, junction_psi_values)
    }


def assess_airtightness_risk(
    n50: float = 10,  # ACH at 50Pa
    ventilation_type: str = "natural",
    has_mvhr: bool = False
) -> Dict[str, Any]:
    """
    Assess risks related to airtightness levels
    
    Both too leaky and too tight can cause problems
    """
    risk_score = 0
    risk_factors = []
    
    # Very leaky building
    if n50 > 15:
        risk_score += 15
        risk_factors.append("Very leaky building - high heat loss from infiltration")
    elif n50 > 10:
        risk_score += 10
        risk_factors.append("Leaky building - significant infiltration heat loss")
    
    # Tight building without adequate ventilation
    if n50 < 5 and ventilation_type == "natural":
        risk_score += 30
        risk_factors.append("Airtight building with only natural ventilation - IAQ risk")
    elif n50 < 3 and not has_mvhr:
        risk_score += 25
        risk_factors.append("Very airtight without MVHR - mechanical ventilation required")
    
    # Imbalanced airtightness
    if n50 < 5 and ventilation_type == "extract_only":
        risk_score += 15
        risk_factors.append("Airtight with extract-only - negative pressure risk")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.AIRTIGHTNESS.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "n50_ach": n50,
        "ventilation_type": ventilation_type,
        "risk_factors": risk_factors,
        "recommendations": get_airtightness_recommendations(n50, ventilation_type, has_mvhr)
    }


def assess_overheating_risk(
    window_percentage: float = 20,  # % of floor area
    orientation: str = "mixed",
    has_shading: bool = False,
    insulation_level: str = "moderate",
    climate_zone: str = "temperate"
) -> Dict[str, Any]:
    """
    Assess summer overheating risk
    """
    risk_score = 0
    risk_factors = []
    
    # High glazing ratio
    if window_percentage > 30:
        risk_score += 20
        risk_factors.append("High glazing ratio increases solar gains")
    elif window_percentage > 25:
        risk_score += 10
        risk_factors.append("Above average glazing area")
    
    # Orientation
    if orientation in ["south", "southwest", "west"]:
        risk_score += 15
        risk_factors.append(f"Predominant {orientation} orientation - high solar exposure")
    
    # No shading
    if not has_shading and window_percentage > 20:
        risk_score += 15
        risk_factors.append("No external shading on significant glazing")
    
    # Well-insulated buildings trap heat
    if insulation_level == "high":
        risk_score += 10
        risk_factors.append("High insulation retains heat in summer")
    
    # Climate zone
    if climate_zone in ["hot", "mediterranean"]:
        risk_score += 15
        risk_factors.append(f"Hot climate zone increases overheating risk")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.OVERHEATING.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "window_percentage": window_percentage,
        "risk_factors": risk_factors,
        "recommendations": get_overheating_recommendations(risk_score, has_shading)
    }


def assess_moisture_accumulation_risk(
    wall_construction: str = "cavity",
    insulation_type: str = "mineral_wool",
    has_vapour_barrier: bool = False,
    external_render: str = "none"
) -> Dict[str, Any]:
    """
    Assess risk of moisture accumulation in building fabric
    """
    risk_score = 0
    risk_factors = []
    
    # Internal insulation without vapour control
    if wall_construction == "solid" and not has_vapour_barrier:
        risk_score += 25
        risk_factors.append("Internal insulation without vapour barrier - moisture trap risk")
    
    # Breathability issues
    if external_render == "cement" and wall_construction in ["solid", "stone"]:
        risk_score += 15
        risk_factors.append("Cement render on traditional wall - breathability reduced")
    
    # Insulation type sensitivity
    if insulation_type in ["mineral_wool", "cellulose"] and not has_vapour_barrier:
        risk_score += 10
        risk_factors.append("Moisture-sensitive insulation without protection")
    
    # Cavity wall issues
    if wall_construction == "cavity" and insulation_type == "blown":
        risk_score += 10
        risk_factors.append("Blown cavity fill may bridge moisture")
    
    risk_level = get_risk_level(risk_score)
    
    return {
        "category": RiskCategory.MOISTURE.value,
        "risk_level": risk_level,
        "risk_score": min(100, risk_score),
        "wall_construction": wall_construction,
        "risk_factors": risk_factors,
        "recommendations": get_moisture_recommendations(wall_construction, has_vapour_barrier)
    }


def perform_comprehensive_risk_assessment(building_data: Dict) -> Dict[str, Any]:
    """
    Perform a comprehensive risk assessment for a building
    
    Args:
        building_data: Dictionary containing building parameters
    
    Returns:
        Complete risk assessment with all categories
    """
    assessments = []
    
    # Condensation risk
    condensation = assess_condensation_risk(
        wall_u_value=building_data.get("wall_u_value", 1.5),
        internal_temp=building_data.get("internal_temp", 20),
        external_temp=building_data.get("external_design_temp", 0),
        internal_rh=building_data.get("internal_rh", 50),
        insulation_position=building_data.get("insulation_position", "external")
    )
    assessments.append(condensation)
    
    # Mould risk
    mould = assess_mould_risk(
        temperature_factor=building_data.get("temperature_factor", 0.8),
        ventilation_rate=building_data.get("ventilation_rate", 0.5),
        moisture_sources=building_data.get("moisture_sources", [])
    )
    assessments.append(mould)
    
    # Thermal bridge risk
    thermal_bridge = assess_thermal_bridge_risk(
        junction_psi_values=building_data.get("junctions", []),
        building_age=building_data.get("year_built", 1970),
        has_retrofit_insulation=building_data.get("has_retrofit_insulation", False)
    )
    assessments.append(thermal_bridge)
    
    # Airtightness risk
    airtightness = assess_airtightness_risk(
        n50=building_data.get("n50", 10),
        ventilation_type=building_data.get("ventilation_type", "natural"),
        has_mvhr=building_data.get("has_mvhr", False)
    )
    assessments.append(airtightness)
    
    # Overheating risk
    overheating = assess_overheating_risk(
        window_percentage=building_data.get("window_percentage", 20),
        orientation=building_data.get("main_orientation", "mixed"),
        has_shading=building_data.get("has_shading", False),
        insulation_level=building_data.get("insulation_level", "moderate"),
        climate_zone=building_data.get("climate_zone", "temperate")
    )
    assessments.append(overheating)
    
    # Moisture accumulation risk
    moisture = assess_moisture_accumulation_risk(
        wall_construction=building_data.get("wall_construction", "cavity"),
        insulation_type=building_data.get("insulation_type", "mineral_wool"),
        has_vapour_barrier=building_data.get("has_vapour_barrier", False),
        external_render=building_data.get("external_render", "none")
    )
    assessments.append(moisture)
    
    # Calculate overall risk score (weighted average)
    total_weighted_score = sum(
        a["risk_score"] * RISK_WEIGHTS.get(RiskCategory(a["category"]), 1.0)
        for a in assessments
    )
    total_weight = sum(RISK_WEIGHTS.get(RiskCategory(a["category"]), 1.0) for a in assessments)
    overall_score = total_weighted_score / total_weight if total_weight > 0 else 0
    
    # Identify critical risks
    critical_risks = [a for a in assessments if a["risk_level"] in ["high", "critical"]]
    
    return {
        "assessments": assessments,
        "summary": {
            "overall_risk_score": round(overall_score, 1),
            "overall_risk_level": get_risk_level(overall_score),
            "critical_risks_count": len(critical_risks),
            "highest_risk_category": max(assessments, key=lambda x: x["risk_score"])["category"] if assessments else None
        },
        "critical_risks": critical_risks,
        "prioritized_actions": get_prioritized_actions(assessments)
    }


def get_risk_level(score: float) -> str:
    """Convert numeric score to risk level"""
    if score >= 60:
        return RiskLevel.CRITICAL.value
    elif score >= 40:
        return RiskLevel.HIGH.value
    elif score >= 20:
        return RiskLevel.MEDIUM.value
    return RiskLevel.LOW.value


def calculate_dew_point(temp: float, rh: float) -> float:
    """Calculate dew point temperature using Magnus formula"""
    a = 17.27
    b = 237.7
    alpha = ((a * temp) / (b + temp)) + math.log(rh / 100)
    return (b * alpha) / (a - alpha)


def get_prioritized_actions(assessments: List[Dict]) -> List[Dict]:
    """Generate prioritized action list from risk assessments"""
    all_recommendations = []
    
    for assessment in sorted(assessments, key=lambda x: -x["risk_score"]):
        if assessment["risk_score"] >= 20:
            for rec in assessment.get("recommendations", []):
                all_recommendations.append({
                    "category": assessment["category"],
                    "risk_level": assessment["risk_level"],
                    "action": rec,
                    "priority": "high" if assessment["risk_score"] >= 40 else "medium"
                })
    
    return all_recommendations[:10]  # Top 10 actions


# Recommendation generators
def get_condensation_recommendations(score: float, insulation_position: str) -> List[str]:
    recs = []
    if score >= 40:
        recs.append("Improve wall insulation to raise surface temperatures")
    if insulation_position == "internal":
        recs.append("Add vapour control layer to internal face of insulation")
        recs.append("Consider external insulation to eliminate interstitial condensation risk")
    if score >= 20:
        recs.append("Install trickle vents or mechanical ventilation to reduce humidity")
    return recs


def get_mould_recommendations(score: float, ventilation_rate: float) -> List[str]:
    recs = []
    if ventilation_rate < 0.5:
        recs.append("Increase ventilation rate to minimum 0.5 ACH")
        recs.append("Install extract fans in wet rooms")
    if score >= 40:
        recs.append("Improve thermal bridge details at cold spots")
        recs.append("Consider MVHR system for whole-house ventilation")
    return recs


def get_thermal_bridge_recommendations(score: float, junctions: List[Dict] = None) -> List[str]:
    recs = []
    if score >= 40:
        recs.append("Address critical thermal bridges with insulated details")
    if junctions:
        high_psi = [j for j in junctions if j.get("psi_value", 0) > 0.3]
        if high_psi:
            recs.append(f"Prioritize improvement of {len(high_psi)} high-loss junctions")
    recs.append("Consider external wall insulation for continuous coverage")
    return recs


def get_airtightness_recommendations(n50: float, vent_type: str, has_mvhr: bool) -> List[str]:
    recs = []
    if n50 > 10:
        recs.append("Improve airtightness through draught-proofing measures")
        recs.append("Seal around windows, doors, and service penetrations")
    if n50 < 5 and not has_mvhr:
        recs.append("Install MVHR or continuous mechanical ventilation")
        recs.append("Do not rely on natural ventilation in airtight buildings")
    return recs


def get_overheating_recommendations(score: float, has_shading: bool) -> List[str]:
    recs = []
    if not has_shading:
        recs.append("Install external shading (brise soleil, shutters, or blinds)")
    if score >= 40:
        recs.append("Consider solar control glazing on south and west elevations")
        recs.append("Plan for night-time ventilation cooling strategy")
    return recs


def get_moisture_recommendations(wall_type: str, has_barrier: bool) -> List[str]:
    recs = []
    if not has_barrier and wall_type == "solid":
        recs.append("Install intelligent vapour barrier with internal insulation")
    recs.append("Ensure breathable construction approach for traditional buildings")
    recs.append("Consider moisture monitoring during first heating season")
    return recs


def get_all_risk_categories() -> List[Dict]:
    """Return all risk categories for frontend"""
    return [
        {"id": rc.value, "name": rc.value.replace("_", " ").title()}
        for rc in RiskCategory
    ]

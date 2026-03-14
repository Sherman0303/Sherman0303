# Thermal Bridge / Psi-Value Junction Engine
# Analyzes building junctions and calculates thermal bridge effects

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class JunctionType(str, Enum):
    WALL_ROOF = "wall_roof"
    WALL_FLOOR = "wall_floor"
    WALL_WINDOW = "wall_window"
    WALL_DOOR = "wall_door"
    CORNER_EXTERNAL = "corner_external"
    CORNER_INTERNAL = "corner_internal"
    INTERMEDIATE_FLOOR = "intermediate_floor"
    BALCONY = "balcony"
    PARAPET = "parapet"
    LINTEL = "lintel"
    SILL = "sill"
    JAMB = "jamb"
    EAVES = "eaves"
    PARTY_WALL = "party_wall"

# Standard Psi-values (W/mK) from BR 497 / ISO 14683
# Values for different construction types and insulation levels
PSI_VALUE_DATABASE = {
    JunctionType.WALL_ROOF: {
        "uninsulated": {"cold_roof": 0.36, "warm_roof": 0.24, "inverted": 0.28},
        "partial": {"cold_roof": 0.20, "warm_roof": 0.12, "inverted": 0.16},
        "continuous": {"cold_roof": 0.08, "warm_roof": 0.04, "inverted": 0.06},
        "accredited": {"cold_roof": 0.06, "warm_roof": 0.02, "inverted": 0.04}
    },
    JunctionType.WALL_FLOOR: {
        "uninsulated": {"suspended": 0.32, "solid": 0.24, "basement": 0.40},
        "partial": {"suspended": 0.18, "solid": 0.12, "basement": 0.28},
        "continuous": {"suspended": 0.08, "solid": 0.04, "basement": 0.16},
        "accredited": {"suspended": 0.05, "solid": 0.02, "basement": 0.10}
    },
    JunctionType.WALL_WINDOW: {
        "uninsulated": {"standard": 0.20, "reveal": 0.25, "flush": 0.15},
        "partial": {"standard": 0.12, "reveal": 0.18, "flush": 0.08},
        "continuous": {"standard": 0.06, "reveal": 0.10, "flush": 0.04},
        "accredited": {"standard": 0.04, "reveal": 0.06, "flush": 0.02}
    },
    JunctionType.CORNER_EXTERNAL: {
        "uninsulated": {"masonry": 0.15, "timber": 0.08, "steel": 0.25},
        "partial": {"masonry": 0.09, "timber": 0.05, "steel": 0.18},
        "continuous": {"masonry": 0.04, "timber": 0.02, "steel": 0.10},
        "accredited": {"masonry": 0.02, "timber": 0.01, "steel": 0.06}
    },
    JunctionType.CORNER_INTERNAL: {
        "uninsulated": {"masonry": -0.05, "timber": -0.02, "steel": -0.08},
        "partial": {"masonry": -0.03, "timber": -0.01, "steel": -0.05},
        "continuous": {"masonry": -0.02, "timber": -0.01, "steel": -0.03},
        "accredited": {"masonry": -0.01, "timber": 0.00, "steel": -0.02}
    },
    JunctionType.INTERMEDIATE_FLOOR: {
        "uninsulated": {"concrete": 0.20, "timber": 0.10, "steel": 0.28},
        "partial": {"concrete": 0.12, "timber": 0.06, "steel": 0.18},
        "continuous": {"concrete": 0.05, "timber": 0.02, "steel": 0.10},
        "accredited": {"concrete": 0.03, "timber": 0.01, "steel": 0.06}
    },
    JunctionType.BALCONY: {
        "uninsulated": {"cantilevered": 1.00, "supported": 0.50, "thermal_break": 0.30},
        "partial": {"cantilevered": 0.70, "supported": 0.35, "thermal_break": 0.15},
        "continuous": {"cantilevered": 0.40, "supported": 0.20, "thermal_break": 0.08},
        "accredited": {"cantilevered": 0.25, "supported": 0.12, "thermal_break": 0.04}
    },
    JunctionType.LINTEL: {
        "uninsulated": {"steel": 0.50, "concrete": 0.30, "insulated": 0.15},
        "partial": {"steel": 0.35, "concrete": 0.20, "insulated": 0.08},
        "continuous": {"steel": 0.20, "concrete": 0.10, "insulated": 0.04},
        "accredited": {"steel": 0.12, "concrete": 0.06, "insulated": 0.02}
    },
    JunctionType.SILL: {
        "uninsulated": {"standard": 0.15, "projecting": 0.20, "flush": 0.10},
        "partial": {"standard": 0.10, "projecting": 0.14, "flush": 0.06},
        "continuous": {"standard": 0.05, "projecting": 0.08, "flush": 0.03},
        "accredited": {"standard": 0.03, "projecting": 0.05, "flush": 0.02}
    },
    JunctionType.JAMB: {
        "uninsulated": {"standard": 0.10, "reveal": 0.15, "flush": 0.06},
        "partial": {"standard": 0.06, "reveal": 0.10, "flush": 0.04},
        "continuous": {"standard": 0.03, "reveal": 0.06, "flush": 0.02},
        "accredited": {"standard": 0.02, "reveal": 0.04, "flush": 0.01}
    }
}

# Minimum internal surface temperatures to avoid condensation (at 20°C, 50% RH)
# Temperature factor (f_Rsi) thresholds
TEMPERATURE_FACTOR_THRESHOLDS = {
    "mould_growth": 0.75,  # f_Rsi >= 0.75 to avoid mould
    "surface_condensation": 0.80,  # f_Rsi >= 0.80 to avoid surface condensation
    "good_practice": 0.90  # f_Rsi >= 0.90 for good practice
}


def get_psi_value(
    junction_type: JunctionType,
    insulation_level: str = "uninsulated",
    detail_type: str = None
) -> float:
    """
    Get the psi-value for a specific junction type and insulation level
    
    Args:
        junction_type: Type of junction (wall-roof, wall-window, etc.)
        insulation_level: 'uninsulated', 'partial', 'continuous', or 'accredited'
        detail_type: Specific detail variant
    
    Returns:
        Psi-value in W/mK
    """
    if junction_type not in PSI_VALUE_DATABASE:
        return 0.10  # Default moderate value
    
    level_data = PSI_VALUE_DATABASE[junction_type].get(insulation_level)
    if not level_data:
        level_data = PSI_VALUE_DATABASE[junction_type].get("uninsulated", {})
    
    if detail_type and detail_type in level_data:
        return level_data[detail_type]
    
    # Return average of all detail types
    if level_data:
        return sum(level_data.values()) / len(level_data)
    
    return 0.10


def calculate_thermal_bridge_heat_loss(
    psi_value: float,
    length: float,
    delta_t: float = 30.0
) -> Dict[str, float]:
    """
    Calculate heat loss through a thermal bridge
    
    Args:
        psi_value: Linear thermal transmittance (W/mK)
        length: Length of the junction (m)
        delta_t: Temperature difference (K), default 30K (20°C inside, -10°C outside)
    
    Returns:
        Heat loss data including annual loss
    """
    # Heat flow rate (W)
    heat_flow = psi_value * length * delta_t
    
    # Annual heat loss (assuming heating season of ~200 days)
    annual_loss_kwh = heat_flow * 200 * 24 / 1000
    
    return {
        "psi_value": psi_value,
        "length_m": length,
        "delta_t_k": delta_t,
        "heat_flow_w": round(heat_flow, 2),
        "annual_loss_kwh": round(annual_loss_kwh, 1)
    }


def calculate_surface_temperature_factor(
    psi_value: float,
    wall_u_value: float,
    internal_surface_resistance: float = 0.13
) -> float:
    """
    Calculate the temperature factor (f_Rsi) at a junction
    
    f_Rsi = (θsi - θe) / (θi - θe)
    
    A higher f_Rsi means the surface is warmer (better)
    """
    # Simplified calculation based on linear thermal transmittance
    # More accurate methods require 2D/3D thermal modelling
    
    # Estimate the effective U-value at the junction
    # This is a simplified approach
    effective_u = wall_u_value + (psi_value / 0.5)  # Assume 0.5m influence width
    
    # Calculate temperature factor
    f_rsi = 1 - (effective_u * internal_surface_resistance)
    f_rsi = max(0, min(1, f_rsi))  # Clamp to 0-1
    
    return round(f_rsi, 3)


def assess_condensation_risk(f_rsi: float, indoor_rh: float = 50) -> Dict[str, Any]:
    """
    Assess condensation and mould risk based on temperature factor
    """
    # Calculate minimum surface temperature at standard conditions
    # θsi = f_Rsi * (θi - θe) + θe
    # At 20°C inside, -10°C outside (heating design conditions)
    theta_i = 20  # Indoor temperature
    theta_e = -10  # Outdoor design temperature
    
    min_surface_temp = f_rsi * (theta_i - theta_e) + theta_e
    
    # Dew point at different RH levels (at 20°C)
    dew_points = {
        40: 6.0,
        50: 9.3,
        60: 12.0,
        70: 14.4,
        80: 16.4
    }
    
    dew_point = dew_points.get(int(indoor_rh), 9.3)
    
    # Assess risks
    mould_risk = "low" if f_rsi >= 0.75 else "medium" if f_rsi >= 0.60 else "high"
    condensation_risk = "low" if min_surface_temp > dew_point + 3 else "medium" if min_surface_temp > dew_point else "high"
    
    return {
        "temperature_factor": f_rsi,
        "min_surface_temp_c": round(min_surface_temp, 1),
        "dew_point_c": dew_point,
        "indoor_rh_percent": indoor_rh,
        "mould_risk": mould_risk,
        "condensation_risk": condensation_risk,
        "meets_building_regs": f_rsi >= 0.75,
        "recommendation": get_junction_recommendation(f_rsi, mould_risk)
    }


def get_junction_recommendation(f_rsi: float, mould_risk: str) -> str:
    """Get improvement recommendation based on temperature factor"""
    if f_rsi >= 0.90:
        return "Junction detail meets good practice standards. No action required."
    elif f_rsi >= 0.80:
        return "Junction detail is acceptable. Consider improvement for enhanced comfort."
    elif f_rsi >= 0.75:
        return "Junction detail meets minimum requirements. Recommend upgrading insulation continuity."
    elif f_rsi >= 0.60:
        return "Junction requires improvement. Install insulated reveals or thermal break details."
    else:
        return "Critical junction failure. Immediate remediation required to prevent mould and condensation."


def analyze_building_junctions(junctions: List[Dict]) -> Dict[str, Any]:
    """
    Analyze all junctions in a building and calculate total thermal bridge impact
    
    Args:
        junctions: List of junction definitions with type, length, and construction details
    
    Returns:
        Comprehensive thermal bridge analysis
    """
    results = []
    total_heat_loss = 0
    total_annual_loss = 0
    critical_junctions = []
    
    for junction in junctions:
        junction_type = JunctionType(junction.get("type", "wall_window"))
        insulation_level = junction.get("insulation_level", "uninsulated")
        detail_type = junction.get("detail_type")
        length = junction.get("length_m", 1.0)
        wall_u_value = junction.get("wall_u_value", 1.5)
        
        # Get psi-value
        psi = get_psi_value(junction_type, insulation_level, detail_type)
        
        # Calculate heat loss
        heat_loss = calculate_thermal_bridge_heat_loss(psi, length)
        total_heat_loss += heat_loss["heat_flow_w"]
        total_annual_loss += heat_loss["annual_loss_kwh"]
        
        # Calculate surface temperature and condensation risk
        f_rsi = calculate_surface_temperature_factor(psi, wall_u_value)
        risk_assessment = assess_condensation_risk(f_rsi)
        
        result = {
            "junction_type": junction_type.value,
            "length_m": length,
            "psi_value": psi,
            "insulation_level": insulation_level,
            "heat_loss": heat_loss,
            "temperature_factor": f_rsi,
            "risk_assessment": risk_assessment,
            "severity": get_severity(risk_assessment["mould_risk"], psi)
        }
        
        results.append(result)
        
        if result["severity"] in ["high", "critical"]:
            critical_junctions.append(result)
    
    # Calculate y-value (thermal bridging coefficient)
    # y = sum(psi * length) / total_envelope_area
    total_psi_length = sum(r["psi_value"] * r["length_m"] for r in results)
    
    return {
        "junctions": results,
        "summary": {
            "total_junctions": len(results),
            "total_heat_loss_w": round(total_heat_loss, 1),
            "total_annual_loss_kwh": round(total_annual_loss, 0),
            "total_psi_length": round(total_psi_length, 2),
            "critical_junctions_count": len(critical_junctions),
            "average_temperature_factor": round(
                sum(r["temperature_factor"] for r in results) / len(results) if results else 0, 3
            )
        },
        "critical_junctions": critical_junctions,
        "recommendations": generate_junction_recommendations(results)
    }


def get_severity(mould_risk: str, psi_value: float) -> str:
    """Determine overall severity of a junction"""
    if mould_risk == "high" or psi_value > 0.5:
        return "critical"
    elif mould_risk == "medium" or psi_value > 0.3:
        return "high"
    elif psi_value > 0.15:
        return "medium"
    else:
        return "low"


def generate_junction_recommendations(results: List[Dict]) -> List[Dict]:
    """Generate prioritized recommendations for thermal bridge improvements"""
    recommendations = []
    
    # Sort by severity and heat loss
    sorted_results = sorted(results, key=lambda x: (
        {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x["severity"], 4),
        -x["heat_loss"]["annual_loss_kwh"]
    ))
    
    for r in sorted_results:
        if r["severity"] in ["critical", "high"]:
            recommendations.append({
                "junction_type": r["junction_type"],
                "priority": "high" if r["severity"] == "critical" else "medium",
                "current_psi": r["psi_value"],
                "target_psi": r["psi_value"] * 0.3,  # 70% improvement target
                "estimated_savings_kwh": r["heat_loss"]["annual_loss_kwh"] * 0.7,
                "action": get_improvement_action(r["junction_type"], r["insulation_level"])
            })
    
    return recommendations[:5]  # Top 5 priorities


def get_improvement_action(junction_type: str, current_level: str) -> str:
    """Get specific improvement action for a junction type"""
    actions = {
        "wall_roof": "Install continuous insulation at eaves with thermal break at wall plate",
        "wall_floor": "Add perimeter insulation to floor edge and thermal break at wall base",
        "wall_window": "Install insulated reveals and window trim with thermal break frame",
        "corner_external": "Apply external wall insulation to wrap corners continuously",
        "intermediate_floor": "Add edge insulation to floor slab perimeter",
        "balcony": "Install structural thermal break connectors (e.g., Schöck Isokorb)",
        "lintel": "Replace with insulated lintel or add external insulation over lintel"
    }
    return actions.get(junction_type, "Improve insulation continuity at junction")


def get_all_junction_types() -> List[Dict]:
    """Return all available junction types for frontend dropdown"""
    return [
        {"id": jt.value, "name": jt.value.replace("_", " ").title()}
        for jt in JunctionType
    ]


def get_psi_value_presets() -> Dict[str, List[Dict]]:
    """Return psi-value presets organized by junction type"""
    presets = {}
    for jtype in JunctionType:
        if jtype in PSI_VALUE_DATABASE:
            presets[jtype.value] = [
                {
                    "insulation_level": level,
                    "details": [
                        {"detail_type": dt, "psi_value": psi}
                        for dt, psi in details.items()
                    ]
                }
                for level, details in PSI_VALUE_DATABASE[jtype].items()
            ]
    return presets

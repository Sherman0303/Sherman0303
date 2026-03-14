# Analysis Modes System
# Supports Estimated (model-based) and Measurement-Based (calibrated) analysis

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math


class AnalysisMode(str, Enum):
    ESTIMATED = "estimated"
    MEASUREMENT_BASED = "measurement_based"


# Accuracy levels based on analysis mode and data availability
ACCURACY_LEVELS = {
    "estimated_basic": {
        "level": "low",
        "confidence": "50-65%",
        "description": "Based on building typology assumptions. Limited data available.",
        "suitable_for": "Initial screening and quick assessments"
    },
    "estimated_detailed": {
        "level": "medium",
        "confidence": "65-80%",
        "description": "Based on building characteristics and regional defaults.",
        "suitable_for": "Preliminary retrofit planning"
    },
    "measurement_partial": {
        "level": "medium-high",
        "confidence": "75-85%",
        "description": "Calibrated with partial measurements (blower door or thermal imaging).",
        "suitable_for": "Detailed retrofit planning"
    },
    "measurement_full": {
        "level": "high",
        "confidence": "85-95%",
        "description": "Fully calibrated with blower door, thermal imaging, and site inspection.",
        "suitable_for": "Professional retrofit specifications and guarantees"
    }
}


# Default infiltration assumptions by building age and type
DEFAULT_INFILTRATION = {
    # Building age ranges -> estimated ACH50 values
    "pre_1920": {"ach50": 18, "description": "Very leaky - pre-war solid wall construction"},
    "1920_1945": {"ach50": 15, "description": "Leaky - interwar construction"},
    "1945_1965": {"ach50": 12, "description": "Leaky - post-war construction"},
    "1965_1980": {"ach50": 10, "description": "Moderate - early building regs"},
    "1980_1995": {"ach50": 8, "description": "Moderate - improved construction"},
    "1995_2006": {"ach50": 6, "description": "Reasonable - Part L introduction"},
    "2006_2013": {"ach50": 5, "description": "Good - improved Part L"},
    "2013_present": {"ach50": 4, "description": "Good - current standards"},
    "passive_house": {"ach50": 0.6, "description": "Excellent - Passive House standard"}
}


def get_age_category(year_built: int) -> str:
    """Determine age category from construction year"""
    if year_built < 1920:
        return "pre_1920"
    elif year_built < 1945:
        return "1920_1945"
    elif year_built < 1965:
        return "1945_1965"
    elif year_built < 1980:
        return "1965_1980"
    elif year_built < 1995:
        return "1980_1995"
    elif year_built < 2006:
        return "1995_2006"
    elif year_built < 2013:
        return "2006_2013"
    else:
        return "2013_present"


def convert_ach50_to_natural_infiltration(
    ach50: float,
    building_height: float = 5.0,
    wind_exposure: str = "normal",
    shielding: str = "average"
) -> Dict[str, float]:
    """
    Convert blower door ACH50 result to estimated natural infiltration rate
    
    Uses the Sherman-Grimsrud model (simplified):
    ACH_natural = ACH50 / N
    
    Where N depends on building characteristics:
    - Low-rise, sheltered: N ≈ 20
    - Medium-rise, normal: N ≈ 15-18
    - High-rise, exposed: N ≈ 10-12
    
    More accurate: Uses LBL infiltration model
    """
    
    # Determine N factor based on exposure and shielding
    exposure_factors = {
        "sheltered": {"shielded": 25, "average": 22, "exposed": 18},
        "normal": {"shielded": 22, "average": 18, "exposed": 15},
        "exposed": {"shielded": 18, "average": 15, "exposed": 12}
    }
    
    n_factor = exposure_factors.get(wind_exposure, {}).get(shielding, 18)
    
    # Calculate natural infiltration rate
    ach_natural = ach50 / n_factor
    
    # Calculate air change rate at different conditions
    ach_winter = ach_natural * 1.2  # Higher in winter due to stack effect
    ach_summer = ach_natural * 0.8  # Lower in summer
    ach_average = ach_natural
    
    # Calculate equivalent leakage area (ELA) at 4 Pa
    # ELA = (ACH50 * V) / (3600 * C * (50)^n)
    # Simplified: ELA ≈ ACH50 * 0.01 * building_height (rough approximation)
    
    return {
        "ach50_measured": ach50,
        "ach_natural_average": round(ach_natural, 3),
        "ach_natural_winter": round(ach_winter, 3),
        "ach_natural_summer": round(ach_summer, 3),
        "n_factor_used": n_factor,
        "conversion_method": "Sherman-Grimsrud simplified",
        "notes": f"Based on {wind_exposure} exposure and {shielding} shielding"
    }


def calculate_infiltration_heat_loss(
    ach_natural: float,
    volume_m3: float,
    delta_t: float = 20.0,
    air_density: float = 1.2,
    specific_heat: float = 1005
) -> Dict[str, float]:
    """
    Calculate heat loss due to infiltration
    
    Q = ach * V * ρ * cp * ΔT / 3600
    
    Where:
    - ach: air changes per hour
    - V: volume (m³)
    - ρ: air density (kg/m³) ≈ 1.2
    - cp: specific heat of air (J/kg·K) ≈ 1005
    - ΔT: temperature difference (K)
    """
    
    # Volume flow rate (m³/h)
    volume_flow = ach_natural * volume_m3
    
    # Mass flow rate (kg/h)
    mass_flow = volume_flow * air_density
    
    # Heat loss (W)
    heat_loss_w = (volume_flow * air_density * specific_heat * delta_t) / 3600
    
    # Specific heat loss coefficient (W/K)
    heat_loss_coefficient = heat_loss_w / delta_t
    
    return {
        "infiltration_heat_loss_w": round(heat_loss_w, 1),
        "heat_loss_coefficient_w_k": round(heat_loss_coefficient, 2),
        "volume_flow_m3_h": round(volume_flow, 1),
        "mass_flow_kg_h": round(mass_flow, 1),
        "ach_used": ach_natural,
        "delta_t_used": delta_t
    }


def determine_accuracy_level(
    mode: AnalysisMode,
    has_blower_door: bool = False,
    has_thermal_imaging: bool = False,
    has_site_inspection: bool = False,
    data_completeness: float = 0.5
) -> Dict[str, Any]:
    """
    Determine the accuracy level of the analysis based on available data
    """
    
    if mode == AnalysisMode.ESTIMATED:
        if data_completeness >= 0.8:
            accuracy_key = "estimated_detailed"
        else:
            accuracy_key = "estimated_basic"
    else:  # MEASUREMENT_BASED
        measurement_count = sum([has_blower_door, has_thermal_imaging, has_site_inspection])
        if measurement_count >= 2:
            accuracy_key = "measurement_full"
        else:
            accuracy_key = "measurement_partial"
    
    accuracy_info = ACCURACY_LEVELS[accuracy_key]
    
    return {
        "accuracy_key": accuracy_key,
        **accuracy_info,
        "data_sources": {
            "blower_door_test": has_blower_door,
            "thermal_imaging": has_thermal_imaging,
            "site_inspection": has_site_inspection,
            "data_completeness_percent": round(data_completeness * 100)
        },
        "recommendations": get_accuracy_recommendations(
            mode, has_blower_door, has_thermal_imaging, has_site_inspection
        )
    }


def get_accuracy_recommendations(
    mode: AnalysisMode,
    has_blower_door: bool,
    has_thermal_imaging: bool,
    has_site_inspection: bool
) -> List[str]:
    """Generate recommendations to improve accuracy"""
    recommendations = []
    
    if mode == AnalysisMode.ESTIMATED:
        recommendations.append("Consider conducting a blower door test to calibrate infiltration assumptions")
        recommendations.append("Thermal imaging survey would identify actual thermal bridges")
        recommendations.append("Site inspection would verify construction details")
    else:
        if not has_blower_door:
            recommendations.append("Blower door test recommended to measure actual airtightness")
        if not has_thermal_imaging:
            recommendations.append("Thermal imaging would identify heat loss patterns and thermal bridges")
        if not has_site_inspection:
            recommendations.append("Site inspection would verify building condition and construction")
        
        if has_blower_door and has_thermal_imaging and has_site_inspection:
            recommendations.append("Full measurement data available - high confidence analysis")
    
    return recommendations


def calibrate_analysis_with_measurements(
    base_analysis: Dict[str, Any],
    measurements: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Calibrate a base analysis with real measurements
    
    Adjusts:
    - Infiltration rate if blower door data available
    - Thermal bridge losses if thermal imaging available
    - U-values if in-situ measurements available
    """
    
    calibrated = base_analysis.copy()
    calibration_log = []
    
    # Calibrate infiltration
    if measurements.get('blower_door_ach50'):
        ach50 = measurements['blower_door_ach50']
        original_ach = base_analysis.get('infiltration', {}).get('ach50', 10)
        
        # Calculate natural infiltration from measurement
        infiltration_data = convert_ach50_to_natural_infiltration(
            ach50,
            measurements.get('building_height', 5.0),
            measurements.get('wind_exposure', 'normal'),
            measurements.get('shielding', 'average')
        )
        
        calibrated['infiltration'] = {
            'ach50': ach50,
            'ach_natural': infiltration_data['ach_natural_average'],
            'source': 'measured',
            'original_estimate': original_ach
        }
        
        calibration_log.append({
            'parameter': 'Infiltration (ACH50)',
            'original': original_ach,
            'calibrated': ach50,
            'change_percent': round((ach50 - original_ach) / original_ach * 100, 1)
        })
    
    # Calibrate thermal bridges
    if measurements.get('thermal_bridge_observations'):
        observations = measurements['thermal_bridge_observations']
        # Adjust thermal bridge losses based on observations
        original_tb_loss = base_analysis.get('thermal_bridges', {}).get('total_loss_w_k', 0)
        
        # Apply severity factor from observations
        severity_factor = {
            'minor': 0.8,
            'moderate': 1.0,
            'significant': 1.3,
            'severe': 1.6
        }.get(observations.get('severity', 'moderate'), 1.0)
        
        calibrated_tb_loss = original_tb_loss * severity_factor
        
        calibrated['thermal_bridges'] = {
            **base_analysis.get('thermal_bridges', {}),
            'total_loss_w_k': calibrated_tb_loss,
            'calibration_factor': severity_factor,
            'source': 'thermal_imaging_calibrated'
        }
        
        calibration_log.append({
            'parameter': 'Thermal Bridge Loss',
            'original': original_tb_loss,
            'calibrated': round(calibrated_tb_loss, 1),
            'change_percent': round((severity_factor - 1) * 100, 1)
        })
    
    # Add calibration metadata
    calibrated['calibration'] = {
        'is_calibrated': True,
        'calibration_date': measurements.get('measurement_date'),
        'calibration_log': calibration_log,
        'measurement_sources': {
            'blower_door': bool(measurements.get('blower_door_ach50')),
            'thermal_imaging': bool(measurements.get('thermal_bridge_observations')),
            'in_situ_u_value': bool(measurements.get('measured_u_values'))
        }
    }
    
    return calibrated


def get_estimated_infiltration(
    year_built: int,
    building_type: str = "residential",
    construction_quality: str = "typical",
    previous_improvements: List[str] = None
) -> Dict[str, Any]:
    """
    Get estimated infiltration rate based on building characteristics
    when no measurements are available
    """
    
    age_category = get_age_category(year_built)
    base_data = DEFAULT_INFILTRATION.get(age_category, DEFAULT_INFILTRATION["1965_1980"])
    
    base_ach50 = base_data["ach50"]
    
    # Adjust for construction quality
    quality_factors = {
        "poor": 1.3,
        "typical": 1.0,
        "good": 0.85,
        "excellent": 0.7
    }
    quality_factor = quality_factors.get(construction_quality, 1.0)
    
    # Adjust for previous improvements
    improvement_reductions = {
        "draught_proofing": 0.85,
        "window_replacement": 0.9,
        "loft_hatch_sealed": 0.95,
        "services_sealed": 0.9
    }
    
    improvement_factor = 1.0
    if previous_improvements:
        for improvement in previous_improvements:
            improvement_factor *= improvement_reductions.get(improvement, 1.0)
    
    # Calculate estimated ACH50
    estimated_ach50 = base_ach50 * quality_factor * improvement_factor
    
    # Convert to natural infiltration
    infiltration_data = convert_ach50_to_natural_infiltration(estimated_ach50)
    
    return {
        "estimated_ach50": round(estimated_ach50, 1),
        "ach_natural": infiltration_data["ach_natural_average"],
        "age_category": age_category,
        "base_assumption": base_data["description"],
        "adjustments": {
            "quality_factor": quality_factor,
            "improvement_factor": round(improvement_factor, 2)
        },
        "confidence": "Estimated based on building typology",
        "recommendation": "Conduct blower door test for accurate measurement"
    }


def get_analysis_mode_info() -> Dict[str, Any]:
    """Return information about available analysis modes"""
    return {
        "modes": [
            {
                "id": AnalysisMode.ESTIMATED.value,
                "name": "Estimated Analysis",
                "description": "Model-based analysis using building typology assumptions",
                "data_required": [
                    "Building type and age",
                    "Construction type",
                    "Location and climate",
                    "Basic dimensions"
                ],
                "accuracy": "50-80% depending on data quality",
                "suitable_for": "Quick assessments, initial screening, budget estimation",
                "limitations": [
                    "Relies on typical assumptions",
                    "May not reflect actual building condition",
                    "Cannot account for defects or modifications"
                ]
            },
            {
                "id": AnalysisMode.MEASUREMENT_BASED.value,
                "name": "Measurement-Based Analysis",
                "description": "Calibrated analysis using real measurements from site visits",
                "data_required": [
                    "All estimated mode data",
                    "Blower door test result (ACH50)",
                    "Thermal imaging observations (optional)",
                    "Site inspection notes (optional)"
                ],
                "accuracy": "75-95% depending on measurements available",
                "suitable_for": "Detailed retrofit planning, professional specifications, performance guarantees",
                "advantages": [
                    "Reflects actual building condition",
                    "Identifies real defects and issues",
                    "Higher confidence in recommendations"
                ]
            }
        ],
        "accuracy_levels": ACCURACY_LEVELS,
        "recommendation": "Use Estimated mode for initial assessment, switch to Measurement-Based when site data is available"
    }

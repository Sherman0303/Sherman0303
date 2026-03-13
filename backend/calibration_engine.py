# Measurement Calibration Engine for RetrofitIQ
# Calibrates building performance model using real measurement data

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import math

class MeasurementData(BaseModel):
    """Input measurement data from on-site survey"""
    # Blower door test
    ach50: Optional[float] = None  # Air changes per hour at 50Pa
    n50: Optional[float] = None  # Alternative notation for ach50
    q50: Optional[float] = None  # Air flow rate at 50Pa (m³/h)
    
    # Temperature measurements
    indoor_temp_celsius: float
    outdoor_temp_celsius: float
    
    # Humidity measurements
    indoor_rh_percent: Optional[float] = None
    outdoor_rh_percent: Optional[float] = None
    
    # Building data
    floor_area_m2: float
    building_volume_m3: Optional[float] = None
    ceiling_height_m: float = 2.5
    
    # Thermal inspection observations
    thermal_observations: Optional[List[str]] = None
    
    # U-value measurements (if available)
    measured_wall_u: Optional[float] = None
    measured_roof_u: Optional[float] = None
    measured_floor_u: Optional[float] = None
    measured_window_u: Optional[float] = None


class CalibratedBuildingModel(BaseModel):
    """Calibrated building performance model"""
    calibration_quality: str  # high, medium, low
    confidence_level: float  # 0-100%
    
    # Calibrated U-values
    wall_u_value: float
    roof_u_value: float
    floor_u_value: float
    window_u_value: float
    
    # Calibrated infiltration
    infiltration_ach: float
    
    # Performance estimates
    heat_loss_total_w: float
    heat_loss_breakdown: Dict[str, float]
    annual_energy_kwh: float
    energy_intensity_kwh_m2: float


# Default U-values by construction period (UK)
DEFAULT_U_VALUES = {
    "pre_1919": {"wall": 2.1, "roof": 2.3, "floor": 1.2, "window": 4.8},
    "1919_1944": {"wall": 1.9, "roof": 2.0, "floor": 1.0, "window": 4.8},
    "1945_1964": {"wall": 1.7, "roof": 1.8, "floor": 0.8, "window": 4.8},
    "1965_1975": {"wall": 1.5, "roof": 1.0, "floor": 0.8, "window": 3.0},
    "1976_1990": {"wall": 1.0, "roof": 0.6, "floor": 0.6, "window": 3.0},
    "1991_2002": {"wall": 0.6, "roof": 0.35, "floor": 0.5, "window": 2.0},
    "2003_2013": {"wall": 0.35, "roof": 0.25, "floor": 0.25, "window": 2.0},
    "post_2013": {"wall": 0.28, "roof": 0.16, "floor": 0.18, "window": 1.4},
}

# Infiltration adjustment factors based on thermal observations
OBSERVATION_ADJUSTMENTS = {
    "visible_gaps_around_windows": {"infiltration_factor": 1.3, "window_u_factor": 1.1},
    "visible_gaps_around_doors": {"infiltration_factor": 1.25},
    "draughts_felt_at_skirting": {"infiltration_factor": 1.2, "floor_u_factor": 1.05},
    "cold_spots_on_walls": {"wall_u_factor": 1.15},
    "cold_spots_at_corners": {"wall_u_factor": 1.1, "thermal_bridge_factor": 1.2},
    "dampness_visible": {"wall_u_factor": 1.1, "condensation_risk": True},
    "mould_visible": {"wall_u_factor": 1.15, "condensation_risk": True},
    "single_glazing": {"window_u_factor": 1.5},
    "failed_double_glazing": {"window_u_factor": 1.3},
    "cold_loft_hatch": {"roof_u_factor": 1.1, "infiltration_factor": 1.1},
    "uninsulated_pipes_in_loft": {"roof_u_factor": 1.05},
    "suspended_floor_ventilation": {"floor_u_factor": 1.1, "infiltration_factor": 1.1},
}


def estimate_infiltration_from_ach50(ach50: float, sheltering_factor: float = 20) -> float:
    """
    Convert blower door test result (ACH50) to natural infiltration rate.
    Uses the 'rule of 20' as a simplified approach.
    
    sheltering_factor: 15-25 depending on exposure (20 typical for semi-sheltered)
    """
    return ach50 / sheltering_factor


def calculate_building_volume(floor_area: float, ceiling_height: float = 2.5) -> float:
    """Calculate building volume from floor area"""
    return floor_area * ceiling_height


def calibrate_u_values(
    construction_period: str,
    measured_values: Dict[str, Optional[float]],
    thermal_observations: List[str]
) -> Dict[str, float]:
    """
    Calibrate U-values using measured data and observations.
    """
    # Start with defaults for the construction period
    defaults = DEFAULT_U_VALUES.get(construction_period, DEFAULT_U_VALUES["1965_1975"])
    
    calibrated = {
        "wall": measured_values.get("wall") or defaults["wall"],
        "roof": measured_values.get("roof") or defaults["roof"],
        "floor": measured_values.get("floor") or defaults["floor"],
        "window": measured_values.get("window") or defaults["window"]
    }
    
    # Apply adjustment factors based on observations
    for obs in thermal_observations:
        if obs in OBSERVATION_ADJUSTMENTS:
            adj = OBSERVATION_ADJUSTMENTS[obs]
            if "wall_u_factor" in adj:
                calibrated["wall"] *= adj["wall_u_factor"]
            if "roof_u_factor" in adj:
                calibrated["roof"] *= adj["roof_u_factor"]
            if "floor_u_factor" in adj:
                calibrated["floor"] *= adj["floor_u_factor"]
            if "window_u_factor" in adj:
                calibrated["window"] *= adj["window_u_factor"]
    
    return calibrated


def calibrate_infiltration(
    ach50: Optional[float],
    building_volume: float,
    thermal_observations: List[str],
    construction_period: str
) -> Dict[str, Any]:
    """
    Calibrate infiltration rate using blower door results and observations.
    """
    # Default infiltration by period if no measurement
    default_ach50 = {
        "pre_1919": 25, "1919_1944": 20, "1945_1964": 18,
        "1965_1975": 15, "1976_1990": 12, "1991_2002": 8,
        "2003_2013": 5, "post_2013": 3
    }
    
    if ach50 is None:
        ach50 = default_ach50.get(construction_period, 15)
        measured = False
    else:
        measured = True
    
    # Apply observation adjustments
    infiltration_factor = 1.0
    for obs in thermal_observations:
        if obs in OBSERVATION_ADJUSTMENTS:
            adj = OBSERVATION_ADJUSTMENTS[obs]
            if "infiltration_factor" in adj:
                infiltration_factor *= adj["infiltration_factor"]
    
    # Convert to natural infiltration
    natural_ach = estimate_infiltration_from_ach50(ach50)
    adjusted_ach = natural_ach * infiltration_factor
    
    # Calculate infiltration heat loss coefficient
    air_heat_capacity = 0.33  # Wh/m³K
    infiltration_loss_coeff = building_volume * adjusted_ach * air_heat_capacity
    
    return {
        "ach50": ach50,
        "ach50_measured": measured,
        "natural_infiltration_ach": round(natural_ach, 2),
        "adjusted_infiltration_ach": round(adjusted_ach, 2),
        "infiltration_heat_loss_coefficient_w_k": round(infiltration_loss_coeff, 1),
        "airtightness_rating": "good" if ach50 < 5 else "moderate" if ach50 < 10 else "poor"
    }


def calculate_heat_loss(
    u_values: Dict[str, float],
    areas: Dict[str, float],
    infiltration_coeff: float,
    delta_t: float
) -> Dict[str, Any]:
    """
    Calculate heat loss through building elements.
    """
    # Fabric heat loss
    fabric_loss = {}
    for element, u in u_values.items():
        area = areas.get(element, 0)
        fabric_loss[element] = u * area * delta_t
    
    total_fabric = sum(fabric_loss.values())
    
    # Infiltration heat loss
    infiltration_loss = infiltration_coeff * delta_t
    
    # Total
    total_loss = total_fabric + infiltration_loss
    
    # Percentages
    breakdown = {
        "walls": round(fabric_loss.get("wall", 0) / total_loss * 100, 1) if total_loss > 0 else 0,
        "roof": round(fabric_loss.get("roof", 0) / total_loss * 100, 1) if total_loss > 0 else 0,
        "floor": round(fabric_loss.get("floor", 0) / total_loss * 100, 1) if total_loss > 0 else 0,
        "windows": round(fabric_loss.get("window", 0) / total_loss * 100, 1) if total_loss > 0 else 0,
        "infiltration": round(infiltration_loss / total_loss * 100, 1) if total_loss > 0 else 0
    }
    
    return {
        "total_heat_loss_w": round(total_loss, 1),
        "fabric_heat_loss_w": round(total_fabric, 1),
        "infiltration_heat_loss_w": round(infiltration_loss, 1),
        "heat_loss_breakdown_percent": breakdown,
        "heat_loss_by_element_w": {k: round(v, 1) for k, v in fabric_loss.items()},
        "delta_t": delta_t
    }


def estimate_annual_energy(
    heat_loss_coeff_w_k: float,
    heating_degree_days: float,
    efficiency: float = 0.9
) -> Dict[str, Any]:
    """
    Estimate annual heating energy from heat loss coefficient.
    """
    # Heat loss coefficient = total heat loss / delta_t (W/K)
    # Annual energy (kWh) = HLC * HDD * 24 / 1000 / efficiency
    
    annual_kwh = (heat_loss_coeff_w_k * heating_degree_days * 24) / (1000 * efficiency)
    
    return {
        "annual_heating_kwh": round(annual_kwh),
        "heating_degree_days": heating_degree_days,
        "system_efficiency": efficiency,
        "heat_loss_coefficient_w_k": round(heat_loss_coeff_w_k, 1)
    }


def assess_condensation_risk(
    indoor_temp: float,
    indoor_rh: float,
    wall_u_value: float,
    outdoor_temp: float
) -> Dict[str, Any]:
    """
    Assess condensation risk based on calibrated data.
    """
    # Calculate surface temperature
    rsi = 0.13  # Internal surface resistance
    r_total = 1 / wall_u_value if wall_u_value > 0 else 10
    
    temp_drop = (indoor_temp - outdoor_temp) * (rsi / r_total)
    surface_temp = indoor_temp - temp_drop
    
    # Calculate dewpoint
    a, b = 17.27, 237.7
    alpha = ((a * indoor_temp) / (b + indoor_temp)) + math.log(indoor_rh / 100)
    dewpoint = (b * alpha) / (a - alpha)
    
    # Assess risk
    margin = surface_temp - dewpoint
    
    if margin < 0:
        risk = "high"
        message = "Surface temperature below dewpoint - condensation likely"
    elif margin < 3:
        risk = "medium"
        message = "Small margin - risk of condensation in cold weather"
    else:
        risk = "low"
        message = "Adequate margin - low condensation risk"
    
    # Mould risk (surface temp below 12.7°C critical)
    mould_risk = "high" if surface_temp < 12.7 else "medium" if surface_temp < 17 else "low"
    
    return {
        "surface_temperature_celsius": round(surface_temp, 1),
        "dewpoint_celsius": round(dewpoint, 1),
        "margin_celsius": round(margin, 1),
        "condensation_risk": risk,
        "mould_risk": mould_risk,
        "message": message
    }


def calibrate_building_model(
    measurements: MeasurementData,
    construction_period: str,
    element_areas: Dict[str, float],
    heating_degree_days: float = 2500
) -> Dict[str, Any]:
    """
    Main function to calibrate building model using measurement data.
    """
    # Calculate building volume
    volume = measurements.building_volume_m3 or calculate_building_volume(
        measurements.floor_area_m2, measurements.ceiling_height_m
    )
    
    # Get thermal observations
    observations = measurements.thermal_observations or []
    
    # Calibrate U-values
    measured_u = {
        "wall": measurements.measured_wall_u,
        "roof": measurements.measured_roof_u,
        "floor": measurements.measured_floor_u,
        "window": measurements.measured_window_u
    }
    calibrated_u = calibrate_u_values(construction_period, measured_u, observations)
    
    # Calibrate infiltration
    ach50 = measurements.ach50 or measurements.n50
    infiltration = calibrate_infiltration(ach50, volume, observations, construction_period)
    
    # Calculate temperature difference during survey
    delta_t = measurements.indoor_temp_celsius - measurements.outdoor_temp_celsius
    
    # Calculate heat loss
    heat_loss = calculate_heat_loss(
        calibrated_u, element_areas, 
        infiltration["infiltration_heat_loss_coefficient_w_k"],
        delta_t
    )
    
    # Calculate heat loss coefficient (W/K)
    hlc = heat_loss["total_heat_loss_w"] / delta_t if delta_t != 0 else 0
    
    # Estimate annual energy
    energy = estimate_annual_energy(hlc, heating_degree_days)
    energy_intensity = energy["annual_heating_kwh"] / measurements.floor_area_m2
    
    # Assess condensation risk
    indoor_rh = measurements.indoor_rh_percent or 50
    condensation = assess_condensation_risk(
        measurements.indoor_temp_celsius,
        indoor_rh,
        calibrated_u["wall"],
        measurements.outdoor_temp_celsius
    )
    
    # Determine calibration quality
    has_blower_door = ach50 is not None
    has_u_measurements = any(v is not None for v in measured_u.values())
    has_observations = len(observations) > 0
    
    if has_blower_door and has_u_measurements:
        quality = "high"
        confidence = 85
    elif has_blower_door or has_u_measurements:
        quality = "medium"
        confidence = 70
    elif has_observations:
        quality = "medium"
        confidence = 60
    else:
        quality = "low"
        confidence = 45
    
    return {
        "calibration_summary": {
            "quality": quality,
            "confidence_percent": confidence,
            "data_sources": {
                "blower_door_test": has_blower_door,
                "u_value_measurements": has_u_measurements,
                "thermal_observations": has_observations,
                "observation_count": len(observations)
            }
        },
        "calibrated_u_values": {k: round(v, 2) for k, v in calibrated_u.items()},
        "infiltration": infiltration,
        "heat_loss_analysis": heat_loss,
        "annual_energy": {
            **energy,
            "energy_intensity_kwh_m2": round(energy_intensity, 1)
        },
        "condensation_risk": condensation,
        "survey_conditions": {
            "indoor_temp": measurements.indoor_temp_celsius,
            "outdoor_temp": measurements.outdoor_temp_celsius,
            "indoor_rh": indoor_rh,
            "delta_t": delta_t
        },
        "building_data": {
            "floor_area_m2": measurements.floor_area_m2,
            "volume_m3": round(volume, 1),
            "construction_period": construction_period
        }
    }


# List of common thermal observations for UI selection
THERMAL_OBSERVATION_OPTIONS = [
    {"id": "visible_gaps_around_windows", "label": "Visible gaps around windows", "category": "air_leakage"},
    {"id": "visible_gaps_around_doors", "label": "Visible gaps around doors", "category": "air_leakage"},
    {"id": "draughts_felt_at_skirting", "label": "Draughts felt at skirting boards", "category": "air_leakage"},
    {"id": "cold_spots_on_walls", "label": "Cold spots on internal walls", "category": "insulation"},
    {"id": "cold_spots_at_corners", "label": "Cold spots at corners/junctions", "category": "thermal_bridge"},
    {"id": "dampness_visible", "label": "Dampness visible on walls", "category": "moisture"},
    {"id": "mould_visible", "label": "Mould growth visible", "category": "moisture"},
    {"id": "single_glazing", "label": "Single glazed windows present", "category": "windows"},
    {"id": "failed_double_glazing", "label": "Failed/misted double glazing", "category": "windows"},
    {"id": "cold_loft_hatch", "label": "Cold around loft hatch", "category": "air_leakage"},
    {"id": "uninsulated_pipes_in_loft", "label": "Uninsulated pipes in loft", "category": "insulation"},
    {"id": "suspended_floor_ventilation", "label": "Draughty suspended floor", "category": "air_leakage"},
]

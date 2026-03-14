# Site Inspection Module for RetrofitIQ
# Mobile-friendly data collection during site visits
# Feeds into Calibration Engine for measurement-driven retrofit planning

from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel
from enum import Enum
import uuid


class InspectionStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REVIEWED = "reviewed"


class AirLeakageLocation(str, Enum):
    WINDOWS = "windows"
    DOORS = "doors"
    SKIRTING = "skirting"
    LOFT_HATCH = "loft_hatch"
    SERVICE_PENETRATIONS = "service_penetrations"
    FLOOR_WALL_JUNCTION = "floor_wall_junction"
    CEILING_WALL_JUNCTION = "ceiling_wall_junction"
    CHIMNEY = "chimney"
    EXTRACTOR_FAN = "extractor_fan"
    LETTERBOX = "letterbox"
    CAT_FLAP = "cat_flap"
    OTHER = "other"


class ConstructionType(str, Enum):
    SOLID_BRICK_9INCH = "solid_brick_9inch"
    SOLID_BRICK_13INCH = "solid_brick_13inch"
    CAVITY_UNFILLED = "cavity_unfilled"
    CAVITY_FILLED = "cavity_filled"
    STONE_SOLID = "stone_solid"
    TIMBER_FRAME = "timber_frame"
    CONCRETE_BLOCK = "concrete_block"
    SYSTEM_BUILD = "system_build"
    STEEL_FRAME = "steel_frame"
    ICF = "icf"
    UNKNOWN = "unknown"


class RoofType(str, Enum):
    PITCHED_COLD_LOFT = "pitched_cold_loft"
    PITCHED_WARM_ROOF = "pitched_warm_roof"
    FLAT_COLD = "flat_cold"
    FLAT_WARM = "flat_warm"
    ROOM_IN_ROOF = "room_in_roof"
    UNKNOWN = "unknown"


class FloorType(str, Enum):
    SOLID_UNINSULATED = "solid_uninsulated"
    SOLID_INSULATED = "solid_insulated"
    SUSPENDED_TIMBER = "suspended_timber"
    SUSPENDED_BEAM_BLOCK = "suspended_beam_block"
    UNKNOWN = "unknown"


class WindowType(str, Enum):
    SINGLE_GLAZED = "single_glazed"
    DOUBLE_GLAZED_OLD = "double_glazed_old"
    DOUBLE_GLAZED_ARGON = "double_glazed_argon"
    TRIPLE_GLAZED = "triple_glazed"
    SECONDARY_GLAZING = "secondary_glazing"


# Pydantic models for inspection data
class BlowerDoorResult(BaseModel):
    """Blower door / airtightness test results"""
    test_date: Optional[str] = None
    ach50: float  # Air changes per hour at 50Pa
    n50: Optional[float] = None
    q50_m3h: Optional[float] = None  # Flow rate at 50Pa
    building_volume_m3: Optional[float] = None
    envelope_area_m2: Optional[float] = None
    test_standard: str = "EN13829"  # Or BS EN ISO 9972
    depressurization: bool = True
    pressurization: bool = False
    average_result: Optional[float] = None
    test_operator: Optional[str] = None
    weather_conditions: Optional[str] = None
    notes: Optional[str] = None


class ThermalImage(BaseModel):
    """Thermal imaging data"""
    image_id: str
    image_url: Optional[str] = None
    location: str  # e.g., "North wall - bedroom 1"
    element_type: str  # wall, window, roof, floor, junction
    timestamp: str
    indoor_temp_c: Optional[float] = None
    outdoor_temp_c: Optional[float] = None
    surface_temp_min_c: Optional[float] = None
    surface_temp_max_c: Optional[float] = None
    emissivity: float = 0.95
    defects_identified: List[str] = []
    notes: Optional[str] = None


class AirLeakagePoint(BaseModel):
    """Air leakage location identified during inspection"""
    location_type: str
    room: Optional[str] = None
    severity: str  # minor, moderate, severe
    description: Optional[str] = None
    photo_url: Optional[str] = None
    repair_priority: str = "medium"  # low, medium, high


class ConstructionObservation(BaseModel):
    """Construction type observation"""
    element: str  # wall, roof, floor, window
    construction_type: str
    estimated_thickness_mm: Optional[float] = None
    insulation_present: bool = False
    insulation_type: Optional[str] = None
    insulation_thickness_mm: Optional[float] = None
    condition: str = "fair"  # good, fair, poor
    notes: Optional[str] = None


class HumidityReading(BaseModel):
    """Humidity and moisture readings"""
    room: str
    indoor_rh_percent: float
    indoor_temp_c: float
    surface_moisture_percent: Optional[float] = None
    moisture_meter_reading: Optional[float] = None
    condensation_present: bool = False
    mould_present: bool = False
    notes: Optional[str] = None


class ThermalBridgeObservation(BaseModel):
    """Thermal bridge identification"""
    junction_type: str  # wall-floor, wall-roof, window-wall, corner, etc.
    location: str
    severity: str  # minor, moderate, severe
    surface_temp_c: Optional[float] = None
    ambient_temp_c: Optional[float] = None
    condensation_risk: bool = False
    notes: Optional[str] = None


class InspectionNote(BaseModel):
    """General inspection notes"""
    category: str  # general, defect, recommendation, safety
    title: str
    description: str
    priority: str = "medium"
    photo_urls: List[str] = []
    timestamp: str


class SiteInspection(BaseModel):
    """Complete site inspection data"""
    inspection_id: str
    building_id: str
    project_id: Optional[str] = None
    
    # Metadata
    inspector_name: Optional[str] = None
    inspection_date: str
    status: str = "in_progress"
    
    # Weather conditions
    weather_outdoor_temp_c: Optional[float] = None
    weather_indoor_temp_c: Optional[float] = None
    weather_conditions: Optional[str] = None  # sunny, cloudy, rain, etc.
    
    # Test results
    blower_door: Optional[BlowerDoorResult] = None
    thermal_images: List[ThermalImage] = []
    air_leakage_points: List[AirLeakagePoint] = []
    
    # Construction observations
    wall_construction: Optional[ConstructionObservation] = None
    roof_construction: Optional[ConstructionObservation] = None
    floor_construction: Optional[ConstructionObservation] = None
    window_observations: List[ConstructionObservation] = []
    
    # Environmental readings
    humidity_readings: List[HumidityReading] = []
    thermal_bridges: List[ThermalBridgeObservation] = []
    
    # General notes
    notes: List[InspectionNote] = []
    
    # Calibration readiness
    calibration_data_complete: bool = False
    data_quality_score: float = 0.0


# Inspection checklist items
INSPECTION_CHECKLIST = {
    "pre_inspection": [
        {"id": "weather_check", "label": "Check weather conditions", "required": True},
        {"id": "access_confirmed", "label": "Access to all areas confirmed", "required": True},
        {"id": "occupant_briefed", "label": "Occupant briefed on inspection", "required": False},
        {"id": "equipment_check", "label": "All equipment functioning", "required": True},
    ],
    "airtightness": [
        {"id": "blower_door_setup", "label": "Blower door equipment set up", "required": True},
        {"id": "all_openings_closed", "label": "All windows/doors closed", "required": True},
        {"id": "vents_sealed", "label": "Intentional vents sealed", "required": True},
        {"id": "depressurization_test", "label": "Depressurization test completed", "required": True},
        {"id": "pressurization_test", "label": "Pressurization test completed", "required": False},
        {"id": "leak_detection", "label": "Air leakage locations identified", "required": True},
    ],
    "thermal_imaging": [
        {"id": "temp_differential", "label": "Temperature differential >10°C confirmed", "required": True},
        {"id": "external_scan", "label": "External thermal scan completed", "required": False},
        {"id": "internal_walls", "label": "Internal walls scanned", "required": True},
        {"id": "windows_scanned", "label": "Windows and doors scanned", "required": True},
        {"id": "junctions_scanned", "label": "Wall/floor/ceiling junctions scanned", "required": True},
        {"id": "defects_documented", "label": "Thermal defects documented", "required": True},
    ],
    "construction_survey": [
        {"id": "wall_type_identified", "label": "Wall construction type identified", "required": True},
        {"id": "roof_type_identified", "label": "Roof construction type identified", "required": True},
        {"id": "floor_type_identified", "label": "Floor construction type identified", "required": True},
        {"id": "window_types", "label": "Window types recorded", "required": True},
        {"id": "insulation_survey", "label": "Existing insulation surveyed", "required": True},
    ],
    "humidity_assessment": [
        {"id": "humidity_readings", "label": "Room humidity readings taken", "required": True},
        {"id": "moisture_meter", "label": "Moisture meter readings where needed", "required": False},
        {"id": "condensation_check", "label": "Condensation locations documented", "required": True},
        {"id": "mould_survey", "label": "Mould presence surveyed", "required": True},
    ],
}


def create_inspection(building_id: str, inspector_name: str = None, project_id: str = None) -> SiteInspection:
    """Create a new site inspection"""
    return SiteInspection(
        inspection_id=f"INS-{uuid.uuid4().hex[:8].upper()}",
        building_id=building_id,
        project_id=project_id,
        inspector_name=inspector_name,
        inspection_date=datetime.now(timezone.utc).isoformat(),
        status=InspectionStatus.DRAFT.value,
        thermal_images=[],
        air_leakage_points=[],
        window_observations=[],
        humidity_readings=[],
        thermal_bridges=[],
        notes=[]
    )


def calculate_data_quality_score(inspection: SiteInspection) -> float:
    """Calculate data quality score based on completeness"""
    score = 0
    max_score = 100
    
    # Blower door test (30 points)
    if inspection.blower_door:
        score += 20
        if inspection.blower_door.average_result:
            score += 5
        if inspection.blower_door.pressurization and inspection.blower_door.depressurization:
            score += 5
    
    # Thermal imaging (25 points)
    if inspection.thermal_images:
        score += 10
        if len(inspection.thermal_images) >= 5:
            score += 10
        if len(inspection.thermal_images) >= 10:
            score += 5
    
    # Construction observations (20 points)
    if inspection.wall_construction:
        score += 5
        if inspection.wall_construction.insulation_thickness_mm:
            score += 2
    if inspection.roof_construction:
        score += 5
        if inspection.roof_construction.insulation_thickness_mm:
            score += 2
    if inspection.floor_construction:
        score += 5
    if inspection.window_observations:
        score += 1
    
    # Air leakage mapping (10 points)
    if inspection.air_leakage_points:
        score += 5
        if len(inspection.air_leakage_points) >= 5:
            score += 5
    
    # Humidity and moisture (10 points)
    if inspection.humidity_readings:
        score += 5
        if len(inspection.humidity_readings) >= 3:
            score += 5
    
    # Thermal bridges (5 points)
    if inspection.thermal_bridges:
        score += 5
    
    return min(score, max_score)


def convert_inspection_to_calibration_input(inspection: SiteInspection) -> Dict[str, Any]:
    """Convert site inspection data to calibration engine input format"""
    
    # Base calibration data
    calibration_input = {
        "inspection_id": inspection.inspection_id,
        "building_id": inspection.building_id,
        "inspection_date": inspection.inspection_date,
        "data_quality_score": calculate_data_quality_score(inspection),
    }
    
    # Temperature data
    if inspection.weather_outdoor_temp_c is not None:
        calibration_input["outdoor_temp_celsius"] = inspection.weather_outdoor_temp_c
    if inspection.weather_indoor_temp_c is not None:
        calibration_input["indoor_temp_celsius"] = inspection.weather_indoor_temp_c
    
    # Blower door results
    if inspection.blower_door:
        calibration_input["ach50"] = inspection.blower_door.ach50
        if inspection.blower_door.building_volume_m3:
            calibration_input["building_volume_m3"] = inspection.blower_door.building_volume_m3
    
    # Thermal observations from images
    thermal_observations = []
    for img in inspection.thermal_images:
        thermal_observations.extend(img.defects_identified)
    
    # Add observations from air leakage points
    for leak in inspection.air_leakage_points:
        if leak.location_type == "windows":
            thermal_observations.append("visible_gaps_around_windows")
        elif leak.location_type == "doors":
            thermal_observations.append("visible_gaps_around_doors")
        elif leak.location_type == "skirting":
            thermal_observations.append("draughts_felt_at_skirting")
        elif leak.location_type == "loft_hatch":
            thermal_observations.append("cold_loft_hatch")
    
    calibration_input["thermal_observations"] = list(set(thermal_observations))
    
    # Construction data to U-value estimates
    if inspection.wall_construction:
        wall = inspection.wall_construction
        calibration_input["wall_construction_type"] = wall.construction_type
        if wall.insulation_thickness_mm:
            calibration_input["wall_insulation_mm"] = wall.insulation_thickness_mm
    
    if inspection.roof_construction:
        roof = inspection.roof_construction
        calibration_input["roof_construction_type"] = roof.construction_type
        if roof.insulation_thickness_mm:
            calibration_input["roof_insulation_mm"] = roof.insulation_thickness_mm
    
    if inspection.floor_construction:
        floor = inspection.floor_construction
        calibration_input["floor_construction_type"] = floor.construction_type
        if floor.insulation_thickness_mm:
            calibration_input["floor_insulation_mm"] = floor.insulation_thickness_mm
    
    # Humidity data
    if inspection.humidity_readings:
        avg_rh = sum(h.indoor_rh_percent for h in inspection.humidity_readings) / len(inspection.humidity_readings)
        calibration_input["indoor_rh_percent"] = avg_rh
        
        # Check for condensation/mould
        has_condensation = any(h.condensation_present for h in inspection.humidity_readings)
        has_mould = any(h.mould_present for h in inspection.humidity_readings)
        
        if has_condensation:
            calibration_input["thermal_observations"].append("dampness_visible")
        if has_mould:
            calibration_input["thermal_observations"].append("mould_visible")
    
    # Thermal bridge data
    if inspection.thermal_bridges:
        severe_bridges = [tb for tb in inspection.thermal_bridges if tb.severity == "severe"]
        if severe_bridges:
            calibration_input["thermal_observations"].append("cold_spots_at_corners")
    
    return calibration_input


def get_inspection_summary(inspection: SiteInspection) -> Dict[str, Any]:
    """Generate summary of inspection findings"""
    
    quality_score = calculate_data_quality_score(inspection)
    
    # Count findings
    defects_count = sum(len(img.defects_identified) for img in inspection.thermal_images)
    leakage_count = len(inspection.air_leakage_points)
    severe_leakage = len([l for l in inspection.air_leakage_points if l.severity == "severe"])
    thermal_bridge_count = len(inspection.thermal_bridges)
    severe_bridges = len([tb for tb in inspection.thermal_bridges if tb.severity == "severe"])
    
    # Humidity issues
    condensation_rooms = [h.room for h in inspection.humidity_readings if h.condensation_present]
    mould_rooms = [h.room for h in inspection.humidity_readings if h.mould_present]
    
    # Determine calibration readiness
    calibration_ready = (
        inspection.blower_door is not None and
        inspection.wall_construction is not None and
        quality_score >= 40
    )
    
    return {
        "inspection_id": inspection.inspection_id,
        "status": inspection.status,
        "data_quality_score": quality_score,
        "calibration_ready": calibration_ready,
        "findings": {
            "thermal_images_count": len(inspection.thermal_images),
            "thermal_defects_count": defects_count,
            "air_leakage_points": leakage_count,
            "severe_leakage_points": severe_leakage,
            "thermal_bridges": thermal_bridge_count,
            "severe_thermal_bridges": severe_bridges,
            "condensation_locations": condensation_rooms,
            "mould_locations": mould_rooms,
        },
        "airtightness": {
            "tested": inspection.blower_door is not None,
            "ach50": inspection.blower_door.ach50 if inspection.blower_door else None,
            "rating": get_airtightness_rating(inspection.blower_door.ach50) if inspection.blower_door else None
        },
        "construction_identified": {
            "walls": inspection.wall_construction is not None,
            "roof": inspection.roof_construction is not None,
            "floor": inspection.floor_construction is not None,
            "windows": len(inspection.window_observations) > 0
        },
        "recommendations_count": len([n for n in inspection.notes if n.category == "recommendation"]),
        "high_priority_issues": len([n for n in inspection.notes if n.priority == "high"])
    }


def get_airtightness_rating(ach50: float) -> str:
    """Get descriptive rating for airtightness"""
    if ach50 <= 1:
        return "Excellent (Passivhaus level)"
    elif ach50 <= 3:
        return "Very Good (Low energy standard)"
    elif ach50 <= 5:
        return "Good (Modern building standard)"
    elif ach50 <= 7:
        return "Average (UK typical new build)"
    elif ach50 <= 10:
        return "Below Average (Older property)"
    elif ach50 <= 15:
        return "Poor (Significant air leakage)"
    else:
        return "Very Poor (Major remedial work needed)"


def estimate_u_value_from_construction(
    element: str,
    construction_type: str,
    insulation_thickness_mm: float = 0,
    insulation_type: str = None
) -> float:
    """Estimate U-value from construction type and insulation"""
    
    # Base U-values by construction (no insulation)
    base_u_values = {
        "wall": {
            "solid_brick_9inch": 2.1,
            "solid_brick_13inch": 1.6,
            "cavity_unfilled": 1.5,
            "cavity_filled": 0.5,
            "stone_solid": 2.4,
            "timber_frame": 0.45,
            "concrete_block": 1.8,
            "system_build": 1.2,
        },
        "roof": {
            "pitched_cold_loft": 2.3,
            "pitched_warm_roof": 0.25,
            "flat_cold": 1.5,
            "flat_warm": 0.25,
            "room_in_roof": 0.35,
        },
        "floor": {
            "solid_uninsulated": 0.8,
            "solid_insulated": 0.25,
            "suspended_timber": 0.7,
            "suspended_beam_block": 0.6,
        }
    }
    
    # Get base U-value
    element_values = base_u_values.get(element, {})
    base_u = element_values.get(construction_type, 1.5)
    
    # If no insulation, return base
    if insulation_thickness_mm <= 0:
        return base_u
    
    # Insulation lambda values
    lambda_values = {
        "mineral_wool": 0.038,
        "pir": 0.022,
        "eps": 0.038,
        "xps": 0.034,
        "wood_fibre": 0.040,
        "cellulose": 0.040,
        "phenolic": 0.020,
        None: 0.035  # default
    }
    
    lambda_val = lambda_values.get(insulation_type, 0.035)
    insulation_r = (insulation_thickness_mm / 1000) / lambda_val
    
    # Combined R-value
    base_r = 1 / base_u
    total_r = base_r + insulation_r
    
    return round(1 / total_r, 3)


# Air leakage location options for mobile UI
AIR_LEAKAGE_LOCATIONS = [
    {"id": "windows", "label": "Windows", "icon": "window"},
    {"id": "doors", "label": "External doors", "icon": "door"},
    {"id": "skirting", "label": "Skirting boards", "icon": "layers"},
    {"id": "loft_hatch", "label": "Loft hatch", "icon": "square"},
    {"id": "service_penetrations", "label": "Service penetrations", "icon": "circle"},
    {"id": "floor_wall_junction", "label": "Floor/wall junction", "icon": "corner"},
    {"id": "ceiling_wall_junction", "label": "Ceiling/wall junction", "icon": "corner"},
    {"id": "chimney", "label": "Chimney/flue", "icon": "flame"},
    {"id": "extractor_fan", "label": "Extractor fan", "icon": "fan"},
    {"id": "letterbox", "label": "Letterbox", "icon": "mail"},
    {"id": "cat_flap", "label": "Cat flap", "icon": "pet"},
    {"id": "other", "label": "Other", "icon": "more"},
]

# Construction type options for mobile UI
CONSTRUCTION_OPTIONS = {
    "wall": [
        {"id": "solid_brick_9inch", "label": "Solid brick (9 inch / 225mm)"},
        {"id": "solid_brick_13inch", "label": "Solid brick (13 inch / 330mm)"},
        {"id": "cavity_unfilled", "label": "Cavity wall (unfilled)"},
        {"id": "cavity_filled", "label": "Cavity wall (filled)"},
        {"id": "stone_solid", "label": "Solid stone"},
        {"id": "timber_frame", "label": "Timber frame"},
        {"id": "concrete_block", "label": "Concrete block"},
        {"id": "system_build", "label": "System build / prefab"},
        {"id": "unknown", "label": "Unknown / unclear"},
    ],
    "roof": [
        {"id": "pitched_cold_loft", "label": "Pitched roof - cold loft"},
        {"id": "pitched_warm_roof", "label": "Pitched roof - insulated at rafter"},
        {"id": "flat_cold", "label": "Flat roof - cold deck"},
        {"id": "flat_warm", "label": "Flat roof - warm deck"},
        {"id": "room_in_roof", "label": "Room in roof"},
        {"id": "unknown", "label": "Unknown"},
    ],
    "floor": [
        {"id": "solid_uninsulated", "label": "Solid floor - uninsulated"},
        {"id": "solid_insulated", "label": "Solid floor - insulated"},
        {"id": "suspended_timber", "label": "Suspended timber floor"},
        {"id": "suspended_beam_block", "label": "Beam and block floor"},
        {"id": "unknown", "label": "Unknown"},
    ],
    "window": [
        {"id": "single_glazed", "label": "Single glazed"},
        {"id": "double_glazed_old", "label": "Double glazed (pre-2002)"},
        {"id": "double_glazed_argon", "label": "Double glazed - argon filled"},
        {"id": "triple_glazed", "label": "Triple glazed"},
        {"id": "secondary_glazing", "label": "Secondary glazing"},
    ]
}

# Thermal defect types for tagging images
THERMAL_DEFECT_TYPES = [
    {"id": "air_leakage", "label": "Air leakage pattern"},
    {"id": "missing_insulation", "label": "Missing insulation"},
    {"id": "thermal_bridge", "label": "Thermal bridge"},
    {"id": "moisture_pattern", "label": "Moisture/damp pattern"},
    {"id": "cold_spot", "label": "Cold spot"},
    {"id": "hot_spot", "label": "Hot spot (heat loss)"},
    {"id": "failed_glazing", "label": "Failed glazing unit"},
    {"id": "radiator_heat", "label": "Radiator heat pattern"},
    {"id": "pipe_heat_loss", "label": "Pipe heat loss"},
    {"id": "normal", "label": "No defect / reference"},
]

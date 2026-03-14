# Thermal Defect Mapping for RetrofitIQ
# Analyzes thermal images to identify building defects

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import math
import base64
from io import BytesIO

# Defect types and their characteristics
class DefectType(str, Enum):
    THERMAL_BRIDGE = "thermal_bridge"
    INSULATION_GAP = "insulation_gap"
    AIR_LEAKAGE = "air_leakage"
    MOISTURE_AREA = "moisture_area"
    WINDOW_SEAL = "window_seal"
    ROOF_DEFECT = "roof_defect"
    UNKNOWN = "unknown"

# Defect severity levels
class DefectSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

# Defect characteristics database
DEFECT_CHARACTERISTICS = {
    DefectType.THERMAL_BRIDGE: {
        "name": "Thermal Bridge",
        "description": "Localized area of high heat transfer through the building envelope",
        "typical_patterns": ["linear", "point", "geometric"],
        "temperature_difference_min": 3,  # °C above surrounding
        "common_locations": ["window reveals", "corners", "junctions", "lintels", "balconies"],
        "remediation": [
            "External insulation wrap",
            "Internal insulation with thermal break",
            "Aerogel insulation for tight spaces"
        ],
        "severity_factors": {
            "area_ratio": 0.3,
            "temp_diff_ratio": 0.5,
            "location_factor": 0.2
        }
    },
    DefectType.INSULATION_GAP: {
        "name": "Insulation Gap/Missing",
        "description": "Area where insulation is absent, displaced, or has settled",
        "typical_patterns": ["irregular", "horizontal_band", "localized"],
        "temperature_difference_min": 2,
        "common_locations": ["walls", "roof", "floor", "around penetrations"],
        "remediation": [
            "Inject cavity fill insulation",
            "Replace or add insulation batts",
            "Spray foam to fill gaps"
        ],
        "severity_factors": {
            "area_ratio": 0.4,
            "temp_diff_ratio": 0.4,
            "location_factor": 0.2
        }
    },
    DefectType.AIR_LEAKAGE: {
        "name": "Air Leakage",
        "description": "Uncontrolled air infiltration through gaps in the building envelope",
        "typical_patterns": ["linear", "point", "around_openings"],
        "temperature_difference_min": 4,
        "common_locations": ["window frames", "door frames", "service penetrations", "skirting"],
        "remediation": [
            "Seal with appropriate tapes and membranes",
            "Replace damaged seals",
            "Inject expanding foam"
        ],
        "severity_factors": {
            "area_ratio": 0.2,
            "temp_diff_ratio": 0.6,
            "location_factor": 0.2
        }
    },
    DefectType.MOISTURE_AREA: {
        "name": "Moisture/Damp Area",
        "description": "Area showing signs of moisture affecting thermal performance",
        "typical_patterns": ["irregular", "spreading", "localized"],
        "temperature_difference_min": 1,
        "common_locations": ["ground floor walls", "around windows", "bathrooms", "roof areas"],
        "remediation": [
            "Identify and fix moisture source",
            "Improve ventilation",
            "Install damp proof course",
            "Allow to dry before insulating"
        ],
        "severity_factors": {
            "area_ratio": 0.3,
            "temp_diff_ratio": 0.3,
            "location_factor": 0.4
        }
    },
    DefectType.WINDOW_SEAL: {
        "name": "Window/Door Seal Failure",
        "description": "Failed seals around windows or doors causing heat loss",
        "typical_patterns": ["perimeter", "corner", "linear"],
        "temperature_difference_min": 3,
        "common_locations": ["window perimeter", "door frames", "glazing units"],
        "remediation": [
            "Replace perimeter seals",
            "Rebed glazing units",
            "Replace failed IGUs"
        ],
        "severity_factors": {
            "area_ratio": 0.2,
            "temp_diff_ratio": 0.5,
            "location_factor": 0.3
        }
    },
    DefectType.ROOF_DEFECT: {
        "name": "Roof Insulation Defect",
        "description": "Missing or inadequate roof/loft insulation",
        "typical_patterns": ["area", "linear", "irregular"],
        "temperature_difference_min": 2,
        "common_locations": ["eaves", "party walls", "around hatches", "valleys"],
        "remediation": [
            "Top up loft insulation",
            "Install insulation at eaves",
            "Seal around penetrations"
        ],
        "severity_factors": {
            "area_ratio": 0.4,
            "temp_diff_ratio": 0.4,
            "location_factor": 0.2
        }
    }
}


@dataclass
class DetectedDefect:
    """Represents a detected thermal defect"""
    defect_type: DefectType
    severity: DefectSeverity
    confidence: float  # 0-1
    location: Dict[str, float]  # x, y, width, height (normalized 0-1)
    temperature_data: Dict[str, float]
    description: str
    remediation_suggestions: List[str]


def analyze_temperature_distribution(
    min_temp: float,
    max_temp: float,
    avg_temp: float,
    hot_spots: List[Dict[str, Any]],
    cold_spots: List[Dict[str, Any]],
    image_type: str = "internal"  # "internal" or "external"
) -> Dict[str, Any]:
    """
    Analyze temperature distribution to identify defect patterns.
    
    For internal surveys: hot spots indicate heat loss
    For external surveys: hot spots indicate heat escaping
    """
    
    temp_range = max_temp - min_temp
    defects = []
    
    # Determine which spots indicate heat loss based on survey type
    if image_type == "internal":
        # Internal: cold spots indicate heat loss / air infiltration
        loss_spots = cold_spots
        gain_spots = hot_spots
    else:
        # External: hot spots indicate heat escaping
        loss_spots = hot_spots
        gain_spots = cold_spots
    
    # Analyze each potential defect spot
    for spot in loss_spots:
        spot_temp = spot.get("temperature", avg_temp)
        spot_area = spot.get("area_percent", 0)
        spot_x = spot.get("x", 0.5)
        spot_y = spot.get("y", 0.5)
        spot_width = spot.get("width", 0.1)
        spot_height = spot.get("height", 0.1)
        
        # Calculate temperature difference
        if image_type == "internal":
            temp_diff = avg_temp - spot_temp
        else:
            temp_diff = spot_temp - avg_temp
        
        # Skip if temperature difference is too small
        if temp_diff < 1.5:
            continue
        
        # Classify defect type based on characteristics
        defect_type = classify_defect(
            temp_diff=temp_diff,
            area_percent=spot_area,
            location=(spot_x, spot_y),
            aspect_ratio=spot_width / max(spot_height, 0.01),
            image_type=image_type
        )
        
        # Calculate severity
        severity = calculate_severity(defect_type, temp_diff, spot_area, temp_range)
        
        # Calculate confidence
        confidence = calculate_confidence(temp_diff, spot_area, temp_range)
        
        # Get defect info
        defect_info = DEFECT_CHARACTERISTICS.get(defect_type, DEFECT_CHARACTERISTICS[DefectType.UNKNOWN])
        
        defects.append({
            "id": f"defect_{len(defects) + 1}",
            "type": defect_type.value,
            "type_name": defect_info["name"],
            "severity": severity.value,
            "confidence": round(confidence, 2),
            "location": {
                "x": round(spot_x, 3),
                "y": round(spot_y, 3),
                "width": round(spot_width, 3),
                "height": round(spot_height, 3),
                "area_percent": round(spot_area, 1)
            },
            "temperature": {
                "spot_temp": round(spot_temp, 1),
                "difference": round(temp_diff, 1),
                "surrounding_avg": round(avg_temp, 1)
            },
            "description": generate_defect_description(defect_type, temp_diff, spot_area, severity),
            "remediation": defect_info["remediation"],
            "common_locations": defect_info["common_locations"]
        })
    
    # Sort by severity
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    defects.sort(key=lambda x: severity_order.get(x["severity"], 4))
    
    return {
        "defects_found": len(defects),
        "defects": defects,
        "temperature_summary": {
            "min": round(min_temp, 1),
            "max": round(max_temp, 1),
            "average": round(avg_temp, 1),
            "range": round(temp_range, 1)
        },
        "overall_assessment": generate_overall_assessment(defects, temp_range)
    }


def classify_defect(
    temp_diff: float,
    area_percent: float,
    location: Tuple[float, float],
    aspect_ratio: float,
    image_type: str
) -> DefectType:
    """Classify defect type based on characteristics"""
    
    x, y = location
    
    # Linear patterns (high aspect ratio) often indicate thermal bridges
    if aspect_ratio > 3 or aspect_ratio < 0.33:
        # Check if at typical thermal bridge locations
        if y < 0.2 or y > 0.8:  # Near top or bottom
            return DefectType.THERMAL_BRIDGE
        if x < 0.15 or x > 0.85:  # Near edges
            return DefectType.THERMAL_BRIDGE
    
    # High temperature difference with small area often indicates air leakage
    if temp_diff > 5 and area_percent < 2:
        return DefectType.AIR_LEAKAGE
    
    # Window/door seal failures typically at specific y positions
    if 0.3 < y < 0.7 and temp_diff > 3:
        if aspect_ratio > 1.5:  # Horizontal pattern at window height
            return DefectType.WINDOW_SEAL
    
    # Roof defects at top of image
    if y < 0.25 and area_percent > 5:
        return DefectType.ROOF_DEFECT
    
    # Large irregular areas often indicate insulation gaps
    if area_percent > 3 and 0.5 < aspect_ratio < 2:
        return DefectType.INSULATION_GAP
    
    # Ground floor cold/moisture
    if y > 0.75 and temp_diff < 4:
        return DefectType.MOISTURE_AREA
    
    # Default to thermal bridge for other patterns
    return DefectType.THERMAL_BRIDGE


def calculate_severity(
    defect_type: DefectType,
    temp_diff: float,
    area_percent: float,
    temp_range: float
) -> DefectSeverity:
    """Calculate defect severity based on characteristics"""
    
    # Get severity factors for this defect type
    factors = DEFECT_CHARACTERISTICS.get(defect_type, {}).get(
        "severity_factors", 
        {"area_ratio": 0.3, "temp_diff_ratio": 0.5, "location_factor": 0.2}
    )
    
    # Normalize temperature difference
    temp_score = min(1.0, temp_diff / 10)
    
    # Normalize area
    area_score = min(1.0, area_percent / 15)
    
    # Calculate weighted severity score
    severity_score = (
        temp_score * factors["temp_diff_ratio"] +
        area_score * factors["area_ratio"] +
        0.5 * factors["location_factor"]  # Average location factor
    )
    
    # Map to severity level
    if severity_score > 0.75:
        return DefectSeverity.CRITICAL
    elif severity_score > 0.5:
        return DefectSeverity.HIGH
    elif severity_score > 0.25:
        return DefectSeverity.MEDIUM
    else:
        return DefectSeverity.LOW


def calculate_confidence(
    temp_diff: float,
    area_percent: float,
    temp_range: float
) -> float:
    """Calculate confidence level for defect detection"""
    
    # Higher temp difference = higher confidence
    temp_confidence = min(1.0, temp_diff / 8)
    
    # Moderate area size = higher confidence (too small or too large is less certain)
    if 1 < area_percent < 10:
        area_confidence = 0.9
    elif 0.5 < area_percent < 20:
        area_confidence = 0.7
    else:
        area_confidence = 0.5
    
    # Good temperature range = better detection
    range_confidence = min(1.0, temp_range / 15)
    
    # Combined confidence
    confidence = (temp_confidence * 0.5 + area_confidence * 0.3 + range_confidence * 0.2)
    
    return min(0.95, max(0.3, confidence))


def generate_defect_description(
    defect_type: DefectType,
    temp_diff: float,
    area_percent: float,
    severity: DefectSeverity
) -> str:
    """Generate human-readable description of the defect"""
    
    defect_info = DEFECT_CHARACTERISTICS.get(defect_type, {})
    name = defect_info.get("name", "Unknown defect")
    
    severity_text = {
        DefectSeverity.CRITICAL: "Critical",
        DefectSeverity.HIGH: "Significant",
        DefectSeverity.MEDIUM: "Moderate",
        DefectSeverity.LOW: "Minor"
    }.get(severity, "")
    
    return f"{severity_text} {name.lower()} detected with {temp_diff:.1f}°C temperature difference, affecting approximately {area_percent:.1f}% of the viewed area. {defect_info.get('description', '')}"


def generate_overall_assessment(
    defects: List[Dict[str, Any]],
    temp_range: float
) -> Dict[str, Any]:
    """Generate overall building condition assessment"""
    
    if not defects:
        return {
            "condition": "good",
            "description": "No significant thermal defects detected in this image.",
            "recommended_action": "Continue monitoring. Consider periodic thermal surveys.",
            "priority": "low"
        }
    
    # Count by severity
    critical = len([d for d in defects if d["severity"] == "critical"])
    high = len([d for d in defects if d["severity"] == "high"])
    medium = len([d for d in defects if d["severity"] == "medium"])
    
    if critical > 0:
        return {
            "condition": "poor",
            "description": f"Critical thermal defects detected ({critical} critical, {high} high severity). Immediate remediation recommended.",
            "recommended_action": "Address critical defects immediately. Consider professional thermal survey for full assessment.",
            "priority": "urgent",
            "defect_counts": {"critical": critical, "high": high, "medium": medium}
        }
    elif high > 1:
        return {
            "condition": "fair",
            "description": f"Multiple significant thermal defects detected ({high} high severity). Planned remediation recommended.",
            "recommended_action": "Schedule remediation works. Prioritize based on impact and cost-effectiveness.",
            "priority": "high",
            "defect_counts": {"critical": critical, "high": high, "medium": medium}
        }
    elif high == 1 or medium > 2:
        return {
            "condition": "moderate",
            "description": f"Some thermal defects detected ({high} high, {medium} medium severity). Monitor and plan improvements.",
            "recommended_action": "Include in planned maintenance. Monitor for deterioration.",
            "priority": "medium",
            "defect_counts": {"critical": critical, "high": high, "medium": medium}
        }
    else:
        return {
            "condition": "good",
            "description": f"Minor thermal irregularities detected ({medium} medium, {len(defects) - medium} low severity).",
            "recommended_action": "Consider addressing during planned maintenance.",
            "priority": "low",
            "defect_counts": {"critical": critical, "high": high, "medium": medium}
        }


def analyze_thermal_image_data(
    image_data: Dict[str, Any],
    survey_type: str = "internal"
) -> Dict[str, Any]:
    """
    Main entry point for thermal image analysis.
    
    Args:
        image_data: Dictionary containing:
            - min_temp: Minimum temperature in image
            - max_temp: Maximum temperature in image
            - avg_temp: Average temperature
            - hot_spots: List of hot spot regions
            - cold_spots: List of cold spot regions
        survey_type: "internal" or "external"
    
    Returns:
        Analysis results with detected defects
    """
    
    result = analyze_temperature_distribution(
        min_temp=image_data.get("min_temp", 10),
        max_temp=image_data.get("max_temp", 25),
        avg_temp=image_data.get("avg_temp", 18),
        hot_spots=image_data.get("hot_spots", []),
        cold_spots=image_data.get("cold_spots", []),
        image_type=survey_type
    )
    
    result["survey_type"] = survey_type
    result["analysis_method"] = "rule_based_gradient_detection"
    result["notes"] = [
        "Analysis based on temperature gradient patterns",
        "For accurate results, ensure proper environmental conditions during survey",
        f"{'Internal' if survey_type == 'internal' else 'External'} survey: {'cold' if survey_type == 'internal' else 'hot'} spots indicate heat loss"
    ]
    
    return result


def get_defect_types_reference() -> List[Dict[str, Any]]:
    """Return reference information about all defect types"""
    return [
        {
            "type": dt.value,
            "name": info["name"],
            "description": info["description"],
            "typical_patterns": info["typical_patterns"],
            "common_locations": info["common_locations"],
            "remediation_options": info["remediation"]
        }
        for dt, info in DEFECT_CHARACTERISTICS.items()
    ]

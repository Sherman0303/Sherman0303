# On-Site Survey Mode for RetrofitIQ
# Quick building data collection during site visits

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel
import uuid
import os
import base64

# Survey templates for different building types
SURVEY_TEMPLATES = {
    "residential_house": {
        "name": "Residential House",
        "sections": [
            {
                "id": "basic_info",
                "name": "Basic Information",
                "fields": [
                    {"id": "address", "label": "Address", "type": "text", "required": True},
                    {"id": "year_built", "label": "Year Built", "type": "number"},
                    {"id": "floor_area", "label": "Floor Area (m²)", "type": "number", "required": True},
                    {"id": "num_floors", "label": "Number of Floors", "type": "select", "options": [1, 2, 3, 4]},
                    {"id": "building_type", "label": "Building Type", "type": "select", 
                     "options": ["Detached", "Semi-detached", "Terraced", "Apartment"]}
                ]
            },
            {
                "id": "walls",
                "name": "External Walls",
                "fields": [
                    {"id": "wall_type", "label": "Wall Construction", "type": "select",
                     "options": ["Solid brick", "Cavity brick", "Stone", "Timber frame", "Concrete block", "Unknown"]},
                    {"id": "wall_insulation", "label": "Existing Insulation", "type": "select",
                     "options": ["None visible", "Cavity fill", "Internal insulation", "External insulation", "Unknown"]},
                    {"id": "wall_condition", "label": "Wall Condition", "type": "select",
                     "options": ["Good", "Fair", "Poor", "Very poor"]},
                    {"id": "wall_notes", "label": "Notes", "type": "textarea"}
                ]
            },
            {
                "id": "roof",
                "name": "Roof",
                "fields": [
                    {"id": "roof_type", "label": "Roof Type", "type": "select",
                     "options": ["Pitched - tiles", "Pitched - slate", "Flat", "Other"]},
                    {"id": "loft_access", "label": "Loft Access", "type": "select",
                     "options": ["Yes - easy", "Yes - difficult", "No", "N/A"]},
                    {"id": "loft_insulation", "label": "Loft Insulation", "type": "select",
                     "options": ["None", "< 100mm", "100-200mm", "200-300mm", "> 300mm", "Unknown"]},
                    {"id": "roof_condition", "label": "Roof Condition", "type": "select",
                     "options": ["Good", "Fair", "Poor", "Very poor"]},
                    {"id": "roof_notes", "label": "Notes", "type": "textarea"}
                ]
            },
            {
                "id": "windows",
                "name": "Windows & Doors",
                "fields": [
                    {"id": "window_type", "label": "Window Glazing", "type": "select",
                     "options": ["Single glazed", "Old double glazed", "Modern double glazed", "Triple glazed", "Mixed"]},
                    {"id": "window_frame", "label": "Frame Material", "type": "select",
                     "options": ["Timber", "uPVC", "Aluminium", "Composite", "Mixed"]},
                    {"id": "window_condition", "label": "Window Condition", "type": "select",
                     "options": ["Good", "Fair", "Poor", "Very poor"]},
                    {"id": "door_type", "label": "Main Door Type", "type": "select",
                     "options": ["Solid timber", "Composite", "uPVC", "Glazed"]},
                    {"id": "windows_notes", "label": "Notes", "type": "textarea"}
                ]
            },
            {
                "id": "heating",
                "name": "Heating System",
                "fields": [
                    {"id": "heating_type", "label": "Heating System", "type": "select",
                     "options": ["Gas boiler", "Oil boiler", "Electric heating", "Heat pump", "District heating", "Other"]},
                    {"id": "boiler_age", "label": "Boiler Age (years)", "type": "number"},
                    {"id": "heating_controls", "label": "Heating Controls", "type": "multiselect",
                     "options": ["Programmer", "Room thermostat", "TRVs", "Smart controls", "None"]},
                    {"id": "heating_condition", "label": "System Condition", "type": "select",
                     "options": ["Good", "Fair", "Poor", "Very poor"]},
                    {"id": "heating_notes", "label": "Notes", "type": "textarea"}
                ]
            },
            {
                "id": "ventilation",
                "name": "Ventilation",
                "fields": [
                    {"id": "ventilation_type", "label": "Ventilation Type", "type": "select",
                     "options": ["Natural only", "Extract fans", "MEV", "MVHR", "Unknown"]},
                    {"id": "trickle_vents", "label": "Trickle Vents Present", "type": "select",
                     "options": ["Yes - all windows", "Yes - some windows", "No", "Unknown"]},
                    {"id": "damp_signs", "label": "Signs of Damp/Mould", "type": "select",
                     "options": ["None", "Minor", "Moderate", "Severe"]},
                    {"id": "ventilation_notes", "label": "Notes", "type": "textarea"}
                ]
            },
            {
                "id": "defects",
                "name": "Defects & Issues",
                "fields": [
                    {"id": "thermal_bridges", "label": "Visible Thermal Bridges", "type": "multiselect",
                     "options": ["Window reveals", "Lintels", "Floor/wall junction", "Roof/wall junction", "Balconies", "None visible"]},
                    {"id": "air_leakage", "label": "Draft/Air Leakage Areas", "type": "multiselect",
                     "options": ["Windows", "Doors", "Loft hatch", "Service penetrations", "Chimney", "None noticeable"]},
                    {"id": "condensation", "label": "Condensation Issues", "type": "select",
                     "options": ["None", "Windows only", "Walls", "Multiple areas", "Severe"]},
                    {"id": "other_defects", "label": "Other Issues", "type": "textarea"}
                ]
            }
        ]
    },
    "commercial_building": {
        "name": "Commercial Building",
        "sections": [
            {
                "id": "basic_info",
                "name": "Basic Information",
                "fields": [
                    {"id": "address", "label": "Address", "type": "text", "required": True},
                    {"id": "building_use", "label": "Building Use", "type": "select",
                     "options": ["Office", "Retail", "Industrial", "Warehouse", "Mixed use"]},
                    {"id": "floor_area", "label": "Total Floor Area (m²)", "type": "number", "required": True},
                    {"id": "num_floors", "label": "Number of Floors", "type": "number"},
                    {"id": "year_built", "label": "Year Built", "type": "number"}
                ]
            }
        ]
    }
}

# Defect categories for quick logging
DEFECT_CATEGORIES = [
    {
        "id": "thermal_bridge",
        "name": "Thermal Bridge",
        "icon": "layers",
        "severity_options": ["Minor", "Moderate", "Severe"],
        "location_options": ["Window reveal", "Door threshold", "Lintel", "Floor junction", 
                            "Roof junction", "Corner", "Balcony", "Other"]
    },
    {
        "id": "insulation_defect",
        "name": "Insulation Defect",
        "icon": "thermometer",
        "severity_options": ["Minor gap", "Significant gap", "Missing insulation", "Compressed/damaged"],
        "location_options": ["External wall", "Roof/loft", "Floor", "Around services", "Other"]
    },
    {
        "id": "air_leakage",
        "name": "Air Leakage",
        "icon": "wind",
        "severity_options": ["Slight draft", "Noticeable draft", "Severe infiltration"],
        "location_options": ["Window frame", "Door seal", "Loft hatch", "Service penetration",
                            "Floor/wall gap", "Chimney", "Letterbox", "Other"]
    },
    {
        "id": "moisture",
        "name": "Moisture/Damp",
        "icon": "droplet",
        "severity_options": ["Condensation only", "Minor damp patch", "Significant damp", "Rising damp", "Mould present"],
        "location_options": ["Window", "External wall", "Internal wall", "Ceiling", "Floor", "Bathroom", "Kitchen", "Other"]
    },
    {
        "id": "structural",
        "name": "Structural Issue",
        "icon": "alert-triangle",
        "severity_options": ["Cosmetic cracks", "Minor cracks", "Significant cracks", "Structural concern"],
        "location_options": ["External wall", "Internal wall", "Foundation", "Roof", "Window/door opening", "Other"]
    }
]


class SurveyData(BaseModel):
    survey_id: str
    project_name: str
    template_id: str
    created_at: str
    updated_at: str
    status: str  # draft, in_progress, completed
    location: Dict[str, Any]
    sections: Dict[str, Dict[str, Any]]
    photos: List[Dict[str, Any]]
    thermal_images: List[Dict[str, Any]]
    defects: List[Dict[str, Any]]
    notes: str


def create_new_survey(
    project_name: str,
    template_id: str = "residential_house",
    country: str = None,
    city: str = None
) -> Dict[str, Any]:
    """Create a new on-site survey"""
    
    template = SURVEY_TEMPLATES.get(template_id, SURVEY_TEMPLATES["residential_house"])
    
    # Initialize empty sections
    sections = {}
    for section in template["sections"]:
        sections[section["id"]] = {field["id"]: None for field in section["fields"]}
    
    survey = {
        "survey_id": str(uuid.uuid4()),
        "project_name": project_name,
        "template_id": template_id,
        "template_name": template["name"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "status": "draft",
        "location": {
            "country": country,
            "city": city,
            "address": None,
            "coordinates": None
        },
        "sections": sections,
        "photos": [],
        "thermal_images": [],
        "defects": [],
        "notes": ""
    }
    
    return survey


def add_photo_to_survey(
    survey: Dict[str, Any],
    photo_data: str,  # Base64 encoded
    caption: str = None,
    location_tag: str = None
) -> Dict[str, Any]:
    """Add a photo to a survey"""
    
    photo = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": photo_data,
        "caption": caption,
        "location_tag": location_tag,
        "type": "photo"
    }
    
    survey["photos"].append(photo)
    survey["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    return photo


def add_thermal_image_to_survey(
    survey: Dict[str, Any],
    image_data: str,  # Base64 encoded
    caption: str = None,
    location_tag: str = None,
    outdoor_temp: float = None,
    indoor_temp: float = None
) -> Dict[str, Any]:
    """Add a thermal image to a survey"""
    
    thermal = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": image_data,
        "caption": caption,
        "location_tag": location_tag,
        "type": "thermal",
        "conditions": {
            "outdoor_temp": outdoor_temp,
            "indoor_temp": indoor_temp
        }
    }
    
    survey["thermal_images"].append(thermal)
    survey["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    return thermal


def add_defect_to_survey(
    survey: Dict[str, Any],
    category: str,
    severity: str,
    location: str,
    description: str = None,
    photo_id: str = None
) -> Dict[str, Any]:
    """Add a defect observation to a survey"""
    
    defect = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "category": category,
        "severity": severity,
        "location": location,
        "description": description,
        "photo_id": photo_id
    }
    
    survey["defects"].append(defect)
    survey["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    return defect


def update_survey_section(
    survey: Dict[str, Any],
    section_id: str,
    field_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Update a section of the survey"""
    
    if section_id not in survey["sections"]:
        survey["sections"][section_id] = {}
    
    survey["sections"][section_id].update(field_data)
    survey["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    return survey


def convert_survey_to_building_data(survey: Dict[str, Any]) -> Dict[str, Any]:
    """Convert survey data to building analysis format"""
    
    sections = survey.get("sections", {})
    basic = sections.get("basic_info", {})
    walls = sections.get("walls", {})
    roof = sections.get("roof", {})
    windows = sections.get("windows", {})
    heating = sections.get("heating", {})
    
    # Map wall types to U-values
    wall_u_values = {
        "Solid brick": 2.0,
        "Cavity brick": 1.5,
        "Stone": 2.2,
        "Timber frame": 0.5,
        "Concrete block": 1.8,
        "Unknown": 1.5
    }
    
    # Map insulation to adjustment factor
    insulation_factors = {
        "None visible": 1.0,
        "Cavity fill": 0.35,
        "Internal insulation": 0.4,
        "External insulation": 0.3,
        "Unknown": 0.8
    }
    
    # Map window types to U-values
    window_u_values = {
        "Single glazed": 5.0,
        "Old double glazed": 2.8,
        "Modern double glazed": 1.4,
        "Triple glazed": 0.8,
        "Mixed": 2.0
    }
    
    # Map roof insulation to U-values
    roof_u_values = {
        "None": 2.5,
        "< 100mm": 0.45,
        "100-200mm": 0.25,
        "200-300mm": 0.16,
        "> 300mm": 0.12,
        "Unknown": 0.5
    }
    
    # Calculate U-values from survey data
    base_wall_u = wall_u_values.get(walls.get("wall_type"), 1.5)
    insulation_factor = insulation_factors.get(walls.get("wall_insulation"), 1.0)
    estimated_wall_u = round(base_wall_u * insulation_factor, 2)
    
    estimated_window_u = window_u_values.get(windows.get("window_type"), 2.0)
    estimated_roof_u = roof_u_values.get(roof.get("loft_insulation"), 0.5)
    
    # Estimate floor area from input
    floor_area = basic.get("floor_area", 100)
    num_floors = basic.get("num_floors", 2)
    
    # Estimate other areas
    wall_area = floor_area * 0.8
    window_area = floor_area * 0.15
    roof_area = floor_area / num_floors if num_floors else floor_area / 2
    
    # Count defects by type
    defects = survey.get("defects", [])
    thermal_bridges = len([d for d in defects if d.get("category") == "thermal_bridge"])
    air_leakage_issues = len([d for d in defects if d.get("category") == "air_leakage"])
    
    # Estimate airtightness from defects and building age
    year_built = basic.get("year_built", 1970)
    base_airtightness = 15 if year_built < 1970 else 12 if year_built < 1990 else 8 if year_built < 2010 else 5
    airtightness = base_airtightness + (air_leakage_issues * 2)
    
    return {
        "source": "on_site_survey",
        "survey_id": survey.get("survey_id"),
        "building_data": {
            "address": basic.get("address"),
            "year_built": year_built,
            "building_type": basic.get("building_type"),
            "floor_area_m2": floor_area,
            "num_floors": num_floors,
            "wall_area_m2": wall_area,
            "window_area_m2": window_area,
            "roof_area_m2": roof_area
        },
        "envelope": {
            "u_wall": estimated_wall_u,
            "u_roof": estimated_roof_u,
            "u_floor": 0.7,  # Default estimate
            "u_window": estimated_window_u,
            "wall_type": walls.get("wall_type"),
            "wall_insulation": walls.get("wall_insulation"),
            "window_type": windows.get("window_type")
        },
        "airtightness": {
            "estimated_ach50": airtightness,
            "draft_issues_count": air_leakage_issues
        },
        "heating": {
            "system_type": heating.get("heating_type"),
            "age_years": heating.get("boiler_age"),
            "condition": heating.get("heating_condition")
        },
        "issues_summary": {
            "thermal_bridges_found": thermal_bridges,
            "air_leakage_issues": air_leakage_issues,
            "moisture_issues": len([d for d in defects if d.get("category") == "moisture"]),
            "total_defects": len(defects)
        },
        "photos_count": len(survey.get("photos", [])),
        "thermal_images_count": len(survey.get("thermal_images", []))
    }


def get_survey_templates() -> List[Dict[str, Any]]:
    """Get available survey templates"""
    return [
        {"id": tid, "name": t["name"], "sections_count": len(t["sections"])}
        for tid, t in SURVEY_TEMPLATES.items()
    ]


def get_defect_categories() -> List[Dict[str, Any]]:
    """Get defect categories for logging"""
    return DEFECT_CATEGORIES

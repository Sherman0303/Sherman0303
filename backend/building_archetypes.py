# Building Archetype & Climate Data Engine for RetrofitIQ
# Auto-estimates building parameters based on typology

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math

# Building age bands with typical characteristics
BUILDING_AGE_BANDS = {
    "pre_1900": {
        "name": "Pre-1900 (Victorian/Edwardian)",
        "typical_wall": "solid_brick",
        "typical_u_wall": 2.1,
        "typical_u_roof": 2.3,
        "typical_u_floor": 1.0,
        "typical_u_window": 4.8,
        "typical_ach50": 18,
        "typical_heating": "gas_boiler",
        "description": "Solid brick walls, single glazing, suspended timber floors"
    },
    "1900_1929": {
        "name": "1900-1929 (Edwardian/Inter-war)",
        "typical_wall": "solid_brick",
        "typical_u_wall": 2.0,
        "typical_u_roof": 2.0,
        "typical_u_floor": 0.9,
        "typical_u_window": 4.8,
        "typical_ach50": 15,
        "typical_heating": "gas_boiler",
        "description": "Solid brick, some early cavity walls, single glazing"
    },
    "1930_1949": {
        "name": "1930-1949 (Inter-war)",
        "typical_wall": "cavity_uninsulated",
        "typical_u_wall": 1.6,
        "typical_u_roof": 1.8,
        "typical_u_floor": 0.8,
        "typical_u_window": 4.8,
        "typical_ach50": 14,
        "typical_heating": "gas_boiler",
        "description": "Early cavity walls (uninsulated), single glazing"
    },
    "1950_1965": {
        "name": "1950-1965 (Post-war)",
        "typical_wall": "cavity_uninsulated",
        "typical_u_wall": 1.5,
        "typical_u_roof": 1.5,
        "typical_u_floor": 0.7,
        "typical_u_window": 4.8,
        "typical_ach50": 12,
        "typical_heating": "gas_boiler",
        "description": "Cavity walls, mixed construction, single/early double glazing"
    },
    "1966_1975": {
        "name": "1966-1975",
        "typical_wall": "cavity_uninsulated",
        "typical_u_wall": 1.2,
        "typical_u_roof": 1.0,
        "typical_u_floor": 0.6,
        "typical_u_window": 3.5,
        "typical_ach50": 11,
        "typical_heating": "gas_boiler",
        "description": "Cavity walls, some loft insulation, early double glazing"
    },
    "1976_1982": {
        "name": "1976-1982 (First Building Regs)",
        "typical_wall": "cavity_partial_insulated",
        "typical_u_wall": 1.0,
        "typical_u_roof": 0.6,
        "typical_u_floor": 0.5,
        "typical_u_window": 3.0,
        "typical_ach50": 10,
        "typical_heating": "gas_boiler",
        "description": "First thermal regulations, partial cavity insulation"
    },
    "1983_1990": {
        "name": "1983-1990",
        "typical_wall": "cavity_insulated",
        "typical_u_wall": 0.6,
        "typical_u_roof": 0.45,
        "typical_u_floor": 0.45,
        "typical_u_window": 2.8,
        "typical_ach50": 9,
        "typical_heating": "gas_boiler",
        "description": "Improved insulation, cavity fill standard"
    },
    "1991_2002": {
        "name": "1991-2002 (Part L 1995)",
        "typical_wall": "cavity_insulated",
        "typical_u_wall": 0.45,
        "typical_u_roof": 0.35,
        "typical_u_floor": 0.35,
        "typical_u_window": 2.0,
        "typical_ach50": 8,
        "typical_heating": "condensing_boiler",
        "description": "Part L introduction, improved standards"
    },
    "2003_2006": {
        "name": "2003-2006 (Part L 2002)",
        "typical_wall": "cavity_insulated",
        "typical_u_wall": 0.35,
        "typical_u_roof": 0.25,
        "typical_u_floor": 0.25,
        "typical_u_window": 1.8,
        "typical_ach50": 7,
        "typical_heating": "condensing_boiler",
        "description": "Enhanced Part L, condensing boilers mandatory"
    },
    "2007_2013": {
        "name": "2007-2013 (Part L 2006)",
        "typical_wall": "cavity_insulated",
        "typical_u_wall": 0.30,
        "typical_u_roof": 0.20,
        "typical_u_floor": 0.22,
        "typical_u_window": 1.6,
        "typical_ach50": 6,
        "typical_heating": "condensing_boiler",
        "description": "Improved Part L, air testing introduced"
    },
    "2014_2021": {
        "name": "2014-2021 (Part L 2013)",
        "typical_wall": "cavity_insulated",
        "typical_u_wall": 0.26,
        "typical_u_roof": 0.16,
        "typical_u_floor": 0.18,
        "typical_u_window": 1.4,
        "typical_ach50": 5,
        "typical_heating": "condensing_boiler",
        "description": "Current Part L standards"
    },
    "2022_present": {
        "name": "2022+ (Part L 2021)",
        "typical_wall": "high_performance",
        "typical_u_wall": 0.18,
        "typical_u_roof": 0.13,
        "typical_u_floor": 0.15,
        "typical_u_window": 1.2,
        "typical_ach50": 4,
        "typical_heating": "heat_pump",
        "description": "Future Homes Standard preparation"
    },
    "passive_house": {
        "name": "Passive House Standard",
        "typical_wall": "super_insulated",
        "typical_u_wall": 0.10,
        "typical_u_roof": 0.10,
        "typical_u_floor": 0.10,
        "typical_u_window": 0.8,
        "typical_ach50": 0.6,
        "typical_heating": "heat_pump",
        "description": "Passive House certified standard"
    }
}

# Wall construction types
WALL_TYPES = {
    "solid_brick_225": {
        "name": "Solid Brick (225mm)",
        "u_value": 2.1,
        "description": "Single leaf solid brick wall",
        "typical_thickness_mm": 225,
        "thermal_mass": "high"
    },
    "solid_brick_335": {
        "name": "Solid Brick (335mm)",
        "u_value": 1.9,
        "description": "1.5 brick solid wall",
        "typical_thickness_mm": 335,
        "thermal_mass": "very_high"
    },
    "solid_stone": {
        "name": "Solid Stone",
        "u_value": 1.8,
        "description": "Traditional stone wall",
        "typical_thickness_mm": 500,
        "thermal_mass": "very_high"
    },
    "cavity_uninsulated": {
        "name": "Cavity Wall (Uninsulated)",
        "u_value": 1.5,
        "description": "Traditional cavity wall without insulation",
        "typical_thickness_mm": 270,
        "thermal_mass": "medium"
    },
    "cavity_partial": {
        "name": "Cavity Wall (Partial Fill)",
        "u_value": 0.6,
        "description": "Cavity wall with 50mm insulation",
        "typical_thickness_mm": 270,
        "thermal_mass": "medium"
    },
    "cavity_full": {
        "name": "Cavity Wall (Full Fill)",
        "u_value": 0.35,
        "description": "Cavity wall with full insulation",
        "typical_thickness_mm": 270,
        "thermal_mass": "medium"
    },
    "timber_frame": {
        "name": "Timber Frame",
        "u_value": 0.35,
        "description": "Modern timber frame construction",
        "typical_thickness_mm": 200,
        "thermal_mass": "low"
    },
    "system_build": {
        "name": "System Build (Concrete)",
        "u_value": 1.8,
        "description": "Non-traditional concrete panel",
        "typical_thickness_mm": 250,
        "thermal_mass": "high"
    }
}

# Glazing types
GLAZING_TYPES = {
    "single": {
        "name": "Single Glazing",
        "u_value": 5.0,
        "g_value": 0.85,
        "description": "Original single glazed windows"
    },
    "double_old": {
        "name": "Double Glazing (Pre-2002)",
        "u_value": 2.8,
        "g_value": 0.76,
        "description": "Early double glazed units"
    },
    "double_modern": {
        "name": "Double Glazing (Modern)",
        "u_value": 1.4,
        "g_value": 0.63,
        "description": "Low-e double glazed units"
    },
    "triple": {
        "name": "Triple Glazing",
        "u_value": 0.8,
        "g_value": 0.50,
        "description": "Triple glazed low-e units"
    }
}

# Building form factors
BUILDING_FORMS = {
    "detached": {
        "name": "Detached House",
        "form_factor": 1.0,
        "heat_loss_factor": 1.0,
        "description": "Exposed on all sides"
    },
    "semi_detached": {
        "name": "Semi-Detached House",
        "form_factor": 0.85,
        "heat_loss_factor": 0.85,
        "description": "One shared wall"
    },
    "mid_terrace": {
        "name": "Mid-Terrace House",
        "form_factor": 0.70,
        "heat_loss_factor": 0.70,
        "description": "Two shared walls"
    },
    "end_terrace": {
        "name": "End-Terrace House",
        "form_factor": 0.78,
        "heat_loss_factor": 0.78,
        "description": "One shared wall, end position"
    },
    "flat_ground": {
        "name": "Ground Floor Flat",
        "form_factor": 0.65,
        "heat_loss_factor": 0.70,
        "description": "Heat loss to ground and above"
    },
    "flat_mid": {
        "name": "Mid-Floor Flat",
        "form_factor": 0.50,
        "heat_loss_factor": 0.55,
        "description": "Surrounded by other units"
    },
    "flat_top": {
        "name": "Top Floor Flat",
        "form_factor": 0.60,
        "heat_loss_factor": 0.65,
        "description": "Heat loss through roof"
    },
    "bungalow": {
        "name": "Bungalow",
        "form_factor": 1.2,
        "heat_loss_factor": 1.15,
        "description": "Large roof area relative to floor"
    }
}

# European climate zones (simplified)
CLIMATE_ZONES = {
    "GB": {
        "name": "United Kingdom",
        "hdd_typical": 2800,
        "winter_design_temp": -3,
        "summer_design_temp": 28,
        "avg_annual_temp": 10,
        "solar_radiation_annual": 1000,  # kWh/m²
        "heating_season_months": 8,
        "regions": {
            "london": {"hdd": 2400, "winter_temp": -1, "solar": 1050},
            "manchester": {"hdd": 2800, "winter_temp": -3, "solar": 950},
            "edinburgh": {"hdd": 3200, "winter_temp": -5, "solar": 900},
            "cardiff": {"hdd": 2600, "winter_temp": -2, "solar": 1000},
            "belfast": {"hdd": 2900, "winter_temp": -3, "solar": 920}
        }
    },
    "DE": {
        "name": "Germany",
        "hdd_typical": 3200,
        "winter_design_temp": -10,
        "summer_design_temp": 32,
        "avg_annual_temp": 9,
        "solar_radiation_annual": 1100,
        "heating_season_months": 8,
        "regions": {
            "berlin": {"hdd": 3100, "winter_temp": -10, "solar": 1050},
            "munich": {"hdd": 3500, "winter_temp": -12, "solar": 1150},
            "hamburg": {"hdd": 3000, "winter_temp": -8, "solar": 950}
        }
    },
    "FR": {
        "name": "France",
        "hdd_typical": 2500,
        "winter_design_temp": -5,
        "summer_design_temp": 32,
        "avg_annual_temp": 12,
        "solar_radiation_annual": 1300,
        "heating_season_months": 7,
        "regions": {
            "paris": {"hdd": 2600, "winter_temp": -5, "solar": 1150},
            "lyon": {"hdd": 2400, "winter_temp": -6, "solar": 1300},
            "marseille": {"hdd": 1600, "winter_temp": 0, "solar": 1700}
        }
    },
    "NL": {
        "name": "Netherlands",
        "hdd_typical": 2800,
        "winter_design_temp": -8,
        "summer_design_temp": 30,
        "avg_annual_temp": 10,
        "solar_radiation_annual": 1000,
        "heating_season_months": 8,
        "regions": {
            "amsterdam": {"hdd": 2700, "winter_temp": -7, "solar": 1000}
        }
    },
    "IE": {
        "name": "Ireland",
        "hdd_typical": 2900,
        "winter_design_temp": -3,
        "summer_design_temp": 24,
        "avg_annual_temp": 10,
        "solar_radiation_annual": 950,
        "heating_season_months": 9,
        "regions": {
            "dublin": {"hdd": 2800, "winter_temp": -2, "solar": 950}
        }
    }
}


def get_age_band(year_built: int) -> str:
    """Determine building age band from construction year"""
    if year_built < 1900:
        return "pre_1900"
    elif year_built < 1930:
        return "1900_1929"
    elif year_built < 1950:
        return "1930_1949"
    elif year_built < 1966:
        return "1950_1965"
    elif year_built < 1976:
        return "1966_1975"
    elif year_built < 1983:
        return "1976_1982"
    elif year_built < 1991:
        return "1983_1990"
    elif year_built < 2003:
        return "1991_2002"
    elif year_built < 2007:
        return "2003_2006"
    elif year_built < 2014:
        return "2007_2013"
    elif year_built < 2022:
        return "2014_2021"
    else:
        return "2022_present"


def estimate_building_parameters(
    year_built: int,
    wall_type: Optional[str] = None,
    glazing_type: Optional[str] = None,
    building_form: str = "detached",
    floor_area_m2: float = 100,
    country_code: str = "GB",
    city: Optional[str] = None,
    num_floors: int = 2
) -> Dict[str, Any]:
    """
    Estimate building parameters based on archetype data.
    
    Returns estimated U-values, infiltration rates, and other parameters
    when no measurement data is available.
    """
    
    # Get age band
    age_band = get_age_band(year_built)
    age_data = BUILDING_AGE_BANDS.get(age_band, BUILDING_AGE_BANDS["1950_1965"])
    
    # Override wall type if specified
    if wall_type and wall_type in WALL_TYPES:
        wall_data = WALL_TYPES[wall_type]
        u_wall = wall_data["u_value"]
    else:
        wall_type = age_data["typical_wall"]
        u_wall = age_data["typical_u_wall"]
    
    # Override glazing type if specified
    if glazing_type and glazing_type in GLAZING_TYPES:
        glazing_data = GLAZING_TYPES[glazing_type]
        u_window = glazing_data["u_value"]
        g_value = glazing_data["g_value"]
    else:
        u_window = age_data["typical_u_window"]
        g_value = 0.63  # Default
    
    # Get form factor
    form_data = BUILDING_FORMS.get(building_form, BUILDING_FORMS["detached"])
    form_factor = form_data["form_factor"]
    heat_loss_factor = form_data["heat_loss_factor"]
    
    # Get climate data
    climate = CLIMATE_ZONES.get(country_code, CLIMATE_ZONES["GB"])
    if city and city.lower() in climate.get("regions", {}):
        region_data = climate["regions"][city.lower()]
        hdd = region_data.get("hdd", climate["hdd_typical"])
        winter_temp = region_data.get("winter_temp", climate["winter_design_temp"])
        solar = region_data.get("solar", climate["solar_radiation_annual"])
    else:
        hdd = climate["hdd_typical"]
        winter_temp = climate["winter_design_temp"]
        solar = climate["solar_radiation_annual"]
    
    # Estimate geometry
    ceiling_height = 2.4 if year_built > 1970 else 2.7 if year_built > 1930 else 3.0
    floor_area_per_floor = floor_area_m2 / num_floors
    perimeter = 4 * math.sqrt(floor_area_per_floor)  # Assume square
    
    # Calculate envelope areas
    wall_area = perimeter * ceiling_height * num_floors * form_factor
    roof_area = floor_area_per_floor if num_floors == 1 else floor_area_per_floor * 0.5
    window_area = floor_area_m2 * 0.15  # Typical 15% glazing ratio
    
    # Estimate infiltration (ACH50)
    ach50 = age_data["typical_ach50"]
    
    # Convert to natural infiltration using rule of 20
    ach_natural = ach50 / 20
    
    # Calculate heated volume
    heated_volume = floor_area_m2 * ceiling_height
    
    # Calculate fabric heat loss coefficient
    fabric_hlc = (
        wall_area * u_wall +
        roof_area * age_data["typical_u_roof"] +
        floor_area_per_floor * age_data["typical_u_floor"] +
        window_area * u_window
    )
    
    # Calculate ventilation heat loss coefficient
    ventilation_hlc = 0.33 * ach_natural * heated_volume
    
    # Total heat loss coefficient
    total_hlc = fabric_hlc + ventilation_hlc
    
    # Estimate annual heat demand (simplified degree-day method)
    annual_heat_demand = total_hlc * hdd * 24 / 1000  # kWh
    
    # Heat demand per m²
    heat_demand_per_m2 = annual_heat_demand / floor_area_m2
    
    # Estimate EPC rating based on heat demand
    if heat_demand_per_m2 < 50:
        epc_estimate = "A"
    elif heat_demand_per_m2 < 75:
        epc_estimate = "B"
    elif heat_demand_per_m2 < 100:
        epc_estimate = "C"
    elif heat_demand_per_m2 < 135:
        epc_estimate = "D"
    elif heat_demand_per_m2 < 175:
        epc_estimate = "E"
    elif heat_demand_per_m2 < 225:
        epc_estimate = "F"
    else:
        epc_estimate = "G"
    
    return {
        "archetype": {
            "age_band": age_band,
            "age_band_name": age_data["name"],
            "description": age_data["description"],
            "wall_type": wall_type,
            "building_form": building_form,
            "form_factor": form_factor
        },
        "estimated_u_values": {
            "wall": round(u_wall, 2),
            "roof": age_data["typical_u_roof"],
            "floor": age_data["typical_u_floor"],
            "windows": round(u_window, 2),
            "window_g_value": g_value
        },
        "estimated_geometry": {
            "floor_area_m2": floor_area_m2,
            "heated_volume_m3": round(heated_volume, 1),
            "wall_area_m2": round(wall_area, 1),
            "roof_area_m2": round(roof_area, 1),
            "window_area_m2": round(window_area, 1),
            "ceiling_height_m": ceiling_height,
            "num_floors": num_floors
        },
        "estimated_infiltration": {
            "ach50": ach50,
            "ach_natural": round(ach_natural, 2),
            "description": f"Typical for {age_data['name']} construction"
        },
        "climate_data": {
            "country": climate["name"],
            "city": city or "National average",
            "heating_degree_days": hdd,
            "winter_design_temp": winter_temp,
            "solar_radiation_kwh_m2": solar,
            "heating_season_months": climate["heating_season_months"]
        },
        "estimated_performance": {
            "fabric_heat_loss_w_k": round(fabric_hlc, 1),
            "ventilation_heat_loss_w_k": round(ventilation_hlc, 1),
            "total_heat_loss_w_k": round(total_hlc, 1),
            "annual_heat_demand_kwh": round(annual_heat_demand),
            "heat_demand_kwh_m2": round(heat_demand_per_m2, 1),
            "estimated_epc": epc_estimate
        },
        "confidence": {
            "level": "estimated",
            "accuracy_range": "50-80%",
            "note": "Based on building archetype assumptions. Actual performance may vary.",
            "recommendations": [
                "Conduct blower door test to verify airtightness",
                "Use thermal imaging to identify actual heat loss patterns",
                "Consider in-situ U-value measurements for accuracy"
            ]
        }
    }


def get_archetype_options() -> Dict[str, Any]:
    """Return all available archetype options for UI"""
    return {
        "age_bands": [
            {"id": k, "name": v["name"], "description": v["description"]}
            for k, v in BUILDING_AGE_BANDS.items()
        ],
        "wall_types": [
            {"id": k, "name": v["name"], "u_value": v["u_value"], "description": v["description"]}
            for k, v in WALL_TYPES.items()
        ],
        "glazing_types": [
            {"id": k, "name": v["name"], "u_value": v["u_value"], "g_value": v["g_value"]}
            for k, v in GLAZING_TYPES.items()
        ],
        "building_forms": [
            {"id": k, "name": v["name"], "form_factor": v["form_factor"], "description": v["description"]}
            for k, v in BUILDING_FORMS.items()
        ],
        "climate_zones": [
            {"code": k, "name": v["name"], "hdd_typical": v["hdd_typical"]}
            for k, v in CLIMATE_ZONES.items()
        ]
    }


def get_climate_data_for_location(
    country_code: str,
    city: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None
) -> Dict[str, Any]:
    """Get climate data for a specific location"""
    
    climate = CLIMATE_ZONES.get(country_code, CLIMATE_ZONES["GB"])
    
    # Try to find regional data
    if city:
        city_lower = city.lower().replace(" ", "")
        for region_name, region_data in climate.get("regions", {}).items():
            if region_name in city_lower or city_lower in region_name:
                return {
                    "source": "regional_database",
                    "country": climate["name"],
                    "city": city,
                    "heating_degree_days": region_data["hdd"],
                    "winter_design_temp_c": region_data["winter_temp"],
                    "summer_design_temp_c": climate["summer_design_temp"],
                    "avg_annual_temp_c": climate["avg_annual_temp"],
                    "solar_radiation_kwh_m2": region_data["solar"],
                    "heating_season_months": climate["heating_season_months"],
                    "latitude": latitude,
                    "longitude": longitude
                }
    
    # Return national average
    return {
        "source": "national_average",
        "country": climate["name"],
        "city": city or "National",
        "heating_degree_days": climate["hdd_typical"],
        "winter_design_temp_c": climate["winter_design_temp"],
        "summer_design_temp_c": climate["summer_design_temp"],
        "avg_annual_temp_c": climate["avg_annual_temp"],
        "solar_radiation_kwh_m2": climate["solar_radiation_annual"],
        "heating_season_months": climate["heating_season_months"],
        "latitude": latitude,
        "longitude": longitude
    }

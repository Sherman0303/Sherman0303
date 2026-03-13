# Climate and Location Engine for RetrofitIQ
# Provides global climate data and regional building regulations

from typing import Dict, Any, List, Optional

# Comprehensive city database with coordinates
CITY_DATABASE = {
    # UK
    "UK": {
        "London": {"lat": 51.5074, "lon": -0.1278, "climate_zone": "Cfb", "hdd_base": 2800},
        "Manchester": {"lat": 53.4808, "lon": -2.2426, "climate_zone": "Cfb", "hdd_base": 3000},
        "Birmingham": {"lat": 52.4862, "lon": -1.8904, "climate_zone": "Cfb", "hdd_base": 2900},
        "Edinburgh": {"lat": 55.9533, "lon": -3.1883, "climate_zone": "Cfb", "hdd_base": 3200},
        "Glasgow": {"lat": 55.8642, "lon": -4.2518, "climate_zone": "Cfb", "hdd_base": 3100},
        "Leeds": {"lat": 53.8008, "lon": -1.5491, "climate_zone": "Cfb", "hdd_base": 3000},
        "Liverpool": {"lat": 53.4084, "lon": -2.9916, "climate_zone": "Cfb", "hdd_base": 2850},
        "Bristol": {"lat": 51.4545, "lon": -2.5879, "climate_zone": "Cfb", "hdd_base": 2700},
        "Newcastle": {"lat": 54.9783, "lon": -1.6178, "climate_zone": "Cfb", "hdd_base": 3100},
        "Cardiff": {"lat": 51.4816, "lon": -3.1791, "climate_zone": "Cfb", "hdd_base": 2750},
    },
    # Germany
    "Germany": {
        "Berlin": {"lat": 52.5200, "lon": 13.4050, "climate_zone": "Dfb", "hdd_base": 3200},
        "Munich": {"lat": 48.1351, "lon": 11.5820, "climate_zone": "Dfb", "hdd_base": 3500},
        "Hamburg": {"lat": 53.5511, "lon": 9.9937, "climate_zone": "Cfb", "hdd_base": 3100},
        "Frankfurt": {"lat": 50.1109, "lon": 8.6821, "climate_zone": "Cfb", "hdd_base": 2900},
        "Cologne": {"lat": 50.9375, "lon": 6.9603, "climate_zone": "Cfb", "hdd_base": 2800},
        "Stuttgart": {"lat": 48.7758, "lon": 9.1829, "climate_zone": "Cfb", "hdd_base": 3100},
        "Dusseldorf": {"lat": 51.2277, "lon": 6.7735, "climate_zone": "Cfb", "hdd_base": 2850},
    },
    # France
    "France": {
        "Paris": {"lat": 48.8566, "lon": 2.3522, "climate_zone": "Cfb", "hdd_base": 2600},
        "Lyon": {"lat": 45.7640, "lon": 4.8357, "climate_zone": "Cfb", "hdd_base": 2400},
        "Marseille": {"lat": 43.2965, "lon": 5.3698, "climate_zone": "Csa", "hdd_base": 1600},
        "Toulouse": {"lat": 43.6047, "lon": 1.4442, "climate_zone": "Cfb", "hdd_base": 2000},
        "Nice": {"lat": 43.7102, "lon": 7.2620, "climate_zone": "Csa", "hdd_base": 1400},
        "Bordeaux": {"lat": 44.8378, "lon": -0.5792, "climate_zone": "Cfb", "hdd_base": 2100},
        "Lille": {"lat": 50.6292, "lon": 3.0573, "climate_zone": "Cfb", "hdd_base": 2800},
    },
    # Netherlands
    "Netherlands": {
        "Amsterdam": {"lat": 52.3676, "lon": 4.9041, "climate_zone": "Cfb", "hdd_base": 2800},
        "Rotterdam": {"lat": 51.9244, "lon": 4.4777, "climate_zone": "Cfb", "hdd_base": 2750},
        "The Hague": {"lat": 52.0705, "lon": 4.3007, "climate_zone": "Cfb", "hdd_base": 2700},
        "Utrecht": {"lat": 52.0907, "lon": 5.1214, "climate_zone": "Cfb", "hdd_base": 2800},
        "Eindhoven": {"lat": 51.4416, "lon": 5.4697, "climate_zone": "Cfb", "hdd_base": 2850},
    },
    # Ireland
    "Ireland": {
        "Dublin": {"lat": 53.3498, "lon": -6.2603, "climate_zone": "Cfb", "hdd_base": 2600},
        "Cork": {"lat": 51.8985, "lon": -8.4756, "climate_zone": "Cfb", "hdd_base": 2400},
        "Galway": {"lat": 53.2707, "lon": -9.0568, "climate_zone": "Cfb", "hdd_base": 2500},
        "Limerick": {"lat": 52.6638, "lon": -8.6267, "climate_zone": "Cfb", "hdd_base": 2450},
    },
    # Spain
    "Spain": {
        "Madrid": {"lat": 40.4168, "lon": -3.7038, "climate_zone": "Csa", "hdd_base": 2000},
        "Barcelona": {"lat": 41.3851, "lon": 2.1734, "climate_zone": "Csa", "hdd_base": 1400},
        "Valencia": {"lat": 39.4699, "lon": -0.3763, "climate_zone": "Csa", "hdd_base": 1200},
        "Seville": {"lat": 37.3891, "lon": -5.9845, "climate_zone": "Csa", "hdd_base": 1100},
        "Bilbao": {"lat": 43.2630, "lon": -2.9350, "climate_zone": "Cfb", "hdd_base": 1800},
    },
    # Italy
    "Italy": {
        "Rome": {"lat": 41.9028, "lon": 12.4964, "climate_zone": "Csa", "hdd_base": 1400},
        "Milan": {"lat": 45.4642, "lon": 9.1900, "climate_zone": "Cfa", "hdd_base": 2400},
        "Naples": {"lat": 40.8518, "lon": 14.2681, "climate_zone": "Csa", "hdd_base": 1200},
        "Turin": {"lat": 45.0703, "lon": 7.6869, "climate_zone": "Cfa", "hdd_base": 2600},
        "Florence": {"lat": 43.7696, "lon": 11.2558, "climate_zone": "Cfa", "hdd_base": 1800},
    },
    # USA
    "USA": {
        "New York": {"lat": 40.7128, "lon": -74.0060, "climate_zone": "Cfa", "hdd_base": 2600},
        "Los Angeles": {"lat": 34.0522, "lon": -118.2437, "climate_zone": "Csb", "hdd_base": 800},
        "Chicago": {"lat": 41.8781, "lon": -87.6298, "climate_zone": "Dfa", "hdd_base": 3500},
        "Houston": {"lat": 29.7604, "lon": -95.3698, "climate_zone": "Cfa", "hdd_base": 900},
        "Phoenix": {"lat": 33.4484, "lon": -112.0740, "climate_zone": "BWh", "hdd_base": 600},
        "Boston": {"lat": 42.3601, "lon": -71.0589, "climate_zone": "Dfa", "hdd_base": 3200},
        "Seattle": {"lat": 47.6062, "lon": -122.3321, "climate_zone": "Csb", "hdd_base": 2600},
        "Denver": {"lat": 39.7392, "lon": -104.9903, "climate_zone": "BSk", "hdd_base": 3300},
    },
    # Canada
    "Canada": {
        "Toronto": {"lat": 43.6532, "lon": -79.3832, "climate_zone": "Dfb", "hdd_base": 4000},
        "Vancouver": {"lat": 49.2827, "lon": -123.1207, "climate_zone": "Cfb", "hdd_base": 2900},
        "Montreal": {"lat": 45.5017, "lon": -73.5673, "climate_zone": "Dfb", "hdd_base": 4500},
        "Calgary": {"lat": 51.0447, "lon": -114.0719, "climate_zone": "Dfb", "hdd_base": 5000},
        "Ottawa": {"lat": 45.4215, "lon": -75.6972, "climate_zone": "Dfb", "hdd_base": 4600},
    },
    # Australia
    "Australia": {
        "Sydney": {"lat": -33.8688, "lon": 151.2093, "climate_zone": "Cfa", "hdd_base": 600},
        "Melbourne": {"lat": -37.8136, "lon": 144.9631, "climate_zone": "Cfb", "hdd_base": 1200},
        "Brisbane": {"lat": -27.4698, "lon": 153.0251, "climate_zone": "Cfa", "hdd_base": 200},
        "Perth": {"lat": -31.9505, "lon": 115.8605, "climate_zone": "Csa", "hdd_base": 600},
        "Adelaide": {"lat": -34.9285, "lon": 138.6007, "climate_zone": "Csb", "hdd_base": 800},
    },
    # Nordic
    "Sweden": {
        "Stockholm": {"lat": 59.3293, "lon": 18.0686, "climate_zone": "Dfb", "hdd_base": 4000},
        "Gothenburg": {"lat": 57.7089, "lon": 11.9746, "climate_zone": "Dfb", "hdd_base": 3600},
        "Malmö": {"lat": 55.6050, "lon": 13.0038, "climate_zone": "Dfb", "hdd_base": 3400},
    },
    "Norway": {
        "Oslo": {"lat": 59.9139, "lon": 10.7522, "climate_zone": "Dfb", "hdd_base": 4200},
        "Bergen": {"lat": 60.3913, "lon": 5.3221, "climate_zone": "Cfb", "hdd_base": 3400},
        "Trondheim": {"lat": 63.4305, "lon": 10.3951, "climate_zone": "Dfc", "hdd_base": 4500},
    },
    "Denmark": {
        "Copenhagen": {"lat": 55.6761, "lon": 12.5683, "climate_zone": "Cfb", "hdd_base": 3000},
        "Aarhus": {"lat": 56.1629, "lon": 10.2039, "climate_zone": "Cfb", "hdd_base": 3100},
    },
    "Finland": {
        "Helsinki": {"lat": 60.1699, "lon": 24.9384, "climate_zone": "Dfb", "hdd_base": 4400},
        "Tampere": {"lat": 61.4978, "lon": 23.7610, "climate_zone": "Dfb", "hdd_base": 4600},
    },
}

# Building regulations by country
BUILDING_REGULATIONS = {
    "UK": {
        "name": "Part L Building Regulations",
        "current_version": "Part L 2021",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.26,
                "roof_u_max": 0.16,
                "floor_u_max": 0.18,
                "window_u_max": 1.4,
                "airtightness_max": 8.0
            },
            "renovation": {
                "wall_u_max": 0.30,
                "roof_u_max": 0.16,
                "floor_u_max": 0.25,
                "window_u_max": 1.4
            }
        },
        "epc_required": True,
        "minimum_rental_epc": "E",
        "future_changes": "Minimum EPC C for rental by 2028"
    },
    "Germany": {
        "name": "Gebäudeenergiegesetz (GEG)",
        "current_version": "GEG 2024",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.24,
                "roof_u_max": 0.20,
                "floor_u_max": 0.30,
                "window_u_max": 1.3,
                "airtightness_max": 3.0
            },
            "renovation": {
                "wall_u_max": 0.24,
                "roof_u_max": 0.24,
                "floor_u_max": 0.50,
                "window_u_max": 1.3
            }
        },
        "epc_required": True,
        "minimum_rental_epc": None,
        "future_changes": "65% renewable heating from 2024"
    },
    "France": {
        "name": "RE2020",
        "current_version": "RE2020",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.25,
                "roof_u_max": 0.17,
                "floor_u_max": 0.20,
                "window_u_max": 1.3,
                "airtightness_max": 4.0
            },
            "renovation": {
                "wall_u_max": 0.36,
                "roof_u_max": 0.20,
                "floor_u_max": 0.36,
                "window_u_max": 1.8
            }
        },
        "epc_required": True,
        "minimum_rental_epc": "F",
        "future_changes": "DPE F banned from rental 2028, E in 2034"
    },
    "Netherlands": {
        "name": "BENG (Bijna Energie Neutrale Gebouwen)",
        "current_version": "BENG 2021",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.22,
                "roof_u_max": 0.17,
                "floor_u_max": 0.22,
                "window_u_max": 1.2,
                "airtightness_max": 3.0
            },
            "renovation": {
                "wall_u_max": 0.29,
                "roof_u_max": 0.17,
                "floor_u_max": 0.29,
                "window_u_max": 1.6
            }
        },
        "epc_required": True,
        "minimum_rental_epc": None,
        "future_changes": "All homes EPC A by 2050"
    },
    "Ireland": {
        "name": "Part L Building Regulations",
        "current_version": "TGD L 2021",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.18,
                "roof_u_max": 0.16,
                "floor_u_max": 0.18,
                "window_u_max": 1.4,
                "airtightness_max": 5.0
            },
            "renovation": {
                "wall_u_max": 0.21,
                "roof_u_max": 0.16,
                "floor_u_max": 0.21,
                "window_u_max": 1.4
            }
        },
        "epc_required": True,
        "minimum_rental_epc": None,
        "future_changes": "All new homes NZEB from 2021"
    },
    "USA": {
        "name": "IECC (International Energy Conservation Code)",
        "current_version": "IECC 2021",
        "requirements": {
            "new_build": {
                "wall_r_min": 13,  # R-value (US system)
                "roof_r_min": 38,
                "floor_r_min": 19,
                "window_u_max": 1.99,  # US uses different scale
                "airtightness_max": None
            }
        },
        "epc_required": False,
        "notes": "Requirements vary significantly by state and climate zone"
    },
    "default": {
        "name": "General Guidelines",
        "requirements": {
            "new_build": {
                "wall_u_max": 0.30,
                "roof_u_max": 0.20,
                "floor_u_max": 0.25,
                "window_u_max": 1.6
            }
        }
    }
}

# Climate zone descriptions
CLIMATE_ZONES = {
    "Af": {"name": "Tropical Rainforest", "heating_demand": "none", "cooling_demand": "high"},
    "Am": {"name": "Tropical Monsoon", "heating_demand": "none", "cooling_demand": "high"},
    "Aw": {"name": "Tropical Savanna", "heating_demand": "none", "cooling_demand": "high"},
    "BWh": {"name": "Hot Desert", "heating_demand": "low", "cooling_demand": "very_high"},
    "BWk": {"name": "Cold Desert", "heating_demand": "moderate", "cooling_demand": "moderate"},
    "BSh": {"name": "Hot Semi-Arid", "heating_demand": "low", "cooling_demand": "high"},
    "BSk": {"name": "Cold Semi-Arid", "heating_demand": "moderate", "cooling_demand": "moderate"},
    "Csa": {"name": "Mediterranean Hot Summer", "heating_demand": "moderate", "cooling_demand": "moderate"},
    "Csb": {"name": "Mediterranean Warm Summer", "heating_demand": "moderate", "cooling_demand": "low"},
    "Cfa": {"name": "Humid Subtropical", "heating_demand": "moderate", "cooling_demand": "moderate"},
    "Cfb": {"name": "Oceanic", "heating_demand": "moderate", "cooling_demand": "low"},
    "Cfc": {"name": "Subpolar Oceanic", "heating_demand": "high", "cooling_demand": "none"},
    "Dfa": {"name": "Hot Summer Continental", "heating_demand": "high", "cooling_demand": "moderate"},
    "Dfb": {"name": "Warm Summer Continental", "heating_demand": "high", "cooling_demand": "low"},
    "Dfc": {"name": "Subarctic", "heating_demand": "very_high", "cooling_demand": "none"},
    "Dfd": {"name": "Extremely Cold Subarctic", "heating_demand": "extreme", "cooling_demand": "none"},
}


def get_location_data(country: str, city: str) -> Dict[str, Any]:
    """Get comprehensive location data for a city"""
    country_data = CITY_DATABASE.get(country, {})
    city_data = country_data.get(city)
    
    if not city_data:
        # Return default data if city not found
        return {
            "found": False,
            "country": country,
            "city": city,
            "message": f"City '{city}' not found in database. Using estimated data."
        }
    
    climate_zone = city_data.get("climate_zone", "Cfb")
    climate_info = CLIMATE_ZONES.get(climate_zone, CLIMATE_ZONES["Cfb"])
    
    return {
        "found": True,
        "country": country,
        "city": city,
        "coordinates": {
            "latitude": city_data["lat"],
            "longitude": city_data["lon"]
        },
        "climate": {
            "zone": climate_zone,
            "zone_name": climate_info["name"],
            "heating_demand": climate_info["heating_demand"],
            "cooling_demand": climate_info["cooling_demand"],
            "heating_degree_days": city_data["hdd_base"]
        }
    }


def get_regulations(country: str) -> Dict[str, Any]:
    """Get building regulations for a country"""
    regs = BUILDING_REGULATIONS.get(country, BUILDING_REGULATIONS["default"])
    return {
        "country": country,
        "regulation_name": regs["name"],
        "version": regs.get("current_version", "Unknown"),
        "requirements": regs.get("requirements", {}),
        "epc_required": regs.get("epc_required", False),
        "minimum_rental_epc": regs.get("minimum_rental_epc"),
        "future_changes": regs.get("future_changes"),
        "notes": regs.get("notes")
    }


def check_compliance(
    country: str,
    building_type: str,  # new_build or renovation
    u_values: Dict[str, float]
) -> Dict[str, Any]:
    """Check if building meets regulatory requirements"""
    regs = BUILDING_REGULATIONS.get(country, BUILDING_REGULATIONS["default"])
    requirements = regs.get("requirements", {}).get(building_type, {})
    
    if not requirements:
        return {
            "compliant": None,
            "message": f"No specific requirements for {building_type} in {country}"
        }
    
    results = []
    all_compliant = True
    
    for element, max_u in requirements.items():
        if element in u_values and max_u:
            actual = u_values[element]
            compliant = actual <= max_u
            if not compliant:
                all_compliant = False
            
            results.append({
                "element": element.replace("_u_max", "").replace("_", " ").title(),
                "required_max": max_u,
                "actual": actual,
                "compliant": compliant,
                "improvement_needed": round(actual - max_u, 2) if not compliant else 0
            })
    
    return {
        "country": country,
        "building_type": building_type,
        "regulation": regs["name"],
        "overall_compliant": all_compliant,
        "element_compliance": results,
        "recommendation": "Building meets requirements" if all_compliant else "Improvements needed to meet regulations"
    }


def get_climate_adjusted_targets(country: str, city: str) -> Dict[str, Any]:
    """Get climate-adjusted performance targets for a location"""
    location = get_location_data(country, city)
    
    if not location.get("found"):
        hdd = 2500  # Default
    else:
        hdd = location["climate"]["heating_degree_days"]
    
    # Adjust targets based on heating degree days
    if hdd > 4000:  # Cold climate
        targets = {
            "wall_u_target": 0.15,
            "roof_u_target": 0.10,
            "window_u_target": 0.80,
            "airtightness_target": 1.0,
            "heating_intensity_target": 50  # kWh/m²
        }
    elif hdd > 3000:  # Cool climate
        targets = {
            "wall_u_target": 0.20,
            "roof_u_target": 0.15,
            "window_u_target": 1.00,
            "airtightness_target": 3.0,
            "heating_intensity_target": 60
        }
    elif hdd > 2000:  # Moderate climate
        targets = {
            "wall_u_target": 0.25,
            "roof_u_target": 0.18,
            "window_u_target": 1.20,
            "airtightness_target": 5.0,
            "heating_intensity_target": 50
        }
    else:  # Mild climate
        targets = {
            "wall_u_target": 0.30,
            "roof_u_target": 0.20,
            "window_u_target": 1.40,
            "airtightness_target": 8.0,
            "heating_intensity_target": 40
        }
    
    return {
        "location": location if location.get("found") else {"country": country, "city": city},
        "heating_degree_days": hdd,
        "climate_category": "cold" if hdd > 4000 else "cool" if hdd > 3000 else "moderate" if hdd > 2000 else "mild",
        "recommended_targets": targets,
        "passive_house_suitable": hdd > 2000,
        "notes": "Targets adjusted for local climate conditions"
    }


def list_countries() -> List[Dict[str, Any]]:
    """List all supported countries with city counts"""
    return [
        {"code": country, "cities": list(cities.keys()), "city_count": len(cities)}
        for country, cities in CITY_DATABASE.items()
    ]


def list_cities(country: str) -> List[Dict[str, Any]]:
    """List all cities for a country"""
    country_data = CITY_DATABASE.get(country, {})
    return [
        {
            "name": city,
            "latitude": data["lat"],
            "longitude": data["lon"],
            "climate_zone": data["climate_zone"],
            "heating_degree_days": data["hdd_base"]
        }
        for city, data in country_data.items()
    ]

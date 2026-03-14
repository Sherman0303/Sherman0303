# Global Location Engine for RetrofitIQ
# Supports any country/city worldwide using Open-Meteo API and regional estimates

import httpx
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import math

# Regional cost indexes (relative to EUR baseline)
REGIONAL_COST_INDEXES = {
    # Western Europe (baseline)
    "western_europe": {"labor_factor": 1.0, "material_factor": 1.0, "currency": "EUR"},
    # Northern Europe
    "northern_europe": {"labor_factor": 1.3, "material_factor": 1.1, "currency": "EUR"},
    # Southern Europe
    "southern_europe": {"labor_factor": 0.7, "material_factor": 0.9, "currency": "EUR"},
    # Eastern Europe
    "eastern_europe": {"labor_factor": 0.45, "material_factor": 0.7, "currency": "EUR"},
    # UK & Ireland
    "british_isles": {"labor_factor": 1.1, "material_factor": 1.05, "currency": "GBP"},
    # North America
    "north_america": {"labor_factor": 1.2, "material_factor": 1.0, "currency": "USD"},
    # Australia/NZ
    "oceania": {"labor_factor": 1.3, "material_factor": 1.15, "currency": "AUD"},
    # East Asia (developed)
    "east_asia_developed": {"labor_factor": 1.1, "material_factor": 0.95, "currency": "USD"},
    # Southeast Asia
    "southeast_asia": {"labor_factor": 0.3, "material_factor": 0.6, "currency": "USD"},
    # South Asia
    "south_asia": {"labor_factor": 0.2, "material_factor": 0.5, "currency": "USD"},
    # Middle East
    "middle_east": {"labor_factor": 0.6, "material_factor": 0.85, "currency": "USD"},
    # South America
    "south_america": {"labor_factor": 0.4, "material_factor": 0.7, "currency": "USD"},
    # Africa
    "africa": {"labor_factor": 0.25, "material_factor": 0.6, "currency": "USD"},
    # Central Asia
    "central_asia": {"labor_factor": 0.3, "material_factor": 0.6, "currency": "USD"},
    # Default fallback
    "global_average": {"labor_factor": 0.6, "material_factor": 0.8, "currency": "USD"}
}

# Country to region mapping
COUNTRY_REGIONS = {
    # Western Europe
    "Germany": "western_europe", "France": "western_europe", "Netherlands": "western_europe",
    "Belgium": "western_europe", "Austria": "western_europe", "Switzerland": "western_europe",
    "Luxembourg": "western_europe",
    # Northern Europe
    "Sweden": "northern_europe", "Norway": "northern_europe", "Denmark": "northern_europe",
    "Finland": "northern_europe", "Iceland": "northern_europe",
    # Southern Europe
    "Spain": "southern_europe", "Italy": "southern_europe", "Portugal": "southern_europe",
    "Greece": "southern_europe", "Cyprus": "southern_europe", "Malta": "southern_europe",
    # Eastern Europe
    "Poland": "eastern_europe", "Czech Republic": "eastern_europe", "Czechia": "eastern_europe",
    "Slovakia": "eastern_europe", "Hungary": "eastern_europe", "Romania": "eastern_europe",
    "Bulgaria": "eastern_europe", "Slovenia": "eastern_europe", "Croatia": "eastern_europe",
    "Serbia": "eastern_europe", "Bosnia and Herzegovina": "eastern_europe",
    "North Macedonia": "eastern_europe", "Albania": "eastern_europe", "Montenegro": "eastern_europe",
    "Kosovo": "eastern_europe", "Moldova": "eastern_europe", "Ukraine": "eastern_europe",
    "Belarus": "eastern_europe", "Lithuania": "eastern_europe", "Latvia": "eastern_europe",
    "Estonia": "eastern_europe",
    # British Isles
    "United Kingdom": "british_isles", "UK": "british_isles", "Ireland": "british_isles",
    # North America
    "United States": "north_america", "USA": "north_america", "Canada": "north_america",
    "Mexico": "south_america",
    # Oceania
    "Australia": "oceania", "New Zealand": "oceania",
    # East Asia Developed
    "Japan": "east_asia_developed", "South Korea": "east_asia_developed",
    "Taiwan": "east_asia_developed", "Hong Kong": "east_asia_developed",
    "Singapore": "east_asia_developed",
    # Southeast Asia
    "Thailand": "southeast_asia", "Vietnam": "southeast_asia", "Philippines": "southeast_asia",
    "Indonesia": "southeast_asia", "Malaysia": "southeast_asia", "Myanmar": "southeast_asia",
    "Cambodia": "southeast_asia", "Laos": "southeast_asia",
    # South Asia
    "India": "south_asia", "Pakistan": "south_asia", "Bangladesh": "south_asia",
    "Sri Lanka": "south_asia", "Nepal": "south_asia",
    # Middle East
    "Saudi Arabia": "middle_east", "United Arab Emirates": "middle_east", "UAE": "middle_east",
    "Qatar": "middle_east", "Kuwait": "middle_east", "Bahrain": "middle_east",
    "Oman": "middle_east", "Israel": "middle_east", "Turkey": "middle_east",
    "Iran": "middle_east", "Iraq": "middle_east", "Jordan": "middle_east",
    "Lebanon": "middle_east", "Syria": "middle_east",
    # South America
    "Brazil": "south_america", "Argentina": "south_america", "Chile": "south_america",
    "Colombia": "south_america", "Peru": "south_america", "Venezuela": "south_america",
    "Ecuador": "south_america", "Bolivia": "south_america", "Paraguay": "south_america",
    "Uruguay": "south_america",
    # Africa
    "South Africa": "africa", "Egypt": "africa", "Morocco": "africa", "Algeria": "africa",
    "Tunisia": "africa", "Libya": "africa", "Nigeria": "africa", "Kenya": "africa",
    "Ghana": "africa", "Ethiopia": "africa", "Tanzania": "africa",
    # Central Asia
    "Russia": "central_asia", "Kazakhstan": "central_asia", "Uzbekistan": "central_asia",
    "Turkmenistan": "central_asia", "Kyrgyzstan": "central_asia", "Tajikistan": "central_asia",
    "Mongolia": "central_asia",
    # China (special case - varies by region)
    "China": "east_asia_developed",
}

# Energy prices by region (EUR/kWh equivalent)
REGIONAL_ENERGY_PRICES = {
    "western_europe": {"electricity": 0.35, "gas": 0.12, "oil": 0.14},
    "northern_europe": {"electricity": 0.25, "gas": 0.15, "oil": 0.16},
    "southern_europe": {"electricity": 0.28, "gas": 0.10, "oil": 0.12},
    "eastern_europe": {"electricity": 0.15, "gas": 0.06, "oil": 0.10},
    "british_isles": {"electricity": 0.34, "gas": 0.10, "oil": 0.12},
    "north_america": {"electricity": 0.15, "gas": 0.04, "oil": 0.08},
    "oceania": {"electricity": 0.25, "gas": 0.08, "oil": 0.12},
    "east_asia_developed": {"electricity": 0.22, "gas": 0.12, "oil": 0.14},
    "southeast_asia": {"electricity": 0.10, "gas": 0.08, "oil": 0.10},
    "south_asia": {"electricity": 0.08, "gas": 0.05, "oil": 0.08},
    "middle_east": {"electricity": 0.06, "gas": 0.03, "oil": 0.05},
    "south_america": {"electricity": 0.12, "gas": 0.06, "oil": 0.10},
    "africa": {"electricity": 0.12, "gas": 0.08, "oil": 0.12},
    "central_asia": {"electricity": 0.08, "gas": 0.04, "oil": 0.08},
    "global_average": {"electricity": 0.15, "gas": 0.08, "oil": 0.10}
}

# Building regulations by region (max U-values for renovation)
REGIONAL_REGULATIONS = {
    "western_europe": {
        "wall_u_max": 0.24, "roof_u_max": 0.20, "floor_u_max": 0.25, "window_u_max": 1.3,
        "epc_required": True, "renewable_mandate": True
    },
    "northern_europe": {
        "wall_u_max": 0.18, "roof_u_max": 0.12, "floor_u_max": 0.18, "window_u_max": 1.0,
        "epc_required": True, "renewable_mandate": True
    },
    "southern_europe": {
        "wall_u_max": 0.40, "roof_u_max": 0.32, "floor_u_max": 0.40, "window_u_max": 2.0,
        "epc_required": True, "renewable_mandate": False
    },
    "eastern_europe": {
        "wall_u_max": 0.30, "roof_u_max": 0.22, "floor_u_max": 0.30, "window_u_max": 1.5,
        "epc_required": True, "renewable_mandate": False
    },
    "british_isles": {
        "wall_u_max": 0.30, "roof_u_max": 0.16, "floor_u_max": 0.25, "window_u_max": 1.4,
        "epc_required": True, "renewable_mandate": False
    },
    "north_america": {
        "wall_u_max": 0.35, "roof_u_max": 0.20, "floor_u_max": 0.30, "window_u_max": 1.7,
        "epc_required": False, "renewable_mandate": False
    },
    "oceania": {
        "wall_u_max": 0.45, "roof_u_max": 0.25, "floor_u_max": 0.35, "window_u_max": 2.0,
        "epc_required": True, "renewable_mandate": False
    },
    "global_average": {
        "wall_u_max": 0.40, "roof_u_max": 0.25, "floor_u_max": 0.35, "window_u_max": 2.0,
        "epc_required": False, "renewable_mandate": False
    }
}


# Country name aliases for better geocoding matching
COUNTRY_ALIASES = {
    "UK": "United Kingdom",
    "USA": "United States",
    "UAE": "United Arab Emirates",
    "Czech Republic": "Czechia",
    "Czechia": "Czech Republic",
    "South Korea": "Korea",
    "North Korea": "Korea",
}

async def geocode_location(city: str, country: str) -> Dict[str, Any]:
    """Get coordinates for a city using Open-Meteo geocoding API"""
    # Normalize country name for matching
    country_normalized = country.strip()
    country_aliases = [country_normalized]
    
    # Add aliases for country name matching
    if country_normalized in COUNTRY_ALIASES:
        country_aliases.append(COUNTRY_ALIASES[country_normalized])
    # Reverse lookup
    for alias, full_name in COUNTRY_ALIASES.items():
        if full_name.lower() == country_normalized.lower():
            country_aliases.append(alias)
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # First try: search with city name and country combined
            search_query = f"{city}"
            response = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": search_query, "count": 10, "language": "en", "format": "json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                # Try to find matching country (check all aliases)
                for result in results:
                    result_country = result.get("country", "").lower()
                    for alias in country_aliases:
                        if alias.lower() == result_country or alias.lower() in result_country:
                            return {
                                "found": True,
                                "latitude": result["latitude"],
                                "longitude": result["longitude"],
                                "name": result.get("name"),
                                "country": result.get("country"),
                                "admin1": result.get("admin1"),  # State/region
                                "timezone": result.get("timezone"),
                                "population": result.get("population", 0)
                            }
                
                # Second try: search with "city, country" format
                search_query_full = f"{city}, {country}"
                response2 = await client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": search_query_full, "count": 5, "language": "en", "format": "json"}
                )
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    results2 = data2.get("results", [])
                    
                    if results2:
                        # Return first result from combined search
                        result = results2[0]
                        return {
                            "found": True,
                            "latitude": result["latitude"],
                            "longitude": result["longitude"],
                            "name": result.get("name"),
                            "country": result.get("country"),
                            "admin1": result.get("admin1"),
                            "timezone": result.get("timezone"),
                            "population": result.get("population", 0)
                        }
                
                # Fallback: Return first result from original search but flag it
                if results:
                    result = results[0]
                    return {
                        "found": True,
                        "latitude": result["latitude"],
                        "longitude": result["longitude"],
                        "name": result.get("name"),
                        "country": result.get("country"),
                        "admin1": result.get("admin1"),
                        "timezone": result.get("timezone"),
                        "population": result.get("population", 0),
                        "country_mismatch": True  # Flag that country might not match
                    }
    except Exception as e:
        print(f"Geocoding error: {e}")
    
    return {"found": False, "error": "Location not found"}


async def get_climate_data(latitude: float, longitude: float) -> Dict[str, Any]:
    """Get climate data from Open-Meteo API"""
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            # Get historical climate data
            response = await client.get(
                "https://archive-api.open-meteo.com/v1/archive",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "start_date": "2023-01-01",
                    "end_date": "2023-12-31",
                    "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min",
                    "timezone": "auto"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                daily = data.get("daily", {})
                temps = daily.get("temperature_2m_mean", [])
                
                if temps:
                    # Calculate heating and cooling degree days
                    base_temp_heating = 15.5  # Base temperature for HDD
                    base_temp_cooling = 18.0  # Base temperature for CDD
                    
                    hdd = sum(max(0, base_temp_heating - t) for t in temps if t is not None)
                    cdd = sum(max(0, t - base_temp_cooling) for t in temps if t is not None)
                    
                    avg_temp = sum(t for t in temps if t is not None) / len([t for t in temps if t is not None])
                    min_temps = daily.get("temperature_2m_min", [])
                    max_temps = daily.get("temperature_2m_max", [])
                    
                    design_temp = min(t for t in min_temps if t is not None) if min_temps else -5
                    summer_max = max(t for t in max_temps if t is not None) if max_temps else 30
                    
                    return {
                        "found": True,
                        "heating_degree_days": round(hdd),
                        "cooling_degree_days": round(cdd),
                        "average_temperature": round(avg_temp, 1),
                        "design_temperature_winter": round(design_temp),
                        "design_temperature_summer": round(summer_max),
                        "climate_zone": classify_climate(avg_temp, hdd, cdd)
                    }
    except Exception as e:
        print(f"Climate data error: {e}")
    
    # Return estimated values based on latitude
    return estimate_climate_from_latitude(latitude)


def classify_climate(avg_temp: float, hdd: float, cdd: float) -> Dict[str, str]:
    """Classify climate based on temperature and degree days"""
    if hdd > 4000:
        climate_type = "cold"
        heating_demand = "very_high"
        cooling_demand = "low"
    elif hdd > 3000:
        climate_type = "cool"
        heating_demand = "high"
        cooling_demand = "low"
    elif hdd > 2000:
        climate_type = "moderate"
        heating_demand = "moderate"
        cooling_demand = "low" if cdd < 500 else "moderate"
    elif hdd > 1000:
        climate_type = "mild"
        heating_demand = "low"
        cooling_demand = "moderate" if cdd > 500 else "low"
    else:
        climate_type = "warm"
        heating_demand = "very_low"
        cooling_demand = "high" if cdd > 1000 else "moderate"
    
    return {
        "type": climate_type,
        "heating_demand": heating_demand,
        "cooling_demand": cooling_demand
    }


def estimate_climate_from_latitude(latitude: float) -> Dict[str, Any]:
    """Estimate climate when API data unavailable"""
    abs_lat = abs(latitude)
    
    if abs_lat > 60:
        hdd, cdd = 5000, 50
        avg_temp, design_temp = -2, -25
    elif abs_lat > 50:
        hdd, cdd = 3500, 100
        avg_temp, design_temp = 8, -10
    elif abs_lat > 40:
        hdd, cdd = 2500, 400
        avg_temp, design_temp = 12, -5
    elif abs_lat > 30:
        hdd, cdd = 1500, 800
        avg_temp, design_temp = 18, 5
    elif abs_lat > 20:
        hdd, cdd = 500, 1500
        avg_temp, design_temp = 24, 15
    else:
        hdd, cdd = 100, 2500
        avg_temp, design_temp = 28, 20
    
    return {
        "found": True,
        "estimated": True,
        "heating_degree_days": hdd,
        "cooling_degree_days": cdd,
        "average_temperature": avg_temp,
        "design_temperature_winter": design_temp,
        "design_temperature_summer": avg_temp + 12,
        "climate_zone": classify_climate(avg_temp, hdd, cdd)
    }


def get_region_for_country(country: str) -> str:
    """Get economic region for a country"""
    return COUNTRY_REGIONS.get(country, "global_average")


def get_cost_factors(country: str) -> Dict[str, Any]:
    """Get construction cost factors for a country"""
    region = get_region_for_country(country)
    factors = REGIONAL_COST_INDEXES.get(region, REGIONAL_COST_INDEXES["global_average"])
    
    return {
        "region": region,
        "labor_factor": factors["labor_factor"],
        "material_factor": factors["material_factor"],
        "base_currency": factors["currency"],
        "base_labor_rate_eur": round(35 * factors["labor_factor"], 2),
        "material_adjustment": factors["material_factor"]
    }


def get_energy_prices(country: str) -> Dict[str, float]:
    """Get energy prices for a country"""
    region = get_region_for_country(country)
    return REGIONAL_ENERGY_PRICES.get(region, REGIONAL_ENERGY_PRICES["global_average"])


def get_regulations(country: str) -> Dict[str, Any]:
    """Get building regulations for a country"""
    region = get_region_for_country(country)
    regs = REGIONAL_REGULATIONS.get(region, REGIONAL_REGULATIONS["global_average"])
    
    return {
        "country": country,
        "region": region,
        "requirements": regs,
        "note": "Values are regional estimates. Check local building codes for exact requirements."
    }


async def get_global_location_data(country: str, city: str) -> Dict[str, Any]:
    """Get comprehensive location data for any city worldwide"""
    
    # Step 1: Geocode the location
    geo = await geocode_location(city, country)
    
    if not geo.get("found"):
        # Return estimated data based on country
        region = get_region_for_country(country)
        return {
            "status": "estimated",
            "message": f"Could not find exact location for {city}, {country}. Using regional estimates.",
            "location": {
                "country": country,
                "city": city,
                "coordinates": None
            },
            "climate": estimate_climate_from_latitude(45),  # Use moderate latitude
            "cost_factors": get_cost_factors(country),
            "energy_prices": get_energy_prices(country),
            "regulations": get_regulations(country)
        }
    
    # Step 2: Get climate data
    climate = await get_climate_data(geo["latitude"], geo["longitude"])
    
    # Step 3: Get economic data
    cost_factors = get_cost_factors(country)
    energy_prices = get_energy_prices(country)
    regulations = get_regulations(country)
    
    return {
        "status": "success",
        "location": {
            "country": geo.get("country", country),
            "city": geo.get("name", city),
            "region": geo.get("admin1"),
            "coordinates": {
                "latitude": geo["latitude"],
                "longitude": geo["longitude"]
            },
            "timezone": geo.get("timezone"),
            "population": geo.get("population")
        },
        "climate": climate,
        "cost_factors": cost_factors,
        "energy_prices": energy_prices,
        "regulations": regulations
    }


def calculate_climate_adjusted_targets(climate_data: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate performance targets based on climate"""
    hdd = climate_data.get("heating_degree_days", 2500)
    
    if hdd > 4000:  # Very cold
        targets = {
            "wall_u_target": 0.12,
            "roof_u_target": 0.08,
            "floor_u_target": 0.12,
            "window_u_target": 0.70,
            "airtightness_target": 1.0,
            "energy_target_kwh_m2": 40
        }
    elif hdd > 3000:  # Cold
        targets = {
            "wall_u_target": 0.15,
            "roof_u_target": 0.12,
            "floor_u_target": 0.15,
            "window_u_target": 0.80,
            "airtightness_target": 1.5,
            "energy_target_kwh_m2": 50
        }
    elif hdd > 2000:  # Moderate
        targets = {
            "wall_u_target": 0.20,
            "roof_u_target": 0.15,
            "floor_u_target": 0.18,
            "window_u_target": 1.00,
            "airtightness_target": 3.0,
            "energy_target_kwh_m2": 60
        }
    elif hdd > 1000:  # Mild
        targets = {
            "wall_u_target": 0.28,
            "roof_u_target": 0.20,
            "floor_u_target": 0.25,
            "window_u_target": 1.40,
            "airtightness_target": 5.0,
            "energy_target_kwh_m2": 50
        }
    else:  # Warm (focus on cooling)
        targets = {
            "wall_u_target": 0.35,
            "roof_u_target": 0.20,  # Still important for solar gain
            "floor_u_target": 0.35,
            "window_u_target": 1.80,
            "airtightness_target": 8.0,
            "energy_target_kwh_m2": 40,  # Cooling focused
            "shading_required": True
        }
    
    return {
        "heating_degree_days": hdd,
        "recommended_targets": targets,
        "passive_house_suitable": hdd > 1500
    }


# List of all countries worldwide for dropdown (ISO 3166-1)
ALL_WORLD_COUNTRIES = [
    "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Antigua and Barbuda", 
    "Argentina", "Armenia", "Australia", "Austria", "Azerbaijan", "Bahamas", "Bahrain", 
    "Bangladesh", "Barbados", "Belarus", "Belgium", "Belize", "Benin", "Bhutan", "Bolivia", 
    "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei", "Bulgaria", "Burkina Faso", 
    "Burundi", "Cambodia", "Cameroon", "Canada", "Cape Verde", "Central African Republic", 
    "Chad", "Chile", "China", "Colombia", "Comoros", "Congo", "Costa Rica", "Croatia", 
    "Cuba", "Cyprus", "Czech Republic", "Czechia", "Denmark", "Djibouti", "Dominica", 
    "Dominican Republic", "DR Congo", "East Timor", "Ecuador", "Egypt", "El Salvador", 
    "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Ethiopia", "Fiji", "Finland", 
    "France", "Gabon", "Gambia", "Georgia", "Germany", "Ghana", "Greece", "Grenada", 
    "Guatemala", "Guinea", "Guinea-Bissau", "Guyana", "Haiti", "Honduras", "Hong Kong", 
    "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq", "Ireland", "Israel", "Italy", 
    "Ivory Coast", "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya", "Kiribati", 
    "Kosovo", "Kuwait", "Kyrgyzstan", "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia", 
    "Libya", "Liechtenstein", "Lithuania", "Luxembourg", "Macau", "Madagascar", "Malawi", 
    "Malaysia", "Maldives", "Mali", "Malta", "Marshall Islands", "Mauritania", "Mauritius", 
    "Mexico", "Micronesia", "Moldova", "Monaco", "Mongolia", "Montenegro", "Morocco", 
    "Mozambique", "Myanmar", "Namibia", "Nauru", "Nepal", "Netherlands", "New Zealand", 
    "Nicaragua", "Niger", "Nigeria", "North Korea", "North Macedonia", "Norway", "Oman", 
    "Pakistan", "Palau", "Palestine", "Panama", "Papua New Guinea", "Paraguay", "Peru", 
    "Philippines", "Poland", "Portugal", "Puerto Rico", "Qatar", "Romania", "Russia", 
    "Rwanda", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", 
    "Samoa", "San Marino", "São Tomé and Príncipe", "Saudi Arabia", "Senegal", "Serbia", 
    "Seychelles", "Sierra Leone", "Singapore", "Slovakia", "Slovenia", "Solomon Islands", 
    "Somalia", "South Africa", "South Korea", "South Sudan", "Spain", "Sri Lanka", "Sudan", 
    "Suriname", "Sweden", "Switzerland", "Syria", "Taiwan", "Tajikistan", "Tanzania", 
    "Thailand", "Togo", "Tonga", "Trinidad and Tobago", "Tunisia", "Turkey", "Turkmenistan", 
    "Tuvalu", "UAE", "Uganda", "UK", "Ukraine", "United Arab Emirates", "United Kingdom", 
    "United States", "Uruguay", "USA", "Uzbekistan", "Vanuatu", "Vatican City", "Venezuela", 
    "Vietnam", "Yemen", "Zambia", "Zimbabwe"
]

# List of all supported countries (for dropdown)
def get_all_countries() -> List[str]:
    """Get comprehensive list of all countries worldwide"""
    # Combine predefined regional countries with complete world list
    all_countries = set(COUNTRY_REGIONS.keys())
    all_countries.update(ALL_WORLD_COUNTRIES)
    return sorted(list(all_countries))

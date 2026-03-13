# Retrofit Cost Intelligence Engine for RetrofitIQ
# Estimates retrofit costs based on location, labor costs, material costs, building size

from typing import Dict, Any, List, Optional
from pydantic import BaseModel

# Regional labor cost factors (EUR per hour as base)
REGIONAL_LABOR_COSTS = {
    # Europe
    "UK": {"base_rate": 35, "factor": 1.0, "currency": "GBP"},
    "Germany": {"base_rate": 40, "factor": 1.0, "currency": "EUR"},
    "France": {"base_rate": 35, "factor": 1.0, "currency": "EUR"},
    "Netherlands": {"base_rate": 38, "factor": 1.0, "currency": "EUR"},
    "Ireland": {"base_rate": 35, "factor": 1.0, "currency": "EUR"},
    "Belgium": {"base_rate": 36, "factor": 1.0, "currency": "EUR"},
    "Austria": {"base_rate": 38, "factor": 1.0, "currency": "EUR"},
    "Switzerland": {"base_rate": 55, "factor": 1.4, "currency": "CHF"},
    "Spain": {"base_rate": 25, "factor": 0.7, "currency": "EUR"},
    "Italy": {"base_rate": 28, "factor": 0.75, "currency": "EUR"},
    "Poland": {"base_rate": 18, "factor": 0.5, "currency": "PLN"},
    "Sweden": {"base_rate": 42, "factor": 1.1, "currency": "SEK"},
    "Norway": {"base_rate": 50, "factor": 1.3, "currency": "NOK"},
    "Denmark": {"base_rate": 45, "factor": 1.15, "currency": "DKK"},
    "Finland": {"base_rate": 40, "factor": 1.05, "currency": "EUR"},
    # North America
    "USA": {"base_rate": 45, "factor": 1.2, "currency": "USD"},
    "Canada": {"base_rate": 42, "factor": 1.1, "currency": "CAD"},
    # Asia Pacific
    "Australia": {"base_rate": 48, "factor": 1.25, "currency": "AUD"},
    "New Zealand": {"base_rate": 40, "factor": 1.0, "currency": "NZD"},
    "Japan": {"base_rate": 38, "factor": 1.0, "currency": "JPY"},
}

# City-level cost adjustments (multiplier on regional rates)
CITY_COST_FACTORS = {
    # UK
    "London": 1.35, "Manchester": 1.0, "Birmingham": 0.95, "Edinburgh": 1.05, "Glasgow": 1.0,
    # Germany
    "Berlin": 1.1, "Munich": 1.3, "Hamburg": 1.15, "Frankfurt": 1.25, "Cologne": 1.05,
    # France
    "Paris": 1.4, "Lyon": 1.1, "Marseille": 1.0, "Toulouse": 0.95, "Nice": 1.1,
    # Netherlands
    "Amsterdam": 1.25, "Rotterdam": 1.1, "The Hague": 1.15, "Utrecht": 1.1,
    # USA
    "New York": 1.5, "Los Angeles": 1.35, "Chicago": 1.2, "Houston": 1.0, "Phoenix": 0.95,
    # Default
    "default": 1.0
}

# Material costs database (EUR per unit)
MATERIAL_COSTS = {
    # Insulation (per m²)
    "mineral_wool_100mm": {"cost": 8, "unit": "m2", "labor_hours": 0.3},
    "mineral_wool_150mm": {"cost": 12, "unit": "m2", "labor_hours": 0.35},
    "mineral_wool_200mm": {"cost": 16, "unit": "m2", "labor_hours": 0.4},
    "pir_50mm": {"cost": 15, "unit": "m2", "labor_hours": 0.25},
    "pir_100mm": {"cost": 28, "unit": "m2", "labor_hours": 0.3},
    "pir_150mm": {"cost": 42, "unit": "m2", "labor_hours": 0.35},
    "eps_100mm": {"cost": 6, "unit": "m2", "labor_hours": 0.25},
    "eps_150mm": {"cost": 9, "unit": "m2", "labor_hours": 0.3},
    "wood_fibre_100mm": {"cost": 25, "unit": "m2", "labor_hours": 0.4},
    "wood_fibre_150mm": {"cost": 38, "unit": "m2", "labor_hours": 0.45},
    
    # Wall systems (per m²)
    "ewi_system_complete": {"cost": 65, "unit": "m2", "labor_hours": 1.5},
    "iwi_system_complete": {"cost": 55, "unit": "m2", "labor_hours": 1.8},
    "cavity_fill": {"cost": 15, "unit": "m2", "labor_hours": 0.1},
    
    # Windows (per m²)
    "double_glazing_pvc": {"cost": 350, "unit": "m2", "labor_hours": 2.5},
    "double_glazing_timber": {"cost": 450, "unit": "m2", "labor_hours": 3.0},
    "triple_glazing_pvc": {"cost": 500, "unit": "m2", "labor_hours": 2.5},
    "triple_glazing_timber": {"cost": 650, "unit": "m2", "labor_hours": 3.0},
    "triple_glazing_alu_timber": {"cost": 800, "unit": "m2", "labor_hours": 3.0},
    
    # Roof insulation (per m²)
    "loft_insulation_270mm": {"cost": 8, "unit": "m2", "labor_hours": 0.15},
    "loft_insulation_400mm": {"cost": 12, "unit": "m2", "labor_hours": 0.2},
    "rafter_insulation_150mm": {"cost": 35, "unit": "m2", "labor_hours": 0.8},
    "rafter_insulation_200mm": {"cost": 45, "unit": "m2", "labor_hours": 0.9},
    
    # Floor insulation (per m²)
    "suspended_floor_insulation": {"cost": 25, "unit": "m2", "labor_hours": 0.6},
    "solid_floor_insulation": {"cost": 45, "unit": "m2", "labor_hours": 1.2},
    
    # Heating systems (per unit)
    "ashp_8kw": {"cost": 6500, "unit": "unit", "labor_hours": 24},
    "ashp_12kw": {"cost": 8500, "unit": "unit", "labor_hours": 28},
    "ashp_16kw": {"cost": 11000, "unit": "unit", "labor_hours": 32},
    "gshp_8kw": {"cost": 12000, "unit": "unit", "labor_hours": 80},
    "gshp_12kw": {"cost": 16000, "unit": "unit", "labor_hours": 90},
    
    # Ventilation
    "mvhr_small": {"cost": 2500, "unit": "unit", "labor_hours": 20},
    "mvhr_medium": {"cost": 3500, "unit": "unit", "labor_hours": 24},
    "mvhr_large": {"cost": 5000, "unit": "unit", "labor_hours": 32},
    
    # Renewables
    "solar_pv_3kwp": {"cost": 4500, "unit": "unit", "labor_hours": 16},
    "solar_pv_4kwp": {"cost": 5500, "unit": "unit", "labor_hours": 16},
    "solar_pv_6kwp": {"cost": 7500, "unit": "unit", "labor_hours": 20},
    "battery_5kwh": {"cost": 3500, "unit": "unit", "labor_hours": 8},
    "battery_10kwh": {"cost": 6000, "unit": "unit", "labor_hours": 10},
    
    # Airtightness
    "airtight_membrane": {"cost": 3, "unit": "m2", "labor_hours": 0.2},
    "airtight_tape": {"cost": 0.5, "unit": "m", "labor_hours": 0.05},
    "service_penetration_seal": {"cost": 15, "unit": "unit", "labor_hours": 0.3},
}

# Retrofit package definitions
RETROFIT_PACKAGES = {
    "basic": {
        "name": "Basic Retrofit",
        "description": "Essential improvements for energy efficiency",
        "measures": [
            {"material": "loft_insulation_270mm", "area_factor": 0.5},  # 50% of floor area
            {"material": "cavity_fill", "area_factor": 0.8},  # 80% of wall area
            {"material": "airtight_membrane", "area_factor": 0.1},  # 10% for critical areas
        ],
        "energy_saving_percent": 25,
        "typical_payback_years": 5
    },
    "standard": {
        "name": "Standard Retrofit",
        "description": "Comprehensive fabric improvements",
        "measures": [
            {"material": "loft_insulation_400mm", "area_factor": 0.5},
            {"material": "ewi_system_complete", "area_factor": 0.8},
            {"material": "double_glazing_pvc", "area_factor": 0.15},
            {"material": "mvhr_small", "quantity": 1},
        ],
        "energy_saving_percent": 50,
        "typical_payback_years": 12
    },
    "deep": {
        "name": "Deep Retrofit",
        "description": "High-performance upgrade",
        "measures": [
            {"material": "rafter_insulation_200mm", "area_factor": 0.5},
            {"material": "ewi_system_complete", "area_factor": 0.8},
            {"material": "suspended_floor_insulation", "area_factor": 1.0},
            {"material": "triple_glazing_pvc", "area_factor": 0.15},
            {"material": "mvhr_medium", "quantity": 1},
            {"material": "ashp_8kw", "quantity": 1},
        ],
        "energy_saving_percent": 70,
        "typical_payback_years": 18
    },
    "passive": {
        "name": "Passive House Standard",
        "description": "Premium upgrade to Passive House level",
        "measures": [
            {"material": "rafter_insulation_200mm", "area_factor": 0.5},
            {"material": "ewi_system_complete", "area_factor": 0.8},
            {"material": "solid_floor_insulation", "area_factor": 1.0},
            {"material": "triple_glazing_alu_timber", "area_factor": 0.15},
            {"material": "mvhr_large", "quantity": 1},
            {"material": "ashp_12kw", "quantity": 1},
            {"material": "solar_pv_4kwp", "quantity": 1},
            {"material": "airtight_membrane", "area_factor": 1.2},
        ],
        "energy_saving_percent": 85,
        "typical_payback_years": 25
    }
}

# Energy prices by country (EUR/kWh equivalent)
ENERGY_PRICES = {
    "UK": {"electricity": 0.34, "gas": 0.10, "oil": 0.12},
    "Germany": {"electricity": 0.40, "gas": 0.12, "oil": 0.14},
    "France": {"electricity": 0.23, "gas": 0.10, "oil": 0.12},
    "Netherlands": {"electricity": 0.45, "gas": 0.18, "oil": 0.15},
    "Ireland": {"electricity": 0.38, "gas": 0.11, "oil": 0.13},
    "Spain": {"electricity": 0.30, "gas": 0.09, "oil": 0.11},
    "Italy": {"electricity": 0.32, "gas": 0.11, "oil": 0.12},
    "USA": {"electricity": 0.16, "gas": 0.05, "oil": 0.08},
    "default": {"electricity": 0.30, "gas": 0.10, "oil": 0.12}
}

# CO2 emission factors (kg CO2/kWh)
CO2_FACTORS = {
    "electricity": 0.233,
    "gas": 0.203,
    "oil": 0.265,
    "heat_pump": 0.08
}


def get_labor_rate(country: str, city: str = None) -> Dict[str, Any]:
    """Get labor rate for a specific location"""
    regional = REGIONAL_LABOR_COSTS.get(country, REGIONAL_LABOR_COSTS.get("UK"))
    city_factor = CITY_COST_FACTORS.get(city, CITY_COST_FACTORS.get("default"))
    
    adjusted_rate = regional["base_rate"] * regional["factor"] * city_factor
    
    return {
        "base_rate_eur": regional["base_rate"],
        "regional_factor": regional["factor"],
        "city_factor": city_factor,
        "adjusted_rate_eur": round(adjusted_rate, 2),
        "local_currency": regional["currency"]
    }


def calculate_measure_cost(
    material_id: str,
    floor_area_m2: float,
    wall_area_m2: float,
    window_area_m2: float,
    labor_rate_eur: float,
    area_factor: float = None,
    quantity: int = None
) -> Dict[str, Any]:
    """Calculate cost for a single retrofit measure"""
    if material_id not in MATERIAL_COSTS:
        return None
    
    material = MATERIAL_COSTS[material_id]
    
    # Determine quantity
    if quantity:
        total_quantity = quantity
    elif area_factor:
        if "floor" in material_id or "loft" in material_id:
            total_quantity = floor_area_m2 * area_factor
        elif "window" in material_id or "glazing" in material_id:
            total_quantity = window_area_m2 * area_factor
        else:
            total_quantity = wall_area_m2 * area_factor
    else:
        total_quantity = 1
    
    material_cost = material["cost"] * total_quantity
    labor_hours = material["labor_hours"] * total_quantity
    labor_cost = labor_hours * labor_rate_eur
    total_cost = material_cost + labor_cost
    
    return {
        "material_id": material_id,
        "quantity": round(total_quantity, 1),
        "unit": material["unit"],
        "material_cost_eur": round(material_cost, 2),
        "labor_hours": round(labor_hours, 1),
        "labor_cost_eur": round(labor_cost, 2),
        "total_cost_eur": round(total_cost, 2)
    }


def estimate_retrofit_costs(
    country: str,
    city: str,
    floor_area_m2: float,
    wall_area_m2: float = None,
    window_area_m2: float = None,
    package: str = "standard",
    current_energy_kwh: float = None,
    heating_fuel: str = "gas"
) -> Dict[str, Any]:
    """
    Estimate complete retrofit costs for a building.
    
    Args:
        country: Country code (e.g., "UK", "Germany")
        city: City name for local cost adjustment
        floor_area_m2: Total floor area
        wall_area_m2: External wall area (estimated if not provided)
        window_area_m2: Total window area (estimated if not provided)
        package: Retrofit package (basic, standard, deep, passive)
        current_energy_kwh: Current annual energy consumption
        heating_fuel: Current heating fuel (gas, oil, electricity)
    """
    # Estimate areas if not provided
    if wall_area_m2 is None:
        wall_area_m2 = floor_area_m2 * 0.8
    if window_area_m2 is None:
        window_area_m2 = floor_area_m2 * 0.15
    if current_energy_kwh is None:
        current_energy_kwh = floor_area_m2 * 150  # Assume 150 kWh/m²
    
    # Get labor rates
    labor_info = get_labor_rate(country, city)
    labor_rate = labor_info["adjusted_rate_eur"]
    
    # Get package definition
    pkg = RETROFIT_PACKAGES.get(package, RETROFIT_PACKAGES["standard"])
    
    # Calculate costs for each measure
    measure_costs = []
    total_material_cost = 0
    total_labor_cost = 0
    total_labor_hours = 0
    
    for measure in pkg["measures"]:
        cost = calculate_measure_cost(
            material_id=measure["material"],
            floor_area_m2=floor_area_m2,
            wall_area_m2=wall_area_m2,
            window_area_m2=window_area_m2,
            labor_rate_eur=labor_rate,
            area_factor=measure.get("area_factor"),
            quantity=measure.get("quantity")
        )
        if cost:
            measure_costs.append(cost)
            total_material_cost += cost["material_cost_eur"]
            total_labor_cost += cost["labor_cost_eur"]
            total_labor_hours += cost["labor_hours"]
    
    total_investment = total_material_cost + total_labor_cost
    
    # Calculate energy savings
    energy_prices = ENERGY_PRICES.get(country, ENERGY_PRICES["default"])
    energy_price = energy_prices.get(heating_fuel, 0.10)
    
    energy_saving_kwh = current_energy_kwh * (pkg["energy_saving_percent"] / 100)
    annual_cost_saving = energy_saving_kwh * energy_price
    
    # CO2 savings
    co2_factor = CO2_FACTORS.get(heating_fuel, 0.2)
    co2_saving_kg = energy_saving_kwh * co2_factor
    
    # Payback calculation
    payback_years = total_investment / annual_cost_saving if annual_cost_saving > 0 else 999
    
    # 25-year net present value (3% discount rate)
    discount_rate = 0.03
    npv_savings = sum(annual_cost_saving / ((1 + discount_rate) ** year) for year in range(1, 26))
    net_benefit = npv_savings - total_investment
    
    return {
        "location": {
            "country": country,
            "city": city,
            "labor_rate_eur_hr": labor_rate,
            "energy_price_eur_kwh": energy_price
        },
        "building": {
            "floor_area_m2": floor_area_m2,
            "wall_area_m2": wall_area_m2,
            "window_area_m2": window_area_m2
        },
        "package": {
            "id": package,
            "name": pkg["name"],
            "description": pkg["description"],
            "energy_saving_percent": pkg["energy_saving_percent"]
        },
        "cost_breakdown": {
            "measures": measure_costs,
            "total_material_cost_eur": round(total_material_cost, 2),
            "total_labor_cost_eur": round(total_labor_cost, 2),
            "total_labor_hours": round(total_labor_hours, 1),
            "total_investment_eur": round(total_investment, 2),
            "cost_per_m2_eur": round(total_investment / floor_area_m2, 2)
        },
        "energy_analysis": {
            "current_energy_kwh": round(current_energy_kwh),
            "energy_saving_kwh": round(energy_saving_kwh),
            "energy_after_kwh": round(current_energy_kwh - energy_saving_kwh),
            "annual_cost_saving_eur": round(annual_cost_saving, 2)
        },
        "environmental_impact": {
            "co2_saving_kg_year": round(co2_saving_kg),
            "co2_saving_tonnes_25yr": round(co2_saving_kg * 25 / 1000, 1),
            "trees_equivalent": round(co2_saving_kg / 22)  # ~22kg CO2 per tree per year
        },
        "financial_analysis": {
            "simple_payback_years": round(payback_years, 1),
            "npv_25yr_eur": round(net_benefit, 2),
            "return_on_investment_percent": round((npv_savings / total_investment - 1) * 100, 1) if total_investment > 0 else 0
        }
    }


def compare_retrofit_packages(
    country: str,
    city: str,
    floor_area_m2: float,
    wall_area_m2: float = None,
    window_area_m2: float = None,
    current_energy_kwh: float = None,
    heating_fuel: str = "gas"
) -> Dict[str, Any]:
    """Compare all retrofit packages for a building"""
    
    comparisons = []
    
    for package_id in ["basic", "standard", "deep", "passive"]:
        estimate = estimate_retrofit_costs(
            country=country,
            city=city,
            floor_area_m2=floor_area_m2,
            wall_area_m2=wall_area_m2,
            window_area_m2=window_area_m2,
            package=package_id,
            current_energy_kwh=current_energy_kwh,
            heating_fuel=heating_fuel
        )
        
        comparisons.append({
            "package": estimate["package"],
            "total_investment_eur": estimate["cost_breakdown"]["total_investment_eur"],
            "annual_saving_eur": estimate["energy_analysis"]["annual_cost_saving_eur"],
            "payback_years": estimate["financial_analysis"]["simple_payback_years"],
            "co2_saving_kg": estimate["environmental_impact"]["co2_saving_kg_year"],
            "npv_25yr_eur": estimate["financial_analysis"]["npv_25yr_eur"]
        })
    
    # Find best value (highest NPV)
    best_value = max(comparisons, key=lambda x: x["npv_25yr_eur"])
    
    return {
        "building": {
            "floor_area_m2": floor_area_m2,
            "location": f"{city}, {country}"
        },
        "comparisons": comparisons,
        "recommendation": {
            "best_value": best_value["package"]["name"],
            "reason": f"Highest 25-year net benefit of €{best_value['npv_25yr_eur']:,.0f}"
        }
    }


def get_material_prices(category: str = None) -> Dict[str, Any]:
    """Get material prices, optionally filtered by category"""
    
    categories = {
        "insulation": ["mineral_wool", "pir", "eps", "wood_fibre"],
        "walls": ["ewi", "iwi", "cavity"],
        "windows": ["glazing"],
        "roof": ["loft", "rafter"],
        "floor": ["floor_insulation"],
        "heating": ["ashp", "gshp"],
        "ventilation": ["mvhr"],
        "renewables": ["solar", "battery"],
        "airtightness": ["airtight", "seal"]
    }
    
    if category and category in categories:
        keywords = categories[category]
        filtered = {
            k: v for k, v in MATERIAL_COSTS.items()
            if any(kw in k for kw in keywords)
        }
        return filtered
    
    return MATERIAL_COSTS

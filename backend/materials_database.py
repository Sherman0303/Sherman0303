# Building Materials Database
# Comprehensive database of building materials with thermal and environmental properties

INSULATION_MATERIALS = {
    "mineral_wool": {
        "name": "Mineral Wool",
        "category": "insulation",
        "thermal_conductivity": 0.035,  # W/(m·K)
        "density": 30,  # kg/m³
        "vapour_resistance_factor": 1,  # μ
        "embodied_carbon": 1.28,  # kg CO₂/kg
        "cost_per_m3": 85,  # EUR
        "fire_rating": "A1",
        "description": "Non-combustible insulation, excellent acoustic properties"
    },
    "mineral_wool_high_density": {
        "name": "Mineral Wool (High Density)",
        "category": "insulation",
        "thermal_conductivity": 0.038,
        "density": 100,
        "vapour_resistance_factor": 1,
        "embodied_carbon": 1.35,
        "cost_per_m3": 120,
        "fire_rating": "A1",
        "description": "High density mineral wool for external wall insulation"
    },
    "pir_board": {
        "name": "PIR Board",
        "category": "insulation",
        "thermal_conductivity": 0.022,
        "density": 32,
        "vapour_resistance_factor": 50,
        "embodied_carbon": 4.26,
        "cost_per_m3": 180,
        "fire_rating": "B-s1,d0",
        "description": "High performance rigid insulation board"
    },
    "pur_board": {
        "name": "PUR Board",
        "category": "insulation",
        "thermal_conductivity": 0.025,
        "density": 35,
        "vapour_resistance_factor": 30,
        "embodied_carbon": 4.50,
        "cost_per_m3": 165,
        "fire_rating": "B-s2,d0",
        "description": "Polyurethane rigid insulation"
    },
    "eps": {
        "name": "EPS (Expanded Polystyrene)",
        "category": "insulation",
        "thermal_conductivity": 0.038,
        "density": 20,
        "vapour_resistance_factor": 30,
        "embodied_carbon": 3.29,
        "cost_per_m3": 65,
        "fire_rating": "E",
        "description": "Cost-effective lightweight insulation"
    },
    "eps_graphite": {
        "name": "EPS Graphite (Grey)",
        "category": "insulation",
        "thermal_conductivity": 0.031,
        "density": 15,
        "vapour_resistance_factor": 30,
        "embodied_carbon": 3.45,
        "cost_per_m3": 95,
        "fire_rating": "E",
        "description": "Enhanced EPS with graphite particles"
    },
    "xps": {
        "name": "XPS (Extruded Polystyrene)",
        "category": "insulation",
        "thermal_conductivity": 0.034,
        "density": 35,
        "vapour_resistance_factor": 150,
        "embodied_carbon": 3.45,
        "cost_per_m3": 145,
        "fire_rating": "E",
        "description": "Moisture resistant, suitable for below ground"
    },
    "wood_fibre": {
        "name": "Wood Fibre Board",
        "category": "insulation",
        "thermal_conductivity": 0.038,
        "density": 160,
        "vapour_resistance_factor": 5,
        "embodied_carbon": 0.45,
        "cost_per_m3": 220,
        "fire_rating": "E",
        "description": "Natural, breathable insulation with thermal mass"
    },
    "cellulose": {
        "name": "Cellulose (Blown)",
        "category": "insulation",
        "thermal_conductivity": 0.040,
        "density": 45,
        "vapour_resistance_factor": 2,
        "embodied_carbon": 0.35,
        "cost_per_m3": 55,
        "fire_rating": "E",
        "description": "Recycled paper insulation, low embodied carbon"
    },
    "sheep_wool": {
        "name": "Sheep Wool",
        "category": "insulation",
        "thermal_conductivity": 0.039,
        "density": 25,
        "vapour_resistance_factor": 2,
        "embodied_carbon": 0.18,
        "cost_per_m3": 280,
        "fire_rating": "E",
        "description": "Natural, moisture regulating insulation"
    },
    "hemp_fibre": {
        "name": "Hemp Fibre",
        "category": "insulation",
        "thermal_conductivity": 0.040,
        "density": 35,
        "vapour_resistance_factor": 1,
        "embodied_carbon": 0.28,
        "cost_per_m3": 195,
        "fire_rating": "E",
        "description": "Natural hemp-based insulation"
    },
    "phenolic_foam": {
        "name": "Phenolic Foam",
        "category": "insulation",
        "thermal_conductivity": 0.020,
        "density": 35,
        "vapour_resistance_factor": 50,
        "embodied_carbon": 3.80,
        "cost_per_m3": 250,
        "fire_rating": "B-s1,d0",
        "description": "Highest performance rigid insulation"
    },
    "aerogel": {
        "name": "Aerogel Blanket",
        "category": "insulation",
        "thermal_conductivity": 0.015,
        "density": 150,
        "vapour_resistance_factor": 5,
        "embodied_carbon": 8.50,
        "cost_per_m3": 4500,
        "fire_rating": "A2",
        "description": "Ultra-thin high-performance insulation"
    }
}

WALL_MATERIALS = {
    "brick_common": {
        "name": "Common Brick",
        "category": "masonry",
        "thermal_conductivity": 0.77,
        "density": 1750,
        "vapour_resistance_factor": 10,
        "embodied_carbon": 0.22,
        "description": "Standard clay brick"
    },
    "brick_engineering": {
        "name": "Engineering Brick",
        "category": "masonry",
        "thermal_conductivity": 1.15,
        "density": 2100,
        "vapour_resistance_factor": 50,
        "embodied_carbon": 0.25,
        "description": "Dense engineering brick"
    },
    "concrete_dense": {
        "name": "Dense Concrete",
        "category": "masonry",
        "thermal_conductivity": 1.75,
        "density": 2300,
        "vapour_resistance_factor": 100,
        "embodied_carbon": 0.13,
        "description": "Standard dense concrete"
    },
    "concrete_lightweight": {
        "name": "Lightweight Concrete Block",
        "category": "masonry",
        "thermal_conductivity": 0.38,
        "density": 1100,
        "vapour_resistance_factor": 10,
        "embodied_carbon": 0.12,
        "description": "Aerated concrete block"
    },
    "aac_block": {
        "name": "AAC Block (Autoclaved Aerated Concrete)",
        "category": "masonry",
        "thermal_conductivity": 0.16,
        "density": 500,
        "vapour_resistance_factor": 5,
        "embodied_carbon": 0.35,
        "description": "Lightweight aerated concrete block"
    },
    "stone_granite": {
        "name": "Granite",
        "category": "masonry",
        "thermal_conductivity": 2.80,
        "density": 2600,
        "vapour_resistance_factor": 10000,
        "embodied_carbon": 0.70,
        "description": "Natural granite stone"
    },
    "stone_limestone": {
        "name": "Limestone",
        "category": "masonry",
        "thermal_conductivity": 1.50,
        "density": 2180,
        "vapour_resistance_factor": 30,
        "embodied_carbon": 0.09,
        "description": "Natural limestone"
    },
    "stone_sandstone": {
        "name": "Sandstone",
        "category": "masonry",
        "thermal_conductivity": 1.80,
        "density": 2200,
        "vapour_resistance_factor": 20,
        "embodied_carbon": 0.06,
        "description": "Natural sandstone"
    },
    "timber_softwood": {
        "name": "Softwood Timber",
        "category": "timber",
        "thermal_conductivity": 0.13,
        "density": 500,
        "vapour_resistance_factor": 50,
        "embodied_carbon": -1.03,
        "description": "Pine/Spruce timber (carbon negative)"
    },
    "timber_hardwood": {
        "name": "Hardwood Timber",
        "category": "timber",
        "thermal_conductivity": 0.18,
        "density": 700,
        "vapour_resistance_factor": 50,
        "embodied_carbon": -0.90,
        "description": "Oak/Ash timber (carbon negative)"
    },
    "osb": {
        "name": "OSB (Oriented Strand Board)",
        "category": "timber",
        "thermal_conductivity": 0.13,
        "density": 650,
        "vapour_resistance_factor": 50,
        "embodied_carbon": 0.45,
        "description": "Engineered wood board"
    },
    "plywood": {
        "name": "Plywood",
        "category": "timber",
        "thermal_conductivity": 0.15,
        "density": 600,
        "vapour_resistance_factor": 150,
        "embodied_carbon": 0.68,
        "description": "Laminated wood board"
    },
    "plasterboard": {
        "name": "Plasterboard (Gypsum)",
        "category": "board",
        "thermal_conductivity": 0.21,
        "density": 900,
        "vapour_resistance_factor": 8,
        "embodied_carbon": 0.39,
        "description": "Standard gypsum plasterboard"
    },
    "cement_board": {
        "name": "Cement Board",
        "category": "board",
        "thermal_conductivity": 0.25,
        "density": 1100,
        "vapour_resistance_factor": 50,
        "embodied_carbon": 0.58,
        "description": "Fibre cement board"
    },
    "render_lime": {
        "name": "Lime Render",
        "category": "finish",
        "thermal_conductivity": 0.80,
        "density": 1600,
        "vapour_resistance_factor": 10,
        "embodied_carbon": 0.12,
        "description": "Traditional breathable render"
    },
    "render_cement": {
        "name": "Cement Render",
        "category": "finish",
        "thermal_conductivity": 1.00,
        "density": 1900,
        "vapour_resistance_factor": 20,
        "embodied_carbon": 0.18,
        "description": "Sand/cement render"
    },
    "plaster_gypsum": {
        "name": "Gypsum Plaster",
        "category": "finish",
        "thermal_conductivity": 0.50,
        "density": 1300,
        "vapour_resistance_factor": 10,
        "embodied_carbon": 0.12,
        "description": "Internal gypsum plaster"
    },
    "air_gap_unventilated": {
        "name": "Unventilated Air Gap",
        "category": "air",
        "thermal_conductivity": 0.18,
        "density": 1,
        "vapour_resistance_factor": 1,
        "embodied_carbon": 0,
        "description": "Still air cavity (25mm+)"
    },
    "air_gap_ventilated": {
        "name": "Ventilated Air Gap",
        "category": "air",
        "thermal_conductivity": 0.55,
        "density": 1,
        "vapour_resistance_factor": 1,
        "embodied_carbon": 0,
        "description": "Ventilated cavity"
    }
}

WINDOW_MATERIALS = {
    "single_glazing": {
        "name": "Single Glazing",
        "category": "glazing",
        "u_value": 5.8,
        "g_value": 0.85,
        "embodied_carbon": 15.0,
        "cost_per_m2": 50,
        "description": "Single pane glass"
    },
    "double_glazing_air": {
        "name": "Double Glazing (Air filled)",
        "category": "glazing",
        "u_value": 2.8,
        "g_value": 0.76,
        "embodied_carbon": 35.0,
        "cost_per_m2": 120,
        "description": "Standard double glazing with air"
    },
    "double_glazing_argon": {
        "name": "Double Glazing (Argon filled)",
        "category": "glazing",
        "u_value": 1.4,
        "g_value": 0.63,
        "embodied_carbon": 38.0,
        "cost_per_m2": 180,
        "description": "Low-E double glazing with argon"
    },
    "triple_glazing_argon": {
        "name": "Triple Glazing (Argon filled)",
        "category": "glazing",
        "u_value": 0.8,
        "g_value": 0.50,
        "embodied_carbon": 55.0,
        "cost_per_m2": 350,
        "description": "Triple glazing with dual Low-E coatings"
    },
    "triple_glazing_krypton": {
        "name": "Triple Glazing (Krypton filled)",
        "category": "glazing",
        "u_value": 0.5,
        "g_value": 0.48,
        "embodied_carbon": 65.0,
        "cost_per_m2": 550,
        "description": "Premium triple glazing with krypton"
    },
    "frame_upvc": {
        "name": "uPVC Frame",
        "category": "frame",
        "u_value_addition": 0.1,
        "embodied_carbon": 6.50,
        "cost_factor": 1.0,
        "description": "Standard uPVC window frame"
    },
    "frame_aluminium": {
        "name": "Aluminium Frame (Non-thermal break)",
        "category": "frame",
        "u_value_addition": 0.8,
        "embodied_carbon": 14.0,
        "cost_factor": 1.3,
        "description": "Aluminium frame without thermal break"
    },
    "frame_aluminium_tb": {
        "name": "Aluminium Frame (Thermal break)",
        "category": "frame",
        "u_value_addition": 0.3,
        "embodied_carbon": 15.0,
        "cost_factor": 1.5,
        "description": "Aluminium frame with thermal break"
    },
    "frame_timber": {
        "name": "Timber Frame",
        "category": "frame",
        "u_value_addition": 0.2,
        "embodied_carbon": 0.45,
        "cost_factor": 1.4,
        "description": "Softwood timber frame"
    },
    "frame_timber_aluminium": {
        "name": "Timber-Aluminium Composite",
        "category": "frame",
        "u_value_addition": 0.2,
        "embodied_carbon": 3.5,
        "cost_factor": 2.0,
        "description": "Timber inside, aluminium outside"
    },
    "frame_fibreglass": {
        "name": "Fibreglass Frame",
        "category": "frame",
        "u_value_addition": 0.15,
        "embodied_carbon": 4.2,
        "cost_factor": 1.6,
        "description": "Insulated fibreglass frame"
    }
}

AIRTIGHTNESS_PRODUCTS = {
    "vapour_control_layer": {
        "name": "Vapour Control Layer (VCL)",
        "category": "membrane",
        "sd_value": 50,  # metres
        "embodied_carbon": 2.5,
        "cost_per_m2": 3.50,
        "description": "Polyethylene vapour barrier"
    },
    "intelligent_membrane": {
        "name": "Intelligent Membrane",
        "category": "membrane",
        "sd_value_range": [0.25, 10],
        "embodied_carbon": 3.2,
        "cost_per_m2": 8.50,
        "description": "Variable permeability membrane"
    },
    "airtight_tape": {
        "name": "Airtight Tape",
        "category": "tape",
        "sd_value": 100,
        "embodied_carbon": 3.8,
        "cost_per_roll": 25,
        "description": "Acrylic airtight tape for joints"
    },
    "compriband": {
        "name": "Compriband Tape",
        "category": "tape",
        "sd_value": 0.1,
        "embodied_carbon": 2.1,
        "cost_per_roll": 35,
        "description": "Pre-compressed expanding foam tape"
    },
    "epdm_gasket": {
        "name": "EPDM Gasket",
        "category": "seal",
        "embodied_carbon": 2.8,
        "cost_per_metre": 4.50,
        "description": "Rubber gasket for penetrations"
    },
    "grommets": {
        "name": "Service Grommets",
        "category": "seal",
        "embodied_carbon": 0.8,
        "cost_per_unit": 12,
        "description": "Pre-formed grommets for cables/pipes"
    }
}

RENDER_SYSTEMS = {
    "acrylic_render": {
        "name": "Acrylic Render System",
        "category": "ewi_finish",
        "thermal_conductivity": 0.70,
        "embodied_carbon": 1.85,
        "cost_per_m2": 35,
        "lifespan_years": 25,
        "description": "Flexible acrylic-based render"
    },
    "silicone_render": {
        "name": "Silicone Render System",
        "category": "ewi_finish",
        "thermal_conductivity": 0.70,
        "embodied_carbon": 2.10,
        "cost_per_m2": 45,
        "lifespan_years": 30,
        "description": "Self-cleaning silicone render"
    },
    "mineral_render": {
        "name": "Mineral Render System",
        "category": "ewi_finish",
        "thermal_conductivity": 0.80,
        "embodied_carbon": 0.45,
        "cost_per_m2": 28,
        "lifespan_years": 35,
        "description": "Breathable mineral render"
    },
    "brick_slip": {
        "name": "Brick Slip System",
        "category": "ewi_finish",
        "thermal_conductivity": 0.77,
        "embodied_carbon": 0.28,
        "cost_per_m2": 85,
        "lifespan_years": 50,
        "description": "Thin brick finish on EWI"
    }
}

# Regional cost factors for different countries
REGIONAL_COST_FACTORS = {
    "GB": {"labour": 1.0, "materials": 1.0, "currency": "GBP"},
    "DE": {"labour": 1.15, "materials": 0.95, "currency": "EUR"},
    "FR": {"labour": 1.10, "materials": 1.0, "currency": "EUR"},
    "ES": {"labour": 0.75, "materials": 0.90, "currency": "EUR"},
    "IT": {"labour": 0.85, "materials": 0.95, "currency": "EUR"},
    "NL": {"labour": 1.20, "materials": 1.05, "currency": "EUR"},
    "BE": {"labour": 1.15, "materials": 1.0, "currency": "EUR"},
    "AT": {"labour": 1.25, "materials": 1.0, "currency": "EUR"},
    "CH": {"labour": 1.80, "materials": 1.40, "currency": "CHF"},
    "SE": {"labour": 1.35, "materials": 1.10, "currency": "SEK"},
    "NO": {"labour": 1.50, "materials": 1.25, "currency": "NOK"},
    "DK": {"labour": 1.40, "materials": 1.15, "currency": "DKK"},
    "FI": {"labour": 1.25, "materials": 1.10, "currency": "EUR"},
    "PL": {"labour": 0.45, "materials": 0.80, "currency": "PLN"},
    "IE": {"labour": 1.10, "materials": 1.05, "currency": "EUR"},
    "US": {"labour": 1.05, "materials": 0.90, "currency": "USD"},
    "CA": {"labour": 1.00, "materials": 0.95, "currency": "CAD"},
    "AU": {"labour": 1.15, "materials": 1.10, "currency": "AUD"},
    "NZ": {"labour": 1.00, "materials": 1.05, "currency": "NZD"},
    "JP": {"labour": 1.10, "materials": 1.20, "currency": "JPY"}
}

# Retrofit benchmark database - real project case studies
RETROFIT_BENCHMARKS = [
    {
        "id": "case_001",
        "title": "Victorian Terrace - Deep Retrofit",
        "location": "London, UK",
        "building_type": "residential",
        "year_built": 1890,
        "floor_area_m2": 120,
        "retrofit_type": "deep",
        "measures": ["EWI 150mm mineral wool", "Triple glazing", "MVHR", "Roof insulation 300mm"],
        "before_energy_kwh_m2": 285,
        "after_energy_kwh_m2": 45,
        "total_cost_eur": 78000,
        "cost_per_m2_eur": 650,
        "payback_years": 12,
        "co2_reduction_percent": 84,
        "airtightness_before": 12,
        "airtightness_after": 1.5,
        "completion_year": 2023
    },
    {
        "id": "case_002",
        "title": "1960s Semi-Detached - EnerPHit",
        "location": "Munich, Germany",
        "building_type": "residential",
        "year_built": 1965,
        "floor_area_m2": 180,
        "retrofit_type": "passive",
        "measures": ["EWI 200mm PIR", "Triple glazing certified", "MVHR 90%", "Basement insulation"],
        "before_energy_kwh_m2": 195,
        "after_energy_kwh_m2": 22,
        "total_cost_eur": 145000,
        "cost_per_m2_eur": 805,
        "payback_years": 18,
        "co2_reduction_percent": 89,
        "airtightness_before": 8,
        "airtightness_after": 0.5,
        "completion_year": 2022
    },
    {
        "id": "case_003",
        "title": "Post-War Flat - Standard Retrofit",
        "location": "Warsaw, Poland",
        "building_type": "residential",
        "year_built": 1955,
        "floor_area_m2": 65,
        "retrofit_type": "standard",
        "measures": ["EWI 100mm EPS", "Double glazing Low-E", "Mechanical ventilation"],
        "before_energy_kwh_m2": 220,
        "after_energy_kwh_m2": 85,
        "total_cost_eur": 18500,
        "cost_per_m2_eur": 285,
        "payback_years": 8,
        "co2_reduction_percent": 61,
        "airtightness_before": 15,
        "airtightness_after": 5,
        "completion_year": 2023
    },
    {
        "id": "case_004",
        "title": "Georgian Townhouse - Heritage Retrofit",
        "location": "Dublin, Ireland",
        "building_type": "residential",
        "year_built": 1820,
        "floor_area_m2": 250,
        "retrofit_type": "deep",
        "measures": ["IWI 80mm wood fibre", "Secondary glazing", "MVHR", "Breathable roof insulation"],
        "before_energy_kwh_m2": 310,
        "after_energy_kwh_m2": 75,
        "total_cost_eur": 125000,
        "cost_per_m2_eur": 500,
        "payback_years": 15,
        "co2_reduction_percent": 76,
        "airtightness_before": 18,
        "airtightness_after": 3,
        "completion_year": 2024
    },
    {
        "id": "case_005",
        "title": "1970s Office Building - Commercial Retrofit",
        "location": "Amsterdam, Netherlands",
        "building_type": "commercial",
        "year_built": 1975,
        "floor_area_m2": 2500,
        "retrofit_type": "deep",
        "measures": ["Overcladding system", "Triple glazing curtain wall", "VRF HVAC", "LED lighting"],
        "before_energy_kwh_m2": 180,
        "after_energy_kwh_m2": 55,
        "total_cost_eur": 1850000,
        "cost_per_m2_eur": 740,
        "payback_years": 14,
        "co2_reduction_percent": 69,
        "airtightness_before": 6,
        "airtightness_after": 1.2,
        "completion_year": 2023
    }
]


def get_all_materials():
    """Return all materials categorized"""
    return {
        "insulation": INSULATION_MATERIALS,
        "wall_materials": WALL_MATERIALS,
        "windows": WINDOW_MATERIALS,
        "airtightness": AIRTIGHTNESS_PRODUCTS,
        "render_systems": RENDER_SYSTEMS
    }


def get_material_by_id(category: str, material_id: str):
    """Get specific material by category and ID"""
    categories = {
        "insulation": INSULATION_MATERIALS,
        "wall_materials": WALL_MATERIALS,
        "windows": WINDOW_MATERIALS,
        "airtightness": AIRTIGHTNESS_PRODUCTS,
        "render_systems": RENDER_SYSTEMS
    }
    return categories.get(category, {}).get(material_id)


def calculate_embodied_carbon(materials_list: list) -> dict:
    """Calculate total embodied carbon for a list of materials"""
    total_carbon = 0
    breakdown = []
    
    for item in materials_list:
        material_id = item.get("material_id")
        category = item.get("category")
        quantity = item.get("quantity", 0)
        
        material = get_material_by_id(category, material_id)
        if material:
            carbon = material.get("embodied_carbon", 0) * quantity
            total_carbon += carbon
            breakdown.append({
                "material": material.get("name"),
                "quantity": quantity,
                "embodied_carbon_per_unit": material.get("embodied_carbon"),
                "total_carbon_kg": round(carbon, 2)
            })
    
    return {
        "total_embodied_carbon_kg": round(total_carbon, 2),
        "breakdown": breakdown
    }


def get_regional_cost(base_cost: float, country_code: str) -> dict:
    """Adjust cost based on regional factors"""
    factors = REGIONAL_COST_FACTORS.get(country_code, REGIONAL_COST_FACTORS["GB"])
    adjusted_cost = base_cost * factors["labour"] * factors["materials"]
    return {
        "base_cost_eur": base_cost,
        "adjusted_cost": round(adjusted_cost, 2),
        "currency": factors["currency"],
        "labour_factor": factors["labour"],
        "materials_factor": factors["materials"]
    }

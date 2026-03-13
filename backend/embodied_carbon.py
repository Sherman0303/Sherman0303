# Embodied Carbon Calculator for RetrofitIQ
# Calculates embodied carbon impact of retrofit materials

from typing import Dict, Any, List, Optional

# Embodied carbon database (kg CO2e per unit)
EMBODIED_CARBON_DB = {
    # Insulation Materials (kg CO2e/m³)
    "insulation": {
        "mineral_wool": {
            "name": "Mineral Wool",
            "carbon_kg_m3": 16,
            "recyclable": True,
            "renewable": False,
            "typical_lifespan": 50
        },
        "glass_wool": {
            "name": "Glass Wool",
            "carbon_kg_m3": 18,
            "recyclable": True,
            "renewable": False,
            "typical_lifespan": 50
        },
        "eps": {
            "name": "Expanded Polystyrene (EPS)",
            "carbon_kg_m3": 95,
            "recyclable": True,
            "renewable": False,
            "typical_lifespan": 50
        },
        "xps": {
            "name": "Extruded Polystyrene (XPS)",
            "carbon_kg_m3": 150,
            "recyclable": True,
            "renewable": False,
            "typical_lifespan": 50
        },
        "pir": {
            "name": "PIR/PUR Foam",
            "carbon_kg_m3": 120,
            "recyclable": False,
            "renewable": False,
            "typical_lifespan": 50
        },
        "phenolic": {
            "name": "Phenolic Foam",
            "carbon_kg_m3": 140,
            "recyclable": False,
            "renewable": False,
            "typical_lifespan": 50
        },
        "wood_fibre": {
            "name": "Wood Fibre",
            "carbon_kg_m3": -160,  # Carbon negative (stores carbon)
            "recyclable": True,
            "renewable": True,
            "typical_lifespan": 50
        },
        "cellulose": {
            "name": "Cellulose (Recycled Paper)",
            "carbon_kg_m3": -40,  # Low carbon, partially stores
            "recyclable": True,
            "renewable": True,
            "typical_lifespan": 40
        },
        "hemp": {
            "name": "Hempcrete/Hemp Fibre",
            "carbon_kg_m3": -130,  # Carbon negative
            "recyclable": True,
            "renewable": True,
            "typical_lifespan": 50
        },
        "cork": {
            "name": "Cork Insulation",
            "carbon_kg_m3": -100,  # Carbon negative
            "recyclable": True,
            "renewable": True,
            "typical_lifespan": 50
        }
    },
    
    # Windows (kg CO2e/m²)
    "windows": {
        "double_pvc": {
            "name": "Double Glazed PVC",
            "carbon_kg_m2": 85,
            "recyclable": True,
            "typical_lifespan": 30
        },
        "double_timber": {
            "name": "Double Glazed Timber",
            "carbon_kg_m2": 45,
            "recyclable": True,
            "typical_lifespan": 40
        },
        "double_alu": {
            "name": "Double Glazed Aluminium",
            "carbon_kg_m2": 180,
            "recyclable": True,
            "typical_lifespan": 40
        },
        "triple_pvc": {
            "name": "Triple Glazed PVC",
            "carbon_kg_m2": 110,
            "recyclable": True,
            "typical_lifespan": 35
        },
        "triple_timber": {
            "name": "Triple Glazed Timber",
            "carbon_kg_m2": 65,
            "recyclable": True,
            "typical_lifespan": 45
        },
        "triple_timber_alu": {
            "name": "Triple Glazed Timber-Aluminium",
            "carbon_kg_m2": 95,
            "recyclable": True,
            "typical_lifespan": 50
        }
    },
    
    # Airtightness Products (kg CO2e/m²)
    "airtightness": {
        "pe_membrane": {
            "name": "PE Vapour Barrier",
            "carbon_kg_m2": 2.5,
            "recyclable": False,
            "typical_lifespan": 50
        },
        "smart_membrane": {
            "name": "Intelligent Membrane",
            "carbon_kg_m2": 3.5,
            "recyclable": False,
            "typical_lifespan": 50
        },
        "acrylic_tape": {
            "name": "Acrylic Airtight Tape",
            "carbon_kg_m": 0.15,
            "recyclable": False,
            "typical_lifespan": 50
        }
    },
    
    # Heating Systems (kg CO2e/unit)
    "heating": {
        "gas_boiler": {
            "name": "Gas Condensing Boiler",
            "carbon_kg_unit": 350,
            "typical_lifespan": 15
        },
        "ashp_monobloc": {
            "name": "Air Source Heat Pump (Monobloc)",
            "carbon_kg_unit": 800,
            "typical_lifespan": 20
        },
        "ashp_split": {
            "name": "Air Source Heat Pump (Split)",
            "carbon_kg_unit": 650,
            "typical_lifespan": 20
        },
        "gshp": {
            "name": "Ground Source Heat Pump",
            "carbon_kg_unit": 1500,
            "typical_lifespan": 25
        }
    },
    
    # Ventilation (kg CO2e/unit)
    "ventilation": {
        "mvhr_small": {
            "name": "MVHR Unit (Small)",
            "carbon_kg_unit": 250,
            "typical_lifespan": 20
        },
        "mvhr_medium": {
            "name": "MVHR Unit (Medium)",
            "carbon_kg_unit": 350,
            "typical_lifespan": 20
        },
        "mev": {
            "name": "MEV System",
            "carbon_kg_unit": 100,
            "typical_lifespan": 15
        }
    },
    
    # Solar PV (kg CO2e/kWp)
    "renewables": {
        "solar_mono": {
            "name": "Monocrystalline Solar Panel",
            "carbon_kg_kwp": 600,
            "typical_lifespan": 30
        },
        "solar_poly": {
            "name": "Polycrystalline Solar Panel",
            "carbon_kg_kwp": 700,
            "typical_lifespan": 25
        },
        "battery_lithium": {
            "name": "Lithium Battery Storage",
            "carbon_kg_kwh": 150,
            "typical_lifespan": 15
        }
    },
    
    # External Wall Insulation Systems (kg CO2e/m²)
    "ewi_systems": {
        "ewi_eps": {
            "name": "EWI with EPS",
            "carbon_kg_m2": 25,
            "includes": ["eps_insulation", "adhesive", "mesh", "render"],
            "typical_lifespan": 40
        },
        "ewi_mineral_wool": {
            "name": "EWI with Mineral Wool",
            "carbon_kg_m2": 18,
            "includes": ["mineral_wool", "adhesive", "mesh", "render"],
            "typical_lifespan": 40
        },
        "ewi_wood_fibre": {
            "name": "EWI with Wood Fibre",
            "carbon_kg_m2": -5,
            "includes": ["wood_fibre", "adhesive", "mesh", "render"],
            "typical_lifespan": 40
        }
    }
}

# Operational carbon factors (kg CO2e/kWh)
OPERATIONAL_CARBON = {
    "electricity_uk": 0.233,
    "electricity_eu_avg": 0.276,
    "gas": 0.203,
    "oil": 0.265,
    "biomass": 0.015,
    "heat_pump_uk": 0.058  # electricity / COP of 4
}


def calculate_material_carbon(
    material_type: str,
    material_id: str,
    quantity: float,
    unit: str = "m2"
) -> Dict[str, Any]:
    """Calculate embodied carbon for a specific material"""
    
    category = EMBODIED_CARBON_DB.get(material_type, {})
    material = category.get(material_id)
    
    if not material:
        return {
            "found": False,
            "material_type": material_type,
            "material_id": material_id
        }
    
    # Calculate carbon based on unit type
    if "carbon_kg_m3" in material:
        carbon_kg = material["carbon_kg_m3"] * quantity
    elif "carbon_kg_m2" in material:
        carbon_kg = material["carbon_kg_m2"] * quantity
    elif "carbon_kg_m" in material:
        carbon_kg = material["carbon_kg_m"] * quantity
    elif "carbon_kg_unit" in material:
        carbon_kg = material["carbon_kg_unit"] * quantity
    elif "carbon_kg_kwp" in material:
        carbon_kg = material["carbon_kg_kwp"] * quantity
    elif "carbon_kg_kwh" in material:
        carbon_kg = material["carbon_kg_kwh"] * quantity
    else:
        carbon_kg = 0
    
    return {
        "found": True,
        "material_name": material["name"],
        "quantity": quantity,
        "unit": unit,
        "embodied_carbon_kg": round(carbon_kg, 1),
        "is_carbon_negative": carbon_kg < 0,
        "recyclable": material.get("recyclable", False),
        "renewable": material.get("renewable", False),
        "typical_lifespan": material.get("typical_lifespan", 30)
    }


def calculate_retrofit_carbon(
    retrofit_spec: Dict[str, Any],
    building_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Calculate total embodied carbon for a retrofit specification
    
    retrofit_spec should contain:
    - wall_insulation: {type, thickness_mm, area_m2}
    - roof_insulation: {type, thickness_mm, area_m2}
    - floor_insulation: {type, thickness_mm, area_m2}
    - windows: {type, area_m2}
    - heating: {type, quantity}
    - ventilation: {type, quantity}
    - solar: {type, capacity_kwp}
    - airtightness: {membrane_area_m2, tape_length_m}
    """
    
    breakdown = []
    total_carbon = 0
    total_carbon_negative = 0
    
    # Wall insulation
    if retrofit_spec.get("wall_insulation"):
        wall = retrofit_spec["wall_insulation"]
        thickness_m = wall.get("thickness_mm", 100) / 1000
        area = wall.get("area_m2", building_data.get("wall_area_m2", 80))
        volume = thickness_m * area
        
        result = calculate_material_carbon("insulation", wall.get("type", "mineral_wool"), volume, "m3")
        if result["found"]:
            breakdown.append({
                "element": "Wall Insulation",
                **result
            })
            if result["embodied_carbon_kg"] < 0:
                total_carbon_negative += abs(result["embodied_carbon_kg"])
            total_carbon += result["embodied_carbon_kg"]
    
    # Roof insulation
    if retrofit_spec.get("roof_insulation"):
        roof = retrofit_spec["roof_insulation"]
        thickness_m = roof.get("thickness_mm", 200) / 1000
        area = roof.get("area_m2", building_data.get("roof_area_m2", 50))
        volume = thickness_m * area
        
        result = calculate_material_carbon("insulation", roof.get("type", "mineral_wool"), volume, "m3")
        if result["found"]:
            breakdown.append({
                "element": "Roof Insulation",
                **result
            })
            if result["embodied_carbon_kg"] < 0:
                total_carbon_negative += abs(result["embodied_carbon_kg"])
            total_carbon += result["embodied_carbon_kg"]
    
    # Windows
    if retrofit_spec.get("windows"):
        win = retrofit_spec["windows"]
        area = win.get("area_m2", building_data.get("window_area_m2", 15))
        
        result = calculate_material_carbon("windows", win.get("type", "triple_timber"), area, "m2")
        if result["found"]:
            breakdown.append({
                "element": "Windows",
                **result
            })
            total_carbon += result["embodied_carbon_kg"]
    
    # Heating system
    if retrofit_spec.get("heating"):
        heat = retrofit_spec["heating"]
        quantity = heat.get("quantity", 1)
        
        result = calculate_material_carbon("heating", heat.get("type", "ashp_monobloc"), quantity, "unit")
        if result["found"]:
            breakdown.append({
                "element": "Heating System",
                **result
            })
            total_carbon += result["embodied_carbon_kg"]
    
    # Ventilation
    if retrofit_spec.get("ventilation"):
        vent = retrofit_spec["ventilation"]
        quantity = vent.get("quantity", 1)
        
        result = calculate_material_carbon("ventilation", vent.get("type", "mvhr_medium"), quantity, "unit")
        if result["found"]:
            breakdown.append({
                "element": "Ventilation",
                **result
            })
            total_carbon += result["embodied_carbon_kg"]
    
    # Solar
    if retrofit_spec.get("solar"):
        solar = retrofit_spec["solar"]
        capacity = solar.get("capacity_kwp", 4)
        
        result = calculate_material_carbon("renewables", solar.get("type", "solar_mono"), capacity, "kWp")
        if result["found"]:
            breakdown.append({
                "element": "Solar PV",
                **result
            })
            total_carbon += result["embodied_carbon_kg"]
    
    # Calculate operational savings
    floor_area = building_data.get("floor_area_m2", 100)
    energy_saving = retrofit_spec.get("energy_saving_kwh", floor_area * 75)
    fuel_type = building_data.get("heating_fuel", "gas")
    
    carbon_factor = OPERATIONAL_CARBON.get(fuel_type, 0.2)
    annual_carbon_saving = energy_saving * carbon_factor
    
    # Calculate carbon payback
    if annual_carbon_saving > 0 and total_carbon > 0:
        carbon_payback_years = total_carbon / annual_carbon_saving
    elif total_carbon <= 0:
        carbon_payback_years = 0  # Already carbon negative
    else:
        carbon_payback_years = 999
    
    # 30-year lifecycle
    lifecycle_carbon = total_carbon - (annual_carbon_saving * 30)
    
    return {
        "breakdown": breakdown,
        "summary": {
            "total_embodied_carbon_kg": round(total_carbon),
            "carbon_stored_kg": round(total_carbon_negative),
            "net_embodied_carbon_kg": round(total_carbon),
            "annual_operational_saving_kg": round(annual_carbon_saving),
            "carbon_payback_years": round(carbon_payback_years, 1),
            "lifecycle_30yr_carbon_kg": round(lifecycle_carbon),
            "is_net_carbon_benefit": lifecycle_carbon < 0
        },
        "context": {
            "equivalent_trees_year": round(abs(annual_carbon_saving) / 22),  # ~22kg CO2 per tree
            "equivalent_car_km": round(abs(annual_carbon_saving) / 0.12),  # ~120g/km average car
            "tonnes_co2_saved_30yr": round((annual_carbon_saving * 30 - total_carbon) / 1000, 1)
        }
    }


def compare_insulation_carbon(
    insulation_types: List[str],
    thickness_mm: float,
    area_m2: float
) -> Dict[str, Any]:
    """Compare embodied carbon of different insulation options"""
    
    thickness_m = thickness_mm / 1000
    volume = thickness_m * area_m2
    
    comparisons = []
    
    for insulation_type in insulation_types:
        result = calculate_material_carbon("insulation", insulation_type, volume, "m3")
        if result["found"]:
            comparisons.append({
                "type": insulation_type,
                "name": result["material_name"],
                "embodied_carbon_kg": result["embodied_carbon_kg"],
                "carbon_per_m2": round(result["embodied_carbon_kg"] / area_m2, 2),
                "is_carbon_negative": result.get("is_carbon_negative", False),
                "renewable": result.get("renewable", False)
            })
    
    # Sort by carbon (lowest first)
    comparisons.sort(key=lambda x: x["embodied_carbon_kg"])
    
    # Find lowest carbon option
    lowest = comparisons[0] if comparisons else None
    highest = comparisons[-1] if comparisons else None
    
    return {
        "parameters": {
            "thickness_mm": thickness_mm,
            "area_m2": area_m2
        },
        "comparisons": comparisons,
        "recommendation": {
            "lowest_carbon": lowest["name"] if lowest else None,
            "highest_carbon": highest["name"] if highest else None,
            "carbon_difference_kg": round(highest["embodied_carbon_kg"] - lowest["embodied_carbon_kg"]) if lowest and highest else 0
        }
    }


def get_material_database() -> Dict[str, Any]:
    """Get the full material database"""
    return {
        "categories": list(EMBODIED_CARBON_DB.keys()),
        "materials": EMBODIED_CARBON_DB,
        "operational_factors": OPERATIONAL_CARBON
    }


def get_low_carbon_recommendations(element: str) -> List[Dict[str, Any]]:
    """Get low-carbon material recommendations for an element"""
    
    recommendations = {
        "wall_insulation": [
            {"material": "wood_fibre", "reason": "Carbon negative, stores CO2 from atmosphere"},
            {"material": "cellulose", "reason": "Made from recycled paper, low embodied energy"},
            {"material": "hemp", "reason": "Fast-growing renewable crop, carbon sequestering"},
            {"material": "mineral_wool", "reason": "Relatively low carbon, good durability"}
        ],
        "windows": [
            {"material": "triple_timber", "reason": "Timber frame stores carbon, long lifespan"},
            {"material": "triple_timber_alu", "reason": "Good balance of durability and carbon"},
            {"material": "double_timber", "reason": "Lower embodied carbon than PVC"}
        ],
        "heating": [
            {"material": "ashp_split", "reason": "Lower embodied carbon than monobloc"},
            {"material": "ashp_monobloc", "reason": "Good lifetime CO2 savings"}
        ]
    }
    
    return recommendations.get(element, [])

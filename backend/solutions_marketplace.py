# Retrofit Solutions Marketplace for RetrofitIQ
# Connects building analysis with real retrofit products

from typing import Dict, Any, List, Optional

# Product categories
PRODUCT_CATEGORIES = {
    "insulation": {
        "name": "Insulation Systems",
        "description": "Thermal insulation for walls, roofs, and floors"
    },
    "windows": {
        "name": "Windows & Glazing",
        "description": "High-performance windows and glazing systems"
    },
    "airtightness": {
        "name": "Airtightness Products",
        "description": "Membranes, tapes, and seals for airtight construction"
    },
    "ventilation": {
        "name": "Ventilation Systems",
        "description": "MVHR and mechanical ventilation solutions"
    },
    "heating": {
        "name": "Heating Systems",
        "description": "Heat pumps and low-carbon heating solutions"
    },
    "thermal_bridges": {
        "name": "Thermal Bridge Solutions",
        "description": "Products to mitigate thermal bridges at junctions"
    },
    "renewables": {
        "name": "Renewable Energy",
        "description": "Solar PV, batteries, and renewable systems"
    }
}

# Retrofit products database
RETROFIT_PRODUCTS = {
    # Insulation Products
    "rockwool_flexi": {
        "name": "Rockwool Flexi",
        "brand": "Rockwool",
        "category": "insulation",
        "type": "mineral_wool",
        "description": "Flexible stone wool insulation for timber frame and retrofit",
        "thermal_conductivity": 0.035,
        "thicknesses": [50, 100, 140, 200],
        "fire_rating": "A1",
        "sustainability_rating": "A",
        "typical_application": ["walls", "roof", "floor"],
        "price_range": {"min": 8, "max": 15, "currency": "EUR", "unit": "m2"}
    },
    "kingspan_kooltherm": {
        "name": "Kingspan Kooltherm K112",
        "brand": "Kingspan",
        "category": "insulation",
        "type": "pir",
        "description": "Premium phenolic foam insulation board for framing applications",
        "thermal_conductivity": 0.018,
        "thicknesses": [25, 50, 75, 100, 120],
        "fire_rating": "C",
        "sustainability_rating": "B",
        "typical_application": ["walls", "roof"],
        "price_range": {"min": 25, "max": 55, "currency": "EUR", "unit": "m2"}
    },
    "steico_flex": {
        "name": "Steico Flex",
        "brand": "Steico",
        "category": "insulation",
        "type": "wood_fibre",
        "description": "Natural wood fibre insulation, excellent for breathable construction",
        "thermal_conductivity": 0.038,
        "thicknesses": [40, 60, 80, 100, 120, 140, 160],
        "fire_rating": "E",
        "sustainability_rating": "A+",
        "typical_application": ["walls", "roof"],
        "price_range": {"min": 22, "max": 45, "currency": "EUR", "unit": "m2"}
    },
    "sto_ewi_system": {
        "name": "StoTherm Classic",
        "brand": "Sto",
        "category": "insulation",
        "type": "ewi_system",
        "description": "Complete external wall insulation system with EPS",
        "thermal_conductivity": 0.032,
        "thicknesses": [50, 100, 150, 200],
        "fire_rating": "B",
        "sustainability_rating": "B",
        "typical_application": ["external_walls"],
        "price_range": {"min": 60, "max": 120, "currency": "EUR", "unit": "m2"}
    },
    
    # Windows
    "internorm_hf310": {
        "name": "Internorm HF 310 Home Pure",
        "brand": "Internorm",
        "category": "windows",
        "type": "triple_glazed",
        "description": "Premium timber-aluminium window with triple glazing",
        "u_value": 0.62,
        "glazing": "triple",
        "frame_material": "timber_aluminium",
        "typical_application": ["windows"],
        "price_range": {"min": 600, "max": 1200, "currency": "EUR", "unit": "m2"}
    },
    "velfac_200": {
        "name": "Velfac 200",
        "brand": "Velfac",
        "category": "windows",
        "type": "triple_glazed",
        "description": "Slim profile composite window ideal for retrofit",
        "u_value": 0.79,
        "glazing": "triple",
        "frame_material": "composite",
        "typical_application": ["windows"],
        "price_range": {"min": 450, "max": 800, "currency": "EUR", "unit": "m2"}
    },
    "rehau_geneo": {
        "name": "Rehau Geneo PHZ",
        "brand": "Rehau",
        "category": "windows",
        "type": "triple_glazed",
        "description": "Passive House certified uPVC window system",
        "u_value": 0.72,
        "glazing": "triple",
        "frame_material": "upvc",
        "typical_application": ["windows"],
        "price_range": {"min": 400, "max": 700, "currency": "EUR", "unit": "m2"}
    },
    
    # Airtightness
    "proclima_intello": {
        "name": "Pro Clima Intello Plus",
        "brand": "Pro Clima",
        "category": "airtightness",
        "type": "membrane",
        "description": "Intelligent vapour check membrane, moisture-variable",
        "sd_value_range": {"min": 0.25, "max": 10},
        "width": 1.5,
        "roll_length": 50,
        "typical_application": ["walls", "roof"],
        "price_range": {"min": 2.5, "max": 4, "currency": "EUR", "unit": "m2"}
    },
    "siga_majpell": {
        "name": "Siga Majpell",
        "brand": "Siga",
        "category": "airtightness",
        "type": "membrane",
        "description": "High-performance vapour barrier for airtight layer",
        "sd_value_range": {"min": 100, "max": 100},
        "width": 1.5,
        "roll_length": 50,
        "typical_application": ["walls", "roof"],
        "price_range": {"min": 2, "max": 3, "currency": "EUR", "unit": "m2"}
    },
    "tescon_vana": {
        "name": "Pro Clima Tescon Vana",
        "brand": "Pro Clima",
        "category": "airtightness",
        "type": "tape",
        "description": "Multi-purpose airtight tape for all substrates",
        "width": 60,
        "roll_length": 30,
        "typical_application": ["joints", "penetrations"],
        "price_range": {"min": 0.8, "max": 1.2, "currency": "EUR", "unit": "m"}
    },
    
    # Ventilation
    "zehnder_comfoair_q": {
        "name": "Zehnder ComfoAir Q450",
        "brand": "Zehnder",
        "category": "ventilation",
        "type": "mvhr",
        "description": "Premium MVHR unit with 95% heat recovery efficiency",
        "heat_recovery_efficiency": 95,
        "max_airflow": 450,
        "noise_level": 28,
        "certified_passive_house": True,
        "typical_application": ["whole_house"],
        "price_range": {"min": 4500, "max": 6500, "currency": "EUR", "unit": "unit"}
    },
    "vent_axia_sentinel": {
        "name": "Vent-Axia Sentinel Kinetic Plus",
        "brand": "Vent-Axia",
        "category": "ventilation",
        "type": "mvhr",
        "description": "Compact MVHR unit ideal for retrofit applications",
        "heat_recovery_efficiency": 93,
        "max_airflow": 350,
        "noise_level": 32,
        "certified_passive_house": True,
        "typical_application": ["whole_house"],
        "price_range": {"min": 2500, "max": 3500, "currency": "EUR", "unit": "unit"}
    },
    
    # Heat Pumps
    "vaillant_arotherm": {
        "name": "Vaillant aroTHERM plus",
        "brand": "Vaillant",
        "category": "heating",
        "type": "air_source_heat_pump",
        "description": "High-efficiency monobloc air source heat pump",
        "capacity_range": [5, 7, 10, 12],
        "cop_at_7_35": 5.0,
        "refrigerant": "R290",
        "noise_level": 52,
        "typical_application": ["heating", "hot_water"],
        "price_range": {"min": 8000, "max": 14000, "currency": "EUR", "unit": "unit"}
    },
    "mitsubishi_ecodan": {
        "name": "Mitsubishi Ecodan",
        "brand": "Mitsubishi Electric",
        "category": "heating",
        "type": "air_source_heat_pump",
        "description": "Reliable split system air source heat pump",
        "capacity_range": [5, 8.5, 11.2, 14],
        "cop_at_7_35": 4.6,
        "refrigerant": "R32",
        "noise_level": 48,
        "typical_application": ["heating", "hot_water"],
        "price_range": {"min": 6500, "max": 12000, "currency": "EUR", "unit": "unit"}
    },
    
    # Thermal Bridge Solutions
    "schoeck_isokorb": {
        "name": "Schöck Isokorb",
        "brand": "Schöck",
        "category": "thermal_bridges",
        "type": "balcony_connector",
        "description": "Structural thermal break for concrete balconies",
        "psi_value": 0.16,
        "typical_application": ["balcony", "canopy"],
        "price_range": {"min": 80, "max": 150, "currency": "EUR", "unit": "m"}
    },
    "compacfoam": {
        "name": "Compacfoam CF200",
        "brand": "Compacfoam",
        "category": "thermal_bridges",
        "type": "loadbearing_insulation",
        "description": "High-strength foam glass for thermal bridge-free foundations",
        "compressive_strength": 200,
        "thermal_conductivity": 0.047,
        "typical_application": ["foundation", "threshold"],
        "price_range": {"min": 35, "max": 60, "currency": "EUR", "unit": "m2"}
    },
    
    # Renewables
    "sunpower_maxeon": {
        "name": "SunPower Maxeon 6",
        "brand": "SunPower",
        "category": "renewables",
        "type": "solar_pv",
        "description": "Premium high-efficiency solar panels",
        "efficiency": 22.8,
        "power_output": 420,
        "warranty_years": 40,
        "typical_application": ["roof"],
        "price_range": {"min": 300, "max": 400, "currency": "EUR", "unit": "panel"}
    },
    "tesla_powerwall": {
        "name": "Tesla Powerwall 3",
        "brand": "Tesla",
        "category": "renewables",
        "type": "battery_storage",
        "description": "Home battery system for solar energy storage",
        "capacity_kwh": 13.5,
        "power_output_kw": 11.5,
        "warranty_years": 10,
        "typical_application": ["energy_storage"],
        "price_range": {"min": 8000, "max": 10000, "currency": "EUR", "unit": "unit"}
    }
}


def get_products_by_category(category: str) -> List[Dict[str, Any]]:
    """Get all products in a category"""
    if category not in PRODUCT_CATEGORIES:
        return []
    
    products = []
    for product_id, product in RETROFIT_PRODUCTS.items():
        if product["category"] == category:
            products.append({
                "id": product_id,
                **product
            })
    return products


def get_product_details(product_id: str) -> Optional[Dict[str, Any]]:
    """Get detailed product information"""
    if product_id not in RETROFIT_PRODUCTS:
        return None
    return {"id": product_id, **RETROFIT_PRODUCTS[product_id]}


def recommend_products_for_issue(issue_type: str, building_info: Dict[str, Any] = None) -> Dict[str, Any]:
    """Recommend products based on identified building issue"""
    
    recommendations = {
        "thermal_bridge": {
            "description": "Thermal bridges cause localized heat loss and condensation risk",
            "primary_solutions": [
                get_product_details("schoeck_isokorb"),
                get_product_details("compacfoam")
            ],
            "secondary_solutions": [
                get_product_details("kingspan_kooltherm"),
                get_product_details("sto_ewi_system")
            ]
        },
        "poor_insulation": {
            "description": "Inadequate insulation leads to high heat loss and energy costs",
            "primary_solutions": [
                get_product_details("kingspan_kooltherm"),
                get_product_details("rockwool_flexi"),
                get_product_details("steico_flex"),
                get_product_details("sto_ewi_system")
            ]
        },
        "air_leakage": {
            "description": "Air infiltration reduces comfort and increases energy demand",
            "primary_solutions": [
                get_product_details("proclima_intello"),
                get_product_details("siga_majpell"),
                get_product_details("tescon_vana")
            ]
        },
        "poor_windows": {
            "description": "Single or old double glazing causes significant heat loss",
            "primary_solutions": [
                get_product_details("internorm_hf310"),
                get_product_details("velfac_200"),
                get_product_details("rehau_geneo")
            ]
        },
        "poor_ventilation": {
            "description": "Inadequate ventilation leads to poor air quality and moisture issues",
            "primary_solutions": [
                get_product_details("zehnder_comfoair_q"),
                get_product_details("vent_axia_sentinel")
            ]
        },
        "inefficient_heating": {
            "description": "Old boilers and direct electric heating are costly and polluting",
            "primary_solutions": [
                get_product_details("vaillant_arotherm"),
                get_product_details("mitsubishi_ecodan")
            ]
        },
        "no_renewables": {
            "description": "Missing opportunity to generate on-site renewable energy",
            "primary_solutions": [
                get_product_details("sunpower_maxeon"),
                get_product_details("tesla_powerwall")
            ]
        }
    }
    
    if issue_type not in recommendations:
        return {
            "issue_type": issue_type,
            "found": False,
            "message": f"No specific recommendations for issue type: {issue_type}"
        }
    
    rec = recommendations[issue_type]
    return {
        "issue_type": issue_type,
        "found": True,
        "description": rec["description"],
        "primary_solutions": [p for p in rec["primary_solutions"] if p],
        "secondary_solutions": [p for p in rec.get("secondary_solutions", []) if p]
    }


def get_comprehensive_retrofit_kit(building_type: str = "typical", performance_target: str = "standard") -> Dict[str, Any]:
    """Get a complete retrofit product kit based on building type and target"""
    
    kits = {
        "standard": {
            "name": "Standard Retrofit Kit",
            "target_u_wall": 0.25,
            "target_airtightness": 5.0,
            "products": {
                "insulation": ["rockwool_flexi", "sto_ewi_system"],
                "windows": ["rehau_geneo"],
                "airtightness": ["proclima_intello", "tescon_vana"],
                "ventilation": ["vent_axia_sentinel"],
                "heating": ["mitsubishi_ecodan"]
            }
        },
        "deep": {
            "name": "Deep Retrofit Kit",
            "target_u_wall": 0.15,
            "target_airtightness": 3.0,
            "products": {
                "insulation": ["kingspan_kooltherm", "sto_ewi_system"],
                "windows": ["velfac_200"],
                "airtightness": ["proclima_intello", "tescon_vana"],
                "ventilation": ["zehnder_comfoair_q"],
                "heating": ["vaillant_arotherm"],
                "renewables": ["sunpower_maxeon"]
            }
        },
        "passive": {
            "name": "Passive House Kit",
            "target_u_wall": 0.10,
            "target_airtightness": 0.6,
            "products": {
                "insulation": ["kingspan_kooltherm", "steico_flex"],
                "windows": ["internorm_hf310"],
                "airtightness": ["siga_majpell", "tescon_vana"],
                "ventilation": ["zehnder_comfoair_q"],
                "heating": ["vaillant_arotherm"],
                "thermal_bridges": ["schoeck_isokorb", "compacfoam"],
                "renewables": ["sunpower_maxeon", "tesla_powerwall"]
            }
        }
    }
    
    kit = kits.get(performance_target, kits["standard"])
    
    # Build detailed product list
    detailed_products = {}
    for category, product_ids in kit["products"].items():
        detailed_products[category] = [
            get_product_details(pid) for pid in product_ids
        ]
    
    return {
        "kit_name": kit["name"],
        "performance_target": performance_target,
        "target_specifications": {
            "wall_u_value": kit["target_u_wall"],
            "airtightness_ach50": kit["target_airtightness"]
        },
        "products_by_category": detailed_products,
        "total_categories": len(detailed_products)
    }


def list_all_categories() -> List[Dict[str, Any]]:
    """List all product categories with counts"""
    result = []
    for cat_id, cat_info in PRODUCT_CATEGORIES.items():
        count = sum(1 for p in RETROFIT_PRODUCTS.values() if p["category"] == cat_id)
        result.append({
            "id": cat_id,
            "name": cat_info["name"],
            "description": cat_info["description"],
            "product_count": count
        })
    return result

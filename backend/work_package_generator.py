# Work Package Generator for RetrofitIQ
# Generates contractor-ready work packages from retrofit strategies

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import math

# UK/European cost database (£/m² or per unit)
RETROFIT_COSTS = {
    # External Wall Insulation
    "external_wall_insulation_eps": {
        "name": "External Wall Insulation (EPS)",
        "unit": "m²",
        "material_cost_low": 45,
        "material_cost_high": 70,
        "labour_cost_low": 65,
        "labour_cost_high": 110,
        "total_low": 110,
        "total_high": 180,
        "productivity_m2_per_day": 8,
        "skill_level": "specialist"
    },
    "external_wall_insulation_mineral_wool": {
        "name": "External Wall Insulation (Mineral Wool)",
        "unit": "m²",
        "material_cost_low": 55,
        "material_cost_high": 85,
        "labour_cost_low": 70,
        "labour_cost_high": 120,
        "total_low": 125,
        "total_high": 205,
        "productivity_m2_per_day": 7,
        "skill_level": "specialist"
    },
    # Internal Wall Insulation
    "internal_wall_insulation_pir": {
        "name": "Internal Wall Insulation (PIR Board)",
        "unit": "m²",
        "material_cost_low": 30,
        "material_cost_high": 55,
        "labour_cost_low": 40,
        "labour_cost_high": 75,
        "total_low": 70,
        "total_high": 130,
        "productivity_m2_per_day": 12,
        "skill_level": "general"
    },
    "internal_wall_insulation_wood_fibre": {
        "name": "Internal Wall Insulation (Wood Fibre)",
        "unit": "m²",
        "material_cost_low": 40,
        "material_cost_high": 70,
        "labour_cost_low": 45,
        "labour_cost_high": 80,
        "total_low": 85,
        "total_high": 150,
        "productivity_m2_per_day": 10,
        "skill_level": "specialist"
    },
    # Loft/Roof Insulation
    "loft_insulation_mineral_wool": {
        "name": "Loft Insulation (Mineral Wool 300mm)",
        "unit": "m²",
        "material_cost_low": 8,
        "material_cost_high": 15,
        "labour_cost_low": 12,
        "labour_cost_high": 20,
        "total_low": 20,
        "total_high": 35,
        "productivity_m2_per_day": 40,
        "skill_level": "general"
    },
    "roof_insulation_between_rafters": {
        "name": "Roof Insulation (Between Rafters)",
        "unit": "m²",
        "material_cost_low": 25,
        "material_cost_high": 45,
        "labour_cost_low": 35,
        "labour_cost_high": 60,
        "total_low": 60,
        "total_high": 105,
        "productivity_m2_per_day": 15,
        "skill_level": "general"
    },
    # Floor Insulation
    "floor_insulation_suspended": {
        "name": "Suspended Floor Insulation",
        "unit": "m²",
        "material_cost_low": 20,
        "material_cost_high": 35,
        "labour_cost_low": 25,
        "labour_cost_high": 45,
        "total_low": 45,
        "total_high": 80,
        "productivity_m2_per_day": 20,
        "skill_level": "general"
    },
    "floor_insulation_solid": {
        "name": "Solid Floor Insulation",
        "unit": "m²",
        "material_cost_low": 35,
        "material_cost_high": 60,
        "labour_cost_low": 45,
        "labour_cost_high": 80,
        "total_low": 80,
        "total_high": 140,
        "productivity_m2_per_day": 10,
        "skill_level": "specialist"
    },
    # Windows
    "windows_double_glazing": {
        "name": "Double Glazed Windows",
        "unit": "window",
        "material_cost_low": 250,
        "material_cost_high": 450,
        "labour_cost_low": 150,
        "labour_cost_high": 250,
        "total_low": 400,
        "total_high": 700,
        "productivity_units_per_day": 3,
        "skill_level": "specialist"
    },
    "windows_triple_glazing": {
        "name": "Triple Glazed Windows",
        "unit": "window",
        "material_cost_low": 400,
        "material_cost_high": 750,
        "labour_cost_low": 200,
        "labour_cost_high": 450,
        "total_low": 600,
        "total_high": 1200,
        "productivity_units_per_day": 2,
        "skill_level": "specialist"
    },
    # Ventilation
    "mvhr_installation": {
        "name": "MVHR System Installation",
        "unit": "system",
        "material_cost_low": 2500,
        "material_cost_high": 5500,
        "labour_cost_low": 1500,
        "labour_cost_high": 3500,
        "total_low": 4000,
        "total_high": 9000,
        "productivity_days": 3,
        "skill_level": "specialist"
    },
    "mev_installation": {
        "name": "MEV System Installation",
        "unit": "system",
        "material_cost_low": 800,
        "material_cost_high": 1500,
        "labour_cost_low": 400,
        "labour_cost_high": 800,
        "total_low": 1200,
        "total_high": 2300,
        "productivity_days": 1,
        "skill_level": "general"
    },
    # Airtightness
    "airtightness_improvements": {
        "name": "Airtightness Improvements",
        "unit": "dwelling",
        "material_cost_low": 200,
        "material_cost_high": 500,
        "labour_cost_low": 300,
        "labour_cost_high": 700,
        "total_low": 500,
        "total_high": 1200,
        "productivity_days": 2,
        "skill_level": "specialist"
    },
    # Heating
    "heat_pump_ashp": {
        "name": "Air Source Heat Pump",
        "unit": "system",
        "material_cost_low": 6000,
        "material_cost_high": 12000,
        "labour_cost_low": 2000,
        "labour_cost_high": 4000,
        "total_low": 8000,
        "total_high": 16000,
        "productivity_days": 3,
        "skill_level": "specialist"
    },
    "heating_controls_upgrade": {
        "name": "Heating Controls Upgrade",
        "unit": "system",
        "material_cost_low": 200,
        "material_cost_high": 600,
        "labour_cost_low": 150,
        "labour_cost_high": 350,
        "total_low": 350,
        "total_high": 950,
        "productivity_days": 0.5,
        "skill_level": "general"
    }
}

# Material specifications database
MATERIAL_SPECS = {
    "eps_100mm": {
        "name": "EPS Insulation Board 100mm",
        "description": "Expanded Polystyrene insulation board",
        "thickness_mm": 100,
        "lambda": 0.038,
        "fire_rating": "E",
        "coverage_per_pack": 6.0,  # m² per pack
        "pack_cost": 45
    },
    "mineral_wool_100mm": {
        "name": "Mineral Wool Insulation 100mm",
        "description": "Non-combustible mineral wool batts",
        "thickness_mm": 100,
        "lambda": 0.035,
        "fire_rating": "A1",
        "coverage_per_pack": 5.76,
        "pack_cost": 35
    },
    "pir_board_50mm": {
        "name": "PIR Insulation Board 50mm",
        "description": "Polyisocyanurate rigid foam board",
        "thickness_mm": 50,
        "lambda": 0.022,
        "fire_rating": "C",
        "coverage_per_pack": 8.64,
        "pack_cost": 55
    },
    "wood_fibre_60mm": {
        "name": "Wood Fibre Board 60mm",
        "description": "Breathable wood fibre insulation",
        "thickness_mm": 60,
        "lambda": 0.038,
        "fire_rating": "E",
        "coverage_per_pack": 4.32,
        "pack_cost": 65
    },
    "vapour_barrier": {
        "name": "Vapour Control Layer",
        "description": "Polyethylene vapour barrier membrane",
        "coverage_per_roll": 75,  # m² per roll
        "roll_cost": 45
    },
    "breather_membrane": {
        "name": "Breather Membrane",
        "description": "Water-resistant vapour-permeable membrane",
        "coverage_per_roll": 100,
        "roll_cost": 65
    },
    "adhesive_render": {
        "name": "Adhesive & Base Coat Render",
        "description": "Polymer-modified render system",
        "coverage_per_bag": 4,  # m² per 25kg bag
        "bag_cost": 18
    },
    "silicone_render": {
        "name": "Silicone Finish Render",
        "description": "Weather-resistant silicone render finish",
        "coverage_per_bucket": 10,  # m² per 25kg bucket
        "bucket_cost": 75
    }
}

# Installation sequence rules
INSTALLATION_SEQUENCE = {
    "structural_repairs": {"order": 1, "description": "Address any structural issues before insulation"},
    "moisture_treatment": {"order": 2, "description": "Resolve damp and moisture problems"},
    "ventilation_first": {"order": 3, "description": "Install ventilation before airtightness"},
    "roof_insulation": {"order": 4, "description": "Insulate roof/loft"},
    "wall_insulation": {"order": 5, "description": "Install wall insulation"},
    "floor_insulation": {"order": 6, "description": "Insulate ground floor"},
    "windows_doors": {"order": 7, "description": "Replace windows and doors"},
    "airtightness": {"order": 8, "description": "Airtightness improvements and sealing"},
    "heating_upgrade": {"order": 9, "description": "Upgrade heating system"},
    "commissioning": {"order": 10, "description": "Final commissioning and testing"}
}


def calculate_material_quantities(
    measure_type: str,
    area_m2: float = 0,
    num_units: int = 0,
    wastage_factor: float = 1.1  # 10% wastage allowance
) -> Dict[str, Any]:
    """Calculate material quantities for a retrofit measure"""
    
    quantities = {
        "measure_type": measure_type,
        "area_m2": area_m2,
        "num_units": num_units,
        "materials": []
    }
    
    if "external_wall_insulation" in measure_type:
        effective_area = area_m2 * wastage_factor
        
        # Insulation boards
        if "eps" in measure_type:
            spec = MATERIAL_SPECS["eps_100mm"]
            packs_needed = math.ceil(effective_area / spec["coverage_per_pack"])
            quantities["materials"].append({
                "item": spec["name"],
                "quantity": packs_needed,
                "unit": "packs",
                "coverage": f"{spec['coverage_per_pack']} m²/pack",
                "estimated_cost": packs_needed * spec["pack_cost"]
            })
        else:
            spec = MATERIAL_SPECS["mineral_wool_100mm"]
            packs_needed = math.ceil(effective_area / spec["coverage_per_pack"])
            quantities["materials"].append({
                "item": spec["name"],
                "quantity": packs_needed,
                "unit": "packs",
                "coverage": f"{spec['coverage_per_pack']} m²/pack",
                "estimated_cost": packs_needed * spec["pack_cost"]
            })
        
        # Adhesive render
        render_spec = MATERIAL_SPECS["adhesive_render"]
        bags_needed = math.ceil(effective_area / render_spec["coverage_per_bag"])
        quantities["materials"].append({
            "item": render_spec["name"],
            "quantity": bags_needed,
            "unit": "bags (25kg)",
            "coverage": f"{render_spec['coverage_per_bag']} m²/bag",
            "estimated_cost": bags_needed * render_spec["bag_cost"]
        })
        
        # Finish render
        finish_spec = MATERIAL_SPECS["silicone_render"]
        buckets_needed = math.ceil(effective_area / finish_spec["coverage_per_bucket"])
        quantities["materials"].append({
            "item": finish_spec["name"],
            "quantity": buckets_needed,
            "unit": "buckets (25kg)",
            "coverage": f"{finish_spec['coverage_per_bucket']} m²/bucket",
            "estimated_cost": buckets_needed * finish_spec["bucket_cost"]
        })
        
    elif "internal_wall_insulation" in measure_type:
        effective_area = area_m2 * wastage_factor
        
        # Insulation
        if "pir" in measure_type:
            spec = MATERIAL_SPECS["pir_board_50mm"]
        else:
            spec = MATERIAL_SPECS["wood_fibre_60mm"]
        
        packs_needed = math.ceil(effective_area / spec["coverage_per_pack"])
        quantities["materials"].append({
            "item": spec["name"],
            "quantity": packs_needed,
            "unit": "packs",
            "coverage": f"{spec['coverage_per_pack']} m²/pack",
            "estimated_cost": packs_needed * spec["pack_cost"]
        })
        
        # Vapour control
        vcl_spec = MATERIAL_SPECS["vapour_barrier"]
        rolls_needed = math.ceil(effective_area / vcl_spec["coverage_per_roll"])
        quantities["materials"].append({
            "item": vcl_spec["name"],
            "quantity": rolls_needed,
            "unit": "rolls",
            "coverage": f"{vcl_spec['coverage_per_roll']} m²/roll",
            "estimated_cost": rolls_needed * vcl_spec["roll_cost"]
        })
        
    elif "loft_insulation" in measure_type:
        effective_area = area_m2 * wastage_factor
        spec = MATERIAL_SPECS["mineral_wool_100mm"]
        
        # Need 3 layers for 300mm total
        packs_needed = math.ceil((effective_area * 3) / spec["coverage_per_pack"])
        quantities["materials"].append({
            "item": f"{spec['name']} (3 layers for 300mm)",
            "quantity": packs_needed,
            "unit": "packs",
            "coverage": f"{spec['coverage_per_pack']} m²/pack",
            "estimated_cost": packs_needed * spec["pack_cost"]
        })
    
    return quantities


def calculate_labour_requirements(
    measure_type: str,
    area_m2: float = 0,
    num_units: int = 0
) -> Dict[str, Any]:
    """Calculate labour requirements for a retrofit measure"""
    
    cost_data = RETROFIT_COSTS.get(measure_type, {})
    
    if not cost_data:
        return {"error": f"Unknown measure type: {measure_type}"}
    
    labour = {
        "measure_type": measure_type,
        "skill_level": cost_data.get("skill_level", "general"),
        "crew_size": 2  # Default crew size
    }
    
    if cost_data.get("unit") == "m²":
        productivity = cost_data.get("productivity_m2_per_day", 10)
        days_needed = math.ceil(area_m2 / productivity)
        labour["duration_days"] = days_needed
        labour["person_days"] = days_needed * labour["crew_size"]
        labour["notes"] = f"Based on {productivity} m²/day productivity"
        
    elif cost_data.get("unit") == "window":
        productivity = cost_data.get("productivity_units_per_day", 2)
        days_needed = math.ceil(num_units / productivity)
        labour["duration_days"] = days_needed
        labour["person_days"] = days_needed * labour["crew_size"]
        labour["notes"] = f"Based on {productivity} windows/day"
        
    elif cost_data.get("unit") in ["system", "dwelling"]:
        days_needed = cost_data.get("productivity_days", 2)
        labour["duration_days"] = days_needed
        labour["person_days"] = days_needed * labour["crew_size"]
        labour["notes"] = "Fixed duration installation"
    
    return labour


def generate_work_package(
    building_data: Dict[str, Any],
    retrofit_measures: List[Dict[str, Any]],
    project_info: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate a complete contractor work package from building data and retrofit measures.
    
    Args:
        building_data: Building geometry, location, current condition
        retrofit_measures: List of proposed retrofit measures
        project_info: Optional project metadata
    
    Returns:
        Complete work package with scope, materials, costs, sequence
    """
    
    work_package = {
        "generated_at": datetime.now().isoformat(),
        "project_info": project_info or {},
        "building_summary": {
            "address": building_data.get("address", "Not specified"),
            "building_type": building_data.get("building_type", "residential"),
            "floor_area_m2": building_data.get("total_floor_area_m2", 0),
            "wall_area_m2": building_data.get("wall_area_m2", 0),
            "roof_area_m2": building_data.get("roof_area_m2", 0),
            "num_windows": len(building_data.get("windows", [])),
            "year_built": building_data.get("year_built", "Unknown")
        },
        "work_items": [],
        "installation_sequence": [],
        "total_costs": {
            "materials_low": 0,
            "materials_high": 0,
            "labour_low": 0,
            "labour_high": 0,
            "total_low": 0,
            "total_high": 0
        },
        "total_duration_days": 0,
        "warnings": [],
        "assumptions": []
    }
    
    # Process each retrofit measure
    sequence_order = 0
    for measure in retrofit_measures:
        measure_type = measure.get("type", "")
        measure_id = measure.get("id", measure_type)
        
        # Get cost data
        cost_data = None
        for key, data in RETROFIT_COSTS.items():
            if key in measure_type.lower().replace(" ", "_"):
                cost_data = data
                measure_id = key
                break
        
        if not cost_data:
            work_package["warnings"].append(f"No cost data found for: {measure_type}")
            continue
        
        # Determine area/quantity
        area_m2 = measure.get("area_m2", 0)
        num_units = measure.get("num_units", 0)
        
        # Auto-calculate from building data if not provided
        if area_m2 == 0 and "wall" in measure_type.lower():
            area_m2 = building_data.get("wall_area_m2", 100)
        elif area_m2 == 0 and "roof" in measure_type.lower():
            area_m2 = building_data.get("roof_area_m2", 50)
        elif area_m2 == 0 and "loft" in measure_type.lower():
            area_m2 = building_data.get("roof_area_m2", building_data.get("total_floor_area_m2", 100) / 2)
        elif area_m2 == 0 and "floor" in measure_type.lower():
            area_m2 = building_data.get("floor_area_m2", building_data.get("total_floor_area_m2", 100) / 2)
        
        if num_units == 0 and "window" in measure_type.lower():
            num_units = len(building_data.get("windows", [])) or 8
        
        # Calculate costs
        if cost_data.get("unit") == "m²":
            material_cost_low = area_m2 * cost_data["material_cost_low"]
            material_cost_high = area_m2 * cost_data["material_cost_high"]
            labour_cost_low = area_m2 * cost_data["labour_cost_low"]
            labour_cost_high = area_m2 * cost_data["labour_cost_high"]
            total_low = area_m2 * cost_data["total_low"]
            total_high = area_m2 * cost_data["total_high"]
            quantity_str = f"{area_m2:.0f} m²"
        elif cost_data.get("unit") == "window":
            material_cost_low = num_units * cost_data["material_cost_low"]
            material_cost_high = num_units * cost_data["material_cost_high"]
            labour_cost_low = num_units * cost_data["labour_cost_low"]
            labour_cost_high = num_units * cost_data["labour_cost_high"]
            total_low = num_units * cost_data["total_low"]
            total_high = num_units * cost_data["total_high"]
            quantity_str = f"{num_units} windows"
        else:
            material_cost_low = cost_data["material_cost_low"]
            material_cost_high = cost_data["material_cost_high"]
            labour_cost_low = cost_data["labour_cost_low"]
            labour_cost_high = cost_data["labour_cost_high"]
            total_low = cost_data["total_low"]
            total_high = cost_data["total_high"]
            quantity_str = f"1 {cost_data.get('unit', 'system')}"
        
        # Calculate materials and labour
        materials = calculate_material_quantities(measure_id, area_m2, num_units)
        labour = calculate_labour_requirements(measure_id, area_m2, num_units)
        
        # Determine sequence order
        sequence_order += 1
        for seq_key, seq_data in INSTALLATION_SEQUENCE.items():
            if seq_key in measure_type.lower() or any(word in measure_type.lower() for word in seq_key.split("_")):
                sequence_order = seq_data["order"]
                break
        
        # Build work item
        work_item = {
            "id": measure_id,
            "name": cost_data["name"],
            "description": measure.get("description", ""),
            "quantity": quantity_str,
            "unit": cost_data.get("unit", "item"),
            "materials": materials.get("materials", []),
            "labour": {
                "skill_level": labour.get("skill_level", "general"),
                "duration_days": labour.get("duration_days", 1),
                "person_days": labour.get("person_days", 2),
                "crew_size": labour.get("crew_size", 2),
                "notes": labour.get("notes", "")
            },
            "costs": {
                "materials_low": round(material_cost_low),
                "materials_high": round(material_cost_high),
                "labour_low": round(labour_cost_low),
                "labour_high": round(labour_cost_high),
                "total_low": round(total_low),
                "total_high": round(total_high)
            },
            "sequence_order": sequence_order,
            "dependencies": measure.get("dependencies", []),
            "warnings": []
        }
        
        # Add warnings for specific measures
        if "internal_wall" in measure_type.lower():
            work_item["warnings"].append("Internal insulation increases condensation risk - consider Glaser analysis")
            work_item["warnings"].append("Ensure adequate ventilation before installation")
        
        if "airtightness" in measure_type.lower():
            work_item["warnings"].append("Improved airtightness requires mechanical ventilation")
        
        work_package["work_items"].append(work_item)
        
        # Update totals
        work_package["total_costs"]["materials_low"] += round(material_cost_low)
        work_package["total_costs"]["materials_high"] += round(material_cost_high)
        work_package["total_costs"]["labour_low"] += round(labour_cost_low)
        work_package["total_costs"]["labour_high"] += round(labour_cost_high)
        work_package["total_costs"]["total_low"] += round(total_low)
        work_package["total_costs"]["total_high"] += round(total_high)
        work_package["total_duration_days"] += labour.get("duration_days", 1)
    
    # Sort work items by sequence
    work_package["work_items"].sort(key=lambda x: x["sequence_order"])
    
    # Generate installation sequence
    for i, item in enumerate(work_package["work_items"], 1):
        work_package["installation_sequence"].append({
            "step": i,
            "work_item": item["name"],
            "duration_days": item["labour"]["duration_days"],
            "skill_required": item["labour"]["skill_level"],
            "dependencies": item.get("dependencies", [])
        })
    
    # Add standard assumptions
    work_package["assumptions"] = [
        "Costs based on UK/European market rates (2024/2025)",
        "10% material wastage allowance included",
        "Standard 2-person crew assumed for most works",
        "Excludes scaffolding, skip hire, and permit costs",
        "Excludes VAT",
        "Weather-dependent works may extend duration",
        "Prices may vary by region and supplier"
    ]
    
    return work_package


def get_available_measures() -> List[Dict[str, Any]]:
    """Return list of available retrofit measures with cost ranges"""
    measures = []
    for key, data in RETROFIT_COSTS.items():
        measures.append({
            "id": key,
            "name": data["name"],
            "unit": data.get("unit", "item"),
            "cost_range": f"£{data['total_low']}-£{data['total_high']} per {data.get('unit', 'item')}",
            "skill_level": data.get("skill_level", "general")
        })
    return measures

# Wall Assembly Builder for RetrofitIQ
# Comprehensive layer-by-layer wall definition with support for all major wall types

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import math

# Surface thermal resistances (m²K/W)
RSI_INTERNAL = 0.13  # Internal surface resistance
RSE_EXTERNAL = 0.04  # External surface resistance

# Wall Type Definitions with Default Layer Configurations
WALL_TYPE_TEMPLATES = {
    "solid_wall": {
        "name": "Solid Wall",
        "category": "masonry",
        "description": "Traditional solid masonry construction (brick, stone, or block)",
        "common_thicknesses": [215, 225, 330, 450],  # mm
        "has_cavity": False,
        "requires_vapour_control": True,
        "typical_retrofit": "ewi_or_iwi",
        "default_layers": [
            {"material_id": "plaster_gypsum", "thickness_mm": 13, "position": "internal"},
            {"material_id": "brick_common", "thickness_mm": 215, "position": "structural"},
            {"material_id": "render_cement", "thickness_mm": 20, "position": "external"}
        ]
    },
    "cavity_wall": {
        "name": "Cavity Wall",
        "category": "masonry",
        "description": "Masonry wall with air cavity between inner and outer leaves",
        "common_thicknesses": [270, 300, 330],  # mm (total)
        "has_cavity": True,
        "cavity_width_mm": 50,
        "cavity_type": "unventilated",  # or "ventilated", "insulated"
        "requires_vapour_control": False,
        "typical_retrofit": "cavity_fill_or_ewi",
        "default_layers": [
            {"material_id": "plaster_gypsum", "thickness_mm": 13, "position": "internal"},
            {"material_id": "concrete_lightweight", "thickness_mm": 100, "position": "inner_leaf"},
            {"material_id": "air_gap_unventilated", "thickness_mm": 50, "position": "cavity", "is_cavity": True},
            {"material_id": "brick_common", "thickness_mm": 102, "position": "outer_leaf"},
        ]
    },
    "timber_frame": {
        "name": "Timber Frame Wall",
        "category": "timber",
        "description": "Timber stud frame with insulation between studs",
        "common_thicknesses": [140, 150, 200, 250],  # mm (stud depth)
        "has_cavity": False,
        "stud_spacing_mm": 600,
        "stud_width_mm": 45,
        "requires_vapour_control": True,
        "typical_retrofit": "service_void_or_external",
        "default_layers": [
            {"material_id": "plasterboard", "thickness_mm": 12.5, "position": "internal"},
            {"material_id": "vapour_control_layer", "thickness_mm": 0.2, "position": "vcl"},
            {"material_id": "mineral_wool", "thickness_mm": 140, "position": "between_studs", "has_bridging": True, "bridge_material": "timber_softwood", "bridge_fraction": 0.15},
            {"material_id": "osb", "thickness_mm": 9, "position": "sheathing"},
            {"material_id": "air_gap_ventilated", "thickness_mm": 25, "position": "ventilated_cavity"},
            {"material_id": "cement_board", "thickness_mm": 8, "position": "external_cladding"}
        ]
    },
    "concrete_wall": {
        "name": "Concrete Wall",
        "category": "masonry",
        "description": "In-situ or precast concrete construction",
        "common_thicknesses": [150, 200, 250, 300],  # mm
        "has_cavity": False,
        "requires_vapour_control": True,
        "typical_retrofit": "ewi_essential",
        "default_layers": [
            {"material_id": "plaster_gypsum", "thickness_mm": 13, "position": "internal"},
            {"material_id": "concrete_dense", "thickness_mm": 200, "position": "structural"},
            {"material_id": "render_cement", "thickness_mm": 20, "position": "external"}
        ]
    },
    "block_wall": {
        "name": "Block Wall",
        "category": "masonry",
        "description": "Concrete block or AAC block construction",
        "common_thicknesses": [100, 140, 150, 200],  # mm
        "has_cavity": False,
        "requires_vapour_control": True,
        "typical_retrofit": "ewi_or_iwi",
        "default_layers": [
            {"material_id": "plaster_gypsum", "thickness_mm": 13, "position": "internal"},
            {"material_id": "concrete_lightweight", "thickness_mm": 140, "position": "structural"},
            {"material_id": "render_cement", "thickness_mm": 20, "position": "external"}
        ]
    },
    "steel_frame": {
        "name": "Steel Frame Wall",
        "category": "metal",
        "description": "Light gauge steel frame with infill insulation",
        "common_thicknesses": [100, 150, 200],  # mm (frame depth)
        "has_cavity": False,
        "stud_spacing_mm": 600,
        "stud_width_mm": 50,
        "requires_vapour_control": True,
        "thermal_bridge_factor": 1.25,  # Steel conducts heat - higher bridge losses
        "typical_retrofit": "external_wrap_essential",
        "default_layers": [
            {"material_id": "plasterboard", "thickness_mm": 15, "position": "internal"},
            {"material_id": "vapour_control_layer", "thickness_mm": 0.2, "position": "vcl"},
            {"material_id": "mineral_wool", "thickness_mm": 150, "position": "between_studs", "has_bridging": True, "bridge_material": "steel_stud", "bridge_fraction": 0.10},
            {"material_id": "osb", "thickness_mm": 11, "position": "sheathing"},
            {"material_id": "air_gap_ventilated", "thickness_mm": 25, "position": "ventilated_cavity"},
            {"material_id": "cement_board", "thickness_mm": 8, "position": "external_cladding"}
        ]
    }
}

# Extended material database for wall assembly
ASSEMBLY_MATERIALS = {
    # Masonry
    "brick_common": {"name": "Common Brick", "lambda": 0.77, "density": 1750, "mu": 10, "category": "masonry"},
    "brick_engineering": {"name": "Engineering Brick", "lambda": 1.15, "density": 2100, "mu": 50, "category": "masonry"},
    "concrete_dense": {"name": "Dense Concrete", "lambda": 1.75, "density": 2300, "mu": 100, "category": "masonry"},
    "concrete_lightweight": {"name": "Lightweight Concrete Block", "lambda": 0.38, "density": 1100, "mu": 10, "category": "masonry"},
    "aac_block": {"name": "AAC Block (Aircrete)", "lambda": 0.16, "density": 500, "mu": 5, "category": "masonry"},
    "stone_granite": {"name": "Granite", "lambda": 2.80, "density": 2600, "mu": 10000, "category": "masonry"},
    "stone_limestone": {"name": "Limestone", "lambda": 1.50, "density": 2180, "mu": 30, "category": "masonry"},
    "stone_sandstone": {"name": "Sandstone", "lambda": 1.80, "density": 2200, "mu": 20, "category": "masonry"},
    
    # Timber & boards
    "timber_softwood": {"name": "Softwood Timber", "lambda": 0.13, "density": 500, "mu": 50, "category": "timber"},
    "timber_hardwood": {"name": "Hardwood Timber", "lambda": 0.18, "density": 700, "mu": 50, "category": "timber"},
    "osb": {"name": "OSB", "lambda": 0.13, "density": 650, "mu": 50, "category": "board"},
    "plywood": {"name": "Plywood", "lambda": 0.15, "density": 600, "mu": 150, "category": "board"},
    "plasterboard": {"name": "Plasterboard", "lambda": 0.21, "density": 900, "mu": 8, "category": "board"},
    "cement_board": {"name": "Cement Board", "lambda": 0.25, "density": 1100, "mu": 50, "category": "board"},
    
    # Insulation
    "mineral_wool": {"name": "Mineral Wool", "lambda": 0.035, "density": 30, "mu": 1, "category": "insulation"},
    "mineral_wool_hd": {"name": "Mineral Wool High Density", "lambda": 0.038, "density": 100, "mu": 1, "category": "insulation"},
    "pir_board": {"name": "PIR Board", "lambda": 0.022, "density": 32, "mu": 50, "category": "insulation"},
    "eps": {"name": "EPS", "lambda": 0.038, "density": 20, "mu": 30, "category": "insulation"},
    "eps_graphite": {"name": "EPS Graphite", "lambda": 0.031, "density": 15, "mu": 30, "category": "insulation"},
    "xps": {"name": "XPS", "lambda": 0.034, "density": 35, "mu": 150, "category": "insulation"},
    "wood_fibre": {"name": "Wood Fibre", "lambda": 0.038, "density": 160, "mu": 5, "category": "insulation"},
    "cellulose": {"name": "Cellulose", "lambda": 0.040, "density": 45, "mu": 2, "category": "insulation"},
    "phenolic_foam": {"name": "Phenolic Foam", "lambda": 0.020, "density": 35, "mu": 50, "category": "insulation"},
    "cavity_batts": {"name": "Cavity Batts (Blown)", "lambda": 0.040, "density": 25, "mu": 1, "category": "insulation"},
    
    # Finishes
    "plaster_gypsum": {"name": "Gypsum Plaster", "lambda": 0.50, "density": 1300, "mu": 10, "category": "finish"},
    "render_cement": {"name": "Cement Render", "lambda": 1.00, "density": 1900, "mu": 20, "category": "finish"},
    "render_lime": {"name": "Lime Render", "lambda": 0.80, "density": 1600, "mu": 10, "category": "finish"},
    "render_silicone": {"name": "Silicone Render", "lambda": 0.70, "density": 1800, "mu": 30, "category": "finish"},
    
    # Air & membranes
    "air_gap_unventilated": {"name": "Unventilated Air Gap", "lambda": 0.18, "density": 1, "mu": 1, "category": "air", "is_air": True},
    "air_gap_ventilated": {"name": "Ventilated Air Gap", "lambda": 0.55, "density": 1, "mu": 1, "category": "air", "is_air": True},
    "vapour_control_layer": {"name": "VCL (Polyethylene)", "lambda": 0.50, "density": 950, "mu": 50000, "category": "membrane"},
    "breather_membrane": {"name": "Breather Membrane", "lambda": 0.50, "density": 100, "mu": 0.1, "category": "membrane"},
    
    # Steel
    "steel_stud": {"name": "Steel Stud", "lambda": 50.0, "density": 7850, "mu": 1000000, "category": "metal"}
}

# Cavity configuration options
CAVITY_CONFIGS = {
    "unventilated": {
        "name": "Unventilated Cavity",
        "description": "Sealed air cavity with no ventilation",
        "thermal_resistance": 0.18,  # m²K/W for 50mm cavity
        "suitable_for_insulation": True,
        "moisture_risk": "low"
    },
    "partially_ventilated": {
        "name": "Partially Ventilated Cavity",
        "description": "Cavity with limited ventilation openings",
        "thermal_resistance": 0.09,  # Reduced due to air movement
        "suitable_for_insulation": True,
        "moisture_risk": "medium"
    },
    "fully_ventilated": {
        "name": "Fully Ventilated Cavity",
        "description": "Cavity with continuous ventilation",
        "thermal_resistance": 0.0,  # No thermal benefit
        "suitable_for_insulation": False,
        "moisture_risk": "low"
    },
    "insulated": {
        "name": "Insulated Cavity",
        "description": "Cavity filled with insulation material",
        "thermal_resistance": None,  # Depends on insulation type
        "suitable_for_insulation": True,
        "moisture_risk": "requires_assessment"
    }
}


class WallLayer(BaseModel):
    """Represents a single layer in a wall assembly"""
    material_id: str
    thickness_mm: float
    position: str = "general"
    is_cavity: bool = False
    has_bridging: bool = False
    bridge_material: Optional[str] = None
    bridge_fraction: float = 0.0  # Fraction of area that is bridging element


class WallAssembly(BaseModel):
    """Complete wall assembly definition"""
    assembly_id: Optional[str] = None
    name: str
    wall_type: str
    layers: List[WallLayer]
    cavity_config: Optional[str] = None
    cavity_insulation: Optional[str] = None
    total_thickness_mm: Optional[float] = None
    notes: Optional[str] = None


def get_material_properties(material_id: str) -> Dict[str, Any]:
    """Get material properties from database"""
    material = ASSEMBLY_MATERIALS.get(material_id)
    if not material:
        return {"name": "Unknown", "lambda": 1.0, "density": 1000, "mu": 10}
    return material


def calculate_layer_r_value(layer: WallLayer) -> float:
    """Calculate thermal resistance of a single layer"""
    material = get_material_properties(layer.material_id)
    
    if layer.is_cavity:
        # Handle cavity layers
        cavity_config = CAVITY_CONFIGS.get("unventilated", {})
        return cavity_config.get("thermal_resistance", 0.18)
    
    # Calculate R-value: R = d / λ
    thickness_m = layer.thickness_mm / 1000
    lambda_value = material["lambda"]
    
    if layer.has_bridging and layer.bridge_material:
        # Calculate combined R-value with thermal bridging (ISO 6946 method)
        bridge_material = get_material_properties(layer.bridge_material)
        
        r_insulation = thickness_m / lambda_value
        r_bridge = thickness_m / bridge_material["lambda"]
        
        # Parallel path method (simplified)
        f_bridge = layer.bridge_fraction
        f_insulation = 1 - f_bridge
        
        # Upper limit (parallel)
        r_upper = 1 / (f_insulation / r_insulation + f_bridge / r_bridge) if r_insulation > 0 else r_bridge
        
        return r_upper
    
    return thickness_m / lambda_value if lambda_value > 0 else 0


def calculate_wall_u_value(assembly: WallAssembly) -> Dict[str, Any]:
    """
    Calculate U-value for complete wall assembly using ISO 6946 method.
    Returns U-value and detailed breakdown.
    """
    # Surface resistances
    r_total = RSI_INTERNAL + RSE_EXTERNAL
    
    layer_breakdown = []
    total_thickness = 0
    
    for layer in assembly.layers:
        material = get_material_properties(layer.material_id)
        r_layer = calculate_layer_r_value(layer)
        r_total += r_layer
        total_thickness += layer.thickness_mm
        
        layer_breakdown.append({
            "material": material["name"],
            "material_id": layer.material_id,
            "thickness_mm": layer.thickness_mm,
            "lambda": material["lambda"],
            "r_value": round(r_layer, 4),
            "position": layer.position,
            "is_cavity": layer.is_cavity,
            "has_bridging": layer.has_bridging
        })
    
    u_value = 1 / r_total if r_total > 0 else 999
    
    return {
        "u_value": round(u_value, 3),
        "r_total": round(r_total, 3),
        "r_internal": RSI_INTERNAL,
        "r_external": RSE_EXTERNAL,
        "total_thickness_mm": total_thickness,
        "layer_breakdown": layer_breakdown,
        "calculation_method": "ISO 6946",
        "meets_regulations": {
            "uk_part_l": u_value <= 0.18,
            "passive_house": u_value <= 0.15,
            "enerphit": u_value <= 0.35
        }
    }


def calculate_vapour_resistance(assembly: WallAssembly) -> Dict[str, Any]:
    """Calculate vapour diffusion resistance for condensation risk assessment"""
    sd_total = 0
    layer_sd = []
    
    for layer in assembly.layers:
        if layer.is_cavity:
            continue
            
        material = get_material_properties(layer.material_id)
        mu = material.get("mu", 10)
        thickness_m = layer.thickness_mm / 1000
        
        # Sd value = μ × d
        sd = mu * thickness_m
        sd_total += sd
        
        layer_sd.append({
            "material": material["name"],
            "thickness_mm": layer.thickness_mm,
            "mu": mu,
            "sd_value": round(sd, 3)
        })
    
    return {
        "total_sd_value": round(sd_total, 2),
        "layer_breakdown": layer_sd,
        "vapour_resistance_rating": "high" if sd_total > 10 else "medium" if sd_total > 1 else "low"
    }


def get_wall_type_templates() -> Dict[str, Any]:
    """Return all available wall type templates"""
    templates = {}
    for key, template in WALL_TYPE_TEMPLATES.items():
        templates[key] = {
            "name": template["name"],
            "category": template["category"],
            "description": template["description"],
            "common_thicknesses": template["common_thicknesses"],
            "has_cavity": template["has_cavity"],
            "typical_retrofit": template["typical_retrofit"]
        }
    return templates


def get_assembly_materials() -> Dict[str, Any]:
    """Return all materials available for wall assembly"""
    return {
        "masonry": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "masonry"},
        "timber": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "timber"},
        "board": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "board"},
        "insulation": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "insulation"},
        "finish": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "finish"},
        "air": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "air"},
        "membrane": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "membrane"},
        "metal": {k: v for k, v in ASSEMBLY_MATERIALS.items() if v["category"] == "metal"}
    }


def get_cavity_configurations() -> Dict[str, Any]:
    """Return all cavity configuration options"""
    return CAVITY_CONFIGS


def create_assembly_from_template(wall_type: str, customizations: Dict[str, Any] = None) -> WallAssembly:
    """Create a wall assembly from a template with optional customizations"""
    if wall_type not in WALL_TYPE_TEMPLATES:
        raise ValueError(f"Unknown wall type: {wall_type}")
    
    template = WALL_TYPE_TEMPLATES[wall_type]
    layers = []
    
    for layer_def in template["default_layers"]:
        layer = WallLayer(
            material_id=layer_def["material_id"],
            thickness_mm=layer_def["thickness_mm"],
            position=layer_def.get("position", "general"),
            is_cavity=layer_def.get("is_cavity", False),
            has_bridging=layer_def.get("has_bridging", False),
            bridge_material=layer_def.get("bridge_material"),
            bridge_fraction=layer_def.get("bridge_fraction", 0.0)
        )
        layers.append(layer)
    
    assembly = WallAssembly(
        name=template["name"],
        wall_type=wall_type,
        layers=layers,
        cavity_config=template.get("cavity_type"),
        notes=template["description"]
    )
    
    # Apply customizations
    if customizations:
        if "cavity_insulation" in customizations and template.get("has_cavity"):
            # Add insulation to cavity
            assembly.cavity_insulation = customizations["cavity_insulation"]
            for i, layer in enumerate(assembly.layers):
                if layer.is_cavity:
                    insulation_material = customizations["cavity_insulation"]
                    assembly.layers[i] = WallLayer(
                        material_id=insulation_material,
                        thickness_mm=layer.thickness_mm,
                        position="cavity_insulation",
                        is_cavity=False
                    )
        
        if "structural_thickness" in customizations:
            for layer in assembly.layers:
                if layer.position in ["structural", "inner_leaf"]:
                    layer.thickness_mm = customizations["structural_thickness"]
    
    return assembly


def calculate_retrofit_u_value(
    existing_assembly: WallAssembly,
    insulation_type: str,
    insulation_thickness_mm: float,
    location: str = "external"  # or "internal", "cavity"
) -> Dict[str, Any]:
    """
    Calculate U-value after adding retrofit insulation.
    """
    insulation_material = get_material_properties(insulation_type)
    if not insulation_material:
        raise ValueError(f"Unknown insulation type: {insulation_type}")
    
    # Create retrofit layer
    retrofit_layer = WallLayer(
        material_id=insulation_type,
        thickness_mm=insulation_thickness_mm,
        position=f"retrofit_{location}"
    )
    
    # Calculate original U-value
    original_result = calculate_wall_u_value(existing_assembly)
    original_u = original_result["u_value"]
    
    # Create new assembly with retrofit
    retrofit_layers = list(existing_assembly.layers)
    
    if location == "external":
        # Add before external finish or at end
        retrofit_layers.append(retrofit_layer)
    elif location == "internal":
        # Add at beginning after internal finish
        retrofit_layers.insert(0, retrofit_layer)
    elif location == "cavity":
        # Replace cavity air with insulation
        for i, layer in enumerate(retrofit_layers):
            if layer.is_cavity:
                retrofit_layers[i] = retrofit_layer
                break
    
    retrofit_assembly = WallAssembly(
        name=f"{existing_assembly.name} + {insulation_material['name']} ({location})",
        wall_type=existing_assembly.wall_type,
        layers=retrofit_layers,
        notes=f"Retrofit: {insulation_thickness_mm}mm {insulation_material['name']} ({location})"
    )
    
    retrofit_result = calculate_wall_u_value(retrofit_assembly)
    retrofit_u = retrofit_result["u_value"]
    
    return {
        "original_u_value": original_u,
        "retrofit_u_value": retrofit_u,
        "u_value_improvement": round(original_u - retrofit_u, 3),
        "improvement_percent": round((1 - retrofit_u / original_u) * 100, 1) if original_u > 0 else 0,
        "insulation_added": {
            "material": insulation_material["name"],
            "thickness_mm": insulation_thickness_mm,
            "location": location
        },
        "retrofit_assembly": retrofit_assembly.model_dump(),
        "detailed_calculation": retrofit_result
    }


def recommend_insulation_thickness(
    target_u_value: float,
    existing_assembly: WallAssembly,
    insulation_type: str,
    location: str = "external",
    max_thickness_mm: float = 300
) -> Dict[str, Any]:
    """
    Calculate required insulation thickness to achieve target U-value.
    """
    insulation_material = get_material_properties(insulation_type)
    if not insulation_material:
        raise ValueError(f"Unknown insulation type: {insulation_type}")
    
    original_result = calculate_wall_u_value(existing_assembly)
    original_u = original_result["u_value"]
    original_r = original_result["r_total"]
    
    if target_u_value >= original_u:
        return {
            "required_thickness_mm": 0,
            "message": "Target U-value already achieved",
            "original_u_value": original_u,
            "target_u_value": target_u_value
        }
    
    # Calculate required additional R-value
    target_r = 1 / target_u_value
    additional_r_needed = target_r - original_r
    
    # Calculate required thickness: d = R × λ
    lambda_value = insulation_material["lambda"]
    required_thickness_m = additional_r_needed * lambda_value
    required_thickness_mm = required_thickness_m * 1000
    
    # Round up to nearest 10mm
    required_thickness_mm = math.ceil(required_thickness_mm / 10) * 10
    
    achievable = required_thickness_mm <= max_thickness_mm
    
    return {
        "required_thickness_mm": min(required_thickness_mm, max_thickness_mm),
        "insulation_material": insulation_material["name"],
        "lambda_value": lambda_value,
        "original_u_value": original_u,
        "target_u_value": target_u_value,
        "achievable": achievable,
        "location": location,
        "additional_r_needed": round(additional_r_needed, 3),
        "notes": "Calculation based on ISO 6946. Add 10-20% for thermal bridging in practice." if achievable else f"Maximum thickness ({max_thickness_mm}mm) exceeded. Consider higher performance insulation."
    }

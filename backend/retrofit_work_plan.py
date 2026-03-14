# Retrofit Work Plan Engine
# Generates step-by-step implementation plans for contractors

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import copy


class WorkPhase(str, Enum):
    PREPARATION = "preparation"
    DEMOLITION = "demolition"
    STRUCTURAL = "structural"
    INSULATION = "insulation"
    AIRTIGHTNESS = "airtightness"
    SERVICES = "services"
    VENTILATION = "ventilation"
    WINDOWS = "windows"
    FINISHES = "finishes"
    COMMISSIONING = "commissioning"


class TaskPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# Work phase definitions with sequencing
WORK_PHASES = {
    WorkPhase.PREPARATION.value: {
        "name": "Preparation & Setup",
        "order": 1,
        "duration_days": {"min": 1, "typical": 2, "max": 5},
        "description": "Site setup, protection, and initial assessments",
        "tasks": [
            {"id": "site_setup", "name": "Site setup and protection", "duration_hours": 4},
            {"id": "scaffold_erect", "name": "Scaffold erection (if required)", "duration_hours": 8},
            {"id": "service_locate", "name": "Locate and mark services", "duration_hours": 2},
            {"id": "photo_record", "name": "Pre-work photographic record", "duration_hours": 1}
        ]
    },
    WorkPhase.DEMOLITION.value: {
        "name": "Removal & Demolition",
        "order": 2,
        "duration_days": {"min": 1, "typical": 3, "max": 7},
        "description": "Remove existing finishes and obsolete elements",
        "tasks": [
            {"id": "strip_internal", "name": "Strip internal finishes where required", "duration_hours": 8},
            {"id": "remove_windows", "name": "Remove existing windows", "duration_hours": 4},
            {"id": "remove_vent", "name": "Remove obsolete ventilation equipment", "duration_hours": 2},
            {"id": "waste_disposal", "name": "Waste removal and disposal", "duration_hours": 4}
        ]
    },
    WorkPhase.STRUCTURAL.value: {
        "name": "Structural Work",
        "order": 3,
        "duration_days": {"min": 0, "typical": 2, "max": 10},
        "description": "Structural repairs and thermal break installation",
        "tasks": [
            {"id": "repair_masonry", "name": "Repair damaged masonry/structure", "duration_hours": 8},
            {"id": "install_lintels", "name": "Install insulated lintels", "duration_hours": 4},
            {"id": "thermal_breaks", "name": "Install structural thermal breaks", "duration_hours": 8}
        ]
    },
    WorkPhase.INSULATION.value: {
        "name": "Insulation Installation",
        "order": 4,
        "duration_days": {"min": 3, "typical": 7, "max": 14},
        "description": "Install wall, roof, and floor insulation",
        "tasks": [
            {"id": "wall_insulation", "name": "Install wall insulation", "duration_hours": 24},
            {"id": "roof_insulation", "name": "Install roof/loft insulation", "duration_hours": 8},
            {"id": "floor_insulation", "name": "Install floor insulation", "duration_hours": 16},
            {"id": "reveal_insulation", "name": "Insulate window/door reveals", "duration_hours": 8}
        ]
    },
    WorkPhase.AIRTIGHTNESS.value: {
        "name": "Airtightness Layer",
        "order": 5,
        "duration_days": {"min": 2, "typical": 4, "max": 7},
        "description": "Install and seal airtightness membrane and tapes",
        "tasks": [
            {"id": "membrane_install", "name": "Install airtightness membrane", "duration_hours": 8},
            {"id": "junction_seal", "name": "Seal all junctions with tape", "duration_hours": 8},
            {"id": "service_seal", "name": "Seal around service penetrations", "duration_hours": 4},
            {"id": "blower_test", "name": "Interim airtightness test", "duration_hours": 2}
        ]
    },
    WorkPhase.WINDOWS.value: {
        "name": "Window Installation",
        "order": 6,
        "duration_days": {"min": 2, "typical": 4, "max": 8},
        "description": "Install new windows with proper sealing",
        "tasks": [
            {"id": "window_install", "name": "Install new windows", "duration_hours": 16},
            {"id": "window_seal", "name": "Seal window frames to airtightness layer", "duration_hours": 4},
            {"id": "window_insulate", "name": "Insulate around window frames", "duration_hours": 4},
            {"id": "sill_finish", "name": "Install window sills and trims", "duration_hours": 4}
        ]
    },
    WorkPhase.VENTILATION.value: {
        "name": "Ventilation System",
        "order": 7,
        "duration_days": {"min": 2, "typical": 5, "max": 10},
        "description": "Install MVHR or MEV system with ductwork",
        "tasks": [
            {"id": "duct_routes", "name": "Plan and prepare duct routes", "duration_hours": 4},
            {"id": "mvhr_unit", "name": "Install MVHR unit", "duration_hours": 4},
            {"id": "ductwork", "name": "Install ductwork", "duration_hours": 16},
            {"id": "terminals", "name": "Install supply/extract terminals", "duration_hours": 8},
            {"id": "duct_seal", "name": "Seal duct connections", "duration_hours": 4}
        ]
    },
    WorkPhase.SERVICES.value: {
        "name": "Services & Electrical",
        "order": 8,
        "duration_days": {"min": 1, "typical": 3, "max": 7},
        "description": "Update electrical and plumbing services",
        "tasks": [
            {"id": "relocate_electric", "name": "Relocate electrical outlets/switches", "duration_hours": 8},
            {"id": "relocate_plumb", "name": "Relocate plumbing if required", "duration_hours": 8},
            {"id": "new_heating", "name": "Install/modify heating system", "duration_hours": 8}
        ]
    },
    WorkPhase.FINISHES.value: {
        "name": "Finishes",
        "order": 9,
        "duration_days": {"min": 3, "typical": 5, "max": 10},
        "description": "Internal and external finishing works",
        "tasks": [
            {"id": "plasterboard", "name": "Install plasterboard linings", "duration_hours": 16},
            {"id": "skim_plaster", "name": "Skim coat plaster", "duration_hours": 8},
            {"id": "external_render", "name": "Apply external render/cladding", "duration_hours": 16},
            {"id": "decoration", "name": "Decoration", "duration_hours": 8}
        ]
    },
    WorkPhase.COMMISSIONING.value: {
        "name": "Commissioning & Handover",
        "order": 10,
        "duration_days": {"min": 1, "typical": 2, "max": 3},
        "description": "Final testing, commissioning, and client handover",
        "tasks": [
            {"id": "final_airtightness", "name": "Final airtightness test", "duration_hours": 2},
            {"id": "commission_mvhr", "name": "Commission MVHR system", "duration_hours": 4},
            {"id": "balance_flows", "name": "Balance ventilation flows", "duration_hours": 2},
            {"id": "client_training", "name": "Client training on systems", "duration_hours": 2},
            {"id": "handover_docs", "name": "Prepare handover documentation", "duration_hours": 4}
        ]
    }
}


# Measure to phase mapping
MEASURE_PHASE_MAPPING = {
    "external_wall_insulation_eps": [WorkPhase.PREPARATION, WorkPhase.INSULATION, WorkPhase.FINISHES],
    "external_wall_insulation_mineral_wool": [WorkPhase.PREPARATION, WorkPhase.INSULATION, WorkPhase.FINISHES],
    "internal_wall_insulation_rigid": [WorkPhase.DEMOLITION, WorkPhase.INSULATION, WorkPhase.AIRTIGHTNESS, WorkPhase.FINISHES],
    "cavity_wall_insulation": [WorkPhase.INSULATION],
    "loft_insulation_mineral_wool": [WorkPhase.INSULATION],
    "rafter_insulation": [WorkPhase.INSULATION, WorkPhase.AIRTIGHTNESS, WorkPhase.FINISHES],
    "double_glazing_upgrade": [WorkPhase.WINDOWS],
    "triple_glazing": [WorkPhase.WINDOWS],
    "secondary_glazing": [WorkPhase.WINDOWS],
    "mvhr_system": [WorkPhase.VENTILATION, WorkPhase.COMMISSIONING],
    "mev_system": [WorkPhase.VENTILATION, WorkPhase.COMMISSIONING],
    "thermal_break_window_reveal": [WorkPhase.INSULATION, WorkPhase.WINDOWS],
    "balcony_thermal_break": [WorkPhase.STRUCTURAL]
}


def generate_work_plan(
    selected_measures: List[str],
    building_data: Dict,
    start_date: Optional[str] = None,
    preferences: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Generate a comprehensive work plan for selected retrofit measures
    
    Args:
        selected_measures: List of measure IDs to include
        building_data: Building characteristics
        start_date: Planned start date (ISO format)
        preferences: Planning preferences (e.g., working days per week)
    
    Returns:
        Complete work plan with phases, tasks, timeline, and costs
    """
    preferences = preferences or {}
    working_days_per_week = preferences.get("working_days_per_week", 5)
    hours_per_day = preferences.get("hours_per_day", 8)
    
    # Determine which phases are needed
    required_phases = set()
    for measure in selected_measures:
        phases = MEASURE_PHASE_MAPPING.get(measure, [])
        for phase in phases:
            required_phases.add(phase.value if isinstance(phase, WorkPhase) else phase)
    
    # Always include preparation and commissioning
    required_phases.add(WorkPhase.PREPARATION.value)
    required_phases.add(WorkPhase.COMMISSIONING.value)
    
    # Build phase plan
    phases = []
    total_duration_days = 0
    total_labor_hours = 0
    
    current_date = datetime.fromisoformat(start_date) if start_date else datetime.now()
    
    for phase_key, phase_data in sorted(WORK_PHASES.items(), key=lambda x: x[1]["order"]):
        if phase_key not in required_phases:
            continue
        
        # Filter tasks based on selected measures
        relevant_tasks = get_relevant_tasks(phase_key, selected_measures, phase_data["tasks"])
        if not relevant_tasks and phase_key not in [WorkPhase.PREPARATION.value, WorkPhase.COMMISSIONING.value]:
            continue
        
        # Calculate phase duration
        task_hours = sum(t.get("duration_hours", 4) for t in relevant_tasks)
        phase_days = max(1, task_hours // hours_per_day)
        
        # Apply building size factor
        floor_area = building_data.get("floor_area", 100)
        size_factor = max(1.0, floor_area / 100)
        adjusted_days = int(phase_days * size_factor)
        
        phase_end_date = current_date + timedelta(days=adjusted_days)
        
        phases.append({
            "id": phase_key,
            "name": phase_data["name"],
            "description": phase_data["description"],
            "order": phase_data["order"],
            "start_date": current_date.isoformat(),
            "end_date": phase_end_date.isoformat(),
            "duration_days": adjusted_days,
            "tasks": relevant_tasks,
            "labor_hours": task_hours,
            "dependencies": get_phase_dependencies(phase_key),
            "critical_path": phase_key in [WorkPhase.INSULATION.value, WorkPhase.AIRTIGHTNESS.value]
        })
        
        total_duration_days += adjusted_days
        total_labor_hours += task_hours
        current_date = phase_end_date
    
    # Generate material list
    materials = generate_material_list(selected_measures, building_data)
    
    # Generate quality checkpoints
    checkpoints = generate_quality_checkpoints(phases)
    
    # Calculate costs
    costs = calculate_work_plan_costs(phases, materials, building_data)
    
    return {
        "plan_id": f"WP-{datetime.now().strftime('%Y%m%d%H%M')}",
        "created_at": datetime.now().isoformat(),
        "building_summary": {
            "floor_area_m2": building_data.get("floor_area", 100),
            "building_type": building_data.get("building_type", "residential"),
            "year_built": building_data.get("year_built", 1970)
        },
        "selected_measures": selected_measures,
        "phases": phases,
        "timeline": {
            "start_date": start_date or datetime.now().isoformat(),
            "end_date": current_date.isoformat(),
            "total_duration_days": total_duration_days,
            "total_labor_hours": total_labor_hours,
            "working_days_per_week": working_days_per_week
        },
        "materials": materials,
        "quality_checkpoints": checkpoints,
        "costs": costs,
        "recommendations": generate_work_recommendations(phases, building_data)
    }


def get_relevant_tasks(phase_key: str, selected_measures: List[str], all_tasks: List[Dict]) -> List[Dict]:
    """Filter tasks based on selected measures"""
    tasks = []
    
    # Task relevance mapping
    task_measure_map = {
        "wall_insulation": ["external_wall_insulation_eps", "external_wall_insulation_mineral_wool", "internal_wall_insulation_rigid", "cavity_wall_insulation"],
        "roof_insulation": ["loft_insulation_mineral_wool", "rafter_insulation"],
        "floor_insulation": ["floor_insulation"],
        "reveal_insulation": ["thermal_break_window_reveal", "external_wall_insulation_eps", "external_wall_insulation_mineral_wool"],
        "window_install": ["double_glazing_upgrade", "triple_glazing"],
        "membrane_install": ["internal_wall_insulation_rigid", "rafter_insulation", "mvhr_system"],
        "mvhr_unit": ["mvhr_system"],
        "ductwork": ["mvhr_system", "mev_system"],
        "thermal_breaks": ["balcony_thermal_break"]
    }
    
    for task in all_tasks:
        task_id = task.get("id", "")
        
        # Check if task is relevant to selected measures
        relevant_measures = task_measure_map.get(task_id, [])
        if relevant_measures:
            if any(m in selected_measures for m in relevant_measures):
                tasks.append(task)
        else:
            # Generic tasks always included
            tasks.append(task)
    
    return tasks


def get_phase_dependencies(phase_key: str) -> List[str]:
    """Get dependencies for a phase"""
    dependencies = {
        WorkPhase.DEMOLITION.value: [WorkPhase.PREPARATION.value],
        WorkPhase.STRUCTURAL.value: [WorkPhase.DEMOLITION.value],
        WorkPhase.INSULATION.value: [WorkPhase.STRUCTURAL.value],
        WorkPhase.AIRTIGHTNESS.value: [WorkPhase.INSULATION.value],
        WorkPhase.WINDOWS.value: [WorkPhase.AIRTIGHTNESS.value],
        WorkPhase.VENTILATION.value: [WorkPhase.AIRTIGHTNESS.value],
        WorkPhase.SERVICES.value: [WorkPhase.AIRTIGHTNESS.value],
        WorkPhase.FINISHES.value: [WorkPhase.WINDOWS.value, WorkPhase.SERVICES.value],
        WorkPhase.COMMISSIONING.value: [WorkPhase.VENTILATION.value, WorkPhase.FINISHES.value]
    }
    return dependencies.get(phase_key, [])


def generate_material_list(selected_measures: List[str], building_data: Dict) -> List[Dict]:
    """Generate material requirements list"""
    materials = []
    floor_area = building_data.get("floor_area", 100)
    wall_area = building_data.get("wall_area", floor_area * 1.5)
    window_area = building_data.get("window_area", floor_area * 0.2)
    
    material_specs = {
        "external_wall_insulation_eps": [
            {"name": "EPS Insulation Board 100mm", "unit": "m²", "quantity_factor": 1.1, "area_type": "wall"},
            {"name": "Adhesive Mortar", "unit": "bags", "quantity_factor": 0.2, "area_type": "wall"},
            {"name": "Mechanical Fixings", "unit": "units", "quantity_factor": 6, "area_type": "wall"},
            {"name": "Base Coat Render", "unit": "bags", "quantity_factor": 0.15, "area_type": "wall"},
            {"name": "Finishing Render", "unit": "bags", "quantity_factor": 0.1, "area_type": "wall"}
        ],
        "external_wall_insulation_mineral_wool": [
            {"name": "Mineral Wool Board 120mm", "unit": "m²", "quantity_factor": 1.1, "area_type": "wall"},
            {"name": "Breathable Adhesive", "unit": "bags", "quantity_factor": 0.2, "area_type": "wall"},
            {"name": "Mechanical Fixings", "unit": "units", "quantity_factor": 6, "area_type": "wall"},
            {"name": "Lime Render", "unit": "bags", "quantity_factor": 0.2, "area_type": "wall"}
        ],
        "internal_wall_insulation_rigid": [
            {"name": "PIR Insulation Board 60mm", "unit": "m²", "quantity_factor": 1.05, "area_type": "wall"},
            {"name": "Plasterboard 12.5mm", "unit": "m²", "quantity_factor": 1.1, "area_type": "wall"},
            {"name": "Adhesive", "unit": "tubes", "quantity_factor": 0.1, "area_type": "wall"},
            {"name": "Vapour Control Membrane", "unit": "m²", "quantity_factor": 1.15, "area_type": "wall"}
        ],
        "loft_insulation_mineral_wool": [
            {"name": "Mineral Wool Roll 300mm", "unit": "m²", "quantity_factor": 1.1, "area_type": "floor"}
        ],
        "mvhr_system": [
            {"name": "MVHR Unit 90% Efficiency", "unit": "unit", "quantity_factor": 1, "area_type": "fixed"},
            {"name": "Rigid Ductwork 160mm", "unit": "m", "quantity_factor": 0.3, "area_type": "floor"},
            {"name": "Supply/Extract Valves", "unit": "units", "quantity_factor": 0.1, "area_type": "floor"},
            {"name": "Duct Tape & Sealant", "unit": "set", "quantity_factor": 1, "area_type": "fixed"}
        ],
        "double_glazing_upgrade": [
            {"name": "A-Rated Double Glazed Units", "unit": "m²", "quantity_factor": 1.0, "area_type": "window"},
            {"name": "uPVC/Timber Frames", "unit": "m²", "quantity_factor": 1.0, "area_type": "window"},
            {"name": "Expanding Foam", "unit": "cans", "quantity_factor": 0.5, "area_type": "window"},
            {"name": "Airtightness Tape", "unit": "m", "quantity_factor": 4, "area_type": "window"}
        ],
        "triple_glazing": [
            {"name": "Triple Glazed Units U=0.8", "unit": "m²", "quantity_factor": 1.0, "area_type": "window"},
            {"name": "Insulated Timber Frames", "unit": "m²", "quantity_factor": 1.0, "area_type": "window"},
            {"name": "Compribands & Tapes", "unit": "m", "quantity_factor": 4, "area_type": "window"}
        ]
    }
    
    for measure in selected_measures:
        specs = material_specs.get(measure, [])
        for spec in specs:
            area = {
                "wall": wall_area,
                "floor": floor_area,
                "window": window_area,
                "fixed": 1
            }.get(spec["area_type"], floor_area)
            
            quantity = area * spec["quantity_factor"]
            
            materials.append({
                "measure": measure,
                "name": spec["name"],
                "unit": spec["unit"],
                "quantity": round(quantity, 1),
                "note": f"For {measure.replace('_', ' ')}"
            })
    
    return materials


def generate_quality_checkpoints(phases: List[Dict]) -> List[Dict]:
    """Generate quality control checkpoints"""
    checkpoints = []
    
    checkpoint_definitions = {
        WorkPhase.INSULATION.value: [
            {"name": "Insulation continuity check", "description": "Verify no gaps in insulation layer", "critical": True},
            {"name": "Thermal bridge treatment", "description": "Check reveals and junctions are insulated", "critical": True}
        ],
        WorkPhase.AIRTIGHTNESS.value: [
            {"name": "Airtightness membrane continuity", "description": "Check membrane is continuous and sealed", "critical": True},
            {"name": "Interim blower door test", "description": "Test airtightness before finishes", "critical": True}
        ],
        WorkPhase.WINDOWS.value: [
            {"name": "Window seal verification", "description": "Check window frames are sealed to airtight layer", "critical": True},
            {"name": "Opening function test", "description": "Verify all windows open correctly", "critical": False}
        ],
        WorkPhase.VENTILATION.value: [
            {"name": "Duct leakage test", "description": "Test ductwork for air leakage", "critical": True},
            {"name": "Flow rate measurement", "description": "Measure supply and extract flow rates", "critical": True}
        ],
        WorkPhase.COMMISSIONING.value: [
            {"name": "Final airtightness test", "description": "Blower door test to verify n50 target", "critical": True},
            {"name": "MVHR commissioning", "description": "Balance system and verify efficiency", "critical": True},
            {"name": "Thermal imaging survey", "description": "Check for cold spots and defects", "critical": False}
        ]
    }
    
    for phase in phases:
        phase_id = phase["id"]
        if phase_id in checkpoint_definitions:
            for cp in checkpoint_definitions[phase_id]:
                checkpoints.append({
                    "phase": phase_id,
                    "phase_name": phase["name"],
                    **cp
                })
    
    return checkpoints


def calculate_work_plan_costs(phases: List[Dict], materials: List[Dict], building_data: Dict) -> Dict[str, Any]:
    """Calculate costs for the work plan"""
    labor_rate = building_data.get("labor_rate", 45)  # €/hour
    
    total_labor_hours = sum(p["labor_hours"] for p in phases)
    labor_cost = total_labor_hours * labor_rate
    
    # Estimate material costs (simplified)
    material_unit_costs = {
        "EPS Insulation Board 100mm": 15,
        "Mineral Wool Board 120mm": 18,
        "PIR Insulation Board 60mm": 22,
        "Plasterboard 12.5mm": 8,
        "A-Rated Double Glazed Units": 200,
        "Triple Glazed Units U=0.8": 300,
        "MVHR Unit 90% Efficiency": 3000,
        "Rigid Ductwork 160mm": 25,
        "Mineral Wool Roll 300mm": 6
    }
    
    material_cost = 0
    for mat in materials:
        unit_cost = material_unit_costs.get(mat["name"], 20)
        material_cost += mat["quantity"] * unit_cost
    
    # Overhead and profit (15%)
    overhead = (labor_cost + material_cost) * 0.15
    
    # Contingency (10%)
    contingency = (labor_cost + material_cost + overhead) * 0.10
    
    total = labor_cost + material_cost + overhead + contingency
    
    return {
        "labor_hours": total_labor_hours,
        "labor_rate": labor_rate,
        "labor_cost": round(labor_cost, 0),
        "material_cost": round(material_cost, 0),
        "overhead_profit": round(overhead, 0),
        "contingency": round(contingency, 0),
        "total_cost": round(total, 0),
        "cost_per_m2": round(total / building_data.get("floor_area", 100), 0)
    }


def generate_work_recommendations(phases: List[Dict], building_data: Dict) -> List[Dict]:
    """Generate recommendations for the work plan"""
    recommendations = []
    
    # Check for airtightness work
    has_airtightness = any(p["id"] == WorkPhase.AIRTIGHTNESS.value for p in phases)
    if has_airtightness:
        recommendations.append({
            "type": "critical",
            "title": "Airtightness Testing",
            "description": "Conduct interim airtightness test before applying finishes to catch defects early"
        })
    
    # Check for MVHR
    has_ventilation = any(p["id"] == WorkPhase.VENTILATION.value for p in phases)
    if has_ventilation:
        recommendations.append({
            "type": "important",
            "title": "MVHR Location",
            "description": "Install MVHR unit in a warm space for optimal efficiency. Ensure easy access for filter changes."
        })
    
    # Building age recommendations
    year_built = building_data.get("year_built", 1970)
    if year_built < 1920:
        recommendations.append({
            "type": "warning",
            "title": "Traditional Building",
            "description": "Pre-1920 building requires breathable insulation approach. Avoid trapping moisture in walls."
        })
    
    # General best practices
    recommendations.append({
        "type": "info",
        "title": "Sequence Matters",
        "description": "Complete insulation and airtightness work before installing services to avoid penetrating membranes."
    })
    
    return recommendations


def get_work_plan_templates() -> List[Dict]:
    """Return available work plan templates"""
    return [
        {
            "id": "basic_retrofit",
            "name": "Basic Retrofit Package",
            "description": "Loft insulation, cavity fill, and window upgrades",
            "measures": ["loft_insulation_mineral_wool", "cavity_wall_insulation", "double_glazing_upgrade"],
            "typical_duration_weeks": 2
        },
        {
            "id": "standard_retrofit",
            "name": "Standard Retrofit Package",
            "description": "Comprehensive fabric upgrade with MEV ventilation",
            "measures": ["external_wall_insulation_eps", "loft_insulation_mineral_wool", "double_glazing_upgrade", "mev_system"],
            "typical_duration_weeks": 4
        },
        {
            "id": "deep_retrofit",
            "name": "Deep Retrofit Package",
            "description": "High-performance upgrade targeting EnerPHit standards",
            "measures": ["external_wall_insulation_mineral_wool", "rafter_insulation", "triple_glazing", "mvhr_system", "thermal_break_window_reveal"],
            "typical_duration_weeks": 8
        }
    ]


def get_contractor_checklist(measure_type: str) -> List[Dict]:
    """Get contractor checklist for a specific measure type"""
    checklists = {
        "external_wall_insulation": [
            {"item": "Check wall for moisture and defects", "phase": "preparation"},
            {"item": "Install starter track at base", "phase": "installation"},
            {"item": "Apply adhesive in correct pattern", "phase": "installation"},
            {"item": "Fix boards with mechanical fixings", "phase": "installation"},
            {"item": "Install insulated reveals", "phase": "installation"},
            {"item": "Apply base coat with mesh", "phase": "finishing"},
            {"item": "Apply finish render", "phase": "finishing"},
            {"item": "Check for gaps and thermal bridges", "phase": "quality"}
        ],
        "airtightness": [
            {"item": "Identify airtightness line on drawings", "phase": "preparation"},
            {"item": "Install membrane with overlaps", "phase": "installation"},
            {"item": "Seal all junctions with tape", "phase": "installation"},
            {"item": "Seal around windows and doors", "phase": "installation"},
            {"item": "Seal service penetrations", "phase": "installation"},
            {"item": "Conduct blower door test", "phase": "quality"},
            {"item": "Identify and seal any leaks", "phase": "quality"}
        ],
        "mvhr": [
            {"item": "Locate unit in warm space", "phase": "preparation"},
            {"item": "Plan duct routes for minimum bends", "phase": "preparation"},
            {"item": "Install ductwork with proper supports", "phase": "installation"},
            {"item": "Seal all duct connections", "phase": "installation"},
            {"item": "Install supply and extract valves", "phase": "installation"},
            {"item": "Commission system", "phase": "commissioning"},
            {"item": "Balance airflows", "phase": "commissioning"},
            {"item": "Train occupants", "phase": "handover"}
        ]
    }
    
    return checklists.get(measure_type, [])

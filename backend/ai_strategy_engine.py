# Enhanced AI Retrofit Strategy Engine
# Combines ALL building analysis data into one unified retrofit recommendation
# Includes Retrofit Sequencing Engine for safe order of works

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime


class StrategyPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WorkSequence(str, Enum):
    SURVEY = "survey_assessment"
    STRUCTURAL = "structural_repairs"
    AIRTIGHTNESS_PREP = "airtightness_preparation"
    INSULATION = "insulation_installation"
    WINDOWS = "window_replacement"
    AIRTIGHTNESS_FINAL = "airtightness_completion"
    VENTILATION = "ventilation_installation"
    HEATING = "heating_upgrade"
    FINISHES = "internal_finishes"
    COMMISSIONING = "commissioning_handover"


# ============================================================================
# RETROFIT SEQUENCING ENGINE
# ============================================================================

RETROFIT_SEQUENCE_RULES = {
    "ventilation_before_airtightness": {
        "rule": "Plan ventilation strategy before completing airtightness works",
        "reason": "Improved airtightness without adequate ventilation causes moisture buildup and poor air quality",
        "risk_if_violated": "Condensation, mould growth, poor indoor air quality"
    },
    "insulation_before_finishes": {
        "rule": "Complete all insulation and airtightness before internal finishes",
        "reason": "Allows inspection of continuity and repairs before covering",
        "risk_if_violated": "Hidden defects, thermal bridges, air leakage paths"
    },
    "structural_before_insulation": {
        "rule": "Address structural issues before applying insulation",
        "reason": "Insulation can hide structural problems and moisture ingress",
        "risk_if_violated": "Trapped moisture, accelerated decay, hidden defects"
    },
    "external_before_internal": {
        "rule": "Complete external waterproofing before internal insulation",
        "reason": "Prevents trapping moisture within the wall assembly",
        "risk_if_violated": "Interstitial condensation, mould behind insulation"
    },
    "airtightness_testing_interim": {
        "rule": "Conduct interim airtightness test before applying finishes",
        "reason": "Identifies and allows repair of air leakage paths",
        "risk_if_violated": "Permanent air leakage, underperformance"
    }
}


def determine_retrofit_sequence(
    building_data: Dict,
    selected_measures: List[str],
    risk_assessment: Dict
) -> Dict[str, Any]:
    """
    Determine the safest and most effective order of retrofit works
    based on building physics principles and risk assessment
    """
    
    # Initialize sequence with all potential phases
    sequence_phases = []
    warnings = []
    
    # Phase 1: Survey and Assessment (always first)
    sequence_phases.append({
        "phase": 1,
        "id": WorkSequence.SURVEY.value,
        "name": "Survey & Assessment",
        "duration": "1-2 weeks",
        "tasks": [
            "Detailed building survey",
            "Baseline airtightness test",
            "Thermal imaging survey",
            "Moisture survey",
            "Structural assessment"
        ],
        "critical_checks": [
            "Identify existing moisture issues",
            "Document thermal bridges",
            "Assess structural condition"
        ],
        "must_complete_before": ["All other phases"]
    })
    
    # Phase 2: Structural Repairs (if needed)
    has_structural_issues = risk_assessment.get('structural_risk', 'low') in ['high', 'critical']
    if has_structural_issues or any('structural' in m.lower() for m in selected_measures):
        sequence_phases.append({
            "phase": 2,
            "id": WorkSequence.STRUCTURAL.value,
            "name": "Structural Repairs",
            "duration": "1-4 weeks",
            "tasks": [
                "Repair structural defects",
                "Address rising damp",
                "Fix roof leaks",
                "Repair pointing/render"
            ],
            "critical_checks": [
                "Allow drying time before insulation",
                "Verify moisture levels below threshold"
            ],
            "must_complete_before": ["Insulation installation"]
        })
        warnings.append({
            "type": "critical",
            "message": "Structural repairs must be completed and building must dry before insulation",
            "rule": "structural_before_insulation"
        })
    
    # Phase 3: External Works and Waterproofing
    has_external_insulation = any('external' in m.lower() for m in selected_measures)
    if has_external_insulation:
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": "external_works",
            "name": "External Insulation & Waterproofing",
            "duration": "3-6 weeks",
            "tasks": [
                "Install external wall insulation",
                "Apply render/cladding",
                "Install new window sills",
                "Address external thermal bridges"
            ],
            "critical_checks": [
                "Ensure continuous insulation layer",
                "Verify weathertightness",
                "Check thermal bridge details"
            ],
            "must_complete_before": ["Internal works", "Window installation"]
        })
    
    # Phase 4: Window Replacement
    has_windows = any('window' in m.lower() or 'glazing' in m.lower() for m in selected_measures)
    if has_windows:
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": WorkSequence.WINDOWS.value,
            "name": "Window & Door Replacement",
            "duration": "1-2 weeks",
            "tasks": [
                "Remove existing windows",
                "Install new windows in thermal plane",
                "Seal to airtightness layer",
                "Insulate reveals"
            ],
            "critical_checks": [
                "Windows aligned with insulation layer",
                "Airtight seal to membrane",
                "Thermal bridge treatment at reveals"
            ],
            "must_complete_before": ["Final airtightness works"]
        })
    
    # Phase 5: Internal Insulation (if applicable)
    has_internal_insulation = any('internal' in m.lower() and 'insulation' in m.lower() for m in selected_measures)
    if has_internal_insulation:
        # Check for moisture risk
        condensation_risk = risk_assessment.get('condensation_risk', 'low')
        if condensation_risk in ['high', 'critical']:
            warnings.append({
                "type": "critical",
                "message": "High condensation risk identified. Internal insulation requires careful moisture management.",
                "rule": "external_before_internal",
                "recommendation": "Consider external insulation instead, or use vapour-permeable internal system"
            })
        
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": WorkSequence.INSULATION.value,
            "name": "Internal Insulation",
            "duration": "2-4 weeks",
            "tasks": [
                "Install insulation boards",
                "Apply vapour control layer",
                "Seal all junctions",
                "Install service void if required"
            ],
            "critical_checks": [
                "Vapour control layer continuity",
                "No gaps in insulation",
                "Thermal bridges at partitions addressed"
            ],
            "must_complete_before": ["Airtightness completion", "Internal finishes"]
        })
    
    # Phase 6: Airtightness Works
    has_airtightness = any('airtight' in m.lower() or 'membrane' in m.lower() for m in selected_measures)
    if has_airtightness or True:  # Always include for deep retrofits
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": WorkSequence.AIRTIGHTNESS_FINAL.value,
            "name": "Airtightness Layer Completion",
            "duration": "1-2 weeks",
            "tasks": [
                "Complete airtightness membrane",
                "Seal all penetrations",
                "Tape all junctions",
                "Conduct interim blower door test"
            ],
            "critical_checks": [
                "All penetrations sealed",
                "Membrane continuity verified",
                "Target n50 achieved or defects identified"
            ],
            "must_complete_before": ["Ventilation installation", "Internal finishes"]
        })
        
        # Critical warning about ventilation
        warnings.append({
            "type": "critical",
            "message": "Ventilation system MUST be installed before or immediately after completing airtightness works",
            "rule": "ventilation_before_airtightness"
        })
    
    # Phase 7: Ventilation Installation
    has_ventilation = any('mvhr' in m.lower() or 'ventilation' in m.lower() or 'mev' in m.lower() for m in selected_measures)
    if has_ventilation or True:  # Strongly recommended for all deep retrofits
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": WorkSequence.VENTILATION.value,
            "name": "Ventilation System Installation",
            "duration": "1-2 weeks",
            "tasks": [
                "Install MVHR/MEV unit",
                "Run ductwork",
                "Install supply/extract valves",
                "Seal duct penetrations"
            ],
            "critical_checks": [
                "Ductwork sealed and insulated",
                "Unit accessible for maintenance",
                "Penetrations through airtight layer sealed"
            ],
            "must_complete_before": ["Internal finishes", "Commissioning"]
        })
    
    # Phase 8: Heating System
    has_heating = any('heating' in m.lower() or 'heat pump' in m.lower() or 'boiler' in m.lower() for m in selected_measures)
    if has_heating:
        sequence_phases.append({
            "phase": len(sequence_phases) + 1,
            "id": WorkSequence.HEATING.value,
            "name": "Heating System Upgrade",
            "duration": "1-2 weeks",
            "tasks": [
                "Install new heating system",
                "Resize radiators if required",
                "Install controls",
                "Commission heating"
            ],
            "critical_checks": [
                "System sized for improved fabric",
                "Controls properly configured",
                "System balanced"
            ],
            "must_complete_before": ["Commissioning"]
        })
    
    # Phase 9: Internal Finishes
    sequence_phases.append({
        "phase": len(sequence_phases) + 1,
        "id": WorkSequence.FINISHES.value,
        "name": "Internal Finishes",
        "duration": "2-3 weeks",
        "tasks": [
            "Install plasterboard",
            "Skim and paint",
            "Install skirting and architraves",
            "Final decoration"
        ],
        "critical_checks": [
            "No damage to airtightness layer",
            "Service penetrations properly sealed"
        ],
        "must_complete_before": ["Commissioning"]
    })
    
    # Phase 10: Commissioning and Handover
    sequence_phases.append({
        "phase": len(sequence_phases) + 1,
        "id": WorkSequence.COMMISSIONING.value,
        "name": "Commissioning & Handover",
        "duration": "1 week",
        "tasks": [
            "Final airtightness test",
            "Commission MVHR and balance flows",
            "Commission heating system",
            "Thermal imaging verification",
            "Client handover and training"
        ],
        "critical_checks": [
            "Airtightness target achieved",
            "Ventilation flows balanced",
            "No thermal anomalies",
            "Client understands system operation"
        ],
        "deliverables": [
            "As-built documentation",
            "Operation and maintenance manual",
            "Commissioning certificates",
            "Client training completed"
        ]
    })
    
    # Calculate total duration - parse duration strings like "1-2 weeks" or "1 week"
    def parse_duration(duration_str):
        """Parse duration string and return (min_weeks, max_weeks)"""
        import re
        nums = re.findall(r'\d+', duration_str)
        if len(nums) >= 2:
            return int(nums[0]), int(nums[1])
        elif len(nums) == 1:
            return int(nums[0]), int(nums[0])
        return 1, 1
    
    total_weeks_min = sum(parse_duration(p['duration'])[0] for p in sequence_phases)
    total_weeks_max = sum(parse_duration(p['duration'])[1] for p in sequence_phases)
    
    return {
        "sequence_id": f"SEQ-{datetime.now().strftime('%Y%m%d%H%M')}",
        "total_phases": len(sequence_phases),
        "estimated_duration": f"{total_weeks_min}-{total_weeks_max} weeks",
        "phases": sequence_phases,
        "sequencing_rules_applied": list(RETROFIT_SEQUENCE_RULES.keys()),
        "warnings": warnings,
        "critical_dependencies": [
            "Survey must be completed before any works begin",
            "Structural repairs before insulation",
            "Ventilation installed before or with airtightness completion",
            "Interim airtightness test before finishes"
        ]
    }


# ============================================================================
# COMPREHENSIVE AI STRATEGY PROMPT
# ============================================================================

def generate_comprehensive_strategy_prompt(complete_building_data: Dict) -> str:
    """
    Generate a comprehensive prompt that includes ALL building analysis data
    for a unified retrofit recommendation
    """
    
    building = complete_building_data.get('building', {})
    thermal_analysis = complete_building_data.get('thermal_analysis', {})
    thermal_bridges = complete_building_data.get('thermal_bridges', {})
    moisture_analysis = complete_building_data.get('moisture_analysis', {})
    risk_assessment = complete_building_data.get('risk_assessment', {})
    airtightness = complete_building_data.get('airtightness', {})
    ventilation = complete_building_data.get('ventilation', {})
    scenarios = complete_building_data.get('scenarios', [])
    costs = complete_building_data.get('cost_analysis', {})
    inspection = complete_building_data.get('site_inspection', {})
    
    prompt = f"""You are a senior building retrofit consultant with expertise in building physics, energy efficiency, and sustainable construction. 

Your task is to analyze ALL the following building data and generate ONE comprehensive, unified retrofit strategy. This strategy should read like a professional consultant's recommendation to a client, explaining not just WHAT to do but WHY based on the analysis results.

=============================================================================
COMPLETE BUILDING DATA
=============================================================================

## 1. BUILDING INFORMATION
- Building Name: {building.get('name', 'Unknown')}
- Type: {building.get('building_type', 'Unknown')}
- Year Built: {building.get('year_built', 'Unknown')}
- Construction Type: {building.get('construction_type', 'Unknown')}
- Floor Area: {building.get('floor_area', 'Unknown')} m²
- Number of Floors: {building.get('num_floors', 1)}
- Ceiling Height: {building.get('ceiling_height', 2.4)} m
- Building Volume: {building.get('volume', 'Unknown')} m³
- Wall Area: {building.get('wall_area', 'Unknown')} m²
- Window Area: {building.get('window_area', 'Unknown')} m²
- Roof Area: {building.get('roof_area', 'Unknown')} m²

## 2. LOCATION & CLIMATE
- Country: {building.get('country', 'Unknown')}
- City: {building.get('city', 'Unknown')}
- Climate Zone: {building.get('climate_zone', 'Unknown')}
- Heating Degree Days: {building.get('heating_degree_days', 'Unknown')}
- Design External Temperature: {building.get('design_ext_temp', 'Unknown')}°C

## 3. CURRENT CONSTRUCTION
### Walls
- Wall Type: {building.get('wall_type', 'Unknown')}
- Current Wall U-value: {thermal_analysis.get('wall_u_value', building.get('wall_u_value', 'Unknown'))} W/m²K
- Wall Assembly: {building.get('wall_assembly', 'Unknown')}
- Insulation Present: {building.get('wall_insulation', 'None')}

### Roof
- Roof Type: {building.get('roof_type', 'Unknown')}
- Current Roof U-value: {thermal_analysis.get('roof_u_value', building.get('roof_u_value', 'Unknown'))} W/m²K
- Loft Insulation: {building.get('loft_insulation', 'Unknown')}

### Floor
- Floor Type: {building.get('floor_type', 'Unknown')}
- Current Floor U-value: {thermal_analysis.get('floor_u_value', building.get('floor_u_value', 'Unknown'))} W/m²K
- Floor Insulation: {building.get('floor_insulation', 'None')}

### Windows
- Window Type: {building.get('window_type', 'Unknown')}
- Glazing: {building.get('glazing_type', 'Unknown')}
- Frame Material: {building.get('frame_material', 'Unknown')}
- Current Window U-value: {thermal_analysis.get('window_u_value', building.get('window_u_value', 'Unknown'))} W/m²K

## 4. THERMAL PERFORMANCE ANALYSIS
- Overall Performance Score: {thermal_analysis.get('overall_score', 'Unknown')}/100
- Current EPC Rating: {thermal_analysis.get('epc_rating', 'Unknown')}
- Annual Heat Loss: {thermal_analysis.get('annual_heat_loss', 'Unknown')} kWh
- Heat Loss Breakdown:
  - Walls: {thermal_analysis.get('wall_heat_loss', 'Unknown')} W
  - Roof: {thermal_analysis.get('roof_heat_loss', 'Unknown')} W
  - Floor: {thermal_analysis.get('floor_heat_loss', 'Unknown')} W
  - Windows: {thermal_analysis.get('window_heat_loss', 'Unknown')} W
  - Thermal Bridges: {thermal_analysis.get('thermal_bridge_heat_loss', 'Unknown')} W
  - Ventilation: {thermal_analysis.get('ventilation_heat_loss', 'Unknown')} W

## 5. THERMAL BRIDGE ANALYSIS
- Total Linear Thermal Bridge Length: {thermal_bridges.get('total_length', 'Unknown')} m
- Total Thermal Bridge Heat Loss: {thermal_bridges.get('total_heat_loss', 'Unknown')} W/K
- Percentage of Total Heat Loss: {thermal_bridges.get('percentage_of_total', 'Unknown')}%
- Critical Junctions Identified:
{format_thermal_bridges(thermal_bridges.get('junctions', []))}

## 6. MOISTURE & CONDENSATION ANALYSIS
- Interstitial Condensation Risk: {moisture_analysis.get('interstitial_risk', 'Unknown')}
- Surface Condensation Risk: {moisture_analysis.get('surface_risk', 'Unknown')}
- Mould Growth Risk: {moisture_analysis.get('mould_risk', 'Unknown')}
- Dew Point Analysis: {moisture_analysis.get('dew_point_result', 'Unknown')}
- Critical Areas: {moisture_analysis.get('critical_areas', 'Unknown')}

## 7. AIRTIGHTNESS
- Current Air Permeability (n50): {airtightness.get('n50', 'Unknown')} ACH @ 50Pa
- Air Leakage Rate: {airtightness.get('air_leakage_rate', 'Unknown')} m³/h/m²
- Main Leakage Paths: {airtightness.get('leakage_paths', 'Unknown')}
- Blower Door Test Result: {airtightness.get('test_result', 'Not conducted')}

## 8. VENTILATION CONDITIONS
- Current Ventilation Type: {ventilation.get('current_type', 'Unknown')}
- Ventilation Rate: {ventilation.get('rate', 'Unknown')} l/s
- Indoor Air Quality: {ventilation.get('air_quality', 'Unknown')}
- Humidity Levels: {ventilation.get('humidity', 'Unknown')}%
- CO2 Levels: {ventilation.get('co2', 'Unknown')} ppm

## 9. RISK ASSESSMENT
- Overall Risk Level: {risk_assessment.get('overall_risk', 'Unknown')}
- Condensation Risk: {risk_assessment.get('condensation_risk', 'Unknown')}
- Mould Risk: {risk_assessment.get('mould_risk', 'Unknown')}
- Structural Risk: {risk_assessment.get('structural_risk', 'Unknown')}
- Overheating Risk: {risk_assessment.get('overheating_risk', 'Unknown')}
- Indoor Air Quality Risk: {risk_assessment.get('iaq_risk', 'Unknown')}
- Fire Safety Risk: {risk_assessment.get('fire_risk', 'Unknown')}

## 10. SITE INSPECTION OBSERVATIONS
- Inspection Date: {inspection.get('date', 'Not conducted')}
- Visible Defects: {inspection.get('defects', 'None noted')}
- Thermal Imaging Findings: {inspection.get('thermal_findings', 'Not conducted')}
- Moisture Readings: {inspection.get('moisture_readings', 'Not taken')}
- Notes: {inspection.get('notes', 'None')}

## 11. SCENARIO COMPARISONS
{format_scenarios(scenarios)}

## 12. COST ESTIMATES
- Estimated Total Retrofit Cost: {costs.get('total_cost', 'Unknown')}
- Cost per m²: {costs.get('cost_per_m2', 'Unknown')}
- Available Grants: {costs.get('grants', 'Unknown')}

=============================================================================
REQUIRED OUTPUT
=============================================================================

Based on ALL the above data, generate a comprehensive retrofit strategy in the following JSON format. Your recommendations must be specifically justified by the data provided - explain WHY each recommendation is made based on the analysis results.

{{
    "report_title": "Retrofit Strategy Report",
    "report_date": "{datetime.now().strftime('%Y-%m-%d')}",
    "building_reference": "{building.get('name', 'Building')}",
    
    "executive_summary": {{
        "overview": "2-3 paragraph executive summary of the building condition and recommended approach",
        "key_findings": ["List of 3-5 most important findings"],
        "recommended_approach": "Summary of recommended retrofit strategy",
        "expected_outcomes": "Summary of expected improvements"
    }},
    
    "building_diagnosis": {{
        "current_condition": "Overall assessment of building condition",
        "performance_rating": "Current performance rating with explanation",
        "main_heat_loss_sources": ["Ranked list of heat loss sources"],
        "critical_defects": ["List of critical issues identified"],
        "positive_aspects": ["Any positive aspects to retain or build upon"]
    }},
    
    "risks_identified": {{
        "critical_risks": [
            {{
                "risk": "Risk description",
                "cause": "What is causing this risk",
                "evidence": "Evidence from analysis",
                "consequence": "What happens if not addressed"
            }}
        ],
        "high_risks": [...],
        "medium_risks": [...],
        "post_retrofit_risks": ["Risks to monitor after retrofit"]
    }},
    
    "recommended_strategy": {{
        "approach": "Overall strategic approach (e.g., fabric-first, deep retrofit)",
        "target_performance": {{
            "target_epc": "Target EPC rating",
            "target_u_values": {{"walls": "X.XX", "roof": "X.XX", "floor": "X.XX", "windows": "X.XX"}},
            "target_airtightness": "Target n50",
            "target_energy_reduction": "X%"
        }},
        "key_measures": [
            {{
                "measure": "Measure name",
                "specification": "Technical specification",
                "priority": "critical/high/medium/low",
                "rationale": "Why this is recommended based on analysis",
                "expected_impact": "Expected improvement"
            }}
        ]
    }},
    
    "insulation_recommendations": {{
        "walls": {{
            "recommendation": "Specific recommendation",
            "specification": "Technical details",
            "target_u_value": "X.XX W/m²K",
            "rationale": "Based on [specific analysis finding]...",
            "installation_notes": "Key installation considerations"
        }},
        "roof": {{...}},
        "floor": {{...}},
        "thermal_bridges": {{
            "priority_junctions": ["Junction types to address"],
            "solutions": ["Specific solutions for each"],
            "rationale": "Why these are priorities"
        }}
    }},
    
    "airtightness_strategy": {{
        "current_performance": "Current n50 and issues",
        "target_performance": "Target n50",
        "key_measures": ["List of airtightness measures"],
        "testing_strategy": "When to test and verify",
        "rationale": "Why this level of airtightness"
    }},
    
    "ventilation_strategy": {{
        "recommendation": "MVHR/MEV/other",
        "specification": "System specification",
        "rationale": "Why this system based on airtightness and occupancy",
        "installation_requirements": ["Key requirements"],
        "commissioning_notes": "Commissioning requirements"
    }},
    
    "retrofit_sequence": {{
        "critical_sequencing_rules": ["Rules that must be followed"],
        "phase_order": [
            {{
                "phase": 1,
                "name": "Phase name",
                "works": ["List of works"],
                "duration": "X weeks",
                "must_complete_before": ["What depends on this"],
                "critical_checks": ["What to verify"]
            }}
        ],
        "sequencing_warnings": ["Warnings about incorrect sequencing"]
    }},
    
    "cost_analysis": {{
        "estimated_total": "£XX,XXX - £XX,XXX",
        "cost_breakdown": {{
            "insulation": "£X,XXX",
            "windows": "£X,XXX",
            "ventilation": "£X,XXX",
            "airtightness": "£X,XXX",
            "heating": "£X,XXX",
            "other": "£X,XXX"
        }},
        "cost_per_m2": "£XXX/m²",
        "available_funding": ["Potential grants/funding"]
    }},
    
    "energy_savings": {{
        "estimated_annual_savings_kwh": XXXX,
        "estimated_annual_savings_cost": "£X,XXX",
        "estimated_co2_reduction_kg": XXXX,
        "payback_period_years": X.X,
        "lifetime_savings": "£XX,XXX over 25 years"
    }},
    
    "post_retrofit_risks": {{
        "moisture_risks": {{
            "risk_level": "low/medium/high",
            "mitigation": "How to prevent",
            "monitoring": "What to monitor"
        }},
        "overheating_risks": {{...}},
        "ventilation_risks": {{...}},
        "recommended_monitoring": ["What to monitor post-retrofit"]
    }},
    
    "comfort_improvements": {{
        "thermal_comfort": "Expected improvement",
        "air_quality": "Expected improvement",
        "noise_reduction": "Expected improvement",
        "health_benefits": "Expected health benefits"
    }},
    
    "phased_roadmap": {{
        "recommended_timeline": "X-X months/years",
        "phases": [
            {{
                "phase": 1,
                "name": "Phase name",
                "measures": ["Measures in this phase"],
                "estimated_cost": "£X,XXX",
                "expected_savings": "X%",
                "timeline": "Month X-Y"
            }}
        ],
        "quick_wins": ["Immediate low-cost improvements"],
        "long_term_measures": ["Measures for future phases"]
    }},
    
    "next_steps": [
        {{
            "step": 1,
            "action": "Action description",
            "timeline": "When to do this",
            "responsible": "Who should do this"
        }}
    ],
    
    "appendix": {{
        "assumptions": ["Key assumptions made"],
        "data_gaps": ["Data that would improve recommendations"],
        "references": ["Technical standards referenced"]
    }}
}}

IMPORTANT INSTRUCTIONS:
1. Base ALL recommendations on the specific data provided - don't make generic recommendations
2. Explain the reasoning behind each recommendation by referencing the analysis data
3. Ensure retrofit sequence prevents moisture and condensation risks
4. Consider the building's age, construction type, and location in all recommendations
5. Provide specific, actionable specifications not vague guidance
6. Highlight critical risks and sequencing requirements
7. The output should read like a professional consultant's report"""

    return prompt


def format_thermal_bridges(junctions: List[Dict]) -> str:
    """Format thermal bridge junctions for the prompt"""
    if not junctions:
        return "  - No thermal bridge data available"
    
    lines = []
    for j in junctions[:5]:  # Limit to top 5
        lines.append(f"  - {j.get('type', 'Unknown')}: ψ={j.get('psi_value', 'N/A')} W/mK, Length={j.get('length', 'N/A')}m")
    return "\n".join(lines)


def format_scenarios(scenarios: List[Dict]) -> str:
    """Format scenarios for the prompt"""
    if not scenarios:
        return "No scenario comparisons available"
    
    lines = []
    for s in scenarios[:4]:  # Limit to 4 scenarios
        lines.append(f"- {s.get('name', 'Scenario')}: Cost={s.get('total_cost', 'N/A')}, Savings={s.get('energy_reduction', 'N/A')}%, Payback={s.get('payback_years', 'N/A')} years")
    return "\n".join(lines)


# ============================================================================
# MAIN AI STRATEGY GENERATION FUNCTION
# ============================================================================

async def generate_comprehensive_retrofit_strategy(
    complete_building_data: Dict,
    preferences: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Generate a comprehensive AI-powered retrofit strategy that combines
    ALL building analysis data into one unified recommendation
    """
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not configured")
        
        # Generate comprehensive prompt
        prompt = generate_comprehensive_strategy_prompt(complete_building_data)
        
        # Add preferences if provided
        if preferences:
            pref_text = "\n\n## CLIENT PREFERENCES\n"
            if preferences.get('budget_limit'):
                pref_text += f"- Maximum Budget: {preferences['budget_limit']}\n"
            if preferences.get('priority'):
                pref_text += f"- Priority: {preferences['priority']}\n"
            if preferences.get('timeline'):
                pref_text += f"- Desired Timeline: {preferences['timeline']}\n"
            if preferences.get('constraints'):
                pref_text += f"- Constraints: {preferences['constraints']}\n"
            if preferences.get('occupancy_during_works'):
                pref_text += f"- Occupancy During Works: {preferences['occupancy_during_works']}\n"
            prompt += pref_text
        
        # Create chat and get response
        chat = LlmChat(
            api_key=api_key,
            session_id=f"retrofit-comprehensive-{complete_building_data.get('building', {}).get('id', 'new')}",
            system_message="You are a senior building retrofit consultant. Provide detailed, technically accurate recommendations based on building physics principles. Always respond with valid JSON only, no markdown formatting."
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Parse response
        response_text = response.strip()
        
        # Extract JSON
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        
        strategy = json.loads(response_text)
        
        # Add metadata
        strategy["metadata"] = {
            "generated_by": "RetrofitIQ AI Strategy Engine v2",
            "model": "gpt-5.2",
            "generated_at": datetime.now().isoformat(),
            "data_completeness": calculate_data_completeness(complete_building_data),
            "confidence": "high" if calculate_data_completeness(complete_building_data) > 70 else "medium"
        }
        
        return strategy
        
    except json.JSONDecodeError as e:
        return generate_comprehensive_fallback_strategy(complete_building_data, str(e))
    except Exception as e:
        return generate_comprehensive_fallback_strategy(complete_building_data, str(e))


def calculate_data_completeness(data: Dict) -> int:
    """Calculate what percentage of building data is available"""
    total_fields = 0
    filled_fields = 0
    
    sections = ['building', 'thermal_analysis', 'thermal_bridges', 'moisture_analysis', 
                'risk_assessment', 'airtightness', 'ventilation']
    
    for section in sections:
        section_data = data.get(section, {})
        if isinstance(section_data, dict):
            total_fields += 10  # Assume 10 key fields per section
            filled_fields += sum(1 for v in section_data.values() if v and v != 'Unknown')
    
    return int((filled_fields / max(total_fields, 1)) * 100)


def generate_comprehensive_fallback_strategy(
    complete_building_data: Dict,
    error_message: str = ""
) -> Dict[str, Any]:
    """Generate rule-based fallback when AI is unavailable"""
    
    building = complete_building_data.get('building', {})
    thermal = complete_building_data.get('thermal_analysis', {})
    risks = complete_building_data.get('risk_assessment', {})
    
    floor_area = building.get('floor_area', 100)
    year_built = building.get('year_built', 1970)
    wall_u = thermal.get('wall_u_value', 1.5)
    
    # Determine recommendations based on building age and U-values
    if year_built < 1920:
        wall_rec = "Breathable internal insulation (wood fibre or calcium silicate) 60-80mm"
        wall_rationale = "Pre-1920 solid wall construction requires breathable insulation to manage moisture"
    elif year_built < 1980:
        wall_rec = "External wall insulation (mineral wool) 120-150mm with render finish"
        wall_rationale = "Post-war construction typically suitable for external insulation"
    else:
        wall_rec = "Cavity wall insulation or internal insulation depending on cavity condition"
        wall_rationale = "Modern construction - check cavity condition before specifying"
    
    base_cost = floor_area * 400
    
    return {
        "report_title": "Retrofit Strategy Report",
        "report_date": datetime.now().strftime('%Y-%m-%d'),
        "building_reference": building.get('name', 'Building'),
        
        "executive_summary": {
            "overview": f"This {year_built} building with {floor_area}m² floor area requires comprehensive fabric improvements to meet modern energy efficiency standards. The current wall U-value of {wall_u} W/m²K indicates significant heat loss through the building envelope. A fabric-first approach focusing on insulation, airtightness, and controlled ventilation is recommended.",
            "key_findings": [
                f"Wall U-value ({wall_u} W/m²K) significantly exceeds modern standards (0.18 W/m²K)",
                "Thermal bridging likely at junctions based on construction age",
                "Ventilation strategy critical to prevent moisture issues post-retrofit",
                f"Building constructed in {year_built} - period-appropriate solutions required"
            ],
            "recommended_approach": "Fabric-first deep retrofit with MVHR ventilation",
            "expected_outcomes": "60-70% reduction in energy consumption, improved comfort, EPC B rating achievable"
        },
        
        "building_diagnosis": {
            "current_condition": f"Building shows typical characteristics of {year_built} construction with poor thermal performance",
            "performance_rating": f"Current estimated EPC: {thermal.get('epc_rating', 'E')}",
            "main_heat_loss_sources": ["Walls (40%)", "Roof (25%)", "Windows (20%)", "Floor (15%)"],
            "critical_defects": ["Poor insulation levels", "Air leakage", "Thermal bridges at junctions"],
            "positive_aspects": ["Solid construction suitable for retrofit", "Standard construction details"]
        },
        
        "recommended_strategy": {
            "approach": "Fabric-first deep retrofit with mechanical ventilation",
            "target_performance": {
                "target_epc": "B",
                "target_u_values": {"walls": "0.18", "roof": "0.13", "floor": "0.15", "windows": "0.8"},
                "target_airtightness": "3.0 ACH @ 50Pa",
                "target_energy_reduction": "65%"
            },
            "key_measures": [
                {"measure": "Wall insulation", "specification": wall_rec, "priority": "critical", 
                 "rationale": wall_rationale, "expected_impact": "40% heat loss reduction"},
                {"measure": "Roof insulation", "specification": "300mm mineral wool at ceiling level", 
                 "priority": "high", "rationale": "Cost-effective measure with significant impact", 
                 "expected_impact": "25% heat loss reduction"},
                {"measure": "Window upgrade", "specification": "Triple glazed, U≤0.8 W/m²K", 
                 "priority": "high", "rationale": "Significant heat loss through glazing", 
                 "expected_impact": "20% heat loss reduction"},
                {"measure": "MVHR system", "specification": "Whole-house MVHR, 90%+ heat recovery", 
                 "priority": "critical", "rationale": "Essential for improved airtightness", 
                 "expected_impact": "Maintains air quality, reduces ventilation heat loss"}
            ]
        },
        
        "retrofit_sequence": {
            "critical_sequencing_rules": [
                "Survey and assessment before any works",
                "Structural repairs before insulation",
                "Ventilation strategy before completing airtightness",
                "Interim airtightness test before finishes"
            ],
            "phase_order": [
                {"phase": 1, "name": "Survey & Preparation", "works": ["Detailed survey", "Baseline testing"], "duration": "1-2 weeks"},
                {"phase": 2, "name": "Structural & External", "works": ["Repairs", "External insulation"], "duration": "3-6 weeks"},
                {"phase": 3, "name": "Windows & Airtightness", "works": ["Window installation", "Membrane installation"], "duration": "2-3 weeks"},
                {"phase": 4, "name": "Ventilation & Services", "works": ["MVHR installation", "Heating upgrade"], "duration": "1-2 weeks"},
                {"phase": 5, "name": "Finishes & Commissioning", "works": ["Internal finishes", "Testing", "Handover"], "duration": "2-3 weeks"}
            ],
            "sequencing_warnings": [
                "DO NOT complete airtightness before ventilation is installed",
                "DO NOT cover insulation before thermal bridge inspection"
            ]
        },
        
        "cost_analysis": {
            "estimated_total": f"£{int(base_cost * 0.8):,} - £{int(base_cost * 1.2):,}",
            "cost_breakdown": {
                "insulation": f"£{int(base_cost * 0.4):,}",
                "windows": f"£{int(base_cost * 0.25):,}",
                "ventilation": f"£{int(base_cost * 0.15):,}",
                "airtightness": f"£{int(base_cost * 0.1):,}",
                "other": f"£{int(base_cost * 0.1):,}"
            },
            "cost_per_m2": f"£{int(base_cost / floor_area)}/m²"
        },
        
        "energy_savings": {
            "estimated_annual_savings_kwh": int(floor_area * 150),
            "estimated_annual_savings_cost": f"£{int(floor_area * 18)}",
            "estimated_co2_reduction_kg": int(floor_area * 30),
            "payback_period_years": 12,
            "lifetime_savings": f"£{int(floor_area * 18 * 25):,} over 25 years"
        },
        
        "post_retrofit_risks": {
            "moisture_risks": {
                "risk_level": "medium" if year_built < 1920 else "low",
                "mitigation": "MVHR maintains controlled humidity, vapour control layer correctly positioned",
                "monitoring": "Monitor humidity levels first winter, check for condensation"
            },
            "overheating_risks": {
                "risk_level": "medium",
                "mitigation": "Summer bypass on MVHR, external shading if south-facing",
                "monitoring": "Monitor summer temperatures"
            }
        },
        
        "next_steps": [
            {"step": 1, "action": "Commission detailed building survey", "timeline": "Next 2 weeks"},
            {"step": 2, "action": "Conduct baseline airtightness test", "timeline": "With survey"},
            {"step": 3, "action": "Obtain quotes from certified installers", "timeline": "Next 4 weeks"},
            {"step": 4, "action": "Apply for available grants", "timeline": "Before works start"}
        ],
        
        "metadata": {
            "generated_by": "RetrofitIQ Rule-Based Engine (Fallback)",
            "note": error_message if error_message else "AI unavailable - using rule-based recommendations",
            "generated_at": datetime.now().isoformat(),
            "confidence": "medium"
        }
    }


# ============================================================================
# SCENARIO OPTIMIZATION
# ============================================================================

def optimize_scenario(scenarios: List[Dict], optimization_criteria: str = "balanced") -> Dict[str, Any]:
    """Analyze multiple scenarios and recommend optimal strategy"""
    
    if not scenarios:
        return {"error": "No scenarios provided"}
    
    scored_scenarios = []
    
    for scenario in scenarios:
        cost = scenario.get('total_cost', 0)
        annual_savings = scenario.get('annual_savings', 0)
        energy_reduction = scenario.get('energy_reduction_percent', 0)
        payback = cost / annual_savings if annual_savings > 0 else 999
        
        if optimization_criteria == "cost":
            score = 100 - (cost / 1000)
        elif optimization_criteria == "savings":
            score = energy_reduction
        elif optimization_criteria == "payback":
            score = max(0, 100 - (payback * 5))
        else:  # balanced
            cost_score = max(0, 100 - (cost / 500))
            savings_score = energy_reduction
            payback_score = max(0, 100 - (payback * 5))
            score = (cost_score * 0.3) + (savings_score * 0.4) + (payback_score * 0.3)
        
        scored_scenarios.append({
            **scenario,
            "payback_years": round(payback, 1),
            "optimization_score": round(score, 1)
        })
    
    scored_scenarios.sort(key=lambda x: x['optimization_score'], reverse=True)
    recommended = scored_scenarios[0]
    
    return {
        "optimization_criteria": optimization_criteria,
        "recommended_scenario": recommended,
        "all_scenarios_ranked": scored_scenarios,
        "recommendation_rationale": f"Based on {optimization_criteria} optimization, '{recommended.get('name', 'Scenario')}' offers the best balance with {recommended.get('energy_reduction_percent', 0)}% energy reduction and {recommended['payback_years']} year payback.",
        "comparison_summary": {
            "best_for_cost": min(scenarios, key=lambda x: x.get('total_cost', 999999)).get('name'),
            "best_for_savings": max(scenarios, key=lambda x: x.get('energy_reduction_percent', 0)).get('name'),
            "best_for_payback": min(scored_scenarios, key=lambda x: x.get('payback_years', 999)).get('name')
        }
    }


def generate_phased_roadmap(strategy: Dict, timeline_years: int = 5, annual_budget: Optional[float] = None) -> Dict[str, Any]:
    """Generate phased retrofit roadmap from strategy"""
    
    phases = strategy.get('phased_roadmap', {}).get('phases', [])
    
    if not phases:
        phases = [
            {"phase": 1, "name": "Quick Wins", "measures": ["Draught-proofing", "Loft top-up", "LED lighting"], 
             "estimated_cost": "£2,000-£5,000", "energy_impact": "10-15%"},
            {"phase": 2, "name": "Building Fabric", "measures": ["Wall insulation", "Floor insulation"], 
             "estimated_cost": "£15,000-£30,000", "energy_impact": "30-40%"},
            {"phase": 3, "name": "Windows & Airtightness", "measures": ["Window replacement", "Airtightness"], 
             "estimated_cost": "£8,000-£15,000", "energy_impact": "15-20%"},
            {"phase": 4, "name": "Ventilation & Heating", "measures": ["MVHR", "Heating upgrade"], 
             "estimated_cost": "£5,000-£12,000", "energy_impact": "10-15%"}
        ]
    
    roadmap_phases = []
    cumulative_savings = 0
    years_per_phase = timeline_years / len(phases)
    
    for i, phase in enumerate(phases):
        start_year = int(i * years_per_phase)
        end_year = int((i + 1) * years_per_phase)
        
        impact = phase.get('energy_impact', '15%')
        if isinstance(impact, str):
            phase_savings = int(impact.replace('%', '').split('-')[0])
        else:
            phase_savings = impact
        cumulative_savings += phase_savings
        
        roadmap_phases.append({
            "phase_number": i + 1,
            "name": phase.get('name', f"Phase {i+1}"),
            "timeline": f"Year {start_year + 1}" if start_year == end_year else f"Year {start_year + 1}-{end_year}",
            "measures": phase.get('measures', []),
            "estimated_cost": phase.get('estimated_cost', 'TBD'),
            "energy_impact": phase.get('energy_impact', 'TBD'),
            "cumulative_energy_reduction": f"{cumulative_savings}%"
        })
    
    return {
        "roadmap_title": f"{timeline_years}-Year Retrofit Roadmap",
        "total_phases": len(roadmap_phases),
        "phases": roadmap_phases,
        "projected_final_performance": {
            "energy_reduction": f"{cumulative_savings}%",
            "target_epc": strategy.get('recommended_strategy', {}).get('target_performance', {}).get('target_epc', 'B')
        },
        "key_milestones": [
            {"year": 1, "milestone": "Quick wins complete, baseline established"},
            {"year": int(timeline_years/2), "milestone": "Core fabric improvements complete"},
            {"year": timeline_years, "milestone": "Full retrofit complete"}
        ]
    }

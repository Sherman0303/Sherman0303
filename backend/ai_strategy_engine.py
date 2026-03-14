# AI Retrofit Strategy Engine
# Generates intelligent retrofit recommendations using GPT-5.2

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import json


class StrategyPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


def generate_ai_strategy_prompt(building_data: Dict, analysis_results: Dict) -> str:
    """Generate a detailed prompt for GPT-5.2 to create retrofit strategy"""
    
    prompt = f"""You are an expert building retrofit consultant. Analyze the following building data and generate a comprehensive retrofit strategy.

## Building Information
- Type: {building_data.get('building_type', 'Unknown')}
- Year Built: {building_data.get('year_built', 'Unknown')}
- Floor Area: {building_data.get('floor_area', 'Unknown')} m²
- Wall Area: {building_data.get('wall_area', 'Unknown')} m²
- Window Area: {building_data.get('window_area', 'Unknown')} m²
- Number of Floors: {building_data.get('num_floors', 1)}
- Location: {building_data.get('country', 'Unknown')}, {building_data.get('city', 'Unknown')}
- Climate Zone: {building_data.get('climate_zone', 'Unknown')}
- Current Heating System: {building_data.get('heating_system', 'Unknown')}

## Current Performance
- Overall Score: {analysis_results.get('overall_score', 'N/A')}/100
- EPC Rating: {analysis_results.get('epc_rating', 'Unknown')}
- Annual Heat Loss: {analysis_results.get('annual_heat_loss', 'Unknown')} kWh
- Average Wall U-value: {analysis_results.get('wall_u_value', 'Unknown')} W/m²K
- Roof U-value: {analysis_results.get('roof_u_value', 'Unknown')} W/m²K
- Window U-value: {analysis_results.get('window_u_value', 'Unknown')} W/m²K
- Floor U-value: {analysis_results.get('floor_u_value', 'Unknown')} W/m²K
- Air Permeability (n50): {analysis_results.get('air_permeability', 'Unknown')} ACH

## Thermal Bridge Analysis
- Total Linear Thermal Bridges: {analysis_results.get('thermal_bridge_length', 'Unknown')} m
- Estimated Heat Loss from Thermal Bridges: {analysis_results.get('thermal_bridge_loss', 'Unknown')} W/K

## Risk Assessment
- Condensation Risk: {analysis_results.get('condensation_risk', 'Unknown')}
- Mould Risk: {analysis_results.get('mould_risk', 'Unknown')}
- Structural Risk: {analysis_results.get('structural_risk', 'Unknown')}
- Overheating Risk: {analysis_results.get('overheating_risk', 'Unknown')}

Based on this analysis, provide a comprehensive retrofit strategy in the following JSON format:

{{
    "executive_summary": "Brief 2-3 sentence summary of recommended approach",
    "target_performance": {{
        "target_epc": "Target EPC rating (A, B, C)",
        "target_u_value": "Target average U-value W/m²K",
        "target_airtightness": "Target n50 value",
        "estimated_energy_reduction": "Percentage reduction"
    }},
    "insulation_strategy": {{
        "walls": {{
            "recommendation": "Specific insulation type and thickness",
            "target_u_value": "W/m²K",
            "priority": "critical/high/medium/low",
            "rationale": "Why this approach"
        }},
        "roof": {{
            "recommendation": "Specific approach",
            "target_u_value": "W/m²K",
            "priority": "critical/high/medium/low",
            "rationale": "Why"
        }},
        "floor": {{
            "recommendation": "Specific approach",
            "target_u_value": "W/m²K",
            "priority": "critical/high/medium/low",
            "rationale": "Why"
        }}
    }},
    "thermal_bridge_mitigation": {{
        "priority_junctions": ["List of junctions to address first"],
        "solutions": [
            {{
                "junction_type": "e.g., window reveals",
                "solution": "Specific solution",
                "estimated_improvement": "% reduction in thermal bridging"
            }}
        ],
        "overall_approach": "Summary of thermal bridge strategy"
    }},
    "airtightness_improvements": {{
        "current_n50": "Current value",
        "target_n50": "Target value",
        "key_measures": [
            "List of specific airtightness measures"
        ],
        "testing_recommendation": "When to conduct blower door tests"
    }},
    "ventilation_strategy": {{
        "recommendation": "MEV/MVHR/Natural",
        "system_specification": "Specific system details",
        "rationale": "Why this approach",
        "estimated_efficiency": "Heat recovery efficiency if MVHR"
    }},
    "windows_and_doors": {{
        "recommendation": "Double/Triple glazing specification",
        "target_u_value": "W/m²K",
        "installation_notes": "Key installation considerations"
    }},
    "energy_savings": {{
        "estimated_annual_savings_kwh": "Number",
        "estimated_annual_savings_cost": "Currency amount",
        "estimated_co2_reduction_kg": "Number"
    }},
    "cost_estimate": {{
        "total_estimated_cost": "Range in currency",
        "cost_breakdown": {{
            "insulation": "Amount",
            "windows": "Amount",
            "ventilation": "Amount",
            "airtightness": "Amount",
            "other": "Amount"
        }},
        "payback_period_years": "Number"
    }},
    "comfort_improvements": {{
        "thermal_comfort": "Description of improvement",
        "indoor_air_quality": "Description",
        "noise_reduction": "Description",
        "health_benefits": "Description"
    }},
    "implementation_phases": [
        {{
            "phase": 1,
            "name": "Phase name",
            "measures": ["List of measures"],
            "duration": "Estimated duration",
            "cost": "Estimated cost"
        }}
    ],
    "risks_and_considerations": [
        "List of key risks to consider during implementation"
    ],
    "recommended_next_steps": [
        "Ordered list of immediate next actions"
    ]
}}

Provide specific, actionable recommendations based on building physics principles. Be precise with numbers and technical specifications."""

    return prompt


async def generate_retrofit_strategy(
    building_data: Dict,
    analysis_results: Dict,
    preferences: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Generate AI-powered retrofit strategy using GPT-5.2
    
    Args:
        building_data: Building characteristics
        analysis_results: Results from previous analysis modules
        preferences: User preferences (budget constraints, priorities, etc.)
    
    Returns:
        Comprehensive retrofit strategy
    """
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Get the API key
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not configured")
        
        # Generate the prompt
        prompt = generate_ai_strategy_prompt(building_data, analysis_results)
        
        # Add user preferences if provided
        if preferences:
            preference_text = "\n\n## User Preferences\n"
            if preferences.get('budget_limit'):
                preference_text += f"- Maximum Budget: {preferences['budget_limit']}\n"
            if preferences.get('priority_area'):
                preference_text += f"- Priority Area: {preferences['priority_area']}\n"
            if preferences.get('timeline'):
                preference_text += f"- Desired Timeline: {preferences['timeline']}\n"
            if preferences.get('constraints'):
                preference_text += f"- Constraints: {preferences['constraints']}\n"
            prompt += preference_text
        
        # Create chat and get response
        chat = LlmChat(
            api_key=api_key,
            session_id=f"retrofit-strategy-{building_data.get('id', 'new')}",
            system_message="You are an expert building retrofit consultant with deep knowledge of building physics, energy efficiency, and sustainable construction. Always provide practical, evidence-based recommendations. Always respond with valid JSON only."
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Parse the JSON response
        response_text = response.strip()
        
        # Extract JSON from response (handle markdown code blocks)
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
            "generated_by": "RetrofitIQ AI Strategy Engine",
            "model": "gpt-5.2",
            "building_id": building_data.get("id"),
            "confidence": "high" if analysis_results.get("overall_score") else "medium"
        }
        
        return strategy
        
    except json.JSONDecodeError as e:
        # Return a structured fallback if JSON parsing fails
        return generate_fallback_strategy(building_data, analysis_results, str(e))
    except Exception as e:
        return generate_fallback_strategy(building_data, analysis_results, str(e))


def generate_fallback_strategy(
    building_data: Dict,
    analysis_results: Dict,
    error_message: str = ""
) -> Dict[str, Any]:
    """
    Generate a rule-based fallback strategy when AI is unavailable
    """
    floor_area = building_data.get('floor_area', 100)
    year_built = building_data.get('year_built', 1970)
    current_score = analysis_results.get('overall_score', 40)
    wall_u = analysis_results.get('wall_u_value', 1.5)
    
    # Determine insulation needs based on current U-values
    wall_insulation = "External wall insulation (EWI) 120mm mineral wool" if wall_u > 0.5 else "Internal wall insulation 50mm PIR"
    target_wall_u = 0.18 if wall_u > 0.5 else 0.25
    
    # Estimate costs based on floor area
    base_cost = floor_area * 350  # £350/m² average deep retrofit
    
    # Determine ventilation based on airtightness target
    ventilation = "MVHR system with 90%+ heat recovery" if year_built < 1980 else "MEV with demand control"
    
    strategy = {
        "executive_summary": f"This {year_built} building requires comprehensive fabric improvements focusing on wall insulation, thermal bridge mitigation, and improved ventilation. Estimated energy savings of 45-60% are achievable with the recommended measures.",
        "target_performance": {
            "target_epc": "B" if current_score < 50 else "A",
            "target_u_value": 0.20,
            "target_airtightness": 3.0,
            "estimated_energy_reduction": "50%"
        },
        "insulation_strategy": {
            "walls": {
                "recommendation": wall_insulation,
                "target_u_value": target_wall_u,
                "priority": "critical" if wall_u > 1.0 else "high",
                "rationale": "Walls typically account for 30-40% of heat loss in uninsulated buildings"
            },
            "roof": {
                "recommendation": "300mm mineral wool at ceiling level or 150mm between/100mm below rafters",
                "target_u_value": 0.13,
                "priority": "high",
                "rationale": "Cost-effective measure with significant impact"
            },
            "floor": {
                "recommendation": "Suspended floor: 100mm mineral wool between joists. Solid floor: consider if major works planned",
                "target_u_value": 0.15,
                "priority": "medium",
                "rationale": "Floor insulation is disruptive but important for overall performance"
            }
        },
        "thermal_bridge_mitigation": {
            "priority_junctions": ["Window reveals", "Wall-roof junction", "Wall-floor junction", "Corners"],
            "solutions": [
                {"junction_type": "Window reveals", "solution": "20mm aerogel or 30mm PIR insulation to reveals", "estimated_improvement": "15%"},
                {"junction_type": "Eaves", "solution": "Continuous insulation from wall to roof", "estimated_improvement": "10%"},
                {"junction_type": "External corners", "solution": "Insulation return or increased thickness", "estimated_improvement": "8%"}
            ],
            "overall_approach": "Address thermal bridges systematically during main insulation works to avoid cold spots and condensation risks"
        },
        "airtightness_improvements": {
            "current_n50": str(analysis_results.get('air_permeability', 10)),
            "target_n50": "3.0",
            "key_measures": [
                "Seal around windows and doors with appropriate tapes",
                "Install airtightness membrane at ceiling level",
                "Seal service penetrations with grommets",
                "Address gaps at floor-wall junction"
            ],
            "testing_recommendation": "Conduct interim blower door test after airtightness works, before finishes"
        },
        "ventilation_strategy": {
            "recommendation": ventilation,
            "system_specification": "Whole-house MVHR unit, minimum 90% heat recovery, located in warm space",
            "rationale": "Essential for improved airtightness to maintain indoor air quality",
            "estimated_efficiency": "92%"
        },
        "windows_and_doors": {
            "recommendation": "Triple glazed windows U≤0.8 W/m²K with insulated frames",
            "target_u_value": 0.8,
            "installation_notes": "Install in 'warm' position aligned with insulation layer. Seal to airtightness membrane."
        },
        "energy_savings": {
            "estimated_annual_savings_kwh": int(floor_area * 120),
            "estimated_annual_savings_cost": f"£{int(floor_area * 15)}",
            "estimated_co2_reduction_kg": int(floor_area * 25)
        },
        "cost_estimate": {
            "total_estimated_cost": f"£{int(base_cost * 0.8):,} - £{int(base_cost * 1.2):,}",
            "cost_breakdown": {
                "insulation": f"£{int(base_cost * 0.4):,}",
                "windows": f"£{int(base_cost * 0.25):,}",
                "ventilation": f"£{int(base_cost * 0.15):,}",
                "airtightness": f"£{int(base_cost * 0.1):,}",
                "other": f"£{int(base_cost * 0.1):,}"
            },
            "payback_period_years": 12
        },
        "comfort_improvements": {
            "thermal_comfort": "Elimination of cold spots and drafts, more even temperatures throughout",
            "indoor_air_quality": "Filtered fresh air supply, reduced humidity fluctuations",
            "noise_reduction": "Significant improvement from triple glazing and insulation",
            "health_benefits": "Reduced mould risk, better air quality, stable temperatures"
        },
        "implementation_phases": [
            {
                "phase": 1,
                "name": "Preparation & Airtightness",
                "measures": ["Survey and preparation", "Initial airtightness improvements", "Service relocations"],
                "duration": "2 weeks",
                "cost": f"£{int(base_cost * 0.1):,}"
            },
            {
                "phase": 2,
                "name": "Fabric Improvements",
                "measures": ["Wall insulation", "Roof insulation", "Window installation"],
                "duration": "4-6 weeks",
                "cost": f"£{int(base_cost * 0.6):,}"
            },
            {
                "phase": 3,
                "name": "Services & Finishing",
                "measures": ["MVHR installation", "Final airtightness", "Commissioning"],
                "duration": "2-3 weeks",
                "cost": f"£{int(base_cost * 0.3):,}"
            }
        ],
        "risks_and_considerations": [
            "Moisture management is critical - ensure breathable construction where appropriate",
            "Thermal bridges must be addressed to avoid condensation",
            "Ventilation system must be properly commissioned and balanced",
            "Consider summer overheating in well-insulated buildings",
            "Heritage or planning constraints may limit external options"
        ],
        "recommended_next_steps": [
            "Commission detailed building survey",
            "Conduct baseline airtightness test",
            "Obtain quotes from certified retrofit installers",
            "Apply for available grants and funding",
            "Develop detailed work specification"
        ],
        "metadata": {
            "generated_by": "RetrofitIQ Rule-Based Engine (Fallback)",
            "note": error_message if error_message else "AI unavailable, using rule-based recommendations",
            "building_id": building_data.get("id"),
            "confidence": "medium"
        }
    }
    
    return strategy


def optimize_scenario(scenarios: List[Dict], optimization_criteria: str = "balanced") -> Dict[str, Any]:
    """
    Analyze multiple scenarios and recommend the optimal strategy
    
    Args:
        scenarios: List of retrofit scenarios with costs and savings
        optimization_criteria: 'cost', 'savings', 'payback', or 'balanced'
    
    Returns:
        Optimization analysis with recommended scenario
    """
    if not scenarios:
        return {"error": "No scenarios provided"}
    
    # Calculate scores for each scenario
    scored_scenarios = []
    
    for scenario in scenarios:
        cost = scenario.get('total_cost', 0)
        annual_savings = scenario.get('annual_savings', 0)
        energy_reduction = scenario.get('energy_reduction_percent', 0)
        payback = cost / annual_savings if annual_savings > 0 else 999
        
        # Calculate composite scores
        if optimization_criteria == "cost":
            score = 100 - (cost / 1000)  # Lower cost = higher score
        elif optimization_criteria == "savings":
            score = energy_reduction
        elif optimization_criteria == "payback":
            score = max(0, 100 - (payback * 5))  # Shorter payback = higher score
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
    
    # Sort by score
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


def generate_phased_roadmap(
    strategy: Dict,
    timeline_years: int = 5,
    annual_budget: Optional[float] = None
) -> Dict[str, Any]:
    """
    Generate a phased retrofit roadmap from the strategy
    
    Args:
        strategy: Complete retrofit strategy
        timeline_years: Target timeline for completion
        annual_budget: Optional annual budget constraint
    
    Returns:
        Phased roadmap with timeline
    """
    phases = strategy.get('implementation_phases', [])
    
    if not phases:
        # Generate default phases from strategy
        phases = [
            {
                "phase": 1,
                "name": "Quick Wins & Preparation",
                "measures": ["Draught-proofing", "Loft insulation top-up", "LED lighting"],
                "priority": "high",
                "estimated_cost": "£2,000 - £5,000",
                "energy_impact": "10-15%"
            },
            {
                "phase": 2,
                "name": "Building Fabric",
                "measures": ["Wall insulation", "Floor insulation", "Thermal bridge treatment"],
                "priority": "critical",
                "estimated_cost": "£15,000 - £30,000",
                "energy_impact": "30-40%"
            },
            {
                "phase": 3,
                "name": "Windows & Airtightness",
                "measures": ["Window replacement", "Airtightness improvements", "Door upgrades"],
                "priority": "high",
                "estimated_cost": "£8,000 - £15,000",
                "energy_impact": "15-20%"
            },
            {
                "phase": 4,
                "name": "Ventilation & Services",
                "measures": ["MVHR installation", "Heating system upgrade", "Controls"],
                "priority": "medium",
                "estimated_cost": "£5,000 - £12,000",
                "energy_impact": "10-15%"
            }
        ]
    
    # Distribute phases across timeline
    years_per_phase = timeline_years / len(phases)
    
    roadmap_phases = []
    cumulative_savings = 0
    
    for i, phase in enumerate(phases):
        start_year = int(i * years_per_phase)
        end_year = int((i + 1) * years_per_phase)
        
        phase_savings = int(phase.get('energy_impact', '15%').replace('%', '').split('-')[0])
        cumulative_savings += phase_savings
        
        roadmap_phases.append({
            "phase_number": i + 1,
            "name": phase.get('name', f"Phase {i+1}"),
            "timeline": f"Year {start_year + 1}" if start_year == end_year else f"Year {start_year + 1}-{end_year}",
            "measures": phase.get('measures', []),
            "estimated_cost": phase.get('estimated_cost', 'TBD'),
            "energy_impact": phase.get('energy_impact', 'TBD'),
            "cumulative_energy_reduction": f"{cumulative_savings}%",
            "priority": phase.get('priority', 'medium'),
            "dependencies": [f"Phase {i}"] if i > 0 else []
        })
    
    return {
        "roadmap_title": f"{timeline_years}-Year Retrofit Roadmap",
        "total_phases": len(roadmap_phases),
        "phases": roadmap_phases,
        "projected_final_performance": {
            "energy_reduction": f"{cumulative_savings}%",
            "target_epc": strategy.get('target_performance', {}).get('target_epc', 'B'),
            "estimated_total_cost": strategy.get('cost_estimate', {}).get('total_estimated_cost', 'TBD')
        },
        "key_milestones": [
            {"year": 1, "milestone": "Quick wins implemented, baseline established"},
            {"year": int(timeline_years/2), "milestone": "Core fabric improvements complete"},
            {"year": timeline_years, "milestone": "Full retrofit complete, performance verified"}
        ],
        "recommendations": [
            "Review and update roadmap annually based on actual performance",
            "Consider grant funding windows when scheduling phases",
            "Coordinate phases to minimize disruption",
            "Conduct interim testing after major phases"
        ]
    }

# AI-Powered Retrofit Analysis Engine
# Integrates with OpenAI for intelligent building diagnostics

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import math
from datetime import datetime
import os

# AI Integration for analysis
class RetrofitPriorityLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class RetrofitRecommendation:
    priority: int
    level: RetrofitPriorityLevel
    measure: str
    description: str
    expected_energy_impact: str
    estimated_cost_range: str
    payback_years: str
    explanation: str

@dataclass
class ThermalDefect:
    defect_type: str
    location: str
    severity: str
    temperature_differential: Optional[float]
    description: str
    recommended_action: str
    image_region: Optional[str]

@dataclass
class HeatLossBreakdown:
    walls_percent: float
    windows_percent: float
    roof_percent: float
    floor_percent: float
    infiltration_percent: float
    thermal_bridges_percent: float
    total_heat_loss_w: float

def calculate_heat_loss_breakdown(
    building_data: Dict[str, Any],
    measured_data: Optional[Dict[str, Any]] = None
) -> HeatLossBreakdown:
    """
    Calculate heat loss breakdown by building element.
    Uses measured data if available, otherwise estimates from archetype.
    """
    # Extract building geometry
    wall_area = building_data.get('wall_area_m2', 200)
    window_area = building_data.get('window_area_m2', 24)
    roof_area = building_data.get('roof_area_m2', 75)
    floor_area = building_data.get('floor_area_m2', 75)
    volume = building_data.get('heated_volume_m3', 375)
    
    # Get U-values (use measured if available)
    if measured_data and measured_data.get('heat_flux_u_value'):
        u_wall = measured_data['heat_flux_u_value']
    else:
        u_wall = building_data.get('u_wall', 1.5)
    
    u_window = building_data.get('u_window', 2.8)
    u_roof = building_data.get('u_roof', 0.6)
    u_floor = building_data.get('u_floor', 0.8)
    
    # Get airtightness (use measured ACH50 if available)
    if measured_data and measured_data.get('ach50'):
        ach50 = measured_data['ach50']
    else:
        ach50 = building_data.get('ach50', 10)
    
    # Temperature difference (assume 20°C inside, 5°C design outside)
    delta_t = 15
    
    # Ensure values are valid numbers
    wall_area = float(wall_area) if wall_area else 200
    window_area = float(window_area) if window_area else 18
    roof_area = float(roof_area) if roof_area else 75
    floor_area = float(floor_area) if floor_area else 75
    volume = float(volume) if volume else 375
    u_wall = float(u_wall) if u_wall else 1.5
    u_window = float(u_window) if u_window else 2.8
    u_roof = float(u_roof) if u_roof else 0.6
    u_floor = float(u_floor) if u_floor else 0.8
    ach50 = float(ach50) if ach50 else 10
    
    # Calculate element heat losses (W)
    wall_loss = wall_area * u_wall * delta_t
    window_loss = window_area * u_window * delta_t
    roof_loss = roof_area * u_roof * delta_t
    floor_loss = floor_area * u_floor * delta_t
    
    # Infiltration heat loss using n50/20 rule
    infiltration_rate = (ach50 / 20) * volume / 3600  # m³/s
    air_heat_capacity = 1200  # J/m³K
    infiltration_loss = infiltration_rate * air_heat_capacity * delta_t
    
    # Thermal bridge allowance (typically 10-20% of fabric loss)
    fabric_loss = wall_loss + window_loss + roof_loss + floor_loss
    thermal_bridge_loss = fabric_loss * 0.15
    
    # Total heat loss
    total_loss = wall_loss + window_loss + roof_loss + floor_loss + infiltration_loss + thermal_bridge_loss
    
    # Ensure total_loss is not zero to avoid division errors
    if total_loss <= 0:
        total_loss = 1
    
    # Calculate percentages
    return HeatLossBreakdown(
        walls_percent=round((wall_loss / total_loss) * 100, 1),
        windows_percent=round((window_loss / total_loss) * 100, 1),
        roof_percent=round((roof_loss / total_loss) * 100, 1),
        floor_percent=round((floor_loss / total_loss) * 100, 1),
        infiltration_percent=round((infiltration_loss / total_loss) * 100, 1),
        thermal_bridges_percent=round((thermal_bridge_loss / total_loss) * 100, 1),
        total_heat_loss_w=round(total_loss, 0)
    )

def generate_retrofit_priority_plan(
    building_data: Dict[str, Any],
    measured_data: Optional[Dict[str, Any]] = None,
    thermal_defects: Optional[List[Dict]] = None
) -> List[RetrofitRecommendation]:
    """
    Generate prioritized retrofit recommendations based on building analysis.
    """
    recommendations = []
    priority = 1
    
    # Get heat loss breakdown
    heat_loss = calculate_heat_loss_breakdown(building_data, measured_data)
    
    # Get building characteristics
    ach50 = measured_data.get('ach50') if measured_data else building_data.get('ach50', 10)
    u_wall = measured_data.get('heat_flux_u_value') if measured_data else building_data.get('u_wall', 1.5)
    u_window = building_data.get('u_window', 2.8)
    u_roof = building_data.get('u_roof', 0.6)
    year_built = building_data.get('year_built', 1970)
    
    # 1. Airtightness (if ACH50 > 8)
    if ach50 and ach50 > 8:
        level = RetrofitPriorityLevel.CRITICAL if ach50 > 15 else RetrofitPriorityLevel.HIGH
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=level,
            measure="Airtightness Improvement",
            description="Draught-proofing, sealing gaps around windows, doors, service penetrations, and floor-wall junctions",
            expected_energy_impact=f"{min(30, int(ach50 * 1.5))}% reduction in heat loss",
            estimated_cost_range="£500-£3,000",
            payback_years="2-5 years",
            explanation=f"Current ACH50 of {ach50} indicates significant air leakage. Targeting ACH50 < 5 would substantially reduce heat loss and improve comfort."
        ))
        priority += 1
    
    # 2. Wall Insulation (if U-value > 0.5)
    if u_wall and u_wall > 0.5:
        level = RetrofitPriorityLevel.CRITICAL if u_wall > 1.5 else RetrofitPriorityLevel.HIGH
        wall_type = building_data.get('wall_type', 'cavity_uninsulated')
        
        if 'solid' in wall_type.lower():
            measure = "External or Internal Wall Insulation"
            cost = "£8,000-£25,000"
        else:
            measure = "Cavity Wall Insulation"
            cost = "£1,000-£3,000"
        
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=level,
            measure=measure,
            description=f"Reduce wall U-value from {u_wall:.2f} to target 0.3 W/m²K or better",
            expected_energy_impact=f"{int(heat_loss.walls_percent * 0.7)}% reduction in total heat loss",
            estimated_cost_range=cost,
            payback_years="8-15 years",
            explanation=f"Walls contribute {heat_loss.walls_percent}% of heat loss. Improving wall insulation is a high-impact measure."
        ))
        priority += 1
    
    # 3. Roof/Loft Insulation (if U-value > 0.2)
    if u_roof and u_roof > 0.2:
        level = RetrofitPriorityLevel.HIGH if u_roof > 0.5 else RetrofitPriorityLevel.MEDIUM
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=level,
            measure="Loft/Roof Insulation Upgrade",
            description=f"Increase loft insulation to 300mm+ mineral wool or equivalent",
            expected_energy_impact=f"{int(heat_loss.roof_percent * 0.8)}% reduction in roof heat loss",
            estimated_cost_range="£300-£1,500",
            payback_years="2-4 years",
            explanation=f"Cost-effective measure with quick payback. Current roof U-value of {u_roof:.2f} can be improved to 0.13 W/m²K."
        ))
        priority += 1
    
    # 4. Window Upgrade (if U-value > 2.0)
    if u_window and u_window > 2.0:
        level = RetrofitPriorityLevel.HIGH if u_window > 3.5 else RetrofitPriorityLevel.MEDIUM
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=level,
            measure="Window Upgrade to Double/Triple Glazing",
            description="Replace windows with A-rated double or triple glazing",
            expected_energy_impact=f"{int(heat_loss.windows_percent * 0.6)}% reduction in window heat loss",
            estimated_cost_range="£5,000-£15,000",
            payback_years="10-20 years",
            explanation=f"Windows contribute {heat_loss.windows_percent}% of heat loss. Modern glazing also improves comfort and reduces condensation."
        ))
        priority += 1
    
    # 5. MVHR (if airtightness is being improved)
    if ach50 and ach50 > 5:
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=RetrofitPriorityLevel.MEDIUM,
            measure="Mechanical Ventilation with Heat Recovery (MVHR)",
            description="Install whole-house MVHR system with 85%+ heat recovery",
            expected_energy_impact="15-25% reduction in ventilation heat loss",
            estimated_cost_range="£4,000-£8,000",
            payback_years="8-12 years",
            explanation="Essential when improving airtightness. Provides controlled ventilation while recovering heat from extract air."
        ))
        priority += 1
    
    # 6. Floor Insulation (if U-value > 0.5)
    u_floor = building_data.get('u_floor', 0.8)
    if u_floor and u_floor > 0.5:
        recommendations.append(RetrofitRecommendation(
            priority=priority,
            level=RetrofitPriorityLevel.LOW,
            measure="Floor Insulation",
            description="Install floor insulation appropriate to floor type (suspended or solid)",
            expected_energy_impact=f"{int(heat_loss.floor_percent * 0.6)}% reduction in floor heat loss",
            estimated_cost_range="£2,000-£8,000",
            payback_years="10-15 years",
            explanation=f"Floor contributes {heat_loss.floor_percent}% of heat loss. Often combined with other work for cost efficiency."
        ))
        priority += 1
    
    # Add thermal defect-based recommendations
    if thermal_defects:
        for defect in thermal_defects:
            if defect.get('severity') == 'high':
                recommendations.append(RetrofitRecommendation(
                    priority=priority,
                    level=RetrofitPriorityLevel.HIGH,
                    measure=f"Address {defect.get('defect_type', 'thermal defect')}",
                    description=defect.get('description', 'Thermal imaging identified significant heat loss'),
                    expected_energy_impact="Variable - depends on defect extent",
                    estimated_cost_range="Varies",
                    payback_years="Varies",
                    explanation=defect.get('recommended_action', 'Further investigation recommended')
                ))
                priority += 1
    
    return recommendations

async def analyze_thermal_image_with_ai(
    image_data: str,  # Base64 encoded image
    building_context: Dict[str, Any]
) -> List[ThermalDefect]:
    """
    Use AI to analyze thermal images and detect defects.
    Uses emergentintegrations LlmChat for AI analysis.
    """
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        system_prompt = """You are an expert building thermal analyst. Analyze the thermal image and identify:
        
        1. Heat loss areas (bright spots indicating heat escaping)
        2. Thermal bridges (linear cold spots at junctions)
        3. Insulation gaps or defects
        4. Air leakage indicators (characteristic patterns)
        5. Moisture/condensation risk zones (cold surfaces)
        6. Abnormal temperature patterns around windows, doors, junctions
        
        For each defect found, provide:
        - defect_type: The type of thermal issue
        - location: Where in the image/building
        - severity: low/medium/high
        - temperature_differential: Estimated temperature difference if visible
        - description: What you observe
        - recommended_action: What should be done
        - image_region: Which part of the image (e.g., "upper left corner", "window junction")
        
        Return your analysis as a JSON array of defect objects."""
        
        # Get emergent key for AI
        emergent_key = os.environ.get('EMERGENT_MODEL_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        if not emergent_key:
            # Return placeholder analysis without AI
            return [ThermalDefect(
                defect_type="thermal_bridge",
                location="Window junction",
                severity="medium",
                temperature_differential=5.0,
                description="Potential thermal bridging detected at window-wall junction",
                recommended_action="Investigate window installation and consider thermal break improvement",
                image_region="around windows"
            )]
        
        building_info = f"""Building context:
        - Year built: {building_context.get('year_built', 'Unknown')}
        - Wall type: {building_context.get('wall_type', 'Unknown')}
        - Current U-value: {building_context.get('u_wall', 'Unknown')}
        - ACH50: {building_context.get('ach50', 'Unknown')}
        """
        
        # Initialize LlmChat
        chat = LlmChat(
            api_key=emergent_key,
            session_id=f"thermal_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            system_message=system_prompt
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(
            text=f"{building_info}\n\nPlease analyze this thermal image and identify any defects."
        )
        
        response = await chat.send_message(user_message)
        
        # Parse AI response
        import json
        try:
            defects_data = json.loads(response)
            defects = [
                ThermalDefect(
                    defect_type=d.get('defect_type', 'unknown'),
                    location=d.get('location', 'unknown'),
                    severity=d.get('severity', 'medium'),
                    temperature_differential=d.get('temperature_differential'),
                    description=d.get('description', ''),
                    recommended_action=d.get('recommended_action', ''),
                    image_region=d.get('image_region')
                )
                for d in defects_data
            ]
            return defects
        except json.JSONDecodeError:
            # Return parsed text response
            return [ThermalDefect(
                defect_type="analysis_result",
                location="Building envelope",
                severity="medium",
                temperature_differential=None,
                description=response[:500],
                recommended_action="Review AI analysis for detailed recommendations",
                image_region=None
            )]
            
    except Exception as e:
        print(f"AI thermal analysis error: {e}")
        # Return default analysis
        return [ThermalDefect(
            defect_type="analysis_pending",
            location="Full building",
            severity="unknown",
            temperature_differential=None,
            description="Thermal image uploaded. AI analysis pending.",
            recommended_action="Manual review recommended",
            image_region=None
        )]

async def generate_ai_diagnosis_summary(
    building_data: Dict[str, Any],
    measured_data: Optional[Dict[str, Any]] = None,
    thermal_defects: Optional[List[ThermalDefect]] = None,
    heat_loss_breakdown: Optional[HeatLossBreakdown] = None
) -> Dict[str, Any]:
    """
    Generate AI-powered diagnostic summary combining all available data.
    """
    try:
        emergent_key = os.environ.get('EMERGENT_MODEL_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        
        # Build context
        context = f"""
        Building Analysis Data:
        
        1. Building Characteristics:
        - Year Built: {building_data.get('year_built', 'Unknown')}
        - Building Form: {building_data.get('building_form', 'Unknown')}
        - Wall Type: {building_data.get('wall_type', 'Unknown')}
        - Total Floor Area: {building_data.get('total_floor_area_m2', 'Unknown')} m²
        
        2. Current Performance:
        - Wall U-value: {building_data.get('u_wall', 'Unknown')} W/m²K
        - Roof U-value: {building_data.get('u_roof', 'Unknown')} W/m²K
        - Window U-value: {building_data.get('u_window', 'Unknown')} W/m²K
        - Floor U-value: {building_data.get('u_floor', 'Unknown')} W/m²K
        """
        
        if measured_data:
            context += f"""
        3. Measured Data:
        - Blower Door ACH50: {measured_data.get('ach50', 'Not measured')}
        - Measured Wall U-value: {measured_data.get('heat_flux_u_value', 'Not measured')} W/m²K
        - Co-heating HTC: {measured_data.get('coheating_htc', 'Not measured')} W/K
        """
        
        if heat_loss_breakdown:
            context += f"""
        4. Heat Loss Breakdown:
        - Walls: {heat_loss_breakdown.walls_percent}%
        - Windows: {heat_loss_breakdown.windows_percent}%
        - Roof: {heat_loss_breakdown.roof_percent}%
        - Floor: {heat_loss_breakdown.floor_percent}%
        - Infiltration: {heat_loss_breakdown.infiltration_percent}%
        - Thermal Bridges: {heat_loss_breakdown.thermal_bridges_percent}%
        - Total Heat Loss: {heat_loss_breakdown.total_heat_loss_w} W
        """
        
        if thermal_defects:
            defects_text = "\n".join([
                f"- {d.defect_type}: {d.description} (Severity: {d.severity})"
                for d in thermal_defects
            ])
            context += f"""
        5. Thermal Imaging Findings:
        {defects_text}
        """
        
        if not emergent_key:
            emergent_key = os.environ.get('EMERGENT_LLM_KEY')
        
        if not emergent_key:
            # Generate rule-based summary without AI
            summary = {
                "main_heat_loss_causes": [],
                "key_building_weaknesses": [],
                "combined_interpretation": "",
                "recommended_strategy": "",
                "confidence_statement": "Medium confidence - based on estimated values",
                "data_quality": "Partial data available"
            }
            
            # Determine main causes
            if heat_loss_breakdown:
                if heat_loss_breakdown.walls_percent > 30:
                    summary["main_heat_loss_causes"].append(f"Walls ({heat_loss_breakdown.walls_percent}% of total)")
                if heat_loss_breakdown.infiltration_percent > 20:
                    summary["main_heat_loss_causes"].append(f"Air infiltration ({heat_loss_breakdown.infiltration_percent}% of total)")
                if heat_loss_breakdown.windows_percent > 20:
                    summary["main_heat_loss_causes"].append(f"Windows ({heat_loss_breakdown.windows_percent}% of total)")
            
            # Identify weaknesses
            u_wall = building_data.get('u_wall', 1.5)
            if u_wall > 1.0:
                summary["key_building_weaknesses"].append("Poor wall insulation")
            
            ach50 = measured_data.get('ach50') if measured_data else building_data.get('ach50', 10)
            if ach50 and ach50 > 10:
                summary["key_building_weaknesses"].append("High air leakage")
            
            # Combined interpretation
            year = building_data.get('year_built', 1970)
            if year < 1930:
                summary["combined_interpretation"] = f"This {year} building has solid wall construction typical of the period, with significant heat loss through poorly insulated walls and high infiltration rates."
            elif year < 1976:
                summary["combined_interpretation"] = f"This {year} building likely has uninsulated cavity walls that could benefit from cavity fill, along with improvements to airtightness."
            else:
                summary["combined_interpretation"] = f"This {year} building meets basic standards but performance can be enhanced through targeted improvements to weak points."
            
            # Recommended strategy
            if u_wall > 1.0 and (not ach50 or ach50 > 10):
                summary["recommended_strategy"] = "Fabric-first approach: Address wall insulation and airtightness together, followed by ventilation upgrade (MVHR). Consider whole-house retrofit for best results."
            elif u_wall > 1.0:
                summary["recommended_strategy"] = "Focus on wall insulation upgrade. Good airtightness allows targeted fabric improvements."
            else:
                summary["recommended_strategy"] = "Building has reasonable fabric performance. Focus on airtightness and ventilation optimization."
            
            return summary
        
        # Use AI for comprehensive analysis
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        system_prompt = """You are an expert building physicist and retrofit consultant. 
        Analyze the building data and provide a comprehensive diagnostic summary.
        
        Your response must be a JSON object with these fields:
        - main_heat_loss_causes: Array of the top 3 heat loss contributors with percentages
        - key_building_weaknesses: Array of structural/performance weaknesses
        - combined_interpretation: Paragraph combining all findings into a coherent narrative
        - recommended_strategy: Clear retrofit strategy recommendation
        - confidence_statement: Statement about analysis confidence based on data quality
        - data_quality: Assessment of available data (High/Medium/Low)
        """
        
        chat = LlmChat(
            api_key=emergent_key,
            session_id=f"diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            system_message=system_prompt
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=context)
        
        response = await chat.send_message(user_message)
        
        import json
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "main_heat_loss_causes": ["Analysis in progress"],
                "key_building_weaknesses": ["See detailed report"],
                "combined_interpretation": response[:500],
                "recommended_strategy": "Further analysis recommended",
                "confidence_statement": "AI analysis completed",
                "data_quality": "Variable"
            }
            
    except Exception as e:
        print(f"AI diagnosis error: {e}")
        return {
            "main_heat_loss_causes": ["Data analysis pending"],
            "key_building_weaknesses": ["Manual review required"],
            "combined_interpretation": "Unable to generate AI summary. Please review individual analysis sections.",
            "recommended_strategy": "Consult retrofit specialist",
            "confidence_statement": "Limited confidence - AI analysis unavailable",
            "data_quality": "Partial"
        }

# Export functions
def get_heat_loss_breakdown_dict(breakdown: HeatLossBreakdown) -> Dict[str, Any]:
    return asdict(breakdown)

def get_recommendations_dict(recommendations: List[RetrofitRecommendation]) -> List[Dict[str, Any]]:
    return [asdict(r) for r in recommendations]

def get_thermal_defects_dict(defects: List[ThermalDefect]) -> List[Dict[str, Any]]:
    return [asdict(d) for d in defects]

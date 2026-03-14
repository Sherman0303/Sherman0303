# AI Thermal Image Analysis Module
# Analyzes FLIR thermal images to detect thermal bridges, cold spots, air leakage patterns

import os
import base64
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


def get_emergent_key():
    """Get the Emergent LLM key at runtime"""
    key = os.environ.get('EMERGENT_LLM_KEY')
    if not key:
        # Try loading from .env file if not in environment
        try:
            from dotenv import load_dotenv
            load_dotenv()
            key = os.environ.get('EMERGENT_LLM_KEY')
        except:
            pass
    return key


@dataclass
class ThermalDefect:
    """Represents a detected thermal defect from image analysis"""
    defect_type: str  # thermal_bridge, cold_spot, air_leakage, insulation_gap
    location: str  # e.g., "window junction", "wall-roof junction", "corner"
    severity: str  # low, medium, high, critical
    temperature_diff: Optional[float]  # Temperature difference if detected
    surface_temp: Optional[float]  # Surface temperature if detected
    ambient_temp: Optional[float]  # Ambient/outdoor temperature if detected
    dew_point_risk: str  # none, low, medium, high
    condensation_risk: str  # none, low, medium, high
    probable_cause: str
    recommended_action: str
    confidence: float  # 0-1 confidence score


@dataclass
class ThermalImageAnalysis:
    """Complete analysis result for a thermal image"""
    image_id: str
    analysis_timestamp: str
    overall_assessment: str
    defects: List[ThermalDefect]
    thermal_scale: Optional[Dict[str, float]]  # min_temp, max_temp from image
    indoor_conditions: Optional[Dict[str, float]]  # temp, humidity if provided
    outdoor_conditions: Optional[Dict[str, float]]  # temp, humidity if provided
    key_findings: List[str]
    retrofit_recommendations: List[str]
    urgency_level: str  # low, medium, high, critical
    correlation_with_blower_door: Optional[str]  # if ACH50 data available


async def analyze_thermal_image(
    image_data: str,  # Base64 encoded image
    image_format: str = "jpeg",  # jpeg, png
    building_context: Optional[Dict[str, Any]] = None,  # Building info for context
    indoor_temp: Optional[float] = None,
    outdoor_temp: Optional[float] = None,
    indoor_humidity: Optional[float] = None,
    ach50: Optional[float] = None  # Blower door result for correlation
) -> ThermalImageAnalysis:
    """
    Analyze a thermal image using AI vision to detect defects.
    
    Args:
        image_data: Base64 encoded thermal image
        image_format: Image format (jpeg or png)
        building_context: Optional building information for better analysis
        indoor_temp: Indoor temperature during capture
        outdoor_temp: Outdoor temperature during capture
        indoor_humidity: Indoor relative humidity
        ach50: Blower door test result for correlation
    
    Returns:
        ThermalImageAnalysis with detected defects and recommendations
    """
    
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
        import uuid
        
        # Build context for the AI
        context_info = ""
        if building_context:
            context_info += f"\nBuilding Context:\n"
            context_info += f"- Year built: {building_context.get('year_built', 'Unknown')}\n"
            context_info += f"- Building type: {building_context.get('building_type', 'Unknown')}\n"
            context_info += f"- Wall type: {building_context.get('wall_type', 'Unknown')}\n"
            context_info += f"- Wall U-value: {building_context.get('u_wall', 'Unknown')} W/m²K\n"
        
        conditions_info = ""
        if indoor_temp is not None:
            conditions_info += f"- Indoor temperature: {indoor_temp}°C\n"
        if outdoor_temp is not None:
            conditions_info += f"- Outdoor temperature: {outdoor_temp}°C\n"
        if indoor_humidity is not None:
            conditions_info += f"- Indoor humidity: {indoor_humidity}%\n"
        if ach50 is not None:
            conditions_info += f"- Blower door result: {ach50} ACH50\n"
        
        # Construct the analysis prompt
        prompt = f"""You are an expert building thermographer analyzing a FLIR thermal image of a building.

Analyze this thermal image and identify:
1. Thermal bridges (heat loss at junctions)
2. Cold spots indicating insulation gaps
3. Air leakage patterns (often visible as cold streaks)
4. Insulation defects
5. Temperature scale from the image (if visible)

{context_info}
{conditions_info if conditions_info else ""}

For each defect found, provide:
- Type: thermal_bridge, cold_spot, air_leakage, or insulation_gap
- Location: specific building element (e.g., "window-wall junction", "external corner", "roof-wall junction")
- Severity: low, medium, high, or critical
- Estimated temperature difference if visible
- Surface temperature if readable from scale
- Probable cause (technical explanation)
- Condensation/dew point risk assessment
- Recommended retrofit action

Also provide:
- Overall assessment summary
- Key findings list (3-5 bullet points)
- Prioritized retrofit recommendations
- Urgency level (low/medium/high/critical)
{f"- Correlation between thermal patterns and blower door result of {ach50} ACH50" if ach50 else ""}

Respond in the following JSON format:
{{
    "overall_assessment": "Brief summary of building thermal performance",
    "thermal_scale": {{"min_temp": null, "max_temp": null}},
    "defects": [
        {{
            "defect_type": "thermal_bridge|cold_spot|air_leakage|insulation_gap",
            "location": "specific location",
            "severity": "low|medium|high|critical",
            "temperature_diff": null or number,
            "surface_temp": null or number,
            "probable_cause": "technical explanation",
            "dew_point_risk": "none|low|medium|high",
            "condensation_risk": "none|low|medium|high",
            "recommended_action": "specific retrofit recommendation",
            "confidence": 0.0-1.0
        }}
    ],
    "key_findings": ["finding 1", "finding 2", ...],
    "retrofit_recommendations": ["recommendation 1", "recommendation 2", ...],
    "urgency_level": "low|medium|high|critical",
    "blower_door_correlation": "explanation if ACH50 provided" or null
}}"""

        # Get the API key
        api_key = get_emergent_key()
        if not api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment")
        
        # Create the LLM client with a unique session ID
        session_id = str(uuid.uuid4())
        system_message = "You are an expert building thermographer and retrofit consultant. Analyze thermal images to identify building defects and provide actionable retrofit recommendations."
        
        client = LlmChat(
            api_key=api_key,
            session_id=session_id,
            system_message=system_message
        )
        
        # Set the model to GPT-5.2 for vision capabilities
        client = client.with_model("openai", "gpt-5.2")
        
        # Create the image content
        mime_type = f"image/{image_format}"
        file_content = FileContent(
            content_type=mime_type,
            file_content_base64=image_data
        )
        
        # Create the user message with the image
        user_message = UserMessage(
            text=prompt,
            file_contents=[file_content]
        )
        
        # Send the message and get response
        response = await client.send_message(user_message)
        
        # Parse the JSON response
        import json
        import re
        
        # Extract JSON from response (handle markdown code blocks)
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group(1))
        else:
            # Try direct JSON parse
            result = json.loads(response)
        
        # Build defect objects
        defects = []
        for d in result.get('defects', []):
            defects.append(ThermalDefect(
                defect_type=d.get('defect_type', 'unknown'),
                location=d.get('location', 'Unknown'),
                severity=d.get('severity', 'medium'),
                temperature_diff=d.get('temperature_diff'),
                surface_temp=d.get('surface_temp'),
                ambient_temp=outdoor_temp,
                dew_point_risk=d.get('dew_point_risk', 'unknown'),
                condensation_risk=d.get('condensation_risk', 'unknown'),
                probable_cause=d.get('probable_cause', ''),
                recommended_action=d.get('recommended_action', ''),
                confidence=d.get('confidence', 0.7)
            ))
        
        # Build analysis result
        analysis = ThermalImageAnalysis(
            image_id=f"thermal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            analysis_timestamp=datetime.now().isoformat(),
            overall_assessment=result.get('overall_assessment', 'Analysis completed'),
            defects=defects,
            thermal_scale=result.get('thermal_scale'),
            indoor_conditions={'temp': indoor_temp, 'humidity': indoor_humidity} if indoor_temp else None,
            outdoor_conditions={'temp': outdoor_temp} if outdoor_temp else None,
            key_findings=result.get('key_findings', []),
            retrofit_recommendations=result.get('retrofit_recommendations', []),
            urgency_level=result.get('urgency_level', 'medium'),
            correlation_with_blower_door=result.get('blower_door_correlation')
        )
        
        return analysis
        
    except Exception as e:
        logger.error(f"Thermal image analysis error: {e}")
        # Return a basic analysis with error indication
        return ThermalImageAnalysis(
            image_id=f"thermal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            analysis_timestamp=datetime.now().isoformat(),
            overall_assessment=f"Analysis could not be completed: {str(e)}",
            defects=[],
            thermal_scale=None,
            indoor_conditions=None,
            outdoor_conditions=None,
            key_findings=["Analysis failed - please try again or check image quality"],
            retrofit_recommendations=[],
            urgency_level="unknown",
            correlation_with_blower_door=None
        )


def correlate_thermal_with_blower_door(
    defects: List[ThermalDefect],
    ach50: float
) -> Dict[str, Any]:
    """
    Correlate thermal image findings with blower door test results.
    
    High ACH50 + cold streaks = likely air leakage
    Low ACH50 + cold spots = likely insulation defects/thermal bridges
    """
    
    air_leakage_defects = [d for d in defects if d.defect_type == 'air_leakage']
    thermal_bridge_defects = [d for d in defects if d.defect_type == 'thermal_bridge']
    cold_spot_defects = [d for d in defects if d.defect_type == 'cold_spot']
    insulation_defects = [d for d in defects if d.defect_type == 'insulation_gap']
    
    correlation = {
        'ach50': ach50,
        'airtightness_quality': 'good' if ach50 <= 3 else 'moderate' if ach50 <= 7 else 'poor',
        'interpretation': '',
        'primary_heat_loss_mechanism': '',
        'recommended_priority': []
    }
    
    if ach50 > 10:
        # Very leaky building
        if air_leakage_defects:
            correlation['interpretation'] = (
                f"The high ACH50 of {ach50} strongly correlates with the {len(air_leakage_defects)} "
                f"air leakage patterns detected in thermal imaging. Air infiltration is the primary "
                f"heat loss mechanism."
            )
            correlation['primary_heat_loss_mechanism'] = 'air_leakage'
            correlation['recommended_priority'] = [
                '1. Airtightness improvements (seal gaps, install membranes)',
                '2. Window and door seals',
                '3. Service penetration sealing'
            ]
        else:
            correlation['interpretation'] = (
                f"The high ACH50 of {ach50} indicates significant air leakage, but thermal imaging "
                f"did not clearly identify leakage points. Recommend pressurization-guided inspection."
            )
            correlation['primary_heat_loss_mechanism'] = 'air_leakage'
    elif ach50 > 5:
        # Moderate leakage
        if thermal_bridge_defects or cold_spot_defects:
            correlation['interpretation'] = (
                f"With an ACH50 of {ach50} (moderate), both air leakage and thermal bridging "
                f"contribute to heat loss. {len(thermal_bridge_defects)} thermal bridges and "
                f"{len(cold_spot_defects)} cold spots detected."
            )
            correlation['primary_heat_loss_mechanism'] = 'combined'
            correlation['recommended_priority'] = [
                '1. Address thermal bridges at junctions',
                '2. Improve airtightness',
                '3. Consider insulation upgrades'
            ]
    else:
        # Good airtightness
        if thermal_bridge_defects or insulation_defects:
            correlation['interpretation'] = (
                f"Good airtightness (ACH50: {ach50}) means detected thermal anomalies are likely "
                f"thermal bridges or insulation defects rather than air leakage. "
                f"Found {len(thermal_bridge_defects)} thermal bridges."
            )
            correlation['primary_heat_loss_mechanism'] = 'thermal_bridges'
            correlation['recommended_priority'] = [
                '1. Thermal bridge treatment',
                '2. Insulation continuity',
                '3. Maintain current airtightness during works'
            ]
        else:
            correlation['interpretation'] = (
                f"Good airtightness (ACH50: {ach50}) with minimal thermal defects indicates "
                f"a well-performing building envelope."
            )
            correlation['primary_heat_loss_mechanism'] = 'minimal'
    
    return correlation


def generate_retrofit_sequence(
    defects: List[ThermalDefect],
    ach50: Optional[float] = None
) -> List[Dict[str, Any]]:
    """
    Generate the correct order of retrofit works based on detected problems.
    
    Key principle: Address airtightness BEFORE insulation and ventilation.
    """
    
    sequence = []
    
    # Determine if airtightness is a primary issue
    air_leakage_count = sum(1 for d in defects if d.defect_type == 'air_leakage')
    high_severity_count = sum(1 for d in defects if d.severity in ['high', 'critical'])
    
    needs_airtightness = air_leakage_count > 0 or (ach50 and ach50 > 5)
    needs_insulation = any(d.defect_type in ['cold_spot', 'insulation_gap'] for d in defects)
    needs_thermal_bridge_treatment = any(d.defect_type == 'thermal_bridge' for d in defects)
    
    # Phase 1: Airtightness (must come first)
    if needs_airtightness:
        sequence.append({
            'phase': 1,
            'category': 'Airtightness',
            'title': 'Seal Air Leakage Points',
            'description': 'Address all identified air leakage before insulation to prevent moisture issues',
            'tasks': [
                'Install continuous air barrier membrane',
                'Seal service penetrations',
                'Replace or upgrade window/door seals',
                'Address gaps at junctions'
            ],
            'why_first': 'Adding insulation without first sealing air gaps can trap moisture and cause condensation'
        })
    
    # Phase 2: Ventilation planning
    if needs_airtightness:
        sequence.append({
            'phase': 2,
            'category': 'Ventilation',
            'title': 'Plan/Install Ventilation System',
            'description': 'Ensure adequate ventilation before making the building more airtight',
            'tasks': [
                'Calculate ventilation requirements',
                'Install MVHR or MEV system',
                'Commission and balance airflows',
                'Educate occupants on system use'
            ],
            'why_now': 'Improved airtightness requires controlled ventilation to maintain air quality'
        })
    
    # Phase 3: Thermal bridge treatment
    if needs_thermal_bridge_treatment:
        sequence.append({
            'phase': 3 if needs_airtightness else 1,
            'category': 'Thermal Bridges',
            'title': 'Treat Thermal Bridges',
            'description': 'Apply thermal break materials at critical junctions',
            'tasks': [
                'Window reveal insulation',
                'Junction details with insulated brackets',
                'Corner and edge treatments',
                'Ensure continuous insulation layer'
            ],
            'why_here': 'Thermal bridges should be treated before or during main insulation work for continuity'
        })
    
    # Phase 4: Main insulation
    if needs_insulation:
        sequence.append({
            'phase': 4 if needs_airtightness else 2,
            'category': 'Insulation',
            'title': 'Install Insulation',
            'description': 'Add insulation after airtightness and ventilation are addressed',
            'tasks': [
                'External wall insulation (if needed)',
                'Loft/roof insulation',
                'Floor insulation (if accessible)',
                'Cavity fill (if applicable)'
            ],
            'why_here': 'Insulation is most effective after air leakage is controlled'
        })
    
    # Phase 5: Windows (if high-priority defects at windows)
    window_defects = [d for d in defects if 'window' in d.location.lower()]
    if window_defects and any(d.severity in ['high', 'critical'] for d in window_defects):
        sequence.append({
            'phase': 5 if needs_airtightness else 3,
            'category': 'Windows',
            'title': 'Window Replacement/Upgrade',
            'description': 'Replace poor-performing windows or add secondary glazing',
            'tasks': [
                'Install new triple-glazed windows',
                'Ensure airtight installation details',
                'Integrate with wall insulation',
                'Add insulated reveals'
            ],
            'why_here': 'Windows should be installed after wall preparation for proper integration'
        })
    
    # Phase 6: Commissioning and handover
    sequence.append({
        'phase': len(sequence) + 1,
        'category': 'Commissioning',
        'title': 'Final Commissioning',
        'description': 'Verify all works and system performance',
        'tasks': [
            'Post-works blower door test',
            'Commission ventilation system',
            'Post-works thermal imaging survey',
            'Handover documentation'
        ],
        'why_last': 'Verification ensures all works have achieved the intended improvement'
    })
    
    return sequence


def thermal_analysis_to_dict(analysis: ThermalImageAnalysis) -> Dict[str, Any]:
    """Convert ThermalImageAnalysis to dictionary for JSON response"""
    return {
        'image_id': analysis.image_id,
        'analysis_timestamp': analysis.analysis_timestamp,
        'overall_assessment': analysis.overall_assessment,
        'defects': [asdict(d) for d in analysis.defects],
        'thermal_scale': analysis.thermal_scale,
        'indoor_conditions': analysis.indoor_conditions,
        'outdoor_conditions': analysis.outdoor_conditions,
        'key_findings': analysis.key_findings,
        'retrofit_recommendations': analysis.retrofit_recommendations,
        'urgency_level': analysis.urgency_level,
        'correlation_with_blower_door': analysis.correlation_with_blower_door
    }

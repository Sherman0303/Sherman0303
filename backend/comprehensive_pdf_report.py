# Comprehensive PDF Report Generator for RetrofitIQ
# Generates client-ready retrofit analysis reports with all sections

from fpdf import FPDF
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
import io
import base64
import re


def sanitize_text(text: str) -> str:
    """Remove or replace characters not supported by Helvetica font"""
    if not text:
        return ""
    
    # Replace common problematic characters
    replacements = {
        '•': '-',
        '–': '-',
        '—': '-',
        '■': '|',
        '□': '|',
        '▪': '|',
        '▫': '|',
        '≈': '~',
        '≤': '<=',
        '≥': '>=',
        '°': 'deg',
        '±': '+/-',
        '²': '2',
        '³': '3',
        '×': 'x',
        '÷': '/',
        '→': '->',
        '←': '<-',
        '↑': '^',
        '↓': 'v',
        '∆': 'delta',
        '∞': 'inf',
        '€': 'EUR',
        '£': 'GBP',
        ''': "'",
        ''': "'",
        '"': '"',
        '"': '"',
        '…': '...',
        '\u2018': "'",
        '\u2019': "'",
        '\u201c': '"',
        '\u201d': '"',
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    # Remove any remaining non-ASCII characters
    text = text.encode('ascii', 'replace').decode('ascii')
    text = text.replace('?', '')  # Remove replacement characters
    
    return text


class ComprehensiveRetrofitPDF(FPDF):
    """Enhanced PDF class for comprehensive RetrofitIQ reports"""
    
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=25)
        self.primary_color = (41, 98, 255)  # RetrofitIQ Blue
        self.secondary_color = (30, 30, 30)
        self.accent_color = (0, 166, 82)  # Green for improvements
        self.warning_color = (237, 28, 36)  # Red for issues
        
    def header(self):
        # Logo area
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(*self.primary_color)
        self.cell(0, 10, 'RetrofitIQ', align='L')
        self.set_font('Helvetica', '', 9)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'Building Performance Intelligence', align='R', ln=True)
        
        # Separator line
        self.set_draw_color(200, 200, 200)
        self.set_line_width(0.3)
        self.line(10, 18, 200, 18)
        self.ln(8)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}} | Generated {datetime.now().strftime("%d %B %Y")} | Confidential', align='C')
        
    def section_title(self, title: str, icon: str = None):
        """Create a prominent section title"""
        self.ln(3)
        self.set_fill_color(*self.primary_color)
        self.rect(10, self.get_y(), 190, 10, 'F')
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(255, 255, 255)
        self.set_xy(15, self.get_y() + 2)
        self.cell(0, 6, title.upper(), ln=True)
        self.set_text_color(*self.secondary_color)
        self.ln(4)
        
    def subsection_title(self, title: str):
        """Create a subsection title"""
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(60, 60, 60)
        self.ln(2)
        self.cell(0, 8, title, ln=True)
        self.set_draw_color(*self.primary_color)
        self.line(10, self.get_y(), 50, self.get_y())
        self.ln(2)
        
    def body_text(self, text: str, indent: int = 0):
        """Standard body text"""
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.set_x(10 + indent)
        # Sanitize text for PDF compatibility
        safe_text = sanitize_text(text)
        self.multi_cell(190 - indent, 5, safe_text)
        
    def key_value_row(self, key: str, value: str, highlight: bool = False, warning: bool = False):
        """Create a key-value row with optional highlighting"""
        self.set_font('Helvetica', '', 10)
        if highlight:
            self.set_fill_color(230, 240, 255)
            self.set_text_color(*self.primary_color)
        elif warning:
            self.set_fill_color(255, 230, 230)
            self.set_text_color(*self.warning_color)
        else:
            self.set_fill_color(248, 248, 248)
            self.set_text_color(50, 50, 50)
        self.cell(80, 8, sanitize_text(key), border=0, fill=True)
        self.set_font('Helvetica', 'B', 10)
        self.cell(0, 8, sanitize_text(str(value)), border=0, fill=True, ln=True)
        
    def table_header(self, columns: List[str], widths: List[int]):
        """Create table header row"""
        self.set_font('Helvetica', 'B', 9)
        self.set_fill_color(*self.primary_color)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(columns):
            self.cell(widths[i], 8, col, border=1, fill=True, align='C')
        self.ln()
        self.set_text_color(*self.secondary_color)
        
    def table_row(self, values: List[str], widths: List[int], alternate: bool = False, highlight: bool = False):
        """Create table data row"""
        self.set_font('Helvetica', '', 9)
        if highlight:
            self.set_fill_color(255, 255, 200)
        elif alternate:
            self.set_fill_color(248, 248, 248)
        else:
            self.set_fill_color(255, 255, 255)
        for i, val in enumerate(values):
            align = 'L' if i == 0 else 'C'
            self.cell(widths[i], 7, sanitize_text(str(val)[:40]), border=1, fill=True, align=align)
        self.ln()
        
    def risk_indicator(self, level: str):
        """Visual risk level indicator"""
        colors = {
            'low': (0, 166, 82),
            'medium': (255, 200, 0),
            'high': (237, 28, 36),
            'critical': (128, 0, 0)
        }
        color = colors.get(level.lower(), (128, 128, 128))
        self.set_fill_color(*color)
        self.rect(self.get_x(), self.get_y() + 1, 6, 6, 'F')
        self.set_x(self.get_x() + 10)
        self.set_font('Helvetica', 'B', 10)
        self.cell(30, 8, level.upper())
        
    def priority_badge(self, priority: str, text: str):
        """Create a priority badge"""
        colors = {
            'critical': (128, 0, 0),
            'high': (237, 28, 36),
            'medium': (255, 140, 0),
            'low': (0, 166, 82)
        }
        color = colors.get(priority.lower(), (128, 128, 128))
        self.set_fill_color(*color)
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 8)
        badge_width = self.get_string_width(priority.upper()) + 6
        self.cell(badge_width, 6, priority.upper(), fill=True, border=0)
        self.set_text_color(*self.secondary_color)
        self.set_font('Helvetica', '', 10)
        self.cell(0, 6, f'  {sanitize_text(text)}', ln=True)


def generate_comprehensive_report(
    building_data: Dict[str, Any],
    analysis_results: Dict[str, Any] = None,
    climate_data: Dict[str, Any] = None,
    ai_diagnosis: Dict[str, Any] = None,
    thermal_defects: List[Dict[str, Any]] = None,
    heat_loss_breakdown: Dict[str, Any] = None,
    retrofit_priorities: List[Dict[str, Any]] = None,
    risk_assessment: Dict[str, Any] = None,
    cost_estimates: List[Dict[str, Any]] = None,
    blower_door_results: Dict[str, Any] = None,
    thermal_images: List[Dict[str, Any]] = None,
    client_info: Dict[str, Any] = None
) -> bytes:
    """
    Generate a comprehensive, client-ready PDF report.
    Returns PDF as bytes.
    """
    
    pdf = ComprehensiveRetrofitPDF()
    pdf.alias_nb_pages()
    
    # ==========================================================================
    # COVER PAGE
    # ==========================================================================
    pdf.add_page()
    
    # Title
    pdf.ln(40)
    pdf.set_font('Helvetica', 'B', 32)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 15, 'RETROFIT ANALYSIS', align='C', ln=True)
    pdf.set_font('Helvetica', '', 18)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, 'REPORT', align='C', ln=True)
    
    pdf.ln(15)
    
    # Building info
    building_name = building_data.get('name', 'Building Assessment')
    address = building_data.get('address', '')
    city = building_data.get('city', '')
    postcode = building_data.get('postcode', '')
    
    full_address = ', '.join(filter(None, [address, city, postcode]))
    
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(41, 98, 255)
    pdf.cell(0, 10, building_name, align='C', ln=True)
    
    if full_address:
        pdf.set_font('Helvetica', '', 12)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(0, 8, full_address, align='C', ln=True)
    
    pdf.ln(25)
    
    # Key metrics summary boxes
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, 'KEY PERFORMANCE INDICATORS', align='C', ln=True)
    pdf.ln(5)
    
    # Create 4 metric boxes
    start_x = 25
    box_width = 40
    box_spacing = 5
    
    # Get values
    epc = analysis_results.get('epc_rating', 'D') if analysis_results else 'D'
    energy_intensity = analysis_results.get('energy', {}).get('energy_intensity_kwh_m2', 180) if analysis_results else 180
    ach50 = building_data.get('airtightness_ach50') or 10
    health_score = analysis_results.get('building_health_score', {}).get('overall', 50) if analysis_results else 50
    
    epc_colors = {
        'A+': (0, 140, 70), 'A': (0, 166, 82), 'B': (25, 176, 92), 'C': (140, 198, 63),
        'D': (255, 200, 0), 'E': (247, 148, 30), 'F': (237, 28, 36), 'G': (128, 0, 0)
    }
    
    metrics = [
        ('Current EPC', epc, epc_colors.get(epc, (200, 200, 200))),
        ('Energy Use', f'{int(energy_intensity)} kWh/m²', (255, 140, 0)),
        ('Airtightness', f'{ach50} ACH50', (100, 100, 200)),
        ('Health Score', f'{int(health_score)}/100', (41, 98, 255))
    ]
    
    y_pos = pdf.get_y()
    for i, (label, value, color) in enumerate(metrics):
        x_pos = start_x + i * (box_width + box_spacing)
        pdf.set_xy(x_pos, y_pos)
        pdf.set_fill_color(*color)
        pdf.rect(x_pos, y_pos, box_width, 25, 'F')
        pdf.set_text_color(255, 255, 255)
        pdf.set_font('Helvetica', 'B', 14)
        pdf.set_xy(x_pos, y_pos + 3)
        pdf.cell(box_width, 10, str(value), align='C')
        pdf.set_font('Helvetica', '', 8)
        pdf.set_xy(x_pos, y_pos + 14)
        pdf.cell(box_width, 8, label, align='C')
    
    pdf.set_y(y_pos + 35)
    
    # Report date
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, f'Report Date: {datetime.now().strftime("%d %B %Y")}', align='C', ln=True)
    
    if client_info:
        pdf.cell(0, 8, f"Prepared for: {client_info.get('name', 'Client')}", align='C', ln=True)
    
    # ==========================================================================
    # PROJECT / BUILDING INFORMATION
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('1. PROJECT / BUILDING INFORMATION')
    
    # Building details
    pdf.subsection_title('Building Overview')
    
    pdf.key_value_row('Property Name', building_name)
    if address:
        pdf.key_value_row('Full Address', full_address)
    if postcode:
        pdf.key_value_row('Postcode', postcode)
    pdf.key_value_row('Year Built', str(building_data.get('year_built', 'Unknown')))
    pdf.key_value_row('Building Type', building_data.get('building_type', 'Residential').replace('_', ' ').title())
    pdf.key_value_row('Building Form', building_data.get('building_form', 'semi_detached').replace('_', ' ').title())
    
    pdf.ln(3)
    pdf.subsection_title('Building Dimensions')
    
    floor_area = building_data.get('total_floor_area_m2', 0)
    volume = building_data.get('heated_volume_m3', 0)
    wall_area = building_data.get('wall_area_m2', 0)
    roof_area = building_data.get('roof_area_m2', 0)
    
    pdf.key_value_row('Total Floor Area', f'{floor_area} m²')
    pdf.key_value_row('Heated Volume', f'{volume} m³')
    pdf.key_value_row('External Wall Area', f'{wall_area} m²')
    pdf.key_value_row('Roof Area', f'{roof_area} m²')
    
    # Climate context
    if climate_data:
        pdf.ln(3)
        pdf.subsection_title('Climate Context')
        pdf.key_value_row('Location', f"{climate_data.get('city', '')}, {climate_data.get('country', '')}")
        pdf.key_value_row('Heating Degree Days', f"{climate_data.get('heating_degree_days', 0)}")
        pdf.key_value_row('Average Temperature', f"{climate_data.get('avg_temperature', 0)}°C")
        pdf.key_value_row('Average Humidity', f"{climate_data.get('avg_humidity', 0)}%")
    
    # Coordinates if available
    lat = building_data.get('latitude')
    lon = building_data.get('longitude')
    if lat and lon:
        pdf.key_value_row('Coordinates', f'{lat:.6f}, {lon:.6f}')
    
    # ==========================================================================
    # BUILDING DIAGNOSIS SUMMARY
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('2. BUILDING DIAGNOSIS SUMMARY')
    
    if ai_diagnosis:
        # AI-generated diagnosis
        pdf.subsection_title('Overall Assessment')
        
        interpretation = ai_diagnosis.get('combined_interpretation', '')
        if interpretation:
            pdf.body_text(interpretation)
        
        pdf.ln(3)
        
        # Main heat loss causes
        causes = ai_diagnosis.get('main_heat_loss_causes', [])
        if causes:
            pdf.subsection_title('Main Heat Loss Causes')
            for cause in causes:
                if isinstance(cause, dict):
                    pdf.body_text(f"• {cause.get('source', 'Unknown')}: {cause.get('percentage', 0)}%", indent=5)
                else:
                    pdf.body_text(f"• {cause}", indent=5)
        
        # Key weaknesses
        weaknesses = ai_diagnosis.get('key_building_weaknesses', [])
        if weaknesses:
            pdf.ln(2)
            pdf.subsection_title('Key Building Weaknesses')
            for weakness in weaknesses:
                pdf.body_text(f"• {weakness}", indent=5)
        
        # Recommended strategy
        strategy = ai_diagnosis.get('recommended_strategy', '')
        if strategy:
            pdf.ln(3)
            pdf.subsection_title('Recommended Strategy')
            pdf.body_text(strategy)
        
        # Confidence
        confidence = ai_diagnosis.get('confidence_statement', '')
        if confidence:
            pdf.ln(2)
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(0, 5, f"Analysis Confidence: {confidence}")
    else:
        # Basic diagnosis from analysis results
        if analysis_results:
            pdf.subsection_title('Current Performance')
            
            u_values = analysis_results.get('u_values', {})
            pdf.key_value_row('Wall U-Value', f"{u_values.get('wall', 'N/A')} W/m²K")
            pdf.key_value_row('Roof U-Value', f"{u_values.get('roof', 'N/A')} W/m²K")
            pdf.key_value_row('Window U-Value', f"{u_values.get('window_avg', 'N/A')} W/m²K")
            pdf.key_value_row('EPC Rating', analysis_results.get('epc_rating', 'D'), highlight=True)
    
    # ==========================================================================
    # THERMAL DEFECTS IDENTIFIED
    # ==========================================================================
    if thermal_defects or thermal_images:
        pdf.add_page()
        pdf.section_title('3. THERMAL DEFECTS IDENTIFIED')
        
        if thermal_images:
            pdf.body_text(f"Analysis based on {len(thermal_images)} thermal image(s) captured during site survey.")
            pdf.ln(3)
        
        if thermal_defects:
            # Table of defects
            columns = ['Defect Type', 'Location', 'Severity', 'Action Required']
            widths = [45, 45, 25, 75]
            pdf.table_header(columns, widths)
            
            for i, defect in enumerate(thermal_defects[:10]):  # Limit to 10
                defect_type = defect.get('defect_type', 'Unknown').replace('_', ' ').title()
                location = defect.get('location', 'N/A')
                severity = defect.get('severity', 'medium').title()
                action = defect.get('recommended_action', defect.get('description', 'Review required'))[:70]
                
                values = [defect_type, location, severity, action]
                pdf.table_row(values, widths, i % 2 == 1, defect.get('severity') == 'high')
            
            # Summary of findings
            high_severity = sum(1 for d in thermal_defects if d.get('severity') == 'high')
            medium_severity = sum(1 for d in thermal_defects if d.get('severity') == 'medium')
            
            pdf.ln(5)
            pdf.subsection_title('Thermal Survey Summary')
            pdf.key_value_row('High Severity Issues', str(high_severity), warning=high_severity > 0)
            pdf.key_value_row('Medium Severity Issues', str(medium_severity))
            pdf.key_value_row('Total Defects Identified', str(len(thermal_defects)))
        else:
            pdf.body_text("No thermal defects identified or thermal imaging data not available.")
    
    # ==========================================================================
    # BLOWER DOOR / AIRTIGHTNESS ANALYSIS
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('4. AIRTIGHTNESS ANALYSIS')
    
    ach50_value = building_data.get('airtightness_ach50') or blower_door_results.get('ach50') if blower_door_results else None
    
    if ach50_value:
        pdf.subsection_title('Blower Door Test Results')
        pdf.key_value_row('ACH50 (Air Changes at 50Pa)', f'{ach50_value}', highlight=True)
        
        # Calculate air permeability
        if floor_area > 0 and volume > 0:
            air_permeability = (ach50_value * volume) / floor_area
            pdf.key_value_row('Air Permeability', f'{air_permeability:.1f} m³/(h·m²)')
        
        # Rating
        if ach50_value <= 1:
            rating = 'Excellent (Passive House level)'
            rating_color = 'low'
        elif ach50_value <= 3:
            rating = 'Good (Modern standards)'
            rating_color = 'low'
        elif ach50_value <= 5:
            rating = 'Average'
            rating_color = 'medium'
        elif ach50_value <= 10:
            rating = 'Below Average (Improvement recommended)'
            rating_color = 'medium'
        else:
            rating = 'Poor (Significant air leakage)'
            rating_color = 'high'
        
        pdf.key_value_row('Airtightness Rating', rating, warning=(rating_color == 'high'))
        
        # Natural infiltration estimate
        natural_ach = ach50_value / 20
        pdf.key_value_row('Estimated Natural Infiltration', f'{natural_ach:.2f} ACH')
        
        if blower_door_results:
            test_date = blower_door_results.get('test_date', '')
            if test_date:
                pdf.key_value_row('Test Date', test_date)
            notes = blower_door_results.get('notes', '')
            if notes:
                pdf.ln(3)
                pdf.subsection_title('Test Notes')
                pdf.body_text(notes)
    else:
        pdf.body_text("No blower door test results available. Airtightness estimated from building age and type.")
        pdf.ln(3)
        
        # Estimated values
        year = building_data.get('year_built', 1970)
        if year > 2006:
            est_ach50 = 5
            note = "Modern building regulations require reasonable airtightness."
        elif year > 1980:
            est_ach50 = 10
            note = "Likely moderate air leakage typical of this construction era."
        else:
            est_ach50 = 15
            note = "Older buildings typically have significant air leakage."
        
        pdf.key_value_row('Estimated ACH50', f'{est_ach50} (based on year built)')
        pdf.ln(2)
        pdf.body_text(note)
    
    # ==========================================================================
    # RISK ANALYSIS
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('5. RISK ANALYSIS')
    
    if risk_assessment:
        # Condensation risk
        pdf.subsection_title('Condensation Risk')
        condensation = risk_assessment.get('condensation', {})
        pdf.key_value_row('Risk Level', condensation.get('risk_level', 'Medium').title(), 
                         warning=condensation.get('risk_level', '').lower() == 'high')
        if condensation.get('details'):
            pdf.body_text(condensation['details'])
        
        # Mould risk
        pdf.ln(3)
        pdf.subsection_title('Mould Growth Risk')
        mould = risk_assessment.get('mould', {})
        pdf.key_value_row('Risk Level', mould.get('risk_level', 'Medium').title(),
                         warning=mould.get('risk_level', '').lower() == 'high')
        if mould.get('affected_areas'):
            pdf.body_text(f"Potential areas of concern: {', '.join(mould['affected_areas'])}")
        
        # Thermal bridge risk
        pdf.ln(3)
        pdf.subsection_title('Thermal Bridge Risk')
        tb = risk_assessment.get('thermal_bridges', {})
        pdf.key_value_row('Risk Level', tb.get('risk_level', 'Medium').title())
        if tb.get('locations'):
            pdf.body_text(f"Key locations: {', '.join(tb['locations'])}")
            
    elif analysis_results:
        # Use condensation data from analysis
        condensation = analysis_results.get('condensation', {})
        
        pdf.subsection_title('Condensation & Mould Risk')
        pdf.key_value_row('Surface Temperature', f"{condensation.get('surface_temperature', 'N/A')}°C")
        pdf.key_value_row('Dew Point', f"{condensation.get('dew_point', 'N/A')}°C")
        pdf.key_value_row('Safety Margin', f"{condensation.get('margin_degrees', 'N/A')}°C")
        pdf.key_value_row('Condensation Risk', condensation.get('condensation_risk', 'N/A').title(),
                         warning=condensation.get('condensation_risk') == 'high')
        pdf.key_value_row('Mould Risk', condensation.get('mould_risk', 'N/A').title(),
                         warning=condensation.get('mould_risk') == 'high')
        
        pdf.ln(3)
        pdf.body_text("Risk levels are assessed based on the relationship between internal surface temperatures and dew point. A margin of less than 3°C indicates high risk of condensation.")
    
    # ==========================================================================
    # RECOMMENDED RETROFIT PLAN
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('6. RECOMMENDED RETROFIT PLAN')
    
    if retrofit_priorities:
        pdf.body_text("Prioritized list of recommended improvement measures based on building assessment:")
        pdf.ln(5)
        
        for i, measure in enumerate(retrofit_priorities[:8]):  # Top 8 measures
            priority_num = measure.get('priority', i + 1)
            level = measure.get('level', 'medium')
            name = measure.get('measure', 'Improvement Measure')
            description = measure.get('description', '')
            impact = measure.get('expected_energy_impact', '')
            cost = measure.get('estimated_cost_range', '')
            payback = measure.get('payback_years', '')
            
            # Priority badge and measure name
            pdf.priority_badge(level, f'{priority_num}. {name}')
            
            # Details
            if description:
                pdf.body_text(description, indent=5)
            
            # Metrics in a compact format
            pdf.set_font('Helvetica', '', 9)
            pdf.set_text_color(80, 80, 80)
            metrics_text = []
            if impact:
                metrics_text.append(f"Impact: {impact}")
            if cost:
                metrics_text.append(f"Cost: {cost}")
            if payback:
                metrics_text.append(f"Payback: {payback}")
            
            if metrics_text:
                pdf.set_x(15)
                pdf.cell(0, 5, ' | '.join(metrics_text), ln=True)
            
            pdf.ln(3)
    else:
        # Generic recommendations based on building data
        pdf.body_text("Based on the building assessment, the following improvements are recommended:")
        pdf.ln(3)
        
        recommendations = []
        
        # Wall insulation
        u_wall = analysis_results.get('u_values', {}).get('wall', 1.5) if analysis_results else 1.5
        if u_wall > 0.5:
            recommendations.append({
                'name': 'Wall Insulation',
                'description': f'Current U-value of {u_wall} W/m²K is above recommended levels. Consider external or cavity wall insulation.',
                'priority': 'HIGH' if u_wall > 1.0 else 'MEDIUM'
            })
        
        # Airtightness
        if (ach50_value or 10) > 5:
            recommendations.append({
                'name': 'Airtightness Improvements',
                'description': 'Draught-proofing and sealing of gaps around windows, doors, and service penetrations.',
                'priority': 'HIGH' if (ach50_value or 10) > 10 else 'MEDIUM'
            })
        
        # Loft insulation
        recommendations.append({
            'name': 'Loft Insulation',
            'description': 'Ensure minimum 300mm of insulation in loft space. Cost-effective measure with quick payback.',
            'priority': 'MEDIUM'
        })
        
        for rec in recommendations:
            pdf.priority_badge(rec['priority'].lower(), rec['name'])
            pdf.body_text(rec['description'], indent=5)
            pdf.ln(2)
    
    # ==========================================================================
    # COST ESTIMATE
    # ==========================================================================
    if cost_estimates or retrofit_priorities:
        pdf.add_page()
        pdf.section_title('7. COST ESTIMATES')
        
        pdf.body_text("Estimated costs are based on UK average prices and may vary by region and contractor. All costs exclude VAT.")
        pdf.ln(5)
        
        if cost_estimates:
            # Detailed cost table
            columns = ['Measure', 'Material Cost', 'Labour Cost', 'Total Est.']
            widths = [80, 35, 35, 40]
            pdf.table_header(columns, widths)
            
            total_materials = 0
            total_labour = 0
            
            for i, item in enumerate(cost_estimates[:10]):
                name = item.get('measure_name', item.get('measure', 'Item'))[:35]
                materials = item.get('material_cost', 0)
                labour = item.get('labour_cost', 0)
                total = item.get('total', materials + labour)
                
                total_materials += materials
                total_labour += labour
                
                values = [name, f'£{materials:,.0f}', f'£{labour:,.0f}', f'£{total:,.0f}']
                pdf.table_row(values, widths, i % 2 == 1)
            
            # Totals
            pdf.ln(3)
            grand_total = total_materials + total_labour
            contingency = grand_total * 0.1
            
            pdf.key_value_row('Materials Subtotal', f'£{total_materials:,.0f}')
            pdf.key_value_row('Labour Subtotal', f'£{total_labour:,.0f}')
            pdf.key_value_row('Contingency (10%)', f'£{contingency:,.0f}')
            pdf.key_value_row('TOTAL ESTIMATED COST', f'£{grand_total + contingency:,.0f}', highlight=True)
            
            if floor_area > 0:
                cost_per_m2 = (grand_total + contingency) / floor_area
                pdf.key_value_row('Cost per m²', f'£{cost_per_m2:,.0f}')
                
        elif retrofit_priorities:
            # Extract costs from priorities
            pdf.subsection_title('Cost Breakdown by Measure')
            
            for i, measure in enumerate(retrofit_priorities[:6]):
                name = measure.get('measure', 'Measure')
                cost = measure.get('estimated_cost_range', 'TBC')
                payback = measure.get('payback_years', 'N/A')
                
                pdf.key_value_row(name, cost)
    
    # ==========================================================================
    # ENERGY IMPROVEMENT / HEAT LOSS REDUCTION
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('8. EXPECTED ENERGY IMPROVEMENT')
    
    if heat_loss_breakdown:
        pdf.subsection_title('Current Heat Loss Breakdown')
        
        # Heat loss table
        columns = ['Element', 'Heat Loss', '% of Total']
        widths = [70, 60, 60]
        pdf.table_header(columns, widths)
        
        elements = [
            ('Walls', heat_loss_breakdown.get('walls_percent', 0)),
            ('Windows', heat_loss_breakdown.get('windows_percent', 0)),
            ('Roof', heat_loss_breakdown.get('roof_percent', 0)),
            ('Floor', heat_loss_breakdown.get('floor_percent', 0)),
            ('Infiltration', heat_loss_breakdown.get('infiltration_percent', 0)),
            ('Thermal Bridges', heat_loss_breakdown.get('thermal_bridges_percent', 0)),
        ]
        
        for i, (name, pct) in enumerate(elements):
            values = [name, f'{pct}%', '|' * int(pct / 5)]  # Simple bar using ASCII
            pdf.table_row(values, widths, i % 2 == 1)
        
        total_w = heat_loss_breakdown.get('total_heat_loss_w', 0)
        pdf.ln(3)
        pdf.key_value_row('Total Heat Loss', f'{total_w:,.0f} W', highlight=True)
        
        # Calculate potential savings
        if total_w > 0:
            # Estimate 40-60% reduction with comprehensive retrofit
            potential_saving_pct = 50
            potential_saving_w = total_w * (potential_saving_pct / 100)
            
            pdf.ln(5)
            pdf.subsection_title('Estimated Improvement Potential')
            pdf.key_value_row('Current Annual Energy', f'{int(total_w * 24 * 220 / 1000):,} kWh')  # ~220 heating days
            pdf.key_value_row('Potential Reduction', f'{potential_saving_pct}%')
            pdf.key_value_row('Estimated Saving', f'{int(potential_saving_w * 24 * 220 / 1000):,} kWh/year', highlight=True)
            
    elif analysis_results:
        energy = analysis_results.get('energy', {})
        heat_losses = analysis_results.get('heat_losses', {})
        
        pdf.subsection_title('Current Energy Performance')
        pdf.key_value_row('Annual Energy Demand', f"{energy.get('annual_demand_kwh', 0):,.0f} kWh")
        pdf.key_value_row('Energy Intensity', f"{energy.get('energy_intensity_kwh_m2', 0)} kWh/m²/year")
        pdf.key_value_row('CO2 Emissions', f"{energy.get('co2_emissions_kg', 0):,.0f} kg/year")
        
        if heat_losses:
            pdf.ln(5)
            pdf.subsection_title('Heat Loss Distribution')
            total = heat_losses.get('total_loss_w', 1)
            
            items = [
                ('Wall Heat Loss', heat_losses.get('wall_loss_w', 0)),
                ('Window Heat Loss', heat_losses.get('window_loss_w', 0)),
                ('Roof Heat Loss', heat_losses.get('roof_loss_w', 0)),
                ('Floor Heat Loss', heat_losses.get('floor_loss_w', 0)),
                ('Infiltration Loss', heat_losses.get('infiltration_loss_w', 0)),
                ('Ventilation Loss', heat_losses.get('ventilation_loss_w', 0)),
            ]
            
            for name, watts in items:
                pct = (watts / total * 100) if total > 0 else 0
                pdf.key_value_row(name, f'{watts:,.0f} W ({pct:.1f}%)')
    
    # EPC improvement potential
    current_epc = analysis_results.get('epc_rating', 'D') if analysis_results else 'D'
    epc_order = ['G', 'F', 'E', 'D', 'C', 'B', 'A', 'A+']
    current_idx = epc_order.index(current_epc) if current_epc in epc_order else 3
    target_idx = min(current_idx + 2, len(epc_order) - 1)  # Improve by 2 bands
    target_epc = epc_order[target_idx]
    
    pdf.ln(5)
    pdf.subsection_title('EPC Rating Potential')
    pdf.key_value_row('Current EPC Rating', current_epc)
    pdf.key_value_row('Target EPC Rating', target_epc, highlight=True)
    
    # ==========================================================================
    # SUMMARY & NEXT STEPS
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('9. SUMMARY & NEXT STEPS')
    
    pdf.subsection_title('Key Findings Summary')
    
    # Generate summary bullets
    summaries = []
    
    if ai_diagnosis and ai_diagnosis.get('recommended_strategy'):
        summaries.append(ai_diagnosis['recommended_strategy'][:200])
    
    if (ach50_value or 10) > 8:
        summaries.append(f"Building shows significant air leakage (ACH50: {ach50_value or 'estimated 10+'}). Airtightness improvements should be a priority.")
    
    u_wall = analysis_results.get('u_values', {}).get('wall', 1.5) if analysis_results else 1.5
    if u_wall > 0.8:
        summaries.append(f"Wall U-value of {u_wall} W/m²K indicates poor insulation. Wall insulation upgrade recommended.")
    
    if thermal_defects:
        high_count = sum(1 for d in thermal_defects if d.get('severity') == 'high')
        if high_count > 0:
            summaries.append(f"Thermal imaging identified {high_count} high-severity defects requiring immediate attention.")
    
    for summary in summaries[:5]:
        pdf.body_text(f"• {summary}", indent=5)
        pdf.ln(2)
    
    pdf.ln(5)
    pdf.subsection_title('Recommended Next Steps')
    
    next_steps = [
        "1. Review this report and prioritize improvement measures based on budget and urgency",
        "2. Obtain detailed quotes from certified installers for selected measures",
        "3. Check eligibility for government grants (BUS, ECO4, Home Upgrade Grant)",
        "4. Plan work sequence to minimize disruption and optimize cost efficiency",
        "5. Arrange pre-works surveys if required (structural, damp, asbestos)",
        "6. Schedule airtightness testing upon completion to verify improvements",
        "7. Commission ventilation system and request handover documentation"
    ]
    
    for step in next_steps:
        pdf.body_text(step)
        pdf.ln(2)
    
    # Disclaimer
    pdf.ln(10)
    pdf.set_draw_color(200, 200, 200)
    pdf.rect(10, pdf.get_y(), 190, 25, 'D')
    pdf.set_xy(12, pdf.get_y() + 2)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(186, 4, 
        "DISCLAIMER: This report is based on the data provided, site observations, and industry-standard calculations. "
        "Actual performance and costs may vary. All estimates should be verified with qualified contractors before proceeding. "
        "RetrofitIQ accepts no liability for decisions made based on this report. This document is confidential and intended "
        "solely for the use of the named recipient.")
    
    # Generate PDF bytes
    return pdf.output()

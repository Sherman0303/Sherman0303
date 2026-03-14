# Professional Client Report Generator
# Generates comprehensive PDF reports for clients

import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from fpdf import FPDF
import io
import base64


class RetrofitReportPDF(FPDF):
    """Custom PDF class for professional retrofit reports"""
    
    def __init__(self, company_name: str = "RetrofitIQ"):
        super().__init__()
        self.company_name = company_name
        self.set_auto_page_break(auto=True, margin=20)
        
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, self.company_name, ln=False)
        self.cell(0, 10, datetime.now().strftime('%d %B %Y'), ln=True, align='R')
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')
        
    def chapter_title(self, title: str, num: int = None):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(30, 60, 114)
        if num:
            self.cell(0, 10, f'{num}. {title}', ln=True)
        else:
            self.cell(0, 10, title, ln=True)
        self.set_draw_color(30, 60, 114)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)
        
    def section_title(self, title: str):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, title, ln=True)
        self.ln(2)
        
    def body_text(self, text: str):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, text)
        self.ln(3)
        
    def bullet_point(self, text: str, indent: int = 10):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 40)
        self.set_x(indent)
        self.cell(5, 6, '-', ln=False)  # Use dash instead of bullet
        self.multi_cell(0, 6, text)
        
    def key_value(self, key: str, value: str, bold_key: bool = True):
        self.set_font('Helvetica', 'B' if bold_key else '', 10)
        self.set_text_color(60, 60, 60)
        self.cell(60, 6, key + ':', ln=False)
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 40)
        self.cell(0, 6, str(value), ln=True)
        
    def risk_indicator(self, level: str):
        colors = {
            'critical': (220, 53, 69),
            'high': (255, 153, 0),
            'medium': (255, 193, 7),
            'low': (40, 167, 69)
        }
        color = colors.get(level.lower(), (150, 150, 150))
        self.set_fill_color(*color)
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 8)
        self.cell(25, 6, level.upper(), fill=True, align='C')
        self.set_text_color(40, 40, 40)
        
    def info_box(self, title: str, content: str, box_type: str = 'info'):
        colors = {
            'info': (230, 242, 255),
            'warning': (255, 243, 205),
            'success': (212, 237, 218),
            'danger': (248, 215, 218)
        }
        border_colors = {
            'info': (0, 123, 255),
            'warning': (255, 193, 7),
            'success': (40, 167, 69),
            'danger': (220, 53, 69)
        }
        
        bg = colors.get(box_type, colors['info'])
        border = border_colors.get(box_type, border_colors['info'])
        
        self.set_fill_color(*bg)
        self.set_draw_color(*border)
        self.set_line_width(0.5)
        
        y_start = self.get_y()
        self.rect(10, y_start, 190, 25, style='DF')
        
        self.set_xy(15, y_start + 3)
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(*border)
        self.cell(0, 6, title, ln=True)
        
        self.set_x(15)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(40, 40, 40)
        self.multi_cell(180, 5, content)
        
        self.set_y(y_start + 28)
        self.ln(3)


def generate_client_report(
    strategy: Dict[str, Any],
    building_data: Dict[str, Any],
    include_appendix: bool = True
) -> bytes:
    """
    Generate a professional PDF client report
    
    Args:
        strategy: Complete retrofit strategy from AI engine
        building_data: Building information
        include_appendix: Whether to include technical appendix
    
    Returns:
        PDF file as bytes
    """
    pdf = RetrofitReportPDF()
    pdf.alias_nb_pages()
    
    # =========================================================================
    # COVER PAGE
    # =========================================================================
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(30, 60, 114)
    pdf.ln(40)
    pdf.cell(0, 15, 'Retrofit Strategy Report', ln=True, align='C')
    
    pdf.set_font('Helvetica', '', 16)
    pdf.set_text_color(80, 80, 80)
    pdf.ln(10)
    building_name = building_data.get('name', strategy.get('building_reference', 'Building Assessment'))
    pdf.cell(0, 10, building_name, ln=True, align='C')
    
    pdf.ln(20)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(0, 8, f"Report Date: {datetime.now().strftime('%d %B %Y')}", ln=True, align='C')
    pdf.cell(0, 8, f"Prepared by: RetrofitIQ Analysis Platform", ln=True, align='C')
    
    # =========================================================================
    # EXECUTIVE SUMMARY
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Executive Summary', 1)
    
    exec_summary = strategy.get('executive_summary', {})
    if isinstance(exec_summary, dict):
        pdf.body_text(exec_summary.get('overview', 'No overview available.'))
        
        pdf.section_title('Key Findings')
        for finding in exec_summary.get('key_findings', []):
            pdf.bullet_point(finding)
        
        pdf.ln(5)
        pdf.section_title('Recommended Approach')
        pdf.body_text(exec_summary.get('recommended_approach', 'See detailed recommendations below.'))
        
        if exec_summary.get('expected_outcomes'):
            pdf.section_title('Expected Outcomes')
            pdf.body_text(exec_summary.get('expected_outcomes', ''))
    else:
        pdf.body_text(str(exec_summary))
    
    # =========================================================================
    # BUILDING DIAGNOSIS
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Building Diagnosis', 2)
    
    diagnosis = strategy.get('building_diagnosis', {})
    
    pdf.section_title('Current Condition')
    pdf.body_text(diagnosis.get('current_condition', 'Assessment based on provided data.'))
    
    pdf.ln(3)
    pdf.key_value('Performance Rating', diagnosis.get('performance_rating', 'See analysis'))
    
    pdf.ln(5)
    pdf.section_title('Main Heat Loss Sources')
    for source in diagnosis.get('main_heat_loss_sources', ['Walls', 'Roof', 'Windows', 'Floor']):
        pdf.bullet_point(source)
    
    pdf.ln(5)
    pdf.section_title('Critical Issues Identified')
    for defect in diagnosis.get('critical_defects', []):
        pdf.bullet_point(defect)
    
    # =========================================================================
    # RISKS IDENTIFIED
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Risks Identified', 3)
    
    risks = strategy.get('risks_identified', {})
    
    # Critical risks
    critical_risks = risks.get('critical_risks', [])
    if critical_risks:
        pdf.section_title('Critical Risks')
        pdf.info_box('Immediate Attention Required', 
                    'The following risks require immediate attention to prevent damage or safety issues.',
                    'danger')
        for risk in critical_risks:
            if isinstance(risk, dict):
                pdf.set_font('Helvetica', 'B', 10)
                pdf.cell(0, 6, f"- {risk.get('risk', 'Risk')}", ln=True)
                pdf.set_font('Helvetica', '', 9)
                if risk.get('cause'):
                    pdf.set_x(15)
                    pdf.cell(0, 5, f"Cause: {risk.get('cause')}", ln=True)
                if risk.get('consequence'):
                    pdf.set_x(15)
                    pdf.cell(0, 5, f"If not addressed: {risk.get('consequence')}", ln=True)
                pdf.ln(2)
            else:
                pdf.bullet_point(str(risk))
    
    # High risks
    high_risks = risks.get('high_risks', [])
    if high_risks:
        pdf.ln(5)
        pdf.section_title('High Priority Risks')
        for risk in high_risks:
            if isinstance(risk, dict):
                pdf.bullet_point(f"{risk.get('risk', 'Risk')}: {risk.get('cause', '')}")
            else:
                pdf.bullet_point(str(risk))
    
    # =========================================================================
    # RECOMMENDED STRATEGY
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Recommended Retrofit Strategy', 4)
    
    rec_strategy = strategy.get('recommended_strategy', {})
    
    pdf.section_title('Strategic Approach')
    pdf.body_text(rec_strategy.get('approach', 'Fabric-first deep retrofit approach recommended.'))
    
    # Target performance
    targets = rec_strategy.get('target_performance', {})
    pdf.ln(5)
    pdf.section_title('Target Performance')
    pdf.key_value('Target EPC Rating', targets.get('target_epc', 'B'))
    pdf.key_value('Target Airtightness', f"{targets.get('target_airtightness', '3.0')} ACH @ 50Pa")
    pdf.key_value('Target Energy Reduction', targets.get('target_energy_reduction', '60%'))
    
    # U-value targets
    u_targets = targets.get('target_u_values', {})
    if u_targets:
        pdf.ln(3)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(0, 6, 'Target U-Values (W/m²K):', ln=True)
        pdf.set_font('Helvetica', '', 10)
        for element, value in u_targets.items():
            pdf.set_x(15)
            pdf.cell(0, 5, f"- {element.title()}: {value} W/m2K", ln=True)
    
    # Key measures
    pdf.ln(5)
    pdf.section_title('Key Retrofit Measures')
    for measure in rec_strategy.get('key_measures', []):
        if isinstance(measure, dict):
            pdf.set_font('Helvetica', 'B', 10)
            priority = measure.get('priority', 'medium')
            pdf.cell(140, 6, f"- {measure.get('measure', 'Measure')}", ln=False)
            pdf.risk_indicator(priority)
            pdf.ln()
            pdf.set_font('Helvetica', '', 9)
            if measure.get('specification'):
                pdf.set_x(15)
                pdf.cell(0, 5, f"Specification: {measure.get('specification')}", ln=True)
            if measure.get('rationale'):
                pdf.set_x(15)
                pdf.multi_cell(180, 5, f"Rationale: {measure.get('rationale')}")
            if measure.get('expected_impact'):
                pdf.set_x(15)
                pdf.cell(0, 5, f"Expected Impact: {measure.get('expected_impact')}", ln=True)
            pdf.ln(2)
        else:
            pdf.bullet_point(str(measure))
    
    # =========================================================================
    # RETROFIT SEQUENCE
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Recommended Order of Works', 5)
    
    sequence = strategy.get('retrofit_sequence', {})
    
    pdf.info_box('Critical Sequencing Information',
                'Following the correct order of works is essential to prevent moisture problems and ensure optimal performance.',
                'warning')
    
    pdf.section_title('Sequencing Rules')
    for rule in sequence.get('critical_sequencing_rules', []):
        pdf.bullet_point(rule)
    
    pdf.ln(5)
    pdf.section_title('Work Phases')
    for phase in sequence.get('phase_order', []):
        if isinstance(phase, dict):
            pdf.set_font('Helvetica', 'B', 11)
            pdf.set_fill_color(240, 240, 240)
            pdf.cell(0, 8, f"Phase {phase.get('phase', '')}: {phase.get('name', '')}", fill=True, ln=True)
            pdf.set_font('Helvetica', '', 10)
            pdf.cell(60, 6, 'Duration:', ln=False)
            pdf.cell(0, 6, phase.get('duration', 'TBD'), ln=True)
            pdf.set_font('Helvetica', '', 9)
            for work in phase.get('works', []):
                pdf.set_x(15)
                pdf.cell(0, 5, f"- {work}", ln=True)
            pdf.ln(3)
    
    # Warnings
    warnings = sequence.get('sequencing_warnings', [])
    if warnings:
        pdf.ln(3)
        pdf.section_title('Important Warnings')
        for warning in warnings:
            pdf.info_box('Warning', warning, 'danger')
    
    # =========================================================================
    # COST ANALYSIS
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Cost Estimates', 6)
    
    costs = strategy.get('cost_analysis', {})
    
    pdf.section_title('Total Investment')
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(30, 60, 114)
    pdf.cell(0, 10, costs.get('estimated_total', 'Contact for quote'), ln=True, align='C')
    pdf.set_text_color(40, 40, 40)
    
    pdf.ln(5)
    pdf.section_title('Cost Breakdown')
    breakdown = costs.get('cost_breakdown', {})
    for item, cost in breakdown.items():
        pdf.key_value(item.replace('_', ' ').title(), str(cost))
    
    if costs.get('cost_per_m2'):
        pdf.ln(3)
        pdf.key_value('Cost per m²', costs.get('cost_per_m2'))
    
    # =========================================================================
    # ENERGY SAVINGS
    # =========================================================================
    pdf.ln(10)
    pdf.chapter_title('Projected Energy Savings', 7)
    
    savings = strategy.get('energy_savings', {})
    
    pdf.info_box('Projected Annual Savings',
                f"Energy: {savings.get('estimated_annual_savings_kwh', 'N/A')} kWh | "
                f"Cost: {savings.get('estimated_annual_savings_cost', 'N/A')} | "
                f"CO2: {savings.get('estimated_co2_reduction_kg', 'N/A')} kg",
                'success')
    
    pdf.ln(5)
    pdf.key_value('Estimated Payback Period', f"{savings.get('payback_period_years', 'N/A')} years")
    if savings.get('lifetime_savings'):
        pdf.key_value('Lifetime Savings', savings.get('lifetime_savings'))
    
    # =========================================================================
    # POST-RETROFIT CONSIDERATIONS
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Post-Retrofit Considerations', 8)
    
    post_risks = strategy.get('post_retrofit_risks', {})
    
    # Moisture risks
    moisture = post_risks.get('moisture_risks', {})
    if moisture:
        pdf.section_title('Moisture Management')
        pdf.key_value('Risk Level', moisture.get('risk_level', 'Unknown'))
        if moisture.get('mitigation'):
            pdf.body_text(f"Mitigation: {moisture.get('mitigation')}")
        if moisture.get('monitoring'):
            pdf.body_text(f"Monitoring: {moisture.get('monitoring')}")
    
    # Comfort improvements
    comfort = strategy.get('comfort_improvements', {})
    if comfort:
        pdf.ln(5)
        pdf.section_title('Expected Comfort Improvements')
        for aspect, improvement in comfort.items():
            if improvement:
                pdf.key_value(aspect.replace('_', ' ').title(), improvement)
    
    # =========================================================================
    # NEXT STEPS
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Recommended Next Steps', 9)
    
    next_steps = strategy.get('next_steps', [])
    if next_steps:
        for i, step in enumerate(next_steps, 1):
            if isinstance(step, dict):
                pdf.set_font('Helvetica', 'B', 11)
                pdf.cell(0, 8, f"Step {i}: {step.get('action', 'Action')}", ln=True)
                pdf.set_font('Helvetica', '', 10)
                if step.get('timeline'):
                    pdf.set_x(15)
                    pdf.cell(0, 5, f"Timeline: {step.get('timeline')}", ln=True)
                if step.get('responsible'):
                    pdf.set_x(15)
                    pdf.cell(0, 5, f"Responsible: {step.get('responsible')}", ln=True)
                pdf.ln(3)
            else:
                pdf.bullet_point(f"Step {i}: {step}")
    else:
        pdf.bullet_point("Commission detailed building survey")
        pdf.bullet_point("Conduct baseline airtightness test")
        pdf.bullet_point("Obtain quotes from certified installers")
        pdf.bullet_point("Apply for available grants and funding")
        pdf.bullet_point("Develop detailed work specification")
    
    # =========================================================================
    # APPENDIX (if included)
    # =========================================================================
    if include_appendix:
        appendix = strategy.get('appendix', {})
        if appendix:
            pdf.add_page()
            pdf.chapter_title('Technical Appendix', 10)
            
            if appendix.get('assumptions'):
                pdf.section_title('Key Assumptions')
                for assumption in appendix.get('assumptions', []):
                    pdf.bullet_point(assumption)
            
            if appendix.get('data_gaps'):
                pdf.ln(5)
                pdf.section_title('Data Gaps')
                for gap in appendix.get('data_gaps', []):
                    pdf.bullet_point(gap)
            
            if appendix.get('references'):
                pdf.ln(5)
                pdf.section_title('Technical References')
                for ref in appendix.get('references', []):
                    pdf.bullet_point(ref)
    
    # =========================================================================
    # DISCLAIMER
    # =========================================================================
    pdf.add_page()
    pdf.chapter_title('Disclaimer')
    pdf.set_font('Helvetica', '', 9)
    pdf.multi_cell(0, 5, """
This report has been prepared based on the information provided and standard building physics calculations. 
The recommendations are intended as guidance and should be validated by qualified professionals before implementation.

Actual costs, savings, and performance may vary based on:
- Actual building condition discovered during works
- Material costs at time of installation
- Quality of installation
- Occupant behavior
- Weather conditions

This report does not constitute a structural survey, and any structural concerns should be assessed by a 
qualified structural engineer. Building regulations approval may be required for certain works.

Generated by RetrofitIQ - Building Retrofit Intelligence Platform
    """)
    
    # Generate PDF bytes
    pdf_bytes = pdf.output()
    return bytes(pdf_bytes)


def generate_report_base64(strategy: Dict, building_data: Dict) -> str:
    """Generate report and return as base64 string"""
    pdf_bytes = generate_client_report(strategy, building_data)
    return base64.b64encode(pdf_bytes).decode('utf-8')

# Professional Client Report Generator for RetrofitIQ
# Generates comprehensive PDF reports for building assessments

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fpdf import FPDF
import os
import tempfile

class RetrofitReport(FPDF):
    """Custom PDF class for retrofit reports"""
    
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
    
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'RetrofitIQ Building Performance Report', 0, 1, 'R')
        self.line(10, 18, 200, 18)
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', '', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', 0, 0, 'C')
    
    def section_title(self, title: str):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(0, 100, 150)
        self.cell(0, 10, title, 0, 1, 'L')
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)
    
    def subsection_title(self, title: str):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, title, 0, 1, 'L')
    
    def body_text(self, text: str):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, text)
        self.ln(2)
    
    def key_value_row(self, key: str, value: str, bold_value: bool = False):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(80, 80, 80)
        self.cell(60, 7, key, 0, 0, 'L')
        self.set_font('Helvetica', 'B' if bold_value else '', 10)
        self.set_text_color(0, 0, 0)
        self.cell(0, 7, str(value), 0, 1, 'L')
    
    def rating_box(self, label: str, rating: str, color: tuple):
        self.set_fill_color(*color)
        self.set_font('Helvetica', 'B', 12)
        x = self.get_x()
        y = self.get_y()
        self.rect(x, y, 40, 20, 'F')
        self.set_xy(x, y + 5)
        self.set_text_color(255, 255, 255)
        self.cell(40, 10, rating, 0, 0, 'C')
        self.set_xy(x + 45, y + 5)
        self.set_text_color(0, 0, 0)
        self.set_font('Helvetica', '', 10)
        self.cell(0, 10, label, 0, 1, 'L')
        self.ln(5)


def get_performance_rating(energy_kwh_m2: float) -> tuple:
    """Get EPC-style rating and color"""
    if energy_kwh_m2 <= 50:
        return "A", (0, 150, 0)
    elif energy_kwh_m2 <= 75:
        return "B", (100, 180, 0)
    elif energy_kwh_m2 <= 100:
        return "C", (180, 200, 0)
    elif energy_kwh_m2 <= 135:
        return "D", (255, 200, 0)
    elif energy_kwh_m2 <= 175:
        return "E", (255, 150, 0)
    elif energy_kwh_m2 <= 225:
        return "F", (255, 100, 0)
    else:
        return "G", (255, 0, 0)


def generate_client_report(
    building_data: Dict[str, Any],
    analysis_results: Dict[str, Any],
    retrofit_recommendations: List[Dict[str, Any]],
    cost_estimates: Dict[str, Any] = None,
    client_info: Dict[str, Any] = None,
    consultant_info: Dict[str, Any] = None
) -> str:
    """
    Generate a professional PDF report for clients.
    
    Returns the path to the generated PDF file.
    """
    
    pdf = RetrofitReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # ===== COVER PAGE =====
    pdf.set_font('Helvetica', 'B', 24)
    pdf.set_text_color(0, 80, 130)
    pdf.ln(30)
    pdf.cell(0, 15, 'Building Performance', 0, 1, 'C')
    pdf.cell(0, 15, 'Assessment Report', 0, 1, 'C')
    
    pdf.ln(20)
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(50, 50, 50)
    
    address = building_data.get("address", "Address not specified")
    pdf.cell(0, 10, address, 0, 1, 'C')
    
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 12)
    report_date = datetime.now().strftime("%d %B %Y")
    pdf.cell(0, 10, f'Report Date: {report_date}', 0, 1, 'C')
    
    if client_info:
        pdf.ln(20)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 7, f"Prepared for: {client_info.get('name', '')}", 0, 1, 'C')
    
    if consultant_info:
        pdf.ln(5)
        pdf.cell(0, 7, f"Prepared by: {consultant_info.get('name', '')}", 0, 1, 'C')
        pdf.cell(0, 7, consultant_info.get('company', ''), 0, 1, 'C')
    
    # ===== EXECUTIVE SUMMARY =====
    pdf.add_page()
    pdf.section_title('Executive Summary')
    
    # Current performance rating
    current_energy = analysis_results.get("energy_intensity_kwh_m2", 150)
    current_rating, current_color = get_performance_rating(current_energy)
    
    pdf.subsection_title('Current Performance')
    pdf.rating_box('Current Rating', current_rating, current_color)
    pdf.body_text(f"The building currently uses approximately {current_energy:.0f} kWh/m² per year, "
                  f"placing it in energy rating band {current_rating}.")
    
    # After retrofit
    if retrofit_recommendations:
        potential_saving = sum(r.get("energy_saving_percent", 0) for r in retrofit_recommendations[:5]) / 100
        potential_saving = min(potential_saving, 0.8)  # Cap at 80%
        future_energy = current_energy * (1 - potential_saving)
        future_rating, future_color = get_performance_rating(future_energy)
        
        pdf.ln(5)
        pdf.subsection_title('Potential After Retrofit')
        pdf.rating_box('Potential Rating', future_rating, future_color)
        pdf.body_text(f"With recommended improvements, the building could achieve approximately "
                     f"{future_energy:.0f} kWh/m² per year (rating {future_rating}), "
                     f"representing a {potential_saving*100:.0f}% improvement.")
    
    # Key findings
    pdf.ln(5)
    pdf.subsection_title('Key Findings')
    
    issues = analysis_results.get("issues", [])
    if issues:
        for issue in issues[:5]:
            pdf.body_text(f"• {issue}")
    else:
        pdf.body_text("• Building envelope shows typical heat loss patterns for its age and construction type")
        pdf.body_text("• Opportunities exist for significant energy efficiency improvements")
    
    # ===== BUILDING DESCRIPTION =====
    pdf.add_page()
    pdf.section_title('Building Description')
    
    pdf.key_value_row('Address:', building_data.get("address", "Not specified"))
    pdf.key_value_row('Building Type:', building_data.get("building_type", "Residential"))
    pdf.key_value_row('Year Built:', str(building_data.get("year_built", "Unknown")))
    pdf.key_value_row('Floor Area:', f'{building_data.get("floor_area_m2", 100):.0f} m²')
    pdf.key_value_row('Number of Floors:', str(building_data.get("num_floors", 2)))
    
    pdf.ln(5)
    pdf.subsection_title('Construction Details')
    
    envelope = analysis_results.get("envelope", {})
    pdf.key_value_row('Wall Construction:', building_data.get("wall_type", "Unknown"))
    pdf.key_value_row('Wall U-value:', f'{envelope.get("u_wall", 1.5):.2f} W/m²K')
    pdf.key_value_row('Roof U-value:', f'{envelope.get("u_roof", 0.5):.2f} W/m²K')
    pdf.key_value_row('Window U-value:', f'{envelope.get("u_window", 2.0):.2f} W/m²K')
    pdf.key_value_row('Glazing Type:', building_data.get("window_type", "Double glazed"))
    
    # ===== HEAT LOSS ANALYSIS =====
    pdf.add_page()
    pdf.section_title('Heat Loss Analysis')
    
    heat_loss = analysis_results.get("heat_loss", {})
    total_loss = heat_loss.get("total_fabric_loss_w", 5000)
    
    pdf.body_text(f"The design heat loss for this building is calculated at approximately {total_loss:.0f} W "
                 f"at design winter conditions. This is the rate at which heat escapes from the building "
                 f"and determines the heating system capacity required.")
    
    pdf.ln(5)
    pdf.subsection_title('Heat Loss Breakdown')
    
    pdf.key_value_row('Walls:', f'{heat_loss.get("wall_loss_w", 2000):.0f} W', True)
    pdf.key_value_row('Roof:', f'{heat_loss.get("roof_loss_w", 1000):.0f} W', True)
    pdf.key_value_row('Floor:', f'{heat_loss.get("floor_loss_w", 500):.0f} W', True)
    pdf.key_value_row('Windows:', f'{heat_loss.get("window_loss_w", 1500):.0f} W', True)
    pdf.key_value_row('Ventilation:', f'{heat_loss.get("ventilation_loss_w", 1000):.0f} W', True)
    pdf.ln(3)
    pdf.key_value_row('TOTAL:', f'{total_loss:.0f} W', True)
    
    # ===== CONDENSATION RISK =====
    pdf.ln(10)
    pdf.subsection_title('Condensation Risk Assessment')
    
    condensation = analysis_results.get("condensation_risk", {})
    risk_level = condensation.get("risk_level", "moderate")
    
    if risk_level == "low":
        pdf.body_text("The building shows LOW condensation risk under normal occupancy conditions. "
                     "Current thermal performance is adequate to prevent surface condensation in most areas.")
    elif risk_level == "moderate":
        pdf.body_text("The building shows MODERATE condensation risk. Some thermal bridges and cold surfaces "
                     "may experience condensation during cold weather, particularly in areas with high humidity.")
    else:
        pdf.body_text("The building shows HIGH condensation risk. Thermal bridges and inadequate insulation "
                     "create cold surfaces prone to condensation. Urgent improvements recommended.")
    
    # ===== RETROFIT RECOMMENDATIONS =====
    pdf.add_page()
    pdf.section_title('Retrofit Recommendations')
    
    pdf.body_text("Based on the building assessment, the following improvements are recommended "
                 "to improve energy efficiency, comfort and building health:")
    pdf.ln(5)
    
    for i, rec in enumerate(retrofit_recommendations[:6], 1):
        pdf.subsection_title(f'{i}. {rec.get("name", "Improvement")}')
        pdf.body_text(rec.get("description", ""))
        
        if rec.get("energy_saving_percent"):
            pdf.key_value_row('Energy Saving:', f'{rec.get("energy_saving_percent"):.0f}%')
        if rec.get("cost_estimate"):
            pdf.key_value_row('Estimated Cost:', f'€{rec.get("cost_estimate"):,.0f}')
        if rec.get("payback_years"):
            pdf.key_value_row('Payback Period:', f'{rec.get("payback_years"):.1f} years')
        
        pdf.ln(3)
    
    # ===== COST SUMMARY =====
    if cost_estimates:
        pdf.add_page()
        pdf.section_title('Investment Summary')
        
        pdf.key_value_row('Total Investment:', f'€{cost_estimates.get("total_investment", 0):,.0f}', True)
        pdf.key_value_row('Annual Energy Saving:', f'€{cost_estimates.get("annual_saving", 0):,.0f}/year', True)
        pdf.key_value_row('Simple Payback:', f'{cost_estimates.get("payback_years", 0):.1f} years', True)
        
        pdf.ln(10)
        pdf.subsection_title('Environmental Impact')
        pdf.key_value_row('Annual CO₂ Reduction:', f'{cost_estimates.get("co2_saving_kg", 0):,.0f} kg/year')
        pdf.key_value_row('25-Year CO₂ Saving:', f'{cost_estimates.get("co2_saving_kg", 0) * 25 / 1000:.1f} tonnes')
    
    # ===== NEXT STEPS =====
    pdf.add_page()
    pdf.section_title('Recommended Next Steps')
    
    steps = [
        "1. Review this report and prioritize improvements based on budget and goals",
        "2. Obtain detailed quotes from qualified contractors for selected measures",
        "3. Check eligibility for government grants and incentives",
        "4. Consider a phased approach if full retrofit is not immediately feasible",
        "5. Ensure proper ventilation strategy is included with airtightness improvements",
        "6. Request completion certificates and updated energy ratings after works"
    ]
    
    for step in steps:
        pdf.body_text(step)
        pdf.ln(2)
    
    # ===== DISCLAIMER =====
    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 5, 
        "Disclaimer: This report is based on visual inspection and available information. "
        "Actual performance may vary. Cost estimates are indicative and should be confirmed "
        "with contractor quotes. Energy savings projections are estimates based on typical "
        "building physics calculations and may vary based on occupant behavior and weather conditions. "
        "This report is generated by RetrofitIQ building performance analysis software.")
    
    # Save PDF
    output_dir = tempfile.gettempdir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"retrofit_report_{timestamp}.pdf"
    filepath = os.path.join(output_dir, filename)
    
    pdf.output(filepath)
    
    return filepath


def generate_quick_summary_report(
    building_data: Dict[str, Any],
    analysis_results: Dict[str, Any]
) -> str:
    """Generate a quick 1-2 page summary report"""
    
    pdf = RetrofitReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Title
    pdf.set_font('Helvetica', 'B', 18)
    pdf.set_text_color(0, 80, 130)
    pdf.cell(0, 15, 'Quick Building Assessment Summary', 0, 1, 'C')
    pdf.ln(5)
    
    # Building info
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 7, f'Address: {building_data.get("address", "Not specified")}', 0, 1, 'L')
    pdf.cell(0, 7, f'Date: {datetime.now().strftime("%d %B %Y")}', 0, 1, 'L')
    pdf.ln(5)
    
    # Performance rating
    current_energy = analysis_results.get("energy_intensity_kwh_m2", 150)
    current_rating, current_color = get_performance_rating(current_energy)
    pdf.rating_box('Performance Rating', current_rating, current_color)
    
    # Key metrics
    pdf.subsection_title('Key Metrics')
    pdf.key_value_row('Energy Use:', f'{current_energy:.0f} kWh/m²/year')
    pdf.key_value_row('Heat Loss:', f'{analysis_results.get("heat_loss", {}).get("total_fabric_loss_w", 5000):.0f} W')
    pdf.key_value_row('Estimated Annual Cost:', f'€{current_energy * building_data.get("floor_area_m2", 100) * 0.15:.0f}')
    
    # Quick recommendations
    pdf.ln(5)
    pdf.subsection_title('Priority Improvements')
    recommendations = analysis_results.get("recommendations", [
        "Improve loft insulation to 300mm+",
        "Upgrade to double or triple glazing",
        "Address thermal bridges at junctions",
        "Improve airtightness with controlled ventilation"
    ])
    
    for rec in recommendations[:4]:
        pdf.body_text(f"• {rec}")
    
    # Save
    output_dir = tempfile.gettempdir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"quick_summary_{timestamp}.pdf"
    filepath = os.path.join(output_dir, filename)
    
    pdf.output(filepath)
    
    return filepath

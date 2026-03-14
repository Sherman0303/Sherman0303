# Professional PDF Report Generator for RetrofitIQ
# Generates comprehensive retrofit analysis reports for clients

from fpdf import FPDF
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
import io
import base64


class RetrofitReportPDF(FPDF):
    """Custom PDF class for RetrofitIQ reports"""
    
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        
    def header(self):
        # Logo placeholder
        self.set_font('Helvetica', 'B', 16)
        self.set_text_color(41, 98, 255)  # Primary blue
        self.cell(0, 10, 'RetrofitIQ', align='L')
        self.set_font('Helvetica', '', 9)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'Retrofit Intelligence Platform', align='R')
        self.ln(15)
        # Line under header
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}} | Generated {datetime.now().strftime("%d %b %Y")} | RetrofitIQ', align='C')
        
    def section_title(self, title: str):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(30, 30, 30)
        self.ln(5)
        self.cell(0, 10, title, ln=True)
        self.set_draw_color(41, 98, 255)
        self.line(10, self.get_y(), 60, self.get_y())
        self.ln(3)
        
    def subsection_title(self, title: str):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(60, 60, 60)
        self.ln(3)
        self.cell(0, 8, title, ln=True)
        
    def body_text(self, text: str):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 6, text)
        
    def key_value_row(self, key: str, value: str, highlight: bool = False):
        self.set_font('Helvetica', '', 10)
        if highlight:
            self.set_fill_color(240, 245, 255)
            self.set_text_color(41, 98, 255)
        else:
            self.set_fill_color(250, 250, 250)
            self.set_text_color(50, 50, 50)
        self.cell(70, 8, key, border=0, fill=True)
        self.set_font('Helvetica', 'B', 10)
        self.cell(0, 8, str(value), border=0, fill=True, ln=True)
        
    def table_header(self, columns: List[str], widths: List[int]):
        self.set_font('Helvetica', 'B', 9)
        self.set_fill_color(41, 98, 255)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(columns):
            self.cell(widths[i], 8, col, border=1, fill=True, align='C')
        self.ln()
        
    def table_row(self, values: List[str], widths: List[int], alternate: bool = False):
        self.set_font('Helvetica', '', 9)
        self.set_text_color(50, 50, 50)
        if alternate:
            self.set_fill_color(248, 248, 248)
        else:
            self.set_fill_color(255, 255, 255)
        for i, val in enumerate(values):
            self.cell(widths[i], 7, str(val)[:30], border=1, fill=True, align='L' if i == 0 else 'C')
        self.ln()
        
    def metric_box(self, label: str, value: str, unit: str = '', color: tuple = (41, 98, 255)):
        self.set_fill_color(*color)
        self.set_draw_color(*color)
        box_width = 45
        self.rect(self.get_x(), self.get_y(), box_width, 20, 'F')
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 14)
        self.set_xy(self.get_x() + 2, self.get_y() + 2)
        self.cell(box_width - 4, 8, f"{value}{unit}", align='C')
        self.set_font('Helvetica', '', 8)
        self.set_xy(self.get_x() - box_width + 2, self.get_y() + 8)
        self.cell(box_width - 4, 6, label, align='C')
        self.set_xy(self.get_x() + box_width + 3, self.get_y() - 10)


def generate_retrofit_report(
    building_data: Dict[str, Any],
    calibration_results: Dict[str, Any] = None,
    heat_loss_data: Dict[str, Any] = None,
    retrofit_strategy: Dict[str, Any] = None,
    scenario_comparison: List[Dict[str, Any]] = None,
    materials_list: List[Dict[str, Any]] = None,
    cost_estimate: Dict[str, Any] = None,
    client_info: Dict[str, Any] = None
) -> bytes:
    """
    Generate a comprehensive PDF report for a retrofit project.
    Returns PDF as bytes.
    """
    
    pdf = RetrofitReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # ==========================================================================
    # COVER PAGE
    # ==========================================================================
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(30, 30, 30)
    pdf.ln(30)
    pdf.cell(0, 15, 'RETROFIT ANALYSIS REPORT', align='C', ln=True)
    
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(100, 100, 100)
    pdf.ln(5)
    
    # Building name/address
    building_name = building_data.get('name', 'Building Analysis')
    address = building_data.get('address', '')
    pdf.cell(0, 8, building_name, align='C', ln=True)
    if address:
        pdf.cell(0, 8, address, align='C', ln=True)
    
    pdf.ln(20)
    
    # Key metrics boxes
    pdf.set_x(30)
    
    # EPC Rating
    epc = calibration_results.get('epc_rating', 'D') if calibration_results else 'D'
    epc_colors = {
        'A': (0, 166, 82), 'B': (25, 176, 92), 'C': (140, 198, 63),
        'D': (255, 200, 0), 'E': (247, 148, 30), 'F': (237, 28, 36), 'G': (128, 0, 0)
    }
    pdf.metric_box('Current EPC', epc, '', epc_colors.get(epc, (200, 200, 200)))
    
    # Energy intensity
    energy = heat_loss_data.get('energy_intensity_kwh_m2', 180) if heat_loss_data else 180
    pdf.metric_box('Energy Use', str(int(energy)), ' kWh/m²', (255, 140, 0))
    
    # Airtightness
    ach50 = building_data.get('airtightness_ach50', 10)
    pdf.metric_box('Airtightness', str(round(ach50, 1)), ' ACH50', (100, 100, 200))
    
    pdf.ln(30)
    
    # Report date and preparer
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Report Date: {datetime.now().strftime('%d %B %Y')}", align='C', ln=True)
    if client_info:
        pdf.cell(0, 6, f"Prepared for: {client_info.get('name', 'Client')}", align='C', ln=True)
    
    # ==========================================================================
    # EXECUTIVE SUMMARY
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('EXECUTIVE SUMMARY')
    
    # Building overview
    pdf.subsection_title('Building Overview')
    
    floor_area = building_data.get('total_floor_area_m2', 100)
    year_built = building_data.get('year_built', 1970)
    building_form = building_data.get('building_form', 'semi_detached').replace('_', ' ').title()
    
    pdf.key_value_row('Floor Area', f"{floor_area} m²")
    pdf.key_value_row('Year Built', str(year_built))
    pdf.key_value_row('Building Type', building_form)
    pdf.key_value_row('Current EPC Rating', epc, highlight=True)
    
    if calibration_results:
        confidence = calibration_results.get('calibration_summary', {}).get('confidence_percent', 50)
        quality = calibration_results.get('calibration_summary', {}).get('quality', 'medium')
        pdf.key_value_row('Calibration Quality', f"{quality.title()} ({confidence}% confidence)")
    
    # Key findings
    pdf.ln(5)
    pdf.subsection_title('Key Findings')
    
    findings = []
    if ach50 > 10:
        findings.append(f"• High air leakage (ACH50: {ach50}) - significant heat loss through infiltration")
    elif ach50 > 5:
        findings.append(f"• Moderate air leakage (ACH50: {ach50}) - airtightness improvements recommended")
    
    if heat_loss_data:
        wall_loss = heat_loss_data.get('heat_loss_breakdown', {}).get('walls_percent', 30)
        if wall_loss > 35:
            findings.append(f"• Walls account for {wall_loss}% of heat loss - insulation priority")
        
        roof_loss = heat_loss_data.get('heat_loss_breakdown', {}).get('roof_percent', 20)
        if roof_loss > 25:
            findings.append(f"• Roof heat loss is significant ({roof_loss}%) - loft insulation recommended")
    
    if not findings:
        findings.append("• Building performs reasonably well for its age")
        findings.append("• Cost-effective improvements available")
    
    for finding in findings:
        pdf.body_text(finding)
    
    # Recommended action
    pdf.ln(5)
    pdf.subsection_title('Recommended Approach')
    
    if retrofit_strategy:
        strategy_name = retrofit_strategy.get('recommended', {}).get('name', 'Standard Retrofit')
        savings = retrofit_strategy.get('recommended', {}).get('energy_saving_percent', 40)
        pdf.body_text(f"Recommended strategy: {strategy_name}")
        pdf.body_text(f"Expected energy reduction: {savings}%")
    else:
        pdf.body_text("A phased retrofit approach is recommended, starting with fabric improvements.")
    
    # ==========================================================================
    # CALIBRATED BUILDING ANALYSIS
    # ==========================================================================
    if calibration_results:
        pdf.add_page()
        pdf.section_title('CALIBRATED BUILDING ANALYSIS')
        
        pdf.body_text("This analysis uses real measurement data to create a calibrated 'digital twin' of the building, providing more accurate retrofit recommendations than estimates based on building age alone.")
        pdf.ln(5)
        
        # U-values
        pdf.subsection_title('Calibrated U-Values')
        
        u_values = calibration_results.get('calibrated_u_values', {})
        pdf.key_value_row('Wall U-value', f"{u_values.get('wall', 1.5)} W/m²K")
        pdf.key_value_row('Roof U-value', f"{u_values.get('roof', 0.4)} W/m²K")
        pdf.key_value_row('Floor U-value', f"{u_values.get('floor', 0.8)} W/m²K")
        pdf.key_value_row('Window U-value', f"{u_values.get('window', 2.8)} W/m²K")
        
        # Infiltration
        pdf.ln(3)
        pdf.subsection_title('Infiltration Analysis')
        
        infiltration = calibration_results.get('infiltration_analysis', {})
        pdf.key_value_row('Measured ACH50', f"{infiltration.get('ach50', 10)}")
        pdf.key_value_row('Infiltration Rate', f"{infiltration.get('infiltration_rate_ach', 0.5)} ACH")
        pdf.key_value_row('Air Leakage Index', f"{infiltration.get('air_permeability_m3_m2h', 10)} m³/m²h")
        pdf.key_value_row('Airtightness Rating', infiltration.get('rating', 'Average'))
        
        # Risk assessment
        risk = calibration_results.get('condensation_risk', {})
        if risk:
            pdf.ln(3)
            pdf.subsection_title('Condensation & Mould Risk')
            pdf.key_value_row('Condensation Risk', risk.get('risk_level', 'Medium').title())
            pdf.key_value_row('Dew Point', f"{risk.get('dew_point_celsius', 12)}°C")
    
    # ==========================================================================
    # HEAT LOSS BREAKDOWN
    # ==========================================================================
    if heat_loss_data:
        pdf.add_page()
        pdf.section_title('HEAT LOSS BREAKDOWN')
        
        pdf.body_text("Analysis of where heat is being lost from the building, identifying priority areas for improvement.")
        pdf.ln(5)
        
        breakdown = heat_loss_data.get('heat_loss_breakdown', {})
        total = heat_loss_data.get('total_heat_loss_kw', 5)
        
        # Heat loss table
        columns = ['Element', 'Heat Loss (W)', '% of Total', 'Priority']
        widths = [50, 40, 35, 40]
        pdf.table_header(columns, widths)
        
        elements = [
            ('Walls', breakdown.get('walls_w', 1500), breakdown.get('walls_percent', 30)),
            ('Roof', breakdown.get('roof_w', 800), breakdown.get('roof_percent', 16)),
            ('Floor', breakdown.get('floor_w', 600), breakdown.get('floor_percent', 12)),
            ('Windows', breakdown.get('windows_w', 1000), breakdown.get('windows_percent', 20)),
            ('Infiltration', breakdown.get('infiltration_w', 1100), breakdown.get('infiltration_percent', 22)),
        ]
        
        for i, (name, watts, pct) in enumerate(elements):
            priority = 'High' if pct > 25 else 'Medium' if pct > 15 else 'Low'
            pdf.table_row([name, str(int(watts)), f"{pct}%", priority], widths, i % 2 == 1)
        
        pdf.ln(5)
        pdf.key_value_row('Total Heat Loss', f"{total:.1f} kW", highlight=True)
        pdf.key_value_row('Annual Energy Demand', f"{heat_loss_data.get('annual_energy_kwh', 15000):,.0f} kWh")
        pdf.key_value_row('Energy Intensity', f"{heat_loss_data.get('energy_intensity_kwh_m2', 150)} kWh/m²/year")
    
    # ==========================================================================
    # RETROFIT STRATEGY
    # ==========================================================================
    if retrofit_strategy:
        pdf.add_page()
        pdf.section_title('RECOMMENDED RETROFIT STRATEGY')
        
        recommended = retrofit_strategy.get('recommended', {})
        pdf.subsection_title(recommended.get('name', 'Retrofit Package'))
        pdf.body_text(recommended.get('description', ''))
        pdf.ln(3)
        
        # Key metrics
        pdf.key_value_row('Total Investment', f"£{recommended.get('total_investment', 0):,.0f}")
        pdf.key_value_row('Annual Energy Saving', f"{recommended.get('energy_saving_percent', 0)}%")
        pdf.key_value_row('Annual Cost Saving', f"£{recommended.get('annual_cost_saving', 0):,.0f}")
        pdf.key_value_row('Simple Payback', f"{recommended.get('payback_years', 0)} years", highlight=True)
        pdf.key_value_row('NPV (20 years)', f"£{recommended.get('npv_20_years', 0):,.0f}")
        pdf.key_value_row('Post-Retrofit EPC', recommended.get('post_retrofit_epc', 'C'))
        pdf.key_value_row('Carbon Reduction', f"{recommended.get('carbon_reduction_percent', 0)}%")
        
        # Included measures
        pdf.ln(5)
        pdf.subsection_title('Included Measures')
        
        measures = recommended.get('measures', [])
        for measure in measures:
            measure_name = measure.replace('_', ' ').title() if isinstance(measure, str) else measure.get('name', '')
            pdf.body_text(f"• {measure_name}")
    
    # ==========================================================================
    # SCENARIO COMPARISON
    # ==========================================================================
    if scenario_comparison and len(scenario_comparison) > 1:
        pdf.add_page()
        pdf.section_title('SCENARIO COMPARISON')
        
        pdf.body_text("Comparison of different retrofit approaches to help identify the best option for your needs and budget.")
        pdf.ln(5)
        
        # Comparison table
        columns = ['Scenario', 'Investment', 'Saving/yr', 'Payback', 'EPC', 'Risk']
        widths = [45, 30, 30, 25, 20, 25]
        pdf.table_header(columns, widths)
        
        for i, scenario in enumerate(scenario_comparison[:5]):
            values = [
                scenario.get('name', 'Scenario')[:20],
                f"£{scenario.get('total_investment', 0):,.0f}",
                f"£{scenario.get('annual_cost_saving', 0):,.0f}",
                f"{scenario.get('payback_years', 0)} yrs",
                scenario.get('post_retrofit_epc', 'C'),
                scenario.get('risk_level', 'Medium')
            ]
            pdf.table_row(values, widths, i % 2 == 1)
    
    # ==========================================================================
    # MATERIALS & COST BREAKDOWN
    # ==========================================================================
    if materials_list or cost_estimate:
        pdf.add_page()
        pdf.section_title('MATERIALS & COST BREAKDOWN')
        
        if cost_estimate:
            pdf.subsection_title('Cost Summary')
            
            grand_total = cost_estimate.get('grand_total', {})
            pdf.key_value_row('Materials Cost', f"£{cost_estimate.get('materials_total', 0):,.0f}")
            pdf.key_value_row('Labour Cost', f"£{cost_estimate.get('labour_total', 0):,.0f}")
            pdf.key_value_row('Contingency', f"£{cost_estimate.get('contingency', 0):,.0f}")
            pdf.ln(2)
            pdf.key_value_row('Total (excl. VAT)', f"£{grand_total.get('min', 0):,.0f} - £{grand_total.get('max', 0):,.0f}", highlight=True)
            
            # Cost per m²
            floor_area = building_data.get('total_floor_area_m2', 100)
            if floor_area > 0:
                cost_per_m2_min = grand_total.get('min', 0) / floor_area
                cost_per_m2_max = grand_total.get('max', 0) / floor_area
                pdf.key_value_row('Cost per m²', f"£{cost_per_m2_min:.0f} - £{cost_per_m2_max:.0f}")
        
        if materials_list:
            pdf.ln(5)
            pdf.subsection_title('Materials List')
            
            columns = ['Product', 'Qty', 'Unit Cost', 'Total']
            widths = [80, 25, 35, 35]
            pdf.table_header(columns, widths)
            
            for i, mat in enumerate(materials_list[:15]):
                values = [
                    mat.get('product_name', 'Material')[:35],
                    str(mat.get('quantity', 1)),
                    f"£{mat.get('unit_cost', 0):.0f}",
                    f"£{mat.get('total_cost', 0):.0f}"
                ]
                pdf.table_row(values, widths, i % 2 == 1)
    
    # ==========================================================================
    # PAYBACK ANALYSIS
    # ==========================================================================
    if retrofit_strategy or cost_estimate:
        pdf.add_page()
        pdf.section_title('FINANCIAL ANALYSIS')
        
        pdf.subsection_title('Payback & Return on Investment')
        
        investment = 0
        annual_saving = 0
        
        if retrofit_strategy:
            rec = retrofit_strategy.get('recommended', {})
            investment = rec.get('total_investment', 0)
            annual_saving = rec.get('annual_cost_saving', 0)
        elif cost_estimate:
            investment = cost_estimate.get('grand_total', {}).get('mid', 0)
            annual_saving = cost_estimate.get('annual_saving', 500)
        
        if investment > 0 and annual_saving > 0:
            payback = investment / annual_saving
            roi_10yr = ((annual_saving * 10) - investment) / investment * 100
            roi_20yr = ((annual_saving * 20) - investment) / investment * 100
            
            pdf.key_value_row('Total Investment', f"£{investment:,.0f}")
            pdf.key_value_row('Annual Saving', f"£{annual_saving:,.0f}")
            pdf.key_value_row('Simple Payback Period', f"{payback:.1f} years", highlight=True)
            pdf.key_value_row('10-Year Return', f"{roi_10yr:.0f}%")
            pdf.key_value_row('20-Year Return', f"{roi_20yr:.0f}%")
            
            pdf.ln(5)
            pdf.body_text("Note: Payback calculations assume constant energy prices. Actual returns may vary based on energy price changes and maintenance costs.")
    
    # ==========================================================================
    # NEXT STEPS
    # ==========================================================================
    pdf.add_page()
    pdf.section_title('NEXT STEPS')
    
    pdf.body_text("To proceed with this retrofit project, we recommend the following steps:")
    pdf.ln(3)
    
    steps = [
        "1. Review this report and confirm the preferred retrofit strategy",
        "2. Obtain detailed quotes from certified contractors",
        "3. Check available grants and incentives (BUS, ECO4, etc.)",
        "4. Plan the work sequence to minimise disruption",
        "5. Arrange pre-works surveys (structural, damp, etc.) if required",
        "6. Schedule works during appropriate weather conditions",
        "7. Plan for post-completion airtightness testing and commissioning"
    ]
    
    for step in steps:
        pdf.body_text(step)
        pdf.ln(2)
    
    # Disclaimer
    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(128, 128, 128)
    pdf.multi_cell(0, 4, "Disclaimer: This report is based on the data provided and site observations. Actual performance may vary. All costs are estimates and should be verified with contractors. RetrofitIQ accepts no liability for decisions made based on this report.")
    
    # Generate PDF bytes
    return pdf.output()


def generate_quick_summary_report(
    building_data: Dict[str, Any],
    analysis_results: Dict[str, Any]
) -> bytes:
    """Generate a shorter summary report for quick reference"""
    
    pdf = RetrofitReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Title
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 15, 'RETROFIT SUMMARY', align='C', ln=True)
    
    building_name = building_data.get('name', 'Building')
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, building_name, align='C', ln=True)
    pdf.ln(10)
    
    # Quick stats
    pdf.section_title('KEY METRICS')
    
    pdf.key_value_row('Floor Area', f"{building_data.get('total_floor_area_m2', 100)} m²")
    pdf.key_value_row('Year Built', str(building_data.get('year_built', 1970)))
    pdf.key_value_row('Current EPC', analysis_results.get('epc_rating', 'D'))
    pdf.key_value_row('Energy Intensity', f"{analysis_results.get('energy_intensity_kwh_m2', 150)} kWh/m²")
    pdf.key_value_row('Airtightness', f"{building_data.get('airtightness_ach50', 10)} ACH50")
    
    pdf.ln(5)
    pdf.section_title('RECOMMENDATIONS')
    
    recommendations = analysis_results.get('recommendations', [
        'Consider wall insulation to reduce heat loss',
        'Improve airtightness with draught-proofing',
        'Upgrade to double or triple glazing'
    ])
    
    for rec in recommendations[:5]:
        pdf.body_text(f"• {rec}")
    
    return pdf.output()

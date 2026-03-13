# PDF Report Generator for Building Performance Diagnostic Platform
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from datetime import datetime
import os


def create_pdf_report(building_data: dict, analysis_results: dict, climate_data: dict, 
                      retrofit_analysis: list = None, report_type: str = "technical") -> bytes:
    """Generate PDF report for building diagnostic"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                           rightMargin=20*mm, leftMargin=20*mm,
                           topMargin=25*mm, bottomMargin=25*mm)
    
    # Styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Title_Custom', 
                              fontSize=24, 
                              spaceAfter=20,
                              textColor=colors.HexColor('#1a1a2e'),
                              fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Heading1_Custom',
                              fontSize=16,
                              spaceBefore=15,
                              spaceAfter=10,
                              textColor=colors.HexColor('#3B82F6'),
                              fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Heading2_Custom',
                              fontSize=12,
                              spaceBefore=10,
                              spaceAfter=5,
                              textColor=colors.HexColor('#1a1a2e'),
                              fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Body_Custom',
                              fontSize=10,
                              spaceAfter=5,
                              textColor=colors.HexColor('#333333')))
    styles.add(ParagraphStyle(name='Footer_Custom',
                              fontSize=8,
                              textColor=colors.HexColor('#666666'),
                              alignment=TA_CENTER))
    
    story = []
    
    # Header
    story.append(Paragraph("BUILDING PERFORMANCE", styles['Title_Custom']))
    story.append(Paragraph("DIAGNOSTIC REPORT", styles['Title_Custom']))
    story.append(Spacer(1, 10*mm))
    
    # Report info
    report_date = datetime.now().strftime("%d %B %Y")
    story.append(Paragraph(f"<b>Building:</b> {building_data.get('name', 'N/A')}", styles['Body_Custom']))
    story.append(Paragraph(f"<b>Location:</b> {building_data.get('city', '')}, {building_data.get('country', '')}", styles['Body_Custom']))
    story.append(Paragraph(f"<b>Report Date:</b> {report_date}", styles['Body_Custom']))
    story.append(Paragraph(f"<b>Report Type:</b> {report_type.title()} Assessment", styles['Body_Custom']))
    story.append(Spacer(1, 10*mm))
    
    # Building Health Score Summary
    health_score = analysis_results.get('building_health_score', {})
    epc_rating = analysis_results.get('epc_rating', 'N/A')
    
    story.append(Paragraph("EXECUTIVE SUMMARY", styles['Heading1_Custom']))
    
    summary_data = [
        ['Building Health Score', f"{health_score.get('overall', 0):.0f} / 100"],
        ['Current EPC Rating', epc_rating],
        ['Annual Energy Demand', f"{analysis_results.get('energy', {}).get('annual_demand_kwh', 0):,.0f} kWh"],
        ['Energy Intensity', f"{analysis_results.get('energy', {}).get('energy_intensity_kwh_m2', 0):.0f} kWh/m²/year"],
        ['CO₂ Emissions', f"{analysis_results.get('energy', {}).get('co2_emissions_kg', 0):,.0f} kg/year"],
    ]
    
    summary_table = Table(summary_data, colWidths=[80*mm, 60*mm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a2e')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10*mm))
    
    # Building Details Section
    story.append(Paragraph("1. BUILDING INFORMATION", styles['Heading1_Custom']))
    
    building_info = [
        ['Parameter', 'Value'],
        ['Building Type', building_data.get('building_type', 'N/A').title()],
        ['Year Built', str(building_data.get('year_built', 'N/A'))],
        ['Total Floor Area', f"{building_data.get('total_floor_area_m2', 0):.0f} m²"],
        ['Heated Volume', f"{building_data.get('heated_volume_m3', 0):.0f} m³"],
        ['Wall Area', f"{building_data.get('wall_area_m2', 0):.0f} m²"],
        ['Roof Area', f"{building_data.get('roof_area_m2', 0):.0f} m²"],
        ['Floor Area', f"{building_data.get('floor_area_m2', 0):.0f} m²"],
        ['Airtightness (ACH50)', f"{building_data.get('airtightness_ach50', 'Not tested')}"],
        ['Ventilation Type', building_data.get('ventilation_type', 'N/A').title()],
    ]
    
    building_table = Table(building_info, colWidths=[80*mm, 60*mm])
    building_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#333333')),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(building_table)
    story.append(Spacer(1, 8*mm))
    
    # Climate Data Section
    story.append(Paragraph("2. CLIMATE CONDITIONS", styles['Heading1_Custom']))
    
    climate_info = [
        ['Parameter', 'Value'],
        ['Location', f"{climate_data.get('city', '')}, {climate_data.get('country', '')}"],
        ['Heating Degree Days', f"{climate_data.get('heating_degree_days', 0):.0f}"],
        ['Cooling Degree Days', f"{climate_data.get('cooling_degree_days', 0):.0f}"],
        ['Average Temperature', f"{climate_data.get('avg_temperature', 0):.1f} °C"],
        ['Average Humidity', f"{climate_data.get('avg_humidity', 0):.0f} %"],
        ['Solar Radiation', f"{climate_data.get('solar_radiation', 0):.0f} W/m²"],
        ['Wind Speed', f"{climate_data.get('wind_speed', 0):.1f} m/s"],
    ]
    
    climate_table = Table(climate_info, colWidths=[80*mm, 60*mm])
    climate_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
    ]))
    story.append(climate_table)
    story.append(Spacer(1, 8*mm))
    
    # Thermal Analysis Section
    story.append(Paragraph("3. THERMAL ANALYSIS", styles['Heading1_Custom']))
    
    u_values = analysis_results.get('u_values', {})
    story.append(Paragraph("3.1 U-Values", styles['Heading2_Custom']))
    
    u_value_info = [
        ['Element', 'U-Value (W/m²K)', 'Target'],
        ['Walls', f"{u_values.get('wall', 0):.3f}", '0.18'],
        ['Roof', f"{u_values.get('roof', 0):.3f}", '0.13'],
        ['Floor', f"{u_values.get('floor', 0):.3f}", '0.18'],
        ['Windows (avg)', f"{u_values.get('window_avg', 0):.3f}", '1.40'],
    ]
    
    u_table = Table(u_value_info, colWidths=[50*mm, 50*mm, 40*mm])
    u_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(u_table)
    story.append(Spacer(1, 5*mm))
    
    calibration = u_values.get('calibration_method', 'layer_calculation')
    story.append(Paragraph(f"<i>Calibration method: {calibration.replace('_', ' ').title()}</i>", styles['Body_Custom']))
    story.append(Spacer(1, 5*mm))
    
    # Heat Loss Breakdown
    heat_losses = analysis_results.get('heat_losses', {})
    story.append(Paragraph("3.2 Heat Loss Breakdown", styles['Heading2_Custom']))
    
    heat_loss_info = [
        ['Component', 'Heat Loss (W)', 'Percentage'],
        ['Walls', f"{heat_losses.get('wall_loss_w', 0):.0f}", ''],
        ['Roof', f"{heat_losses.get('roof_loss_w', 0):.0f}", ''],
        ['Floor', f"{heat_losses.get('floor_loss_w', 0):.0f}", ''],
        ['Windows', f"{heat_losses.get('window_loss_w', 0):.0f}", ''],
        ['Ventilation', f"{heat_losses.get('ventilation_loss_w', 0):.0f}", ''],
        ['Infiltration', f"{heat_losses.get('infiltration_loss_w', 0):.0f}", ''],
        ['Total Loss', f"{heat_losses.get('total_loss_w', 0):.0f}", '100%'],
        ['Solar Gains', f"-{heat_losses.get('solar_gains_w', 0):.0f}", ''],
        ['Net Heat Loss', f"{heat_losses.get('net_heat_loss_w', 0):.0f}", ''],
    ]
    
    # Calculate percentages
    total = heat_losses.get('total_loss_w', 1)
    for i, row in enumerate(heat_loss_info[1:7], 1):
        try:
            value = float(row[1])
            pct = (value / total) * 100
            heat_loss_info[i][2] = f"{pct:.1f}%"
        except:
            pass
    
    heat_table = Table(heat_loss_info, colWidths=[50*mm, 50*mm, 40*mm])
    heat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BACKGROUND', (0, 7), (-1, 7), colors.HexColor('#f8f9fa')),
        ('BACKGROUND', (0, 9), (-1, 9), colors.HexColor('#e9ecef')),
        ('FONTNAME', (0, 7), (-1, 7), 'Helvetica-Bold'),
        ('FONTNAME', (0, 9), (-1, 9), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(heat_table)
    story.append(Spacer(1, 8*mm))
    
    # Risk Assessment Section
    story.append(Paragraph("4. RISK ASSESSMENT", styles['Heading1_Custom']))
    
    condensation = analysis_results.get('condensation', {})
    risk_data = [
        ['Risk Type', 'Level', 'Details'],
        ['Condensation Risk', condensation.get('condensation_risk', 'N/A').upper(), 
         f"Surface temp: {condensation.get('surface_temperature', 0):.1f}°C, Dew point: {condensation.get('dew_point', 0):.1f}°C"],
        ['Mould Risk', condensation.get('mould_risk', 'N/A').upper(),
         f"Margin: {condensation.get('margin_degrees', 0):.1f}°C"],
    ]
    
    risk_table = Table(risk_data, colWidths=[40*mm, 30*mm, 70*mm])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 8*mm))
    
    # Building Health Score Breakdown
    story.append(Paragraph("5. BUILDING HEALTH SCORE", styles['Heading1_Custom']))
    
    health_data = [
        ['Category', 'Score', 'Rating'],
        ['Thermal Performance', f"{health_score.get('thermal_performance', 0):.0f}", get_rating(health_score.get('thermal_performance', 0))],
        ['Airtightness', f"{health_score.get('airtightness', 0):.0f}", get_rating(health_score.get('airtightness', 0))],
        ['Humidity Control', f"{health_score.get('humidity', 0):.0f}", get_rating(health_score.get('humidity', 0))],
        ['Ventilation', f"{health_score.get('ventilation', 0):.0f}", get_rating(health_score.get('ventilation', 0))],
        ['Condensation Risk', f"{health_score.get('condensation_risk', 0):.0f}", get_rating(health_score.get('condensation_risk', 0))],
        ['Mould Risk', f"{health_score.get('mould_risk', 0):.0f}", get_rating(health_score.get('mould_risk', 0))],
        ['OVERALL SCORE', f"{health_score.get('overall', 0):.0f}", get_rating(health_score.get('overall', 0))],
    ]
    
    health_table = Table(health_data, colWidths=[50*mm, 40*mm, 50*mm])
    health_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -2), colors.white),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e9ecef')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
    ]))
    story.append(health_table)
    
    # Retrofit Analysis Section (if available)
    if retrofit_analysis:
        story.append(PageBreak())
        story.append(Paragraph("6. RETROFIT SCENARIOS", styles['Heading1_Custom']))
        
        for i, scenario in enumerate(retrofit_analysis[:4], 1):
            option = scenario.get('option', {})
            analysis = scenario.get('analysis', {})
            
            story.append(Paragraph(f"Option {i}: {option.get('name', 'N/A')}", styles['Heading2_Custom']))
            story.append(Paragraph(option.get('description', ''), styles['Body_Custom']))
            
            retrofit_data = [
                ['Metric', 'Value'],
                ['Energy Before', f"{analysis.get('energy_demand_before', 0):,.0f} kWh/year"],
                ['Energy After', f"{analysis.get('energy_demand_after', 0):,.0f} kWh/year"],
                ['Energy Savings', f"{analysis.get('energy_savings_percent', 0):.1f}%"],
                ['CO₂ Reduction', f"{analysis.get('co2_reduction_kg', 0):,.0f} kg/year"],
                ['Investment Cost', f"€{analysis.get('investment_cost', 0):,.0f}"],
                ['Annual Savings', f"€{analysis.get('cost_savings_annual', 0):,.0f}"],
                ['Payback Period', f"{analysis.get('payback_years', 0):.1f} years"],
            ]
            
            retrofit_table = Table(retrofit_data, colWidths=[60*mm, 60*mm])
            retrofit_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10B981')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('PADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
            ]))
            story.append(retrofit_table)
            story.append(Spacer(1, 5*mm))
    
    # Recommendations Section
    story.append(Paragraph("7. RECOMMENDATIONS", styles['Heading1_Custom']))
    
    recommendations = generate_recommendations(analysis_results, building_data)
    for i, rec in enumerate(recommendations, 1):
        story.append(Paragraph(f"{i}. {rec}", styles['Body_Custom']))
    
    story.append(Spacer(1, 10*mm))
    
    # Footer
    story.append(Paragraph("_" * 80, styles['Body_Custom']))
    story.append(Paragraph(
        f"Report generated by Building Performance Diagnostic Platform | {report_date}",
        styles['Footer_Custom']
    ))
    story.append(Paragraph(
        "This report is based on building physics calculations and the data provided.",
        styles['Footer_Custom']
    ))
    
    # Build PDF
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes


def get_rating(score: float) -> str:
    """Convert score to rating text"""
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    elif score >= 40:
        return "Fair"
    elif score >= 20:
        return "Poor"
    else:
        return "Critical"


def generate_recommendations(analysis: dict, building: dict) -> list:
    """Generate recommendations based on analysis"""
    recommendations = []
    
    health = analysis.get('building_health_score', {})
    u_values = analysis.get('u_values', {})
    condensation = analysis.get('condensation', {})
    
    # Thermal recommendations
    if health.get('thermal_performance', 100) < 50:
        if u_values.get('wall', 0) > 0.5:
            recommendations.append("Priority: Improve wall insulation. Current U-value is significantly above modern standards. Consider external wall insulation (EWI) with 100-150mm of mineral wool or PIR.")
        if u_values.get('window_avg', 0) > 2.0:
            recommendations.append("Window upgrade recommended. Consider replacing with double or triple glazed units with Low-E coating and argon fill.")
    
    # Airtightness recommendations
    if health.get('airtightness', 100) < 50:
        ach50 = building.get('airtightness_ach50', 10)
        if ach50 > 5:
            recommendations.append(f"Improve airtightness. Current ACH50 of {ach50} indicates significant air leakage. Focus on sealing around windows, doors, service penetrations, and at wall-floor junctions.")
    
    # Ventilation recommendations
    if health.get('ventilation', 100) < 60:
        vent_type = building.get('ventilation_type', 'natural')
        if vent_type == 'natural':
            recommendations.append("Consider installing mechanical ventilation with heat recovery (MVHR) to ensure adequate air quality while reducing heat loss.")
    
    # Condensation recommendations
    if condensation.get('condensation_risk') in ['medium', 'high']:
        recommendations.append("Condensation risk detected. Ensure adequate ventilation and consider improving thermal performance of cold surfaces. Monitor humidity levels.")
    
    if condensation.get('mould_risk') in ['medium', 'high']:
        recommendations.append("Mould risk identified. Address thermal bridges, improve insulation continuity, and ensure adequate ventilation to prevent moisture accumulation.")
    
    # General recommendations
    energy_intensity = analysis.get('energy', {}).get('energy_intensity_kwh_m2', 0)
    if energy_intensity > 150:
        recommendations.append("Energy intensity is high. A phased retrofit approach is recommended, starting with the building envelope before upgrading heating systems.")
    
    if not recommendations:
        recommendations.append("Building performance is generally good. Consider minor improvements to further optimise energy efficiency and maintain current standards.")
    
    return recommendations

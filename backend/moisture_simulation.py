# Dynamic Condensation and Moisture Simulation for RetrofitIQ
# Hygrothermal analysis for condensation risk assessment

from typing import Dict, Any, List, Optional
import math

# Saturation vapour pressure constants (Buck equation)
def saturation_vapour_pressure(temp_celsius: float) -> float:
    """Calculate saturation vapour pressure at given temperature (Pa)"""
    if temp_celsius >= 0:
        # Over water
        p_sat = 611.21 * math.exp((18.678 - temp_celsius / 234.5) * (temp_celsius / (257.14 + temp_celsius)))
    else:
        # Over ice
        p_sat = 611.15 * math.exp((23.036 - temp_celsius / 333.7) * (temp_celsius / (279.82 + temp_celsius)))
    return p_sat


def vapour_pressure_from_rh(temp_celsius: float, relative_humidity: float) -> float:
    """Calculate actual vapour pressure from temperature and RH"""
    p_sat = saturation_vapour_pressure(temp_celsius)
    return p_sat * (relative_humidity / 100)


def dewpoint_temperature(temp_celsius: float, relative_humidity: float) -> float:
    """Calculate dewpoint temperature"""
    if relative_humidity <= 0:
        return -273.15  # Absolute zero
    
    # Magnus formula approximation
    a = 17.27
    b = 237.7
    
    alpha = ((a * temp_celsius) / (b + temp_celsius)) + math.log(relative_humidity / 100)
    dewpoint = (b * alpha) / (a - alpha)
    
    return round(dewpoint, 1)


# Material vapour resistance factors (μ values)
VAPOUR_RESISTANCE_FACTORS = {
    # Masonry
    "brick": 10,
    "concrete_dense": 100,
    "concrete_lightweight": 10,
    "aac_block": 5,
    "stone": 50,
    
    # Insulation
    "mineral_wool": 1,
    "eps": 30,
    "xps": 150,
    "pir": 50,
    "wood_fibre": 5,
    "phenolic": 50,
    
    # Boards
    "plasterboard": 8,
    "osb": 50,
    "plywood": 150,
    
    # Membranes
    "vapour_barrier_pe": 50000,
    "vapour_check": 5000,
    "breather_membrane": 0.1,
    "smart_vcl": 2,  # Variable
    
    # Finishes
    "plaster": 10,
    "render_cement": 20,
    "render_lime": 10,
    "paint_standard": 5,
    "paint_vapour_barrier": 500
}


class WallLayerMoisture:
    """Represents a wall layer for moisture analysis"""
    def __init__(
        self,
        name: str,
        thickness_mm: float,
        thermal_conductivity: float,
        mu_value: float  # Vapour resistance factor
    ):
        self.name = name
        self.thickness_m = thickness_mm / 1000
        self.thermal_conductivity = thermal_conductivity
        self.mu_value = mu_value
        
        # Calculate thermal resistance
        self.r_value = self.thickness_m / thermal_conductivity if thermal_conductivity > 0 else 0
        
        # Calculate vapour resistance (sd value = μ × d)
        self.sd_value = mu_value * self.thickness_m


def glaser_analysis(
    layers: List[WallLayerMoisture],
    internal_temp: float,
    internal_rh: float,
    external_temp: float,
    external_rh: float,
    rsi: float = 0.13,  # Internal surface resistance
    rse: float = 0.04   # External surface resistance
) -> Dict[str, Any]:
    """
    Perform Glaser method condensation analysis.
    Returns temperature and vapour pressure profiles through wall.
    """
    # Total thermal resistance
    r_total = rsi + sum(layer.r_value for layer in layers) + rse
    
    # Total vapour resistance (sd total)
    sd_total = sum(layer.sd_value for layer in layers)
    
    # Internal and external vapour pressures
    p_internal = vapour_pressure_from_rh(internal_temp, internal_rh)
    p_external = vapour_pressure_from_rh(external_temp, external_rh)
    
    # Calculate temperature and vapour pressure at each interface
    interfaces = []
    cumulative_r = rsi
    cumulative_sd = 0
    
    # Internal surface
    temp_at_surface = internal_temp - (internal_temp - external_temp) * (rsi / r_total)
    interfaces.append({
        "position": "Internal surface",
        "distance_mm": 0,
        "temperature": round(temp_at_surface, 1),
        "saturation_pressure": round(saturation_vapour_pressure(temp_at_surface)),
        "actual_pressure": None,  # Will calculate after
        "cumulative_r": round(cumulative_r, 3),
        "cumulative_sd": 0
    })
    
    # Through each layer
    distance_mm = 0
    for layer in layers:
        distance_mm += layer.thickness_m * 1000
        cumulative_r += layer.r_value
        cumulative_sd += layer.sd_value
        
        temp_at_interface = internal_temp - (internal_temp - external_temp) * (cumulative_r / r_total)
        
        interfaces.append({
            "position": f"After {layer.name}",
            "layer_name": layer.name,
            "distance_mm": round(distance_mm, 1),
            "temperature": round(temp_at_interface, 1),
            "saturation_pressure": round(saturation_vapour_pressure(temp_at_interface)),
            "cumulative_r": round(cumulative_r, 3),
            "cumulative_sd": round(cumulative_sd, 3)
        })
    
    # Calculate actual vapour pressure at each interface
    # Linear interpolation based on sd values
    for interface in interfaces:
        if sd_total > 0:
            fraction = interface["cumulative_sd"] / sd_total
        else:
            fraction = interface["cumulative_r"] / r_total
        
        actual_p = p_internal - (p_internal - p_external) * fraction
        interface["actual_pressure"] = round(actual_p)
        interface["dewpoint"] = round(dewpoint_temperature(interface["temperature"], 100 * actual_p / saturation_vapour_pressure(interface["temperature"])), 1)
    
    # Check for condensation (where actual pressure > saturation pressure)
    condensation_zones = []
    for i, interface in enumerate(interfaces):
        if interface["actual_pressure"] > interface["saturation_pressure"]:
            condensation_zones.append({
                "position": interface["position"],
                "distance_mm": interface["distance_mm"],
                "temperature": interface["temperature"],
                "excess_vapour_pressure": interface["actual_pressure"] - interface["saturation_pressure"],
                "severity": "high" if interface["actual_pressure"] > interface["saturation_pressure"] * 1.1 else "moderate"
            })
    
    # Determine overall risk
    if condensation_zones:
        if any(z["severity"] == "high" for z in condensation_zones):
            overall_risk = "high"
        else:
            overall_risk = "moderate"
    else:
        overall_risk = "low"
    
    # Check interstitial condensation specifically (not at surfaces)
    interstitial_risk = any(
        z["distance_mm"] > 0 and z["distance_mm"] < sum(l.thickness_m * 1000 for l in layers)
        for z in condensation_zones
    )
    
    return {
        "analysis_method": "Glaser (ISO 13788)",
        "conditions": {
            "internal": {"temp": internal_temp, "rh": internal_rh, "vapour_pressure": round(p_internal)},
            "external": {"temp": external_temp, "rh": external_rh, "vapour_pressure": round(p_external)}
        },
        "thermal_resistance_total": round(r_total, 3),
        "vapour_resistance_sd_total": round(sd_total, 2),
        "interfaces": interfaces,
        "condensation_zones": condensation_zones,
        "overall_risk": overall_risk,
        "interstitial_condensation_risk": interstitial_risk,
        "dewpoint_internal": dewpoint_temperature(internal_temp, internal_rh)
    }


def monthly_condensation_check(
    layers: List[WallLayerMoisture],
    internal_temp: float,
    internal_rh: float,
    monthly_external_temps: List[float],  # 12 values
    monthly_external_rh: List[float]  # 12 values
) -> Dict[str, Any]:
    """
    Check condensation risk for each month of the year.
    """
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    
    monthly_results = []
    high_risk_months = []
    
    for i, month in enumerate(months):
        ext_temp = monthly_external_temps[i] if i < len(monthly_external_temps) else 10
        ext_rh = monthly_external_rh[i] if i < len(monthly_external_rh) else 80
        
        result = glaser_analysis(
            layers, internal_temp, internal_rh, ext_temp, ext_rh
        )
        
        monthly_results.append({
            "month": month,
            "external_temp": ext_temp,
            "external_rh": ext_rh,
            "risk_level": result["overall_risk"],
            "condensation_zones": len(result["condensation_zones"]),
            "interstitial_risk": result["interstitial_condensation_risk"]
        })
        
        if result["overall_risk"] in ["high", "moderate"]:
            high_risk_months.append(month)
    
    return {
        "monthly_analysis": monthly_results,
        "high_risk_months": high_risk_months,
        "annual_risk_summary": "high" if len(high_risk_months) > 3 else "moderate" if high_risk_months else "low",
        "recommendation": generate_moisture_recommendations(monthly_results, layers)
    }


def generate_moisture_recommendations(
    monthly_results: List[Dict],
    layers: List[WallLayerMoisture]
) -> List[str]:
    """Generate recommendations based on moisture analysis"""
    recommendations = []
    
    high_risk_count = sum(1 for m in monthly_results if m["risk_level"] == "high")
    moderate_risk_count = sum(1 for m in monthly_results if m["risk_level"] == "moderate")
    has_interstitial = any(m["interstitial_risk"] for m in monthly_results)
    
    if high_risk_count > 0:
        recommendations.append(f"High condensation risk identified in {high_risk_count} months - review wall construction")
    
    if has_interstitial:
        recommendations.append("Interstitial condensation risk detected - consider adding vapour control layer on warm side")
        
        # Check if there's a VCL already
        has_vcl = any("vapour" in layer.name.lower() or layer.mu_value > 1000 for layer in layers)
        if not has_vcl:
            recommendations.append("No effective vapour control layer detected - strongly recommend adding VCL/VCB")
    
    # Check vapour resistance distribution
    total_sd = sum(layer.sd_value for layer in layers)
    internal_sd = sum(layer.sd_value for layer in layers[:len(layers)//2])
    
    if total_sd > 0 and internal_sd / total_sd < 0.3:
        recommendations.append("Vapour resistance is concentrated on external side - risk of moisture trapping")
    
    if high_risk_count == 0 and moderate_risk_count == 0:
        recommendations.append("Wall assembly shows acceptable moisture performance")
    
    return recommendations


def analyze_retrofit_moisture_impact(
    existing_layers: List[Dict[str, Any]],
    retrofit_type: str,  # "ewi", "iwi", "cavity"
    insulation_material: str,
    insulation_thickness_mm: float,
    include_vcl: bool = True,
    internal_temp: float = 20.0,
    internal_rh: float = 50.0,
    external_temp_winter: float = 0.0,
    external_rh_winter: float = 90.0
) -> Dict[str, Any]:
    """
    Analyze moisture impact of retrofit insulation.
    """
    # Convert existing layers to WallLayerMoisture objects
    existing = [
        WallLayerMoisture(
            name=layer.get("name", "Unknown"),
            thickness_mm=layer.get("thickness_mm", 100),
            thermal_conductivity=layer.get("lambda", 1.0),
            mu_value=layer.get("mu", 10)
        )
        for layer in existing_layers
    ]
    
    # Get insulation properties
    insulation_mu = VAPOUR_RESISTANCE_FACTORS.get(insulation_material, 30)
    insulation_lambda = {
        "mineral_wool": 0.035, "eps": 0.038, "xps": 0.034,
        "pir": 0.022, "wood_fibre": 0.038, "phenolic": 0.020
    }.get(insulation_material, 0.035)
    
    # Create retrofit layers
    insulation_layer = WallLayerMoisture(
        name=f"Retrofit {insulation_material}",
        thickness_mm=insulation_thickness_mm,
        thermal_conductivity=insulation_lambda,
        mu_value=insulation_mu
    )
    
    vcl_layer = WallLayerMoisture(
        name="Vapour Control Layer",
        thickness_mm=0.2,
        thermal_conductivity=0.5,
        mu_value=50000
    ) if include_vcl else None
    
    # Build retrofit assembly based on type
    if retrofit_type == "iwi":
        # Internal wall insulation
        retrofit_layers = []
        if include_vcl:
            retrofit_layers.append(vcl_layer)
        retrofit_layers.append(insulation_layer)
        retrofit_layers.extend(existing)
    elif retrofit_type == "ewi":
        # External wall insulation
        retrofit_layers = list(existing)
        retrofit_layers.append(insulation_layer)
        # Breather membrane for EWI
        retrofit_layers.append(WallLayerMoisture(
            name="Breather membrane",
            thickness_mm=0.5,
            thermal_conductivity=0.5,
            mu_value=0.1
        ))
    else:  # cavity
        # Cavity fill - insert in middle
        mid = len(existing) // 2
        retrofit_layers = existing[:mid] + [insulation_layer] + existing[mid:]
    
    # Run analysis on existing and retrofit assemblies
    existing_analysis = glaser_analysis(
        existing, internal_temp, internal_rh, 
        external_temp_winter, external_rh_winter
    )
    
    retrofit_analysis = glaser_analysis(
        retrofit_layers, internal_temp, internal_rh,
        external_temp_winter, external_rh_winter
    )
    
    # Compare results
    risk_change = ""
    if existing_analysis["overall_risk"] == "high" and retrofit_analysis["overall_risk"] == "low":
        risk_change = "improved"
    elif existing_analysis["overall_risk"] == "low" and retrofit_analysis["overall_risk"] == "high":
        risk_change = "worsened"
    elif existing_analysis["overall_risk"] == retrofit_analysis["overall_risk"]:
        risk_change = "unchanged"
    else:
        risk_change = "changed"
    
    return {
        "retrofit_type": retrofit_type,
        "insulation": {
            "material": insulation_material,
            "thickness_mm": insulation_thickness_mm,
            "vcl_included": include_vcl
        },
        "existing_assembly_risk": existing_analysis["overall_risk"],
        "retrofit_assembly_risk": retrofit_analysis["overall_risk"],
        "risk_change": risk_change,
        "existing_analysis": existing_analysis,
        "retrofit_analysis": retrofit_analysis,
        "warnings": generate_retrofit_moisture_warnings(
            retrofit_type, retrofit_analysis, include_vcl
        ),
        "recommendations": retrofit_analysis.get("recommendations", []) + generate_moisture_recommendations(
            [{"risk_level": retrofit_analysis["overall_risk"], "interstitial_risk": retrofit_analysis["interstitial_condensation_risk"]}],
            retrofit_layers
        )
    }


def generate_retrofit_moisture_warnings(
    retrofit_type: str,
    analysis: Dict[str, Any],
    has_vcl: bool
) -> List[str]:
    """Generate specific warnings for retrofit moisture risks"""
    warnings = []
    
    if retrofit_type == "iwi" and not has_vcl:
        warnings.append("WARNING: IWI without vapour control layer has high interstitial condensation risk")
    
    if retrofit_type == "iwi" and analysis["interstitial_condensation_risk"]:
        warnings.append("Interstitial condensation predicted - review VCL placement and continuity")
    
    if retrofit_type == "cavity" and analysis["overall_risk"] != "low":
        warnings.append("Cavity insulation may cause moisture issues - ensure cavity is clean and dry")
    
    if analysis["overall_risk"] == "high":
        warnings.append("HIGH RISK: This retrofit configuration may cause significant moisture problems")
    
    return warnings

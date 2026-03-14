from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Response, Request, Query, Body
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import httpx
import jwt
import bcrypt
import json
import math
import io

# Local imports
from materials_database import (
    get_all_materials, get_material_by_id, calculate_embodied_carbon,
    get_regional_cost, RETROFIT_BENCHMARKS, REGIONAL_COST_FACTORS,
    INSULATION_MATERIALS, WALL_MATERIALS, WINDOW_MATERIALS
)
from pdf_generator import create_pdf_report, create_quick_assessment_pdf
from thermal_analysis import analyze_thermal_image
from quick_diagnostic import quick_diagnostic, WALL_TYPE_DEFAULTS, BUILDING_TYPE_FACTORS
from wall_assembly import (
    WallAssembly as WallAssemblyCalc, WallLayer as WallLayerCalc, get_wall_type_templates, get_assembly_materials,
    get_cavity_configurations, create_assembly_from_template,
    calculate_wall_u_value as calc_wall_u, calculate_vapour_resistance,
    calculate_retrofit_u_value, recommend_insulation_thickness
)
from construction_details import (
    get_junction_detail, get_all_junction_types,
    get_retrofit_detail, get_all_retrofit_details,
    generate_construction_package, get_airtightness_checklist
)
from grant_checker import (
    get_grants_by_country, get_all_grant_countries,
    get_regulations_by_country, check_grant_eligibility,
    check_regulation_compliance
)
from comfort_simulator import (
    calculate_surface_temperature, calculate_mould_risk_factor,
    calculate_operative_temperature, estimate_indoor_co2,
    simulate_retrofit_impact
)
from moisture_simulation import (
    glaser_analysis, monthly_condensation_check,
    analyze_retrofit_moisture_impact, WallLayerMoisture
)
from calibration_engine import (
    calibrate_building_model as run_calibration, MeasurementData,
    THERMAL_OBSERVATION_OPTIONS
)
from retrofit_roadmap import (
    generate_retrofit_roadmap as create_retrofit_roadmap, get_priority_measures,
    RETROFIT_MEASURES
)
from thermal_analysis import ThermalImageAnalyzer
from regional_settings import (
    get_currency_for_country, get_unit_system, get_regional_settings,
    calculate_volume, convert_temperature, convert_length, convert_area,
    convert_volume, convert_u_value, get_all_currencies, format_currency,
    COUNTRY_CURRENCY_MAP
)
from thermal_bridge_engine import (
    get_psi_value, calculate_thermal_bridge_heat_loss, 
    calculate_surface_temperature_factor, assess_condensation_risk as assess_junction_condensation,
    analyze_building_junctions, get_all_junction_types as get_thermal_bridge_junction_types,
    get_psi_value_presets, JunctionType
)
from risk_prediction import (
    perform_comprehensive_risk_assessment, get_all_risk_categories,
    assess_condensation_risk as assess_condensation_risk_detailed,
    assess_mould_risk, assess_thermal_bridge_risk, assess_airtightness_risk,
    assess_overheating_risk, assess_moisture_accumulation_risk
)
from retrofit_measures import (
    get_all_measures, get_measures_by_category, get_measure_by_id,
    get_all_categories as get_measure_categories, recommend_measures,
    calculate_measure_impact, get_measure_compatibility
)
from scenario_comparison import (
    create_baseline_scenario, create_retrofit_scenario, 
    compare_scenarios as compare_retrofit_scenarios_engine,
    get_scenario_presets, ScenarioType
)
from retrofit_intelligence import (
    anonymize_project_data, find_similar_projects,
    calculate_platform_statistics, generate_recommendations_from_patterns,
    get_climate_zone, get_floor_area_band
)
from cost_optimisation import (
    simulate_retrofit_scenario, simulate_custom_scenario,
    compare_scenarios as compare_cost_scenarios,
    get_available_measures as get_cost_measures,
    get_scenario_templates
)
from contractor_database import (
    get_all_materials, get_materials_by_category, get_material_by_id,
    get_all_system_assemblies, get_systems_by_category,
    get_labour_rates_dict, get_available_regions, get_available_categories,
    calculate_system_cost, calculate_full_retrofit_estimate,
    get_materials_with_supplier_links, get_material_with_links, get_supplier_list
)
from site_inspection import (
    create_inspection, SiteInspection, BlowerDoorResult, ThermalImage,
    AirLeakagePoint, ConstructionObservation, HumidityReading, ThermalBridgeObservation,
    InspectionNote, calculate_data_quality_score, convert_inspection_to_calibration_input,
    get_inspection_summary, get_airtightness_rating, estimate_u_value_from_construction,
    AIR_LEAKAGE_LOCATIONS, CONSTRUCTION_OPTIONS, THERMAL_DEFECT_TYPES, INSPECTION_CHECKLIST
)
from pdf_report_generator import generate_retrofit_report, generate_quick_summary_report
from comprehensive_pdf_report import generate_comprehensive_report
from retrofit_decision_ai import (
    generate_retrofit_recommendation, identify_archetype,
    ARCHETYPE_PATTERNS, MEASURE_DESCRIPTIONS
)
from ai_thermal_image_analysis import (
    analyze_thermal_image, correlate_thermal_with_blower_door,
    generate_retrofit_sequence, thermal_analysis_to_dict
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET_KEY', 'bpd-jwt-secret-2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 168  # 7 days

# Emergent LLM Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

app = FastAPI(title="RetrofitIQ - Building Performance Diagnostic Platform")
api_router = APIRouter(prefix="/api")
security = HTTPBearer(auto_error=False)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    created_at: datetime

class TokenResponse(BaseModel):
    token: str
    user: User

class ClimateData(BaseModel):
    model_config = ConfigDict(extra="ignore")
    country: str
    city: str
    latitude: float
    longitude: float
    heating_degree_days: float
    cooling_degree_days: float
    avg_temperature: float
    avg_humidity: float
    solar_radiation: float
    wind_speed: float

class WallLayer(BaseModel):
    material: str
    thickness_mm: float
    thermal_conductivity: float  # W/(m·K)

class WindowData(BaseModel):
    orientation: str  # N, S, E, W
    area_m2: float
    u_value: float
    g_value: float  # Solar heat gain coefficient
    frame_type: str

class BuildingInput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str
    country: str
    city: str
    building_type: str  # residential, commercial, industrial
    year_built: int
    total_floor_area_m2: float
    heated_volume_m3: float
    wall_area_m2: float
    roof_area_m2: float
    floor_area_m2: float
    wall_layers: List[WallLayer]
    windows: List[WindowData]
    airtightness_ach50: Optional[float] = None  # Blower door result
    heat_flux_u_value: Optional[float] = None  # From heat flux sensor
    indoor_temp_setpoint: float = 20.0
    ventilation_type: str  # natural, mechanical, MVHR
    ventilation_rate: float = 0.5  # ACH

class Building(BaseModel):
    model_config = ConfigDict(extra="ignore")
    building_id: str
    user_id: str
    input_data: BuildingInput
    climate_data: Optional[ClimateData] = None
    analysis_results: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

class RetrofitOption(BaseModel):
    name: str
    description: str
    wall_u_value_improvement: float
    roof_u_value_improvement: float
    window_u_value_improvement: float
    airtightness_improvement: float
    ventilation_upgrade: Optional[str] = None
    estimated_cost: float
    currency: str = "EUR"

class RetrofitAnalysis(BaseModel):
    model_config = ConfigDict(extra="ignore")
    option_name: str
    energy_demand_before: float
    energy_demand_after: float
    energy_savings_kwh: float
    energy_savings_percent: float
    co2_before_kg: float
    co2_after_kg: float
    co2_reduction_kg: float
    cost_savings_annual: float
    investment_cost: float
    payback_years: float
    currency: str

class ContractorGuidance(BaseModel):
    category: str
    title: str
    materials: List[str]
    installation_steps: List[str]
    airtightness_details: List[str]
    quality_checks: List[str]
    warnings: List[str]

class BuildingHealthScore(BaseModel):
    overall_score: float
    thermal_performance: float
    airtightness_score: float
    humidity_risk: float
    ventilation_score: float
    condensation_risk: float
    mould_risk: float
    epc_rating_before: str
    epc_rating_after: str

class ExchangeRates(BaseModel):
    base_currency: str
    rates: Dict[str, float]
    last_updated: datetime

# =============================================================================
# AUTHENTICATION HELPERS
# =============================================================================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_id: str) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iat": datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    # Try cookie first
    session_token = request.cookies.get("session_token")
    
    if session_token:
        # Check session in database
        session_doc = await db.user_sessions.find_one({"session_token": session_token}, {"_id": 0})
        if session_doc:
            expires_at = session_doc.get("expires_at")
            if isinstance(expires_at, str):
                expires_at = datetime.fromisoformat(expires_at)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if expires_at > datetime.now(timezone.utc):
                user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
                if user_doc:
                    if isinstance(user_doc.get('created_at'), str):
                        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
                    return User(**user_doc)
    
    # Try Authorization header
    if credentials:
        try:
            payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            user_id = payload.get("user_id")
            user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
            if user_doc:
                if isinstance(user_doc.get('created_at'), str):
                    user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
                return User(**user_doc)
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
    
    raise HTTPException(status_code=401, detail="Not authenticated")

# =============================================================================
# BUILDING PHYSICS ENGINE
# =============================================================================

def calculate_wall_u_value(layers: List[WallLayer]) -> float:
    """Calculate U-value from wall layer properties"""
    r_total = 0.13 + 0.04  # Internal and external surface resistances
    for layer in layers:
        r_total += (layer.thickness_mm / 1000) / layer.thermal_conductivity
    return 1 / r_total

def calculate_heat_loss_transmission(area_m2: float, u_value: float, delta_t: float) -> float:
    """Calculate transmission heat loss (W)"""
    return area_m2 * u_value * delta_t

def calculate_heat_loss_ventilation(volume_m3: float, ach: float, delta_t: float) -> float:
    """Calculate ventilation heat loss (W)"""
    # Air specific heat capacity * density = 0.34 Wh/(m³·K)
    return 0.34 * volume_m3 * ach * delta_t

def calculate_infiltration_loss(volume_m3: float, ach50: float, delta_t: float, wind_factor: float = 20) -> float:
    """Estimate infiltration heat loss from blower door ACH50"""
    # Simplified n50 to natural infiltration conversion
    natural_ach = ach50 / wind_factor
    return 0.34 * volume_m3 * natural_ach * delta_t

def calculate_solar_gains(windows: List[WindowData], solar_radiation: float) -> float:
    """Calculate solar heat gains through windows (W)"""
    total_gains = 0
    orientation_factors = {"S": 1.0, "E": 0.6, "W": 0.6, "N": 0.3}
    for window in windows:
        factor = orientation_factors.get(window.orientation, 0.5)
        gains = window.area_m2 * window.g_value * solar_radiation * factor
        total_gains += gains
    return total_gains

def calculate_dew_point(temp: float, humidity: float) -> float:
    """Calculate dew point temperature"""
    a = 17.27
    b = 237.7
    alpha = ((a * temp) / (b + temp)) + math.log(humidity / 100)
    return (b * alpha) / (a - alpha)

def assess_condensation_risk(surface_temp: float, dew_point: float) -> Dict[str, Any]:
    """Assess condensation and mould risk"""
    margin = surface_temp - dew_point
    risk_level = "low"
    if margin < 3:
        risk_level = "high"
    elif margin < 5:
        risk_level = "medium"
    
    # Mould growth risk (typically occurs at 80% RH at surface)
    mould_risk = "low"
    if margin < 4:
        mould_risk = "high"
    elif margin < 6:
        mould_risk = "medium"
    
    return {
        "surface_temperature": round(surface_temp, 1),
        "dew_point": round(dew_point, 1),
        "margin_degrees": round(margin, 1),
        "condensation_risk": risk_level,
        "mould_risk": mould_risk
    }

def calculate_annual_energy_demand(heat_loss_w: float, heating_degree_days: float) -> float:
    """Calculate annual heating energy demand (kWh)"""
    return heat_loss_w * 24 * heating_degree_days / 1000

def calculate_co2_emissions(energy_kwh: float, fuel_type: str = "gas") -> float:
    """Calculate CO2 emissions from energy use"""
    emission_factors = {
        "gas": 0.203,      # kg CO2/kWh
        "oil": 0.265,
        "electricity": 0.233,
        "heat_pump": 0.08
    }
    return energy_kwh * emission_factors.get(fuel_type, 0.2)

def get_epc_rating(energy_intensity: float) -> str:
    """Get EPC rating from energy intensity (kWh/m²/year)"""
    if energy_intensity <= 25:
        return "A+"
    elif energy_intensity <= 50:
        return "A"
    elif energy_intensity <= 75:
        return "B"
    elif energy_intensity <= 100:
        return "C"
    elif energy_intensity <= 125:
        return "D"
    elif energy_intensity <= 150:
        return "E"
    elif energy_intensity <= 200:
        return "F"
    else:
        return "G"

def perform_building_analysis(building: BuildingInput, climate: ClimateData) -> Dict[str, Any]:
    """Perform complete building physics analysis"""
    # Calculate U-values
    wall_u_value = building.heat_flux_u_value if building.heat_flux_u_value else calculate_wall_u_value(building.wall_layers)
    
    # Average window U-value
    avg_window_u = sum(w.u_value * w.area_m2 for w in building.windows) / max(sum(w.area_m2 for w in building.windows), 1)
    total_window_area = sum(w.area_m2 for w in building.windows)
    
    # Design temperature difference
    delta_t = building.indoor_temp_setpoint - climate.avg_temperature
    
    # Heat losses
    wall_loss = calculate_heat_loss_transmission(building.wall_area_m2, wall_u_value, delta_t)
    roof_loss = calculate_heat_loss_transmission(building.roof_area_m2, 0.25, delta_t)  # Assumed roof U-value
    floor_loss = calculate_heat_loss_transmission(building.floor_area_m2, 0.35, delta_t)  # Assumed floor U-value
    window_loss = calculate_heat_loss_transmission(total_window_area, avg_window_u, delta_t)
    
    ventilation_loss = calculate_heat_loss_ventilation(building.heated_volume_m3, building.ventilation_rate, delta_t)
    infiltration_loss = calculate_infiltration_loss(building.heated_volume_m3, building.airtightness_ach50 or 10, delta_t)
    
    total_heat_loss = wall_loss + roof_loss + floor_loss + window_loss + ventilation_loss + infiltration_loss
    
    # Solar gains
    solar_gains = calculate_solar_gains(building.windows, climate.solar_radiation)
    
    # Net heat loss
    net_heat_loss = max(total_heat_loss - solar_gains, 0)
    
    # Annual energy
    annual_energy = calculate_annual_energy_demand(net_heat_loss, climate.heating_degree_days)
    energy_intensity = annual_energy / building.total_floor_area_m2
    
    # CO2 emissions
    co2_emissions = calculate_co2_emissions(annual_energy)
    
    # Condensation risk
    avg_humidity = climate.avg_humidity
    dew_point = calculate_dew_point(building.indoor_temp_setpoint, avg_humidity)
    
    # Estimate internal surface temperature (simplified)
    internal_surface_temp = building.indoor_temp_setpoint - (wall_u_value * delta_t * 0.13)
    condensation_assessment = assess_condensation_risk(internal_surface_temp, dew_point)
    
    # Building Health Score calculation
    thermal_score = max(0, 100 - (wall_u_value * 50))
    airtightness_score = max(0, 100 - ((building.airtightness_ach50 or 10) * 5))
    humidity_score = 100 if 40 <= avg_humidity <= 60 else max(0, 100 - abs(avg_humidity - 50) * 2)
    ventilation_score = 100 if building.ventilation_type == "MVHR" else 70 if building.ventilation_type == "mechanical" else 40
    condensation_score = 100 if condensation_assessment["condensation_risk"] == "low" else 50 if condensation_assessment["condensation_risk"] == "medium" else 20
    mould_score = 100 if condensation_assessment["mould_risk"] == "low" else 50 if condensation_assessment["mould_risk"] == "medium" else 20
    
    overall_score = (thermal_score + airtightness_score + humidity_score + ventilation_score + condensation_score + mould_score) / 6
    
    return {
        "u_values": {
            "wall": round(wall_u_value, 3),
            "roof": 0.25,
            "floor": 0.35,
            "window_avg": round(avg_window_u, 3),
            "calibration_method": "heat_flux_sensor" if building.heat_flux_u_value else "layer_calculation"
        },
        "heat_losses": {
            "wall_loss_w": round(wall_loss, 1),
            "roof_loss_w": round(roof_loss, 1),
            "floor_loss_w": round(floor_loss, 1),
            "window_loss_w": round(window_loss, 1),
            "ventilation_loss_w": round(ventilation_loss, 1),
            "infiltration_loss_w": round(infiltration_loss, 1),
            "total_loss_w": round(total_heat_loss, 1),
            "solar_gains_w": round(solar_gains, 1),
            "net_heat_loss_w": round(net_heat_loss, 1)
        },
        "energy": {
            "annual_demand_kwh": round(annual_energy, 1),
            "energy_intensity_kwh_m2": round(energy_intensity, 1),
            "co2_emissions_kg": round(co2_emissions, 1)
        },
        "condensation": condensation_assessment,
        "building_health_score": {
            "overall": round(overall_score, 1),
            "thermal_performance": round(thermal_score, 1),
            "airtightness": round(airtightness_score, 1),
            "humidity": round(humidity_score, 1),
            "ventilation": round(ventilation_score, 1),
            "condensation_risk": round(condensation_score, 1),
            "mould_risk": round(mould_score, 1)
        },
        "epc_rating": get_epc_rating(energy_intensity)
    }

def calculate_retrofit_scenario(building: BuildingInput, climate: ClimateData, option: RetrofitOption, original_analysis: Dict) -> RetrofitAnalysis:
    """Calculate retrofit scenario outcomes"""
    # Get original values
    original_wall_u = original_analysis["u_values"]["wall"]
    original_energy = original_analysis["energy"]["annual_demand_kwh"]
    original_co2 = original_analysis["energy"]["co2_emissions_kg"]
    
    # Apply improvements
    new_wall_u = max(0.1, original_wall_u - option.wall_u_value_improvement)
    new_ach50 = max(0.6, (building.airtightness_ach50 or 10) - option.airtightness_improvement)
    
    # Recalculate energy demand (simplified)
    improvement_factor = 1 - (option.wall_u_value_improvement / original_wall_u * 0.4 + option.airtightness_improvement / 10 * 0.2)
    new_energy = original_energy * max(0.2, improvement_factor)
    new_co2 = calculate_co2_emissions(new_energy)
    
    energy_savings = original_energy - new_energy
    co2_reduction = original_co2 - new_co2
    
    # Cost calculations (assumed €0.10/kWh energy price)
    energy_price = 0.10
    annual_savings = energy_savings * energy_price
    payback = option.estimated_cost / annual_savings if annual_savings > 0 else 999
    
    return RetrofitAnalysis(
        option_name=option.name,
        energy_demand_before=round(original_energy, 1),
        energy_demand_after=round(new_energy, 1),
        energy_savings_kwh=round(energy_savings, 1),
        energy_savings_percent=round((energy_savings / original_energy) * 100, 1),
        co2_before_kg=round(original_co2, 1),
        co2_after_kg=round(new_co2, 1),
        co2_reduction_kg=round(co2_reduction, 1),
        cost_savings_annual=round(annual_savings, 2),
        investment_cost=option.estimated_cost,
        payback_years=round(payback, 1),
        currency=option.currency
    )

# =============================================================================
# CONTRACTOR GUIDANCE DATA
# =============================================================================

CONTRACTOR_GUIDANCE = {
    "external_wall_insulation": ContractorGuidance(
        category="Wall Insulation",
        title="External Wall Insulation (EWI)",
        materials=["EPS/Mineral Wool Insulation Boards (100-200mm)", "Adhesive Mortar", "Mechanical Fixings", "Render System", "Corner Beads", "Window Reveals"],
        installation_steps=[
            "1. Survey wall condition and check for damp issues",
            "2. Install starter track at base level with thermal break",
            "3. Apply adhesive to insulation boards in dot-and-dab pattern",
            "4. Fix boards from bottom up, staggering joints",
            "5. Install mechanical fixings (min 6 per m²)",
            "6. Apply mesh-reinforced base coat",
            "7. Apply finish coat/render",
            "8. Install window reveals and sills"
        ],
        airtightness_details=[
            "Seal all penetrations with appropriate tape/mastic",
            "Ensure continuity at wall-roof junction",
            "Use airtight window installation tape at reveals",
            "Seal around service penetrations with EPDM grommets"
        ],
        quality_checks=[
            "Check insulation board alignment and flatness",
            "Verify adhesive coverage (min 40%)",
            "Test fixing pull-out resistance",
            "Check render thickness and coverage",
            "Thermal imaging after completion"
        ],
        warnings=[
            "Do not install on damp walls - address moisture issues first",
            "Maintain fire breaks at each floor level",
            "Protect insulation from rain during installation"
        ]
    ),
    "window_installation": ContractorGuidance(
        category="Windows",
        title="High-Performance Window Installation",
        materials=["Triple-glazed windows (U-value <0.8)", "EPDM compriband tape", "Airtight internal tape", "Weather-resistant external tape", "Insulation strips", "Window sills"],
        installation_steps=[
            "1. Remove old window and clean opening",
            "2. Check opening dimensions and squareness",
            "3. Apply compriband to window frame",
            "4. Position window in opening with packers",
            "5. Check level, plumb, and square",
            "6. Fix frame with appropriate fixings",
            "7. Apply airtight tape internally",
            "8. Apply weather tape externally",
            "9. Insulate reveal gaps",
            "10. Install internal and external sills"
        ],
        airtightness_details=[
            "Ensure continuous airtight seal around entire frame",
            "Overlap tapes at corners minimum 50mm",
            "Connect window tape to wall airtight layer",
            "Test with smoke pencil after installation"
        ],
        quality_checks=[
            "Check frame alignment and operation",
            "Test airtightness with smoke test",
            "Verify thermal bridge-free installation",
            "Check drainage provision",
            "Thermal imaging verification"
        ],
        warnings=[
            "Never install windows without proper support packers",
            "Do not rely on expanding foam for airtightness",
            "Ensure adequate ventilation during installation"
        ]
    ),
    "roof_insulation": ContractorGuidance(
        category="Roof Insulation",
        title="Roof Insulation Installation",
        materials=["Mineral Wool/PIR Insulation", "Vapour Control Layer", "Airtight tapes", "Battens", "Breather membrane"],
        installation_steps=[
            "1. Survey existing roof structure",
            "2. Install vapour control layer on warm side",
            "3. Fit insulation between and under rafters",
            "4. Ensure no gaps or compression of insulation",
            "5. Seal all joints with airtight tape",
            "6. Install battens and plasterboard",
            "7. Seal around all penetrations"
        ],
        airtightness_details=[
            "Continuous vapour control layer on warm side",
            "Seal at wall-roof junction",
            "Use EPDM grommets for pipe penetrations",
            "Tape all VCL joints with 50mm overlap"
        ],
        quality_checks=[
            "Check insulation thickness and coverage",
            "Verify no thermal bridges at rafters",
            "Test airtightness of VCL",
            "Visual inspection of all junctions"
        ],
        warnings=[
            "Maintain ventilation gap above insulation if required",
            "Do not compress insulation - reduces effectiveness",
            "Ensure electrical cables are not covered by insulation without proper rating"
        ]
    )
}

# =============================================================================
# API ENDPOINTS - AUTHENTICATION
# =============================================================================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    now = datetime.now(timezone.utc)
    
    user_doc = {
        "user_id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password_hash": hash_password(user_data.password),
        "picture": None,
        "created_at": now.isoformat()
    }
    await db.users.insert_one(user_doc)
    
    token = create_jwt_token(user_id)
    
    return TokenResponse(
        token=token,
        user=User(user_id=user_id, email=user_data.email, name=user_data.name, created_at=now)
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(credentials.password, user_doc.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user_doc["user_id"])
    created_at = user_doc.get("created_at")
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return TokenResponse(
        token=token,
        user=User(
            user_id=user_doc["user_id"],
            email=user_doc["email"],
            name=user_doc["name"],
            picture=user_doc.get("picture"),
            created_at=created_at
        )
    )

@api_router.get("/auth/session")
async def process_session(session_id: str, response: Response):
    """Process OAuth session from Emergent Auth"""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": session_id}
            )
            if resp.status_code != 200:
                raise HTTPException(status_code=401, detail="Invalid session")
            
            data = resp.json()
    except Exception as e:
        logger.error(f"Session processing error: {e}")
        raise HTTPException(status_code=401, detail="Session processing failed")
    
    user_id = data.get("id", f"user_{uuid.uuid4().hex[:12]}")
    email = data.get("email")
    name = data.get("name", "User")
    picture = data.get("picture")
    session_token = data.get("session_token")
    
    # Upsert user
    now = datetime.now(timezone.utc)
    await db.users.update_one(
        {"email": email},
        {"$set": {
            "user_id": user_id,
            "email": email,
            "name": name,
            "picture": picture,
            "updated_at": now.isoformat()
        }, "$setOnInsert": {"created_at": now.isoformat()}},
        upsert=True
    )
    
    # Store session
    expires_at = now + timedelta(days=7)
    await db.user_sessions.update_one(
        {"session_token": session_token},
        {"$set": {
            "user_id": user_id,
            "session_token": session_token,
            "expires_at": expires_at.isoformat(),
            "created_at": now.isoformat()
        }},
        upsert=True
    )
    
    # Set cookie
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        max_age=7*24*60*60,
        path="/"
    )
    
    return {
        "user_id": user_id,
        "email": email,
        "name": name,
        "picture": picture
    }

@api_router.get("/auth/me")
async def get_me(user: User = Depends(get_current_user)):
    return user

@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    response.delete_cookie("session_token", path="/")
    return {"message": "Logged out"}

# =============================================================================
# API ENDPOINTS - CLIMATE DATA
# =============================================================================

@api_router.get("/climate/countries")
async def get_countries():
    """Get list of supported countries with major cities"""
    countries = [
        {"code": "GB", "name": "United Kingdom", "cities": ["London", "Manchester", "Birmingham", "Edinburgh", "Glasgow"]},
        {"code": "DE", "name": "Germany", "cities": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne"]},
        {"code": "FR", "name": "France", "cities": ["Paris", "Lyon", "Marseille", "Toulouse", "Nice"]},
        {"code": "ES", "name": "Spain", "cities": ["Madrid", "Barcelona", "Valencia", "Seville", "Bilbao"]},
        {"code": "IT", "name": "Italy", "cities": ["Rome", "Milan", "Naples", "Turin", "Florence"]},
        {"code": "NL", "name": "Netherlands", "cities": ["Amsterdam", "Rotterdam", "The Hague", "Utrecht", "Eindhoven"]},
        {"code": "BE", "name": "Belgium", "cities": ["Brussels", "Antwerp", "Ghent", "Bruges", "Liège"]},
        {"code": "AT", "name": "Austria", "cities": ["Vienna", "Graz", "Linz", "Salzburg", "Innsbruck"]},
        {"code": "CH", "name": "Switzerland", "cities": ["Zurich", "Geneva", "Basel", "Bern", "Lausanne"]},
        {"code": "SE", "name": "Sweden", "cities": ["Stockholm", "Gothenburg", "Malmö", "Uppsala", "Linköping"]},
        {"code": "NO", "name": "Norway", "cities": ["Oslo", "Bergen", "Trondheim", "Stavanger", "Drammen"]},
        {"code": "DK", "name": "Denmark", "cities": ["Copenhagen", "Aarhus", "Odense", "Aalborg", "Esbjerg"]},
        {"code": "FI", "name": "Finland", "cities": ["Helsinki", "Espoo", "Tampere", "Oulu", "Turku"]},
        {"code": "PL", "name": "Poland", "cities": ["Warsaw", "Krakow", "Wroclaw", "Poznan", "Gdansk"]},
        {"code": "IE", "name": "Ireland", "cities": ["Dublin", "Cork", "Galway", "Limerick", "Waterford"]},
        {"code": "US", "name": "United States", "cities": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]},
        {"code": "CA", "name": "Canada", "cities": ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa"]},
        {"code": "AU", "name": "Australia", "cities": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"]},
        {"code": "NZ", "name": "New Zealand", "cities": ["Auckland", "Wellington", "Christchurch", "Hamilton", "Dunedin"]},
        {"code": "JP", "name": "Japan", "cities": ["Tokyo", "Osaka", "Kyoto", "Yokohama", "Nagoya"]}
    ]
    return countries

@api_router.get("/climate/data")
async def get_climate_data(country: str, city: str):
    """Fetch climate data from Open-Meteo API"""
    # City coordinates (simplified lookup)
    city_coords = {
        "London": (51.5074, -0.1278), "Manchester": (53.4808, -2.2426), "Birmingham": (52.4862, -1.8904),
        "Edinburgh": (55.9533, -3.1883), "Glasgow": (55.8642, -4.2518),
        "Berlin": (52.5200, 13.4050), "Munich": (48.1351, 11.5820), "Hamburg": (53.5511, 9.9937),
        "Frankfurt": (50.1109, 8.6821), "Cologne": (50.9375, 6.9603),
        "Paris": (48.8566, 2.3522), "Lyon": (45.7640, 4.8357), "Marseille": (43.2965, 5.3698),
        "Toulouse": (43.6047, 1.4442), "Nice": (43.7102, 7.2620),
        "Madrid": (40.4168, -3.7038), "Barcelona": (41.3851, 2.1734), "Valencia": (39.4699, -0.3763),
        "Seville": (37.3891, -5.9845), "Bilbao": (43.2630, -2.9350),
        "Rome": (41.9028, 12.4964), "Milan": (45.4642, 9.1900), "Naples": (40.8518, 14.2681),
        "Turin": (45.0703, 7.6869), "Florence": (43.7696, 11.2558),
        "Amsterdam": (52.3676, 4.9041), "Rotterdam": (51.9244, 4.4777),
        "Brussels": (50.8503, 4.3517), "Antwerp": (51.2194, 4.4025),
        "Vienna": (48.2082, 16.3738), "Zurich": (47.3769, 8.5417), "Geneva": (46.2044, 6.1432),
        "Stockholm": (59.3293, 18.0686), "Oslo": (59.9139, 10.7522), "Copenhagen": (55.6761, 12.5683),
        "Helsinki": (60.1699, 24.9384), "Warsaw": (52.2297, 21.0122),
        "Dublin": (53.3498, -6.2603), "Cork": (51.8985, -8.4756),
        "New York": (40.7128, -74.0060), "Los Angeles": (34.0522, -118.2437), "Chicago": (41.8781, -87.6298),
        "Toronto": (43.6532, -79.3832), "Vancouver": (49.2827, -123.1207), "Montreal": (45.5017, -73.5673),
        "Sydney": (-33.8688, 151.2093), "Melbourne": (-37.8136, 144.9631), "Brisbane": (-27.4698, 153.0251),
        "Auckland": (-36.8509, 174.7645), "Wellington": (-41.2865, 174.7762),
        "Tokyo": (35.6762, 139.6503), "Osaka": (34.6937, 135.5023)
    }
    
    coords = city_coords.get(city, (51.5074, -0.1278))  # Default to London
    lat, lon = coords
    
    try:
        async with httpx.AsyncClient() as http_client:
            # Get climate data from Open-Meteo
            url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2023-01-01&end_date=2023-12-31&daily=temperature_2m_mean,relative_humidity_2m_mean,shortwave_radiation_sum,wind_speed_10m_max&timezone=auto"
            resp = await http_client.get(url)
            
            if resp.status_code == 200:
                data = resp.json()
                daily = data.get("daily", {})
                
                temps = daily.get("temperature_2m_mean", [])
                humidity = daily.get("relative_humidity_2m_mean", [])
                solar = daily.get("shortwave_radiation_sum", [])
                wind = daily.get("wind_speed_10m_max", [])
                
                avg_temp = sum(t for t in temps if t) / len([t for t in temps if t]) if temps else 10
                avg_humidity = sum(h for h in humidity if h) / len([h for h in humidity if h]) if humidity else 70
                avg_solar = sum(s for s in solar if s) / len([s for s in solar if s]) if solar else 100
                avg_wind = sum(w for w in wind if w) / len([w for w in wind if w]) if wind else 5
                
                # Calculate heating degree days (base 18°C)
                hdd = sum(max(0, 18 - t) for t in temps if t is not None)
                # Calculate cooling degree days (base 24°C)
                cdd = sum(max(0, t - 24) for t in temps if t is not None)
                
                return ClimateData(
                    country=country,
                    city=city,
                    latitude=lat,
                    longitude=lon,
                    heating_degree_days=round(hdd, 0),
                    cooling_degree_days=round(cdd, 0),
                    avg_temperature=round(avg_temp, 1),
                    avg_humidity=round(avg_humidity, 1),
                    solar_radiation=round(avg_solar, 1),
                    wind_speed=round(avg_wind, 1)
                )
    except Exception as e:
        logger.error(f"Climate API error: {e}")
    
    # Fallback data
    return ClimateData(
        country=country,
        city=city,
        latitude=lat,
        longitude=lon,
        heating_degree_days=2500,
        cooling_degree_days=200,
        avg_temperature=10.5,
        avg_humidity=75,
        solar_radiation=120,
        wind_speed=5.0
    )


@api_router.get("/climate/by-coordinates")
async def get_climate_by_coordinates(latitude: float, longitude: float):
    """Fetch climate data using coordinates directly from Open-Meteo API"""
    try:
        async with httpx.AsyncClient(timeout=15.0) as http_client:
            # Get climate data from Open-Meteo archive
            url = f"https://archive-api.open-meteo.com/v1/archive?latitude={latitude}&longitude={longitude}&start_date=2023-01-01&end_date=2023-12-31&daily=temperature_2m_mean,relative_humidity_2m_mean,shortwave_radiation_sum,wind_speed_10m_max&timezone=auto"
            resp = await http_client.get(url)
            
            if resp.status_code == 200:
                data = resp.json()
                daily = data.get("daily", {})
                
                temps = daily.get("temperature_2m_mean", [])
                humidity = daily.get("relative_humidity_2m_mean", [])
                solar = daily.get("shortwave_radiation_sum", [])
                wind = daily.get("wind_speed_10m_max", [])
                
                avg_temp = sum(t for t in temps if t) / len([t for t in temps if t]) if temps else 10
                avg_humidity = sum(h for h in humidity if h) / len([h for h in humidity if h]) if humidity else 70
                avg_solar = sum(s for s in solar if s) / len([s for s in solar if s]) if solar else 100
                avg_wind = sum(w for w in wind if w) / len([w for w in wind if w]) if wind else 5
                
                # Calculate heating degree days (base 18°C)
                hdd = sum(max(0, 18 - t) for t in temps if t is not None)
                # Calculate cooling degree days (base 24°C)
                cdd = sum(max(0, t - 24) for t in temps if t is not None)
                
                # Determine country from coordinates (approximate)
                country = "United Kingdom"
                city = "UK Location"
                
                # Simple UK bounds check
                if 49.9 <= latitude <= 60.9 and -8.6 <= longitude <= 1.8:
                    country = "United Kingdom"
                    # Try to get location name via reverse geocoding
                    try:
                        geo_url = f"https://nominatim.openstreetmap.org/reverse?lat={latitude}&lon={longitude}&format=json&addressdetails=1"
                        geo_resp = await http_client.get(geo_url, headers={'User-Agent': 'RetrofitIQ'})
                        if geo_resp.status_code == 200:
                            geo_data = geo_resp.json()
                            addr = geo_data.get('address', {})
                            city = addr.get('city') or addr.get('town') or addr.get('village') or addr.get('suburb') or addr.get('county') or 'UK Location'
                    except Exception as geo_error:
                        logger.warning(f"Reverse geocoding failed: {geo_error}")
                
                return ClimateData(
                    country=country,
                    city=city,
                    latitude=latitude,
                    longitude=longitude,
                    heating_degree_days=round(hdd, 0),
                    cooling_degree_days=round(cdd, 0),
                    avg_temperature=round(avg_temp, 1),
                    avg_humidity=round(avg_humidity, 1),
                    solar_radiation=round(avg_solar, 1),
                    wind_speed=round(avg_wind, 1)
                )
    except Exception as e:
        logger.error(f"Climate API error for coordinates ({latitude}, {longitude}): {e}")
    
    # Fallback data for UK
    return ClimateData(
        country="United Kingdom",
        city="UK Location",
        latitude=latitude,
        longitude=longitude,
        heating_degree_days=2500,
        cooling_degree_days=200,
        avg_temperature=10.5,
        avg_humidity=75,
        solar_radiation=120,
        wind_speed=5.0
    )

# =============================================================================
# API ENDPOINTS - EXCHANGE RATES
# =============================================================================

@api_router.get("/exchange-rates")
async def get_exchange_rates(base: str = "EUR"):
    """Get exchange rates from ExchangeRate-API"""
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://api.exchangerate-api.com/v4/latest/{base}"
            resp = await http_client.get(url)
            
            if resp.status_code == 200:
                data = resp.json()
                return ExchangeRates(
                    base_currency=base,
                    rates=data.get("rates", {}),
                    last_updated=datetime.now(timezone.utc)
                )
    except Exception as e:
        logger.error(f"Exchange rate API error: {e}")
    
    # Fallback rates
    return ExchangeRates(
        base_currency=base,
        rates={"USD": 1.08, "GBP": 0.86, "EUR": 1.0, "CHF": 0.96, "JPY": 162.5, "AUD": 1.65, "CAD": 1.47},
        last_updated=datetime.now(timezone.utc)
    )

# =============================================================================
# API ENDPOINTS - BUILDINGS
# =============================================================================

@api_router.post("/buildings")
async def create_building(building_input: BuildingInput, user: User = Depends(get_current_user)):
    """Create a new building project"""
    building_id = f"bld_{uuid.uuid4().hex[:12]}"
    now = datetime.now(timezone.utc)
    
    # Fetch climate data
    climate_data = await get_climate_data(building_input.country, building_input.city)
    
    # Perform analysis
    analysis_results = perform_building_analysis(building_input, climate_data)
    
    building_doc = {
        "building_id": building_id,
        "user_id": user.user_id,
        "input_data": building_input.model_dump(),
        "climate_data": climate_data.model_dump(),
        "analysis_results": analysis_results,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat()
    }
    
    await db.buildings.insert_one(building_doc)
    
    return {
        "building_id": building_id,
        "input_data": building_input,
        "climate_data": climate_data,
        "analysis_results": analysis_results
    }

@api_router.get("/buildings")
async def list_buildings(user: User = Depends(get_current_user)):
    """List all buildings for current user"""
    buildings = await db.buildings.find({"user_id": user.user_id}, {"_id": 0}).to_list(100)
    return buildings

@api_router.get("/buildings/{building_id}")
async def get_building(building_id: str, user: User = Depends(get_current_user)):
    """Get a specific building"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return building

@api_router.put("/buildings/{building_id}")
async def update_building(building_id: str, building_input: BuildingInput, user: User = Depends(get_current_user)):
    """Update building data and recalculate analysis"""
    existing = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Building not found")
    
    # Re-fetch climate data if location changed
    climate_data = await get_climate_data(building_input.country, building_input.city)
    
    # Recalculate analysis
    analysis_results = perform_building_analysis(building_input, climate_data)
    
    now = datetime.now(timezone.utc)
    await db.buildings.update_one(
        {"building_id": building_id},
        {"$set": {
            "input_data": building_input.model_dump(),
            "climate_data": climate_data.model_dump(),
            "analysis_results": analysis_results,
            "updated_at": now.isoformat()
        }}
    )
    
    return {
        "building_id": building_id,
        "input_data": building_input,
        "climate_data": climate_data,
        "analysis_results": analysis_results
    }

@api_router.delete("/buildings/{building_id}")
async def delete_building(building_id: str, user: User = Depends(get_current_user)):
    """Delete a building project"""
    result = await db.buildings.delete_one({"building_id": building_id, "user_id": user.user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Building not found")
    return {"message": "Building deleted"}


@api_router.patch("/buildings/{building_id}")
async def update_building(building_id: str, update_data: dict, user: User = Depends(get_current_user)):
    """Update a building project (rename, update input_data, etc.)"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    # Build update object
    update_fields = {}
    
    if "input_data" in update_data:
        # Merge with existing input_data to preserve other fields
        existing_input = building.get("input_data", {})
        existing_input.update(update_data["input_data"])
        update_fields["input_data"] = existing_input
    
    if "name" in update_data:
        # Shortcut to update just the name
        existing_input = building.get("input_data", {})
        existing_input["name"] = update_data["name"]
        update_fields["input_data"] = existing_input
    
    if update_fields:
        update_fields["updated_at"] = datetime.now(timezone.utc)
        await db.buildings.update_one(
            {"building_id": building_id, "user_id": user.user_id},
            {"$set": update_fields}
        )
    
    # Return updated building
    updated = await db.buildings.find_one({"building_id": building_id}, {"_id": 0})
    return updated

# =============================================================================
# API ENDPOINTS - RETROFIT ANALYSIS
# =============================================================================

@api_router.post("/buildings/{building_id}/retrofit-analysis")
async def analyze_retrofit_options(building_id: str, user: User = Depends(get_current_user)):
    """Calculate all retrofit scenarios for a building"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    building_input = BuildingInput(**building["input_data"])
    climate_data = ClimateData(**building["climate_data"])
    original_analysis = building["analysis_results"]
    
    # Define retrofit options
    retrofit_options = [
        RetrofitOption(
            name="Option 1 - Basic Improvements",
            description="Essential improvements with minimal disruption",
            wall_u_value_improvement=0.2,
            roof_u_value_improvement=0.1,
            window_u_value_improvement=0.3,
            airtightness_improvement=2,
            estimated_cost=15000
        ),
        RetrofitOption(
            name="Option 2 - Standard Retrofit",
            description="Comprehensive upgrade for significant energy savings",
            wall_u_value_improvement=0.5,
            roof_u_value_improvement=0.2,
            window_u_value_improvement=0.8,
            airtightness_improvement=4,
            ventilation_upgrade="mechanical",
            estimated_cost=35000
        ),
        RetrofitOption(
            name="Option 3 - Deep Retrofit",
            description="Major renovation for excellent performance",
            wall_u_value_improvement=0.8,
            roof_u_value_improvement=0.3,
            window_u_value_improvement=1.2,
            airtightness_improvement=6,
            ventilation_upgrade="MVHR",
            estimated_cost=60000
        ),
        RetrofitOption(
            name="Option 4 - Passive House Level",
            description="Premium upgrade to Passive House standard",
            wall_u_value_improvement=1.0,
            roof_u_value_improvement=0.4,
            window_u_value_improvement=1.5,
            airtightness_improvement=8,
            ventilation_upgrade="MVHR",
            estimated_cost=90000
        )
    ]
    
    results = []
    for option in retrofit_options:
        analysis = calculate_retrofit_scenario(building_input, climate_data, option, original_analysis)
        results.append({
            "option": option.model_dump(),
            "analysis": analysis.model_dump()
        })
    
    # Store retrofit analysis
    await db.buildings.update_one(
        {"building_id": building_id},
        {"$set": {"retrofit_analysis": results}}
    )
    
    return results

@api_router.get("/buildings/{building_id}/passive-house-feasibility")
async def check_passive_house_feasibility(building_id: str, user: User = Depends(get_current_user)):
    """Evaluate Passive House retrofit feasibility"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    analysis = building["analysis_results"]
    input_data = building["input_data"]
    climate = building["climate_data"]
    
    # Passive House criteria
    energy_intensity = analysis["energy"]["energy_intensity_kwh_m2"]
    current_ach = input_data.get("airtightness_ach50", 10)
    
    feasibility_score = 0
    improvements_required = []
    
    # Energy demand check (target: 15 kWh/m²/year for heating)
    if energy_intensity > 150:
        improvements_required.append("Major envelope improvements needed - current energy demand very high")
    elif energy_intensity > 75:
        improvements_required.append("Significant insulation upgrades required")
        feasibility_score += 20
    elif energy_intensity > 30:
        improvements_required.append("Moderate insulation improvements needed")
        feasibility_score += 40
    else:
        feasibility_score += 60
    
    # Airtightness check (target: 0.6 ACH50)
    if current_ach > 10:
        improvements_required.append("Extensive airtightness work required - current building very leaky")
    elif current_ach > 5:
        improvements_required.append("Significant airtightness improvements needed")
        feasibility_score += 10
    elif current_ach > 2:
        improvements_required.append("Moderate airtightness work required")
        feasibility_score += 20
    else:
        feasibility_score += 30
    
    # Ventilation check
    if input_data.get("ventilation_type") != "MVHR":
        improvements_required.append("MVHR (Heat Recovery Ventilation) installation required")
    else:
        feasibility_score += 10
    
    # Climate factor
    hdd = climate.get("heating_degree_days", 2500)
    if hdd > 4000:
        improvements_required.append("Challenging climate - extra insulation needed")
    elif hdd < 2000:
        improvements_required.append("Favorable climate for Passive House")
        feasibility_score += 10
    
    return {
        "feasibility_score": feasibility_score,
        "feasibility_rating": "High" if feasibility_score >= 70 else "Medium" if feasibility_score >= 40 else "Low",
        "improvements_required": improvements_required,
        "passive_house_targets": {
            "heating_demand_target": "15 kWh/m²/year",
            "airtightness_target": "0.6 ACH50",
            "ventilation": "MVHR with 75%+ efficiency"
        },
        "current_performance": {
            "energy_intensity": round(energy_intensity, 1),
            "airtightness": current_ach,
            "ventilation_type": input_data.get("ventilation_type", "natural")
        }
    }

# =============================================================================
# API ENDPOINTS - CONTRACTOR GUIDANCE
# =============================================================================

@api_router.get("/contractor/guidance")
async def get_contractor_guidance_list():
    """Get list of available contractor guidance"""
    return [
        {"id": "external_wall_insulation", "title": "External Wall Insulation (EWI)", "category": "Wall Insulation"},
        {"id": "window_installation", "title": "High-Performance Window Installation", "category": "Windows"},
        {"id": "roof_insulation", "title": "Roof Insulation Installation", "category": "Roof Insulation"}
    ]

@api_router.get("/contractor/guidance/{guidance_id}")
async def get_contractor_guidance(guidance_id: str):
    """Get detailed contractor guidance"""
    guidance = CONTRACTOR_GUIDANCE.get(guidance_id)
    if not guidance:
        raise HTTPException(status_code=404, detail="Guidance not found")
    return guidance.model_dump()

# =============================================================================
# API ENDPOINTS - AI ADVISOR
# =============================================================================

@api_router.post("/buildings/{building_id}/ai-recommendations")
async def get_ai_recommendations(building_id: str, user: User = Depends(get_current_user)):
    """Get AI-powered retrofit recommendations"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    if not EMERGENT_LLM_KEY:
        raise HTTPException(status_code=503, detail="AI service not configured")
    
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Prepare building context
        analysis = building["analysis_results"]
        input_data = building["input_data"]
        climate = building["climate_data"]
        
        context = f"""
Building Analysis Summary:
- Location: {input_data['city']}, {input_data['country']}
- Building Type: {input_data['building_type']}
- Year Built: {input_data['year_built']}
- Floor Area: {input_data['total_floor_area_m2']} m²

Current Performance:
- Wall U-value: {analysis['u_values']['wall']} W/(m²·K)
- Energy Intensity: {analysis['energy']['energy_intensity_kwh_m2']} kWh/m²/year
- CO2 Emissions: {analysis['energy']['co2_emissions_kg']} kg/year
- Airtightness: {input_data.get('airtightness_ach50', 'Unknown')} ACH50
- EPC Rating: {analysis['epc_rating']}

Building Health Score: {analysis['building_health_score']['overall']}/100
- Thermal Performance: {analysis['building_health_score']['thermal_performance']}
- Airtightness: {analysis['building_health_score']['airtightness']}
- Condensation Risk: {analysis['condensation']['condensation_risk']}
- Mould Risk: {analysis['condensation']['mould_risk']}

Climate Data:
- Heating Degree Days: {climate['heating_degree_days']}
- Average Temperature: {climate['avg_temperature']}°C
- Average Humidity: {climate['avg_humidity']}%
"""
        
        # Initialize LlmChat with correct API
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"retrofit_{building_id}_{uuid.uuid4().hex[:8]}",
            system_message="""You are an expert building physics consultant specializing in energy retrofit for RetrofitIQ platform. 
Provide practical, prioritized recommendations based on the building analysis data.
Focus on:
1. Most impactful improvements for energy savings
2. Quick wins with good ROI
3. Risk mitigation (condensation, mould)
4. Phased approach if budget is limited
Keep recommendations specific and actionable."""
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(
            text=f"Based on this building analysis, provide retrofit recommendations:\n\n{context}\n\nGive 5 prioritized recommendations with estimated impact and cost-effectiveness."
        )
        
        response = await chat.send_message(user_message)
        
        return {
            "building_id": building_id,
            "recommendations": response,
            "generated_at": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"AI recommendation error: {e}")
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

# =============================================================================
# API ENDPOINTS - REPORTS
# =============================================================================

@api_router.get("/buildings/{building_id}/report")
async def generate_report(building_id: str, report_type: str = "technical", user: User = Depends(get_current_user)):
    """Generate building report"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building["input_data"]
    analysis = building["analysis_results"]
    climate = building["climate_data"]
    retrofit = building.get("retrofit_analysis", [])
    
    if report_type == "technical":
        report = {
            "title": f"Technical Assessment Report - {input_data['name']}",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "building_summary": {
                "name": input_data["name"],
                "location": f"{input_data['city']}, {input_data['country']}",
                "type": input_data["building_type"],
                "year_built": input_data["year_built"],
                "floor_area": f"{input_data['total_floor_area_m2']} m²"
            },
            "climate_conditions": climate,
            "thermal_analysis": {
                "u_values": analysis["u_values"],
                "heat_losses": analysis["heat_losses"]
            },
            "energy_performance": analysis["energy"],
            "risk_assessment": {
                "condensation": analysis["condensation"],
                "building_health": analysis["building_health_score"]
            },
            "epc_rating": analysis["epc_rating"],
            "retrofit_options": retrofit
        }
    elif report_type == "homeowner":
        report = {
            "title": f"Home Energy Summary - {input_data['name']}",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "your_home": {
                "location": f"{input_data['city']}, {input_data['country']}",
                "energy_rating": analysis["epc_rating"],
                "health_score": f"{analysis['building_health_score']['overall']}/100"
            },
            "energy_costs": {
                "annual_energy_use": f"{analysis['energy']['annual_demand_kwh']} kWh",
                "estimated_annual_cost": f"€{analysis['energy']['annual_demand_kwh'] * 0.1:.0f}"
            },
            "key_issues": [],
            "recommended_improvements": []
        }
        
        # Add issues
        if analysis["condensation"]["condensation_risk"] != "low":
            report["key_issues"].append(f"Condensation risk: {analysis['condensation']['condensation_risk']}")
        if analysis["building_health_score"]["thermal_performance"] < 50:
            report["key_issues"].append("Poor thermal insulation")
        if analysis["building_health_score"]["airtightness"] < 50:
            report["key_issues"].append("Building is drafty")
        
        # Add recommendations from retrofit
        if retrofit:
            for opt in retrofit[:2]:
                report["recommended_improvements"].append({
                    "name": opt["option"]["name"],
                    "savings": f"{opt['analysis']['energy_savings_percent']}% energy reduction",
                    "cost": f"€{opt['analysis']['investment_cost']:,.0f}",
                    "payback": f"{opt['analysis']['payback_years']:.1f} years"
                })
    else:
        report = {"error": "Unknown report type"}
    
    return report

# =============================================================================
# API ENDPOINTS - FILE UPLOADS
# =============================================================================

@api_router.post("/buildings/{building_id}/upload")
async def upload_file(building_id: str, file: UploadFile = File(...), file_type: str = "thermal_image", user: User = Depends(get_current_user)):
    """Upload thermal images or site photos"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    file_id = f"file_{uuid.uuid4().hex[:12]}"
    content = await file.read()
    
    # Store file info in database (content stored as base64 or reference)
    import base64
    file_doc = {
        "file_id": file_id,
        "building_id": building_id,
        "user_id": user.user_id,
        "filename": file.filename,
        "file_type": file_type,
        "content_type": file.content_type,
        "size": len(content),
        "content_base64": base64.b64encode(content).decode('utf-8') if len(content) < 5000000 else None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.files.insert_one(file_doc)
    
    # If thermal image, run analysis
    analysis_result = None
    if file_type == "thermal_image" and file.content_type and file.content_type.startswith("image/"):
        analysis_result = analyze_thermal_image(content, "exterior")
        if analysis_result.get("status") == "success":
            await db.files.update_one(
                {"file_id": file_id},
                {"$set": {"thermal_analysis": analysis_result}}
            )
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "file_type": file_type,
        "message": "File uploaded successfully",
        "thermal_analysis": analysis_result
    }

@api_router.get("/buildings/{building_id}/files")
async def list_files(building_id: str, user: User = Depends(get_current_user)):
    """List uploaded files for a building"""
    files = await db.files.find({"building_id": building_id, "user_id": user.user_id}, {"_id": 0, "content_base64": 0}).to_list(100)
    return files

@api_router.get("/buildings/{building_id}/thermal-analysis/{file_id}")
async def get_thermal_analysis(building_id: str, file_id: str, user: User = Depends(get_current_user)):
    """Get thermal analysis for an uploaded image"""
    file_doc = await db.files.find_one(
        {"file_id": file_id, "building_id": building_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not file_doc:
        raise HTTPException(status_code=404, detail="File not found")
    
    return file_doc.get("thermal_analysis", {"status": "not_analyzed"})

# =============================================================================
# API ENDPOINTS - PDF REPORTS
# =============================================================================

@api_router.get("/buildings/{building_id}/report/pdf")
async def generate_pdf_report(building_id: str, user: User = Depends(get_current_user)):
    """Generate PDF diagnostic report"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    try:
        pdf_bytes = create_pdf_report(
            building_data=building.get("input_data", {}),
            analysis_results=building.get("analysis_results", {}),
            climate_data=building.get("climate_data", {}),
            retrofit_analysis=building.get("retrofit_analysis", []),
            report_type="technical"
        )
        
        filename = f"building_diagnostic_report_{building_id[:8]}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        logger.error(f"PDF generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


@api_router.get("/buildings/{building_id}/report/comprehensive-pdf")
async def generate_comprehensive_pdf_report(building_id: str, user: User = Depends(get_current_user)):
    """Generate comprehensive client-ready PDF report with all sections"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    try:
        input_data = building.get("input_data", {})
        analysis_results = building.get("analysis_results", {})
        climate_data = building.get("climate_data", {})
        
        # Try to get AI diagnosis
        ai_diagnosis = None
        heat_loss_dict = None
        priorities_dict = None
        try:
            from ai_retrofit_analysis import (
                generate_ai_diagnosis_summary, calculate_heat_loss_breakdown,
                generate_retrofit_priority_plan, get_heat_loss_breakdown_dict,
                get_recommendations_dict
            )
            
            # Build data for AI analysis with safe defaults
            building_analysis_data = {
                'year_built': input_data.get('year_built') or 1970,
                'building_form': input_data.get('building_form') or 'semi_detached',
                'wall_type': input_data.get('wall_type') or 'cavity_uninsulated',
                'total_floor_area_m2': float(input_data.get('total_floor_area_m2') or 100),
                'wall_area_m2': float(input_data.get('wall_area_m2') or 200),
                'roof_area_m2': float(input_data.get('roof_area_m2') or 75),
                'floor_area_m2': float(input_data.get('floor_area_m2') or 75),
                'heated_volume_m3': float(input_data.get('heated_volume_m3') or 375),
                'u_wall': float(analysis_results.get('u_values', {}).get('wall') or 1.5),
                'u_roof': float(analysis_results.get('u_values', {}).get('roof') or 0.4),
                'u_floor': float(analysis_results.get('u_values', {}).get('floor') or 0.8),
                'u_window': float(analysis_results.get('u_values', {}).get('window_avg') or 2.8),
                'ach50': float(input_data.get('airtightness_ach50') or 10),
            }
            
            measured_data = {
                'ach50': input_data.get('airtightness_ach50'),
                'heat_flux_u_value': input_data.get('heat_flux_u_value'),
            }
            
            # Calculate heat loss breakdown
            heat_loss = calculate_heat_loss_breakdown(building_analysis_data, measured_data)
            heat_loss_dict = get_heat_loss_breakdown_dict(heat_loss)
            
            # Generate retrofit priorities
            priorities = generate_retrofit_priority_plan(building_analysis_data, measured_data)
            priorities_dict = get_recommendations_dict(priorities)
            
            # Generate AI diagnosis
            ai_diagnosis = await generate_ai_diagnosis_summary(
                building_analysis_data, measured_data, None, heat_loss
            )
            
        except Exception as ai_error:
            logger.warning(f"AI analysis not available: {ai_error}")
        
        # Get thermal defects if available
        thermal_defects = input_data.get('thermal_analysis_results', [])
        if thermal_defects:
            # Flatten if nested
            flattened_defects = []
            for result in thermal_defects:
                if isinstance(result, dict) and 'defects' in result:
                    flattened_defects.extend(result['defects'])
                elif isinstance(result, dict):
                    flattened_defects.append(result)
            thermal_defects = flattened_defects
        
        # Get blower door results
        blower_door_results = {
            'ach50': input_data.get('airtightness_ach50'),
            'test_date': input_data.get('blower_door_test_date'),
            'notes': input_data.get('blower_door_notes'),
        } if input_data.get('blower_door_measured') else None
        
        # Build risk assessment from analysis
        risk_assessment = None
        if analysis_results.get('condensation'):
            cond = analysis_results['condensation']
            risk_assessment = {
                'condensation': {
                    'risk_level': cond.get('condensation_risk', 'medium'),
                    'details': f"Surface temperature {cond.get('surface_temperature')}°C with dew point {cond.get('dew_point')}°C"
                },
                'mould': {
                    'risk_level': cond.get('mould_risk', 'medium'),
                    'affected_areas': ['Window reveals', 'External corners'] if cond.get('mould_risk') == 'high' else []
                },
                'thermal_bridges': {
                    'risk_level': 'medium' if input_data.get('year_built', 1970) < 1990 else 'low',
                    'locations': ['Window/wall junctions', 'Floor/wall junctions', 'Roof/wall junctions']
                }
            }
        
        # Generate client info
        client_info = {
            'name': user.name,
            'email': user.email
        }
        
        # Generate the comprehensive PDF
        pdf_bytes = generate_comprehensive_report(
            building_data=input_data,
            analysis_results=analysis_results,
            climate_data=climate_data,
            ai_diagnosis=ai_diagnosis,
            thermal_defects=thermal_defects,
            heat_loss_breakdown=heat_loss_dict,
            retrofit_priorities=priorities_dict,
            risk_assessment=risk_assessment,
            cost_estimates=None,  # Can be added from contractor estimate
            blower_door_results=blower_door_results,
            thermal_images=input_data.get('thermal_images', []),
            client_info=client_info
        )
        
        building_name = input_data.get('name', 'building').replace(' ', '_')[:20]
        filename = f"RetrofitIQ_Report_{building_name}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        logger.error(f"Comprehensive PDF generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

# =============================================================================
# API ENDPOINTS - MATERIALS DATABASE
# =============================================================================

@api_router.get("/materials")
async def get_materials():
    """Get all building materials from database"""
    return get_all_materials()

@api_router.get("/materials/{category}")
async def get_materials_by_category(category: str):
    """Get materials by category"""
    all_materials = get_all_materials()
    if category not in all_materials:
        raise HTTPException(status_code=404, detail="Category not found")
    return all_materials[category]

@api_router.get("/materials/{category}/{material_id}")
async def get_material(category: str, material_id: str):
    """Get specific material details"""
    material = get_material_by_id(category, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return material

# =============================================================================
# API ENDPOINTS - EMBODIED CARBON
# =============================================================================

class EmbodiedCarbonRequest(BaseModel):
    materials: List[Dict[str, Any]]

@api_router.post("/embodied-carbon/calculate")
async def calc_embodied_carbon(request: EmbodiedCarbonRequest):
    """Calculate embodied carbon for a list of materials"""
    return calculate_embodied_carbon(request.materials)

@api_router.get("/buildings/{building_id}/embodied-carbon")
async def get_building_embodied_carbon(building_id: str, user: User = Depends(get_current_user)):
    """Calculate embodied carbon for building retrofit"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    
    # Estimate retrofit materials based on building data
    wall_area = input_data.get("wall_area_m2", 100)
    roof_area = input_data.get("roof_area_m2", 50)
    window_area = sum(w.get("area_m2", 0) for w in input_data.get("windows", []))
    
    # Calculate embodied carbon for typical retrofit scenarios
    scenarios = []
    
    # Basic retrofit
    basic_carbon = (
        wall_area * 0.1 * INSULATION_MATERIALS["eps"]["density"] * INSULATION_MATERIALS["eps"]["embodied_carbon"] / 1000 +
        roof_area * 0.2 * INSULATION_MATERIALS["mineral_wool"]["density"] * INSULATION_MATERIALS["mineral_wool"]["embodied_carbon"] / 1000
    )
    
    # Deep retrofit
    deep_carbon = (
        wall_area * 0.15 * INSULATION_MATERIALS["mineral_wool_high_density"]["density"] * INSULATION_MATERIALS["mineral_wool_high_density"]["embodied_carbon"] / 1000 +
        roof_area * 0.3 * INSULATION_MATERIALS["mineral_wool"]["density"] * INSULATION_MATERIALS["mineral_wool"]["embodied_carbon"] / 1000 +
        window_area * WINDOW_MATERIALS["triple_glazing_argon"]["embodied_carbon"]
    )
    
    # Passive retrofit
    passive_carbon = (
        wall_area * 0.2 * INSULATION_MATERIALS["wood_fibre"]["density"] * INSULATION_MATERIALS["wood_fibre"]["embodied_carbon"] / 1000 +
        roof_area * 0.4 * INSULATION_MATERIALS["cellulose"]["density"] * INSULATION_MATERIALS["cellulose"]["embodied_carbon"] / 1000 +
        window_area * WINDOW_MATERIALS["triple_glazing_krypton"]["embodied_carbon"]
    )
    
    # Calculate operational carbon savings
    annual_co2 = analysis.get("energy", {}).get("co2_emissions_kg", 0)
    
    return {
        "building_id": building_id,
        "retrofit_scenarios": [
            {
                "name": "Basic Retrofit",
                "embodied_carbon_kg": round(basic_carbon, 1),
                "annual_operational_savings_kg": round(annual_co2 * 0.3, 1),
                "carbon_payback_years": round(basic_carbon / (annual_co2 * 0.3), 1) if annual_co2 > 0 else 0
            },
            {
                "name": "Deep Retrofit",
                "embodied_carbon_kg": round(deep_carbon, 1),
                "annual_operational_savings_kg": round(annual_co2 * 0.6, 1),
                "carbon_payback_years": round(deep_carbon / (annual_co2 * 0.6), 1) if annual_co2 > 0 else 0
            },
            {
                "name": "Passive Retrofit (Low Carbon Materials)",
                "embodied_carbon_kg": round(passive_carbon, 1),
                "annual_operational_savings_kg": round(annual_co2 * 0.85, 1),
                "carbon_payback_years": round(passive_carbon / (annual_co2 * 0.85), 1) if annual_co2 > 0 else 0
            }
        ],
        "current_annual_co2_kg": round(annual_co2, 1),
        "lifetime_analysis_years": 30
    }

# =============================================================================
# API ENDPOINTS - RETROFIT COST INTELLIGENCE
# =============================================================================

@api_router.get("/buildings/{building_id}/cost-estimate")
async def get_retrofit_cost_estimate(building_id: str, user: User = Depends(get_current_user)):
    """Get detailed retrofit cost estimate based on building and location"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    country = input_data.get("country", "GB")
    
    wall_area = input_data.get("wall_area_m2", 100)
    roof_area = input_data.get("roof_area_m2", 50)
    floor_area = input_data.get("total_floor_area_m2", 100)
    window_area = sum(w.get("area_m2", 0) for w in input_data.get("windows", []))
    
    # Base costs (EUR)
    base_costs = {
        "ewi_basic": wall_area * 120,  # EWI with EPS
        "ewi_premium": wall_area * 180,  # EWI with mineral wool
        "iwi": wall_area * 0.4 * 85,  # Internal wall insulation (40% of walls)
        "roof_insulation": roof_area * 45,
        "floor_insulation": floor_area * 55,
        "windows_double": window_area * 450,
        "windows_triple": window_area * 750,
        "mvhr": floor_area * 35 + 3500,  # Per m² + unit cost
        "airtightness": floor_area * 15,
        "labour_percentage": 0.45
    }
    
    # Apply regional factors
    regional = get_regional_cost(1, country)
    labour_factor = regional["labour_factor"]
    materials_factor = regional["materials_factor"]
    
    scenarios = [
        {
            "name": "Option 1 - Basic Improvements",
            "measures": ["Loft insulation", "Cavity wall insulation (if applicable)", "Draught proofing"],
            "material_cost": round((base_costs["roof_insulation"] * 0.5 + base_costs["airtightness"]) * materials_factor, 0),
            "labour_cost": round((base_costs["roof_insulation"] * 0.5 + base_costs["airtightness"]) * base_costs["labour_percentage"] * labour_factor, 0),
        },
        {
            "name": "Option 2 - Standard Retrofit",
            "measures": ["External wall insulation (EPS)", "Double glazing upgrade", "Roof insulation", "Basic airtightness"],
            "material_cost": round((base_costs["ewi_basic"] + base_costs["windows_double"] + base_costs["roof_insulation"]) * materials_factor, 0),
            "labour_cost": round((base_costs["ewi_basic"] + base_costs["windows_double"] + base_costs["roof_insulation"]) * base_costs["labour_percentage"] * labour_factor, 0),
        },
        {
            "name": "Option 3 - Deep Retrofit",
            "measures": ["External wall insulation (mineral wool)", "Triple glazing", "Full roof insulation", "MVHR", "Airtightness"],
            "material_cost": round((base_costs["ewi_premium"] + base_costs["windows_triple"] + base_costs["roof_insulation"] + base_costs["mvhr"] * 0.6 + base_costs["airtightness"]) * materials_factor, 0),
            "labour_cost": round((base_costs["ewi_premium"] + base_costs["windows_triple"] + base_costs["roof_insulation"] + base_costs["mvhr"] * 0.4 + base_costs["airtightness"]) * base_costs["labour_percentage"] * labour_factor, 0),
        },
        {
            "name": "Option 4 - Passive House Level",
            "measures": ["Premium EWI system", "Passive House certified windows", "Enhanced roof insulation", "Certified MVHR", "Full airtightness package", "Floor insulation"],
            "material_cost": round((base_costs["ewi_premium"] * 1.3 + base_costs["windows_triple"] * 1.4 + base_costs["roof_insulation"] * 1.5 + base_costs["mvhr"] * 0.6 + base_costs["airtightness"] * 2 + base_costs["floor_insulation"]) * materials_factor, 0),
            "labour_cost": round((base_costs["ewi_premium"] * 1.3 + base_costs["windows_triple"] * 1.4 + base_costs["roof_insulation"] * 1.5 + base_costs["mvhr"] * 0.4 + base_costs["airtightness"] * 2 + base_costs["floor_insulation"]) * base_costs["labour_percentage"] * labour_factor, 0),
        }
    ]
    
    for scenario in scenarios:
        scenario["total_cost"] = scenario["material_cost"] + scenario["labour_cost"]
        scenario["cost_per_m2"] = round(scenario["total_cost"] / floor_area, 0)
        scenario["currency"] = regional["currency"]
    
    return {
        "building_id": building_id,
        "country": country,
        "floor_area_m2": floor_area,
        "cost_estimates": scenarios,
        "regional_factors": {
            "labour_factor": labour_factor,
            "materials_factor": materials_factor,
            "currency": regional["currency"]
        },
        "disclaimer": "Costs are estimates based on typical retrofit projects. Actual costs may vary."
    }

# =============================================================================
# API ENDPOINTS - RETROFIT BENCHMARKS
# =============================================================================

@api_router.get("/benchmarks")
async def get_retrofit_benchmarks(building_type: Optional[str] = None, retrofit_type: Optional[str] = None):
    """Get retrofit benchmark case studies"""
    benchmarks = RETROFIT_BENCHMARKS
    
    if building_type:
        benchmarks = [b for b in benchmarks if b["building_type"] == building_type]
    
    if retrofit_type:
        benchmarks = [b for b in benchmarks if b["retrofit_type"] == retrofit_type]
    
    return {
        "total": len(benchmarks),
        "benchmarks": benchmarks
    }

@api_router.get("/buildings/{building_id}/benchmark-comparison")
async def compare_to_benchmarks(building_id: str, user: User = Depends(get_current_user)):
    """Compare building to benchmark database"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    
    building_type = input_data.get("building_type", "residential")
    energy_intensity = analysis.get("energy", {}).get("energy_intensity_kwh_m2", 0)
    
    # Find similar benchmarks
    similar = [b for b in RETROFIT_BENCHMARKS if b["building_type"] == building_type]
    
    if not similar:
        similar = RETROFIT_BENCHMARKS
    
    avg_before = sum(b["before_energy_kwh_m2"] for b in similar) / len(similar)
    avg_after = sum(b["after_energy_kwh_m2"] for b in similar) / len(similar)
    avg_cost = sum(b["cost_per_m2_eur"] for b in similar) / len(similar)
    
    return {
        "building_id": building_id,
        "current_energy_intensity": round(energy_intensity, 1),
        "benchmark_comparison": {
            "average_before_retrofit": round(avg_before, 1),
            "average_after_retrofit": round(avg_after, 1),
            "your_building_vs_average": "better" if energy_intensity < avg_before else "worse",
            "potential_after_retrofit": round(avg_after, 1),
            "average_cost_per_m2": round(avg_cost, 0)
        },
        "similar_projects": similar[:3],
        "total_benchmarks": len(similar)
    }

# =============================================================================
# API ENDPOINTS - PROJECT COMPARISON
# =============================================================================

@api_router.post("/buildings/compare")
async def compare_buildings(building_ids: List[str], user: User = Depends(get_current_user)):
    """Compare multiple buildings side by side"""
    if len(building_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 buildings required for comparison")
    if len(building_ids) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 buildings can be compared")
    
    buildings = []
    for bid in building_ids:
        building = await db.buildings.find_one({"building_id": bid, "user_id": user.user_id}, {"_id": 0})
        if building:
            buildings.append(building)
    
    if len(buildings) < 2:
        raise HTTPException(status_code=404, detail="Not enough buildings found")
    
    comparison = []
    for b in buildings:
        input_data = b.get("input_data", {})
        analysis = b.get("analysis_results", {})
        health = analysis.get("building_health_score", {})
        energy = analysis.get("energy", {})
        
        comparison.append({
            "building_id": b.get("building_id"),
            "name": input_data.get("name", "Unknown"),
            "location": f"{input_data.get('city', '')}, {input_data.get('country', '')}",
            "floor_area_m2": input_data.get("total_floor_area_m2", 0),
            "year_built": input_data.get("year_built", 0),
            "health_score": round(health.get("overall", 0), 1),
            "epc_rating": analysis.get("epc_rating", "N/A"),
            "energy_intensity_kwh_m2": round(energy.get("energy_intensity_kwh_m2", 0), 1),
            "annual_energy_kwh": round(energy.get("annual_demand_kwh", 0), 0),
            "co2_emissions_kg": round(energy.get("co2_emissions_kg", 0), 0),
            "wall_u_value": round(analysis.get("u_values", {}).get("wall", 0), 3),
            "airtightness_ach50": input_data.get("airtightness_ach50", "N/A")
        })
    
    # Calculate averages and rankings
    avg_health = sum(c["health_score"] for c in comparison) / len(comparison)
    avg_energy = sum(c["energy_intensity_kwh_m2"] for c in comparison) / len(comparison)
    
    # Rank by health score
    for c in comparison:
        c["health_rank"] = sorted([x["health_score"] for x in comparison], reverse=True).index(c["health_score"]) + 1
        c["energy_rank"] = sorted([x["energy_intensity_kwh_m2"] for x in comparison]).index(c["energy_intensity_kwh_m2"]) + 1
    
    return {
        "buildings": comparison,
        "summary": {
            "average_health_score": round(avg_health, 1),
            "average_energy_intensity": round(avg_energy, 1),
            "best_performer": max(comparison, key=lambda x: x["health_score"])["name"],
            "worst_performer": min(comparison, key=lambda x: x["health_score"])["name"]
        }
    }

# =============================================================================
# API ENDPOINTS - DIGITAL TWIN
# =============================================================================

@api_router.post("/buildings/{building_id}/digital-twin")
async def create_digital_twin(building_id: str, user: User = Depends(get_current_user)):
    """Create or update digital twin for building"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    now = datetime.now(timezone.utc)
    
    # Create digital twin record
    twin_data = {
        "twin_id": f"twin_{uuid.uuid4().hex[:12]}",
        "building_id": building_id,
        "user_id": user.user_id,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
        "geometry": {
            "floor_area_m2": building["input_data"].get("total_floor_area_m2"),
            "heated_volume_m3": building["input_data"].get("heated_volume_m3"),
            "wall_area_m2": building["input_data"].get("wall_area_m2"),
            "roof_area_m2": building["input_data"].get("roof_area_m2")
        },
        "materials": {
            "wall_layers": building["input_data"].get("wall_layers", []),
            "windows": building["input_data"].get("windows", [])
        },
        "performance_history": [
            {
                "date": now.isoformat(),
                "type": "baseline",
                "health_score": building["analysis_results"].get("building_health_score", {}).get("overall", 0),
                "energy_intensity": building["analysis_results"].get("energy", {}).get("energy_intensity_kwh_m2", 0),
                "epc_rating": building["analysis_results"].get("epc_rating", "N/A")
            }
        ],
        "retrofit_history": [],
        "measurements": []
    }
    
    # Upsert digital twin
    await db.digital_twins.update_one(
        {"building_id": building_id, "user_id": user.user_id},
        {"$set": twin_data},
        upsert=True
    )
    
    return twin_data

@api_router.get("/buildings/{building_id}/digital-twin")
async def get_digital_twin(building_id: str, user: User = Depends(get_current_user)):
    """Get digital twin data"""
    twin = await db.digital_twins.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not twin:
        raise HTTPException(status_code=404, detail="Digital twin not found. Create one first.")
    return twin

@api_router.post("/buildings/{building_id}/digital-twin/measurement")
async def add_measurement_to_twin(building_id: str, measurement: Dict[str, Any], user: User = Depends(get_current_user)):
    """Add measurement data to digital twin"""
    measurement_doc = {
        "measurement_id": f"meas_{uuid.uuid4().hex[:8]}",
        "date": datetime.now(timezone.utc).isoformat(),
        "type": measurement.get("type", "general"),
        "value": measurement.get("value"),
        "unit": measurement.get("unit"),
        "notes": measurement.get("notes", "")
    }
    
    await db.digital_twins.update_one(
        {"building_id": building_id, "user_id": user.user_id},
        {"$push": {"measurements": measurement_doc}}
    )
    
    return {"message": "Measurement added", "measurement": measurement_doc}

# =============================================================================
# API ENDPOINTS - RETROFIT RISK ASSESSMENT
# =============================================================================

@api_router.get("/buildings/{building_id}/retrofit-risks")
async def assess_retrofit_risks(building_id: str, user: User = Depends(get_current_user)):
    """Assess potential risks of retrofit strategies"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    climate = building.get("climate_data", {})
    
    risks = []
    warnings = []
    
    # Check for interstitial condensation risk with IWI
    wall_u = analysis.get("u_values", {}).get("wall", 1.0)
    humidity = climate.get("avg_humidity", 70)
    
    if wall_u > 0.5 and humidity > 70:
        risks.append({
            "type": "interstitial_condensation",
            "severity": "high",
            "title": "Interstitial Condensation Risk with Internal Wall Insulation",
            "description": "Adding internal wall insulation to a poorly insulated wall in high humidity conditions may cause condensation within the wall structure.",
            "mitigation": [
                "Use intelligent vapour control membrane",
                "Consider external wall insulation instead",
                "Ensure adequate ventilation",
                "Use breathable insulation materials (wood fibre, sheep wool)"
            ]
        })
    
    # Check for moisture accumulation
    ach50 = input_data.get("airtightness_ach50", 10)
    vent_type = input_data.get("ventilation_type", "natural")
    
    if ach50 < 5 and vent_type == "natural":
        risks.append({
            "type": "moisture_accumulation",
            "severity": "high",
            "title": "Moisture Accumulation Risk",
            "description": "Improving airtightness without mechanical ventilation may lead to moisture buildup and poor air quality.",
            "mitigation": [
                "Install MVHR (Mechanical Ventilation with Heat Recovery)",
                "At minimum, install continuous mechanical extract ventilation",
                "Monitor relative humidity levels",
                "Ensure bathroom and kitchen extracts are adequate"
            ]
        })
    
    # Check for thermal bridge issues at windows
    windows = input_data.get("windows", [])
    avg_window_u = sum(w.get("u_value", 2.8) for w in windows) / len(windows) if windows else 2.8
    
    if wall_u < 0.3 and avg_window_u > 1.5:
        risks.append({
            "type": "thermal_bridge",
            "severity": "medium",
            "title": "Thermal Bridge Risk at Windows",
            "description": "High-performance walls with lower-performance windows may create thermal bridging at window reveals and frames.",
            "mitigation": [
                "Insulate window reveals",
                "Upgrade windows to match wall performance",
                "Use insulated window sills",
                "Consider triple glazing with thermal break frames"
            ]
        })
    
    # Check for floor slab thermal bridge
    floor_area = input_data.get("floor_area_m2", 75)
    wall_area = input_data.get("wall_area_m2", 200)
    
    if floor_area / wall_area < 0.4:  # Typical house ratio
        warnings.append({
            "type": "floor_thermal_bridge",
            "severity": "low",
            "title": "Floor Slab Thermal Bridge",
            "description": "External wall insulation without floor edge insulation creates a thermal bridge at the wall-floor junction.",
            "mitigation": [
                "Install perimeter floor insulation",
                "Use thermal break at wall-floor junction",
                "Consider internal floor edge insulation if external not possible"
            ]
        })
    
    # Ventilation imbalance risk
    if vent_type == "MVHR" and ach50 > 3:
        warnings.append({
            "type": "ventilation_imbalance",
            "severity": "medium",
            "title": "MVHR Efficiency Reduced",
            "description": "MVHR systems are less effective in leaky buildings. Air bypasses the heat exchanger through gaps.",
            "mitigation": [
                "Improve airtightness to ACH50 < 3",
                "Seal all service penetrations",
                "Install airtight layer throughout envelope",
                "Commission MVHR system after airtightness improvements"
            ]
        })
    
    # Calculate overall risk score
    risk_score = 100
    for r in risks:
        if r["severity"] == "high":
            risk_score -= 25
        elif r["severity"] == "medium":
            risk_score -= 15
    for w in warnings:
        if w["severity"] == "medium":
            risk_score -= 8
        else:
            risk_score -= 4
    
    return {
        "building_id": building_id,
        "risk_assessment_score": max(0, risk_score),
        "risk_level": "low" if risk_score >= 80 else "medium" if risk_score >= 50 else "high",
        "critical_risks": risks,
        "warnings": warnings,
        "total_issues": len(risks) + len(warnings),
        "recommendation": "Address critical risks before proceeding with retrofit" if risks else "Proceed with retrofit, addressing warnings as budget allows"
    }

# =============================================================================
# API ENDPOINTS - RETROFIT ROADMAP
# =============================================================================

@api_router.get("/buildings/{building_id}/retrofit-roadmap")
async def generate_retrofit_roadmap(building_id: str, budget_eur: Optional[int] = None, user: User = Depends(get_current_user)):
    """Generate phased retrofit roadmap"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    
    floor_area = input_data.get("total_floor_area_m2", 100)
    wall_area = input_data.get("wall_area_m2", 200)
    roof_area = input_data.get("roof_area_m2", 75)
    
    # Define retrofit phases
    phases = [
        {
            "phase": 1,
            "name": "Quick Wins",
            "duration": "1-2 months",
            "measures": [
                {"name": "Draught proofing", "cost": floor_area * 8, "energy_saving_percent": 5},
                {"name": "Loft insulation top-up", "cost": roof_area * 25, "energy_saving_percent": 8},
                {"name": "Hot water cylinder insulation", "cost": 150, "energy_saving_percent": 2}
            ],
            "priority": "immediate"
        },
        {
            "phase": 2,
            "name": "Building Fabric",
            "duration": "3-6 months",
            "measures": [
                {"name": "Wall insulation", "cost": wall_area * 120, "energy_saving_percent": 25},
                {"name": "Floor insulation", "cost": floor_area * 45, "energy_saving_percent": 8}
            ],
            "priority": "high"
        },
        {
            "phase": 3,
            "name": "Windows & Doors",
            "duration": "1-2 months",
            "measures": [
                {"name": "Window replacement", "cost": floor_area * 60, "energy_saving_percent": 10},
                {"name": "Door upgrades", "cost": 2500, "energy_saving_percent": 2}
            ],
            "priority": "medium"
        },
        {
            "phase": 4,
            "name": "Ventilation & Services",
            "duration": "2-4 weeks",
            "measures": [
                {"name": "MVHR installation", "cost": floor_area * 35 + 3500, "energy_saving_percent": 15},
                {"name": "Airtightness improvements", "cost": floor_area * 15, "energy_saving_percent": 5}
            ],
            "priority": "high"
        },
        {
            "phase": 5,
            "name": "Renewable Energy",
            "duration": "1-2 weeks",
            "measures": [
                {"name": "Solar PV (if suitable)", "cost": 6000, "energy_saving_percent": 20},
                {"name": "Heat pump (if suitable)", "cost": 12000, "energy_saving_percent": 30}
            ],
            "priority": "future"
        }
    ]
    
    # Calculate totals and running performance
    total_cost = 0
    cumulative_savings = 0
    current_energy = analysis.get("energy", {}).get("annual_demand_kwh", 15000)
    
    for phase in phases:
        phase_cost = sum(m["cost"] for m in phase["measures"])
        phase_savings = sum(m["energy_saving_percent"] for m in phase["measures"])
        
        phase["total_cost"] = round(phase_cost, 0)
        phase["energy_saving_percent"] = phase_savings
        
        total_cost += phase_cost
        cumulative_savings += phase_savings
        
        energy_after = current_energy * (1 - phase_savings/100)
        phase["energy_after_kwh"] = round(energy_after, 0)
        phase["cumulative_savings_percent"] = round(cumulative_savings, 1)
        phase["co2_reduction_kg"] = round(current_energy * phase_savings/100 * 0.2, 0)
        
        current_energy = energy_after
    
    return {
        "building_id": building_id,
        "roadmap": phases,
        "summary": {
            "total_investment": round(total_cost, 0),
            "total_energy_reduction_percent": round(cumulative_savings, 1),
            "estimated_final_energy_kwh": round(current_energy, 0),
            "recommended_start": phases[0]["name"]
        },
        "budget_guidance": f"For a budget of €{budget_eur:,}, focus on phases 1-2" if budget_eur and budget_eur < total_cost/2 else "Full retrofit recommended for maximum savings"
    }

# =============================================================================
# API ENDPOINTS - PASSIVE HOUSE PATHWAY
# =============================================================================

@api_router.get("/buildings/{building_id}/passive-house-pathway")
async def get_passive_house_pathway(building_id: str, user: User = Depends(get_current_user)):
    """Get pathway to Passive House / EnerPHit / Low Energy Building standards"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    climate = building.get("climate_data", {})
    
    energy_intensity = analysis.get("energy", {}).get("energy_intensity_kwh_m2", 150)
    ach50 = input_data.get("airtightness_ach50", 10)
    wall_u = analysis.get("u_values", {}).get("wall", 1.0)
    window_u = analysis.get("u_values", {}).get("window_avg", 2.8)
    
    # Define standards
    standards = [
        {
            "name": "Passive House Classic",
            "targets": {
                "heating_demand_kwh_m2": 15,
                "primary_energy_kwh_m2": 120,
                "airtightness_ach50": 0.6,
                "wall_u_value": 0.15,
                "window_u_value": 0.8
            },
            "current_gap": {
                "energy": max(0, energy_intensity - 15),
                "airtightness": max(0, ach50 - 0.6),
                "wall_u": max(0, wall_u - 0.15),
                "window_u": max(0, window_u - 0.8)
            },
            "feasibility": "challenging" if energy_intensity > 100 else "possible" if energy_intensity > 50 else "achievable"
        },
        {
            "name": "EnerPHit (Retrofit Standard)",
            "targets": {
                "heating_demand_kwh_m2": 25,
                "primary_energy_kwh_m2": 120,
                "airtightness_ach50": 1.0,
                "wall_u_value": 0.35,
                "window_u_value": 0.85
            },
            "current_gap": {
                "energy": max(0, energy_intensity - 25),
                "airtightness": max(0, ach50 - 1.0),
                "wall_u": max(0, wall_u - 0.35),
                "window_u": max(0, window_u - 0.85)
            },
            "feasibility": "challenging" if energy_intensity > 150 else "possible" if energy_intensity > 75 else "achievable"
        },
        {
            "name": "Low Energy Building",
            "targets": {
                "heating_demand_kwh_m2": 50,
                "airtightness_ach50": 3.0,
                "wall_u_value": 0.25,
                "window_u_value": 1.4
            },
            "current_gap": {
                "energy": max(0, energy_intensity - 50),
                "airtightness": max(0, ach50 - 3.0),
                "wall_u": max(0, wall_u - 0.25),
                "window_u": max(0, window_u - 1.4)
            },
            "feasibility": "challenging" if energy_intensity > 200 else "possible" if energy_intensity > 100 else "achievable"
        }
    ]
    
    # Recommend achievable standard
    recommended = None
    for std in standards:
        if std["feasibility"] == "achievable":
            recommended = std["name"]
            break
    if not recommended:
        for std in standards:
            if std["feasibility"] == "possible":
                recommended = std["name"]
                break
    
    return {
        "building_id": building_id,
        "current_performance": {
            "energy_intensity_kwh_m2": round(energy_intensity, 1),
            "airtightness_ach50": ach50,
            "wall_u_value": round(wall_u, 3),
            "window_u_value": round(window_u, 3)
        },
        "standards": standards,
        "recommended_target": recommended or "Low Energy Building",
        "key_improvements_needed": [
            f"Reduce wall U-value from {wall_u:.2f} to 0.15-0.35 W/(m²K)",
            f"Improve airtightness from {ach50} to 0.6-3.0 ACH50",
            f"Upgrade windows to U-value 0.8-1.4 W/(m²K)",
            "Install MVHR with 75%+ heat recovery"
        ]
    }

# =============================================================================
# API ENDPOINTS - MEASUREMENT CALIBRATION
# =============================================================================

class CalibrationData(BaseModel):
    blower_door_ach50: Optional[float] = None
    heat_flux_u_value: Optional[float] = None
    humidity_readings: Optional[List[float]] = None
    temperature_readings: Optional[List[float]] = None
    airflow_measurements: Optional[Dict[str, float]] = None

@api_router.post("/buildings/{building_id}/calibrate")
async def calibrate_building_model(building_id: str, calibration: CalibrationData, user: User = Depends(get_current_user)):
    """Calibrate building model with real measurements"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    
    calibration_results = {
        "calibration_date": datetime.now(timezone.utc).isoformat(),
        "measurements_used": [],
        "model_adjustments": [],
        "confidence_level": "low"
    }
    
    confidence_score = 0
    
    # Calibrate with blower door
    if calibration.blower_door_ach50:
        original_ach = input_data.get("airtightness_ach50", 10)
        measured_ach = calibration.blower_door_ach50
        
        calibration_results["measurements_used"].append({
            "type": "blower_door",
            "measured_value": measured_ach,
            "original_estimate": original_ach,
            "adjustment": round(measured_ach - original_ach, 2)
        })
        
        # Update input data
        input_data["airtightness_ach50"] = measured_ach
        calibration_results["model_adjustments"].append(f"Airtightness updated from {original_ach} to {measured_ach} ACH50")
        confidence_score += 30
    
    # Calibrate with heat flux
    if calibration.heat_flux_u_value:
        original_u = analysis.get("u_values", {}).get("wall", 1.0)
        measured_u = calibration.heat_flux_u_value
        
        calibration_results["measurements_used"].append({
            "type": "heat_flux",
            "measured_value": measured_u,
            "calculated_value": original_u,
            "adjustment": round(measured_u - original_u, 3)
        })
        
        input_data["heat_flux_u_value"] = measured_u
        calibration_results["model_adjustments"].append(f"Wall U-value calibrated from {original_u:.3f} to {measured_u:.3f} W/(m²K)")
        confidence_score += 40
    
    # Calibrate with humidity
    if calibration.humidity_readings:
        avg_humidity = sum(calibration.humidity_readings) / len(calibration.humidity_readings)
        calibration_results["measurements_used"].append({
            "type": "humidity",
            "average_reading": round(avg_humidity, 1),
            "readings_count": len(calibration.humidity_readings)
        })
        confidence_score += 15
    
    # Calibrate with temperature
    if calibration.temperature_readings:
        avg_temp = sum(calibration.temperature_readings) / len(calibration.temperature_readings)
        calibration_results["measurements_used"].append({
            "type": "temperature",
            "average_reading": round(avg_temp, 1),
            "readings_count": len(calibration.temperature_readings)
        })
        confidence_score += 15
    
    # Set confidence level
    if confidence_score >= 70:
        calibration_results["confidence_level"] = "high"
    elif confidence_score >= 40:
        calibration_results["confidence_level"] = "medium"
    else:
        calibration_results["confidence_level"] = "low"
    
    calibration_results["confidence_score"] = confidence_score
    
    # Recalculate analysis with calibrated data
    climate_data = ClimateData(**building.get("climate_data", {}))
    new_analysis = perform_building_analysis(BuildingInput(**input_data), climate_data)
    
    # Update building with calibrated data
    await db.buildings.update_one(
        {"building_id": building_id},
        {"$set": {
            "input_data": input_data,
            "analysis_results": new_analysis,
            "calibration": calibration_results,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    return {
        "building_id": building_id,
        "calibration": calibration_results,
        "updated_analysis": new_analysis
    }

# =============================================================================
# API ENDPOINTS - DYNAMIC OPTIMIZATION
# =============================================================================

@api_router.get("/buildings/{building_id}/optimize-retrofit")
async def optimize_retrofit_strategy(
    building_id: str,
    max_budget: Optional[int] = None,
    target_energy_reduction: Optional[int] = None,
    prioritize: str = "cost_effectiveness",
    user: User = Depends(get_current_user)
):
    """Find optimal retrofit strategy based on constraints"""
    building = await db.buildings.find_one({"building_id": building_id, "user_id": user.user_id}, {"_id": 0})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    analysis = building.get("analysis_results", {})
    
    floor_area = input_data.get("total_floor_area_m2", 100)
    wall_area = input_data.get("wall_area_m2", 200)
    
    # Define individual measures with cost-benefit
    measures = [
        {"id": "loft_insulation", "name": "Loft Insulation", "cost": floor_area * 25, "energy_saving": 8, "co2_saving": 5, "complexity": 1},
        {"id": "draught_proof", "name": "Draught Proofing", "cost": floor_area * 8, "energy_saving": 5, "co2_saving": 3, "complexity": 1},
        {"id": "ewi_basic", "name": "External Wall Insulation (Basic)", "cost": wall_area * 120, "energy_saving": 25, "co2_saving": 20, "complexity": 3},
        {"id": "ewi_premium", "name": "External Wall Insulation (Premium)", "cost": wall_area * 180, "energy_saving": 35, "co2_saving": 28, "complexity": 3},
        {"id": "windows_double", "name": "Double Glazing Upgrade", "cost": floor_area * 45, "energy_saving": 8, "co2_saving": 6, "complexity": 2},
        {"id": "windows_triple", "name": "Triple Glazing", "cost": floor_area * 75, "energy_saving": 12, "co2_saving": 10, "complexity": 2},
        {"id": "mvhr", "name": "MVHR System", "cost": floor_area * 35 + 3500, "energy_saving": 15, "co2_saving": 12, "complexity": 2},
        {"id": "floor_insulation", "name": "Floor Insulation", "cost": floor_area * 45, "energy_saving": 6, "co2_saving": 5, "complexity": 2},
    ]
    
    # Calculate cost-effectiveness for each measure
    for m in measures:
        m["cost_per_percent_saving"] = m["cost"] / m["energy_saving"]
        m["cost_per_co2_kg"] = m["cost"] / (m["co2_saving"] * 10)  # Assuming 10x multiplier for annual savings
    
    # Sort by prioritization
    if prioritize == "cost_effectiveness":
        measures.sort(key=lambda x: x["cost_per_percent_saving"])
    elif prioritize == "energy_reduction":
        measures.sort(key=lambda x: -x["energy_saving"])
    elif prioritize == "carbon_reduction":
        measures.sort(key=lambda x: -x["co2_saving"])
    elif prioritize == "simplicity":
        measures.sort(key=lambda x: x["complexity"])
    
    # Select optimal combination
    selected = []
    total_cost = 0
    total_energy = 0
    total_co2 = 0
    
    for m in measures:
        if max_budget and total_cost + m["cost"] > max_budget:
            continue
        if target_energy_reduction and total_energy >= target_energy_reduction:
            break
        
        selected.append(m)
        total_cost += m["cost"]
        total_energy += m["energy_saving"]
        total_co2 += m["co2_saving"]
    
    return {
        "building_id": building_id,
        "optimization_criteria": {
            "prioritize": prioritize,
            "max_budget": max_budget,
            "target_energy_reduction": target_energy_reduction
        },
        "optimal_strategy": {
            "measures": [{"id": m["id"], "name": m["name"], "cost": round(m["cost"], 0)} for m in selected],
            "total_cost": round(total_cost, 0),
            "total_energy_reduction_percent": total_energy,
            "total_co2_reduction_percent": total_co2,
            "average_payback_years": round(total_cost / (analysis.get("energy", {}).get("annual_demand_kwh", 10000) * total_energy/100 * 0.1), 1)
        },
        "all_measures_ranked": measures
    }

# =============================================================================
# API ENDPOINTS - QUICK DIAGNOSTIC
# =============================================================================

class QuickDiagnosticRequest(BaseModel):
    city: str
    country: str
    building_type: str
    year_built: int
    floor_area_m2: float
    wall_type: str
    heating_degree_days: Optional[float] = None

@api_router.post("/quick-diagnostic")
async def run_quick_diagnostic(request: QuickDiagnosticRequest):
    """Run quick building diagnostic based on minimal inputs"""
    try:
        result = quick_diagnostic(
            city=request.city,
            country=request.country,
            building_type=request.building_type,
            year_built=request.year_built,
            floor_area_m2=request.floor_area_m2,
            wall_type=request.wall_type,
            heating_degree_days=request.heating_degree_days
        )
        return result
    except Exception as e:
        logger.error(f"Quick diagnostic error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/quick-diagnostic/wall-types")
async def get_wall_types():
    """Get available wall types for quick diagnostic"""
    return WALL_TYPE_DEFAULTS

@api_router.get("/quick-diagnostic/building-types")
async def get_building_types():
    """Get available building types for quick diagnostic"""
    return BUILDING_TYPE_FACTORS

@api_router.post("/quick-diagnostic/pdf")
async def generate_quick_assessment_pdf(request: QuickDiagnosticRequest):
    """Generate one-page Quick Assessment PDF report"""
    try:
        # Run diagnostic first
        result = quick_diagnostic(
            city=request.city,
            country=request.country,
            building_type=request.building_type,
            year_built=request.year_built,
            floor_area_m2=request.floor_area_m2,
            wall_type=request.wall_type,
            heating_degree_days=request.heating_degree_days
        )
        
        # Generate PDF
        pdf_bytes = create_quick_assessment_pdf(result)
        
        # Return as downloadable file
        from fastapi.responses import Response
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=quick_assessment_{request.city.lower().replace(' ', '_')}_{request.building_type}.pdf"
            }
        )
    except Exception as e:
        logger.error(f"Quick assessment PDF generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# API ENDPOINTS - WALL ASSEMBLY BUILDER
# =============================================================================

@api_router.get("/wall-assembly/templates")
async def get_wall_templates():
    """Get all available wall type templates"""
    return get_wall_type_templates()

@api_router.get("/wall-assembly/materials")
async def get_wall_materials():
    """Get all materials available for wall assembly"""
    return get_assembly_materials()

@api_router.get("/wall-assembly/cavity-configs")
async def get_cavity_configs():
    """Get cavity configuration options"""
    return get_cavity_configurations()

class WallAssemblyRequest(BaseModel):
    wall_type: str
    customizations: Optional[Dict[str, Any]] = None

@api_router.post("/wall-assembly/create-from-template")
async def create_wall_from_template(request: WallAssemblyRequest):
    """Create a wall assembly from a template"""
    try:
        assembly = create_assembly_from_template(
            wall_type=request.wall_type,
            customizations=request.customizations
        )
        return assembly.model_dump()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

class WallAssemblyCalcRequest(BaseModel):
    name: str
    wall_type: str
    layers: List[Dict[str, Any]]
    cavity_config: Optional[str] = None
    notes: Optional[str] = None

@api_router.post("/wall-assembly/calculate")
async def calculate_assembly_u_value(request: WallAssemblyCalcRequest):
    """Calculate U-value for a custom wall assembly"""
    try:
        layers = [WallLayerCalc(**layer) for layer in request.layers]
        assembly = WallAssemblyCalc(
            name=request.name,
            wall_type=request.wall_type,
            layers=layers,
            cavity_config=request.cavity_config,
            notes=request.notes
        )
        
        u_value_result = calc_wall_u(assembly)
        vapour_result = calculate_vapour_resistance(assembly)
        
        return {
            "assembly": assembly.model_dump(),
            "thermal_analysis": u_value_result,
            "vapour_analysis": vapour_result
        }
    except Exception as e:
        logger.error(f"Wall assembly calculation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class RetrofitInsulationRequest(BaseModel):
    wall_type: str
    insulation_type: str
    insulation_thickness_mm: float
    location: str = "external"  # external, internal, cavity

@api_router.post("/wall-assembly/retrofit-u-value")
async def calculate_retrofit(request: RetrofitInsulationRequest):
    """Calculate U-value improvement with retrofit insulation"""
    try:
        existing_assembly = create_assembly_from_template(request.wall_type)
        result = calculate_retrofit_u_value(
            existing_assembly=existing_assembly,
            insulation_type=request.insulation_type,
            insulation_thickness_mm=request.insulation_thickness_mm,
            location=request.location
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Retrofit calculation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class InsulationThicknessRequest(BaseModel):
    target_u_value: float
    wall_type: str
    insulation_type: str
    location: str = "external"
    max_thickness_mm: float = 300

@api_router.post("/wall-assembly/recommend-thickness")
async def recommend_thickness(request: InsulationThicknessRequest):
    """Recommend insulation thickness to achieve target U-value"""
    try:
        existing_assembly = create_assembly_from_template(request.wall_type)
        result = recommend_insulation_thickness(
            target_u_value=request.target_u_value,
            existing_assembly=existing_assembly,
            insulation_type=request.insulation_type,
            location=request.location,
            max_thickness_mm=request.max_thickness_mm
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Thickness recommendation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# API ENDPOINTS - CONSTRUCTION DETAILS
# =============================================================================

@api_router.get("/construction-details/junctions")
async def list_junction_types():
    """Get all available junction detail types"""
    return get_all_junction_types()

@api_router.get("/construction-details/junctions/{junction_type}")
async def get_junction(junction_type: str):
    """Get construction detail for a specific junction"""
    result = get_junction_detail(junction_type)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@api_router.get("/construction-details/retrofit")
async def list_retrofit_details():
    """Get all available retrofit detail types"""
    return get_all_retrofit_details()

@api_router.get("/construction-details/retrofit/{detail_type}")
async def get_retrofit(detail_type: str):
    """Get specific retrofit construction detail"""
    result = get_retrofit_detail(detail_type)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

class ConstructionPackageRequest(BaseModel):
    building_type: str
    retrofit_type: str  # ewi, iwi, cavity
    selected_junctions: List[str]

@api_router.post("/construction-details/generate-package")
async def generate_package(request: ConstructionPackageRequest):
    """Generate complete construction package for a project"""
    try:
        package = generate_construction_package(
            building_type=request.building_type,
            retrofit_type=request.retrofit_type,
            selected_junctions=request.selected_junctions
        )
        return package
    except Exception as e:
        logger.error(f"Package generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/construction-details/airtightness-checklist")
async def get_checklist():
    """Get comprehensive airtightness installation checklist"""
    return get_airtightness_checklist()

# =============================================================================
# API ENDPOINTS - GRANT AND REGULATION CHECKER (P2)
# =============================================================================

@api_router.get("/grants/countries")
async def list_grant_countries():
    """Get list of countries with grant data"""
    return get_all_grant_countries()

@api_router.get("/grants/{country_code}")
async def get_country_grants(country_code: str):
    """Get grants available in a specific country"""
    result = get_grants_by_country(country_code)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@api_router.get("/regulations/{country_code}")
async def get_country_regulations(country_code: str):
    """Get building regulations for a specific country"""
    result = get_regulations_by_country(country_code)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

class GrantEligibilityRequest(BaseModel):
    country_code: str
    building_type: str
    epc_rating: str
    year_built: int
    planned_measures: List[str]
    household_income: Optional[float] = None
    receives_benefits: bool = False
    on_gas_grid: bool = True

@api_router.post("/grants/check-eligibility")
async def check_eligibility(request: GrantEligibilityRequest):
    """Check grant eligibility based on building and household details"""
    result = check_grant_eligibility(
        country_code=request.country_code,
        building_type=request.building_type,
        epc_rating=request.epc_rating,
        year_built=request.year_built,
        planned_measures=request.planned_measures,
        household_income=request.household_income,
        receives_benefits=request.receives_benefits,
        on_gas_grid=request.on_gas_grid
    )
    return result

class RegulationComplianceRequest(BaseModel):
    country_code: str
    element_type: str  # wall, roof, floor, window
    u_value: float
    is_new_build: bool = False

@api_router.post("/regulations/check-compliance")
async def check_compliance(request: RegulationComplianceRequest):
    """Check if building element meets regulatory requirements"""
    result = check_regulation_compliance(
        country_code=request.country_code,
        element_type=request.element_type,
        u_value=request.u_value,
        is_new_build=request.is_new_build
    )
    return result

# =============================================================================
# API ENDPOINTS - COMFORT SIMULATOR (P2)
# =============================================================================

class ComfortSimulationRequest(BaseModel):
    current_wall_u: float
    current_roof_u: float
    current_window_u: float
    current_ach50: float
    retrofit_wall_u: float
    retrofit_roof_u: float
    retrofit_window_u: float
    retrofit_ach50: float
    floor_area: float
    external_temp_winter: float = 0.0
    external_temp_summer: float = 28.0
    internal_temp: float = 21.0
    relative_humidity: float = 50.0
    occupants: int = 3
    ceiling_height: float = 2.5
    install_mvhr: bool = False

@api_router.post("/comfort/simulate-retrofit")
async def simulate_comfort(request: ComfortSimulationRequest):
    """Simulate comfort and health impact of retrofit measures"""
    try:
        result = simulate_retrofit_impact(
            current_wall_u=request.current_wall_u,
            current_roof_u=request.current_roof_u,
            current_window_u=request.current_window_u,
            current_ach50=request.current_ach50,
            retrofit_wall_u=request.retrofit_wall_u,
            retrofit_roof_u=request.retrofit_roof_u,
            retrofit_window_u=request.retrofit_window_u,
            retrofit_ach50=request.retrofit_ach50,
            floor_area=request.floor_area,
            external_temp_winter=request.external_temp_winter,
            external_temp_summer=request.external_temp_summer,
            internal_temp=request.internal_temp,
            relative_humidity=request.relative_humidity,
            occupants=request.occupants,
            ceiling_height=request.ceiling_height,
            install_mvhr=request.install_mvhr
        )
        return result
    except Exception as e:
        logger.error(f"Comfort simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/comfort/surface-temp")
async def get_surface_temp(
    internal_temp: float = 21.0,
    external_temp: float = 0.0,
    u_value: float = 1.5
):
    """Calculate internal surface temperature"""
    surface_temp = calculate_surface_temperature(internal_temp, external_temp, u_value)
    mould_risk = calculate_mould_risk_factor(surface_temp, 50)
    return {
        "surface_temperature": surface_temp,
        "mould_risk": mould_risk
    }

# =============================================================================
# API ENDPOINTS - MOISTURE SIMULATION (P2)
# =============================================================================

class MoistureAnalysisRequest(BaseModel):
    layers: List[Dict[str, Any]]  # [{name, thickness_mm, lambda, mu}]
    internal_temp: float = 20.0
    internal_rh: float = 50.0
    external_temp: float = 0.0
    external_rh: float = 90.0

@api_router.post("/moisture/glaser-analysis")
async def run_glaser_analysis(request: MoistureAnalysisRequest):
    """Run Glaser method condensation analysis"""
    try:
        layers = [
            WallLayerMoisture(
                name=layer.get("name", "Unknown"),
                thickness_mm=layer.get("thickness_mm", 100),
                thermal_conductivity=layer.get("lambda", 1.0),
                mu_value=layer.get("mu", 10)
            )
            for layer in request.layers
        ]
        
        result = glaser_analysis(
            layers=layers,
            internal_temp=request.internal_temp,
            internal_rh=request.internal_rh,
            external_temp=request.external_temp,
            external_rh=request.external_rh
        )
        return result
    except Exception as e:
        logger.error(f"Moisture analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class RetrofitMoistureRequest(BaseModel):
    existing_layers: List[Dict[str, Any]]
    retrofit_type: str  # ewi, iwi, cavity
    insulation_material: str
    insulation_thickness_mm: float
    include_vcl: bool = True
    internal_temp: float = 20.0
    internal_rh: float = 50.0
    external_temp_winter: float = 0.0
    external_rh_winter: float = 90.0

@api_router.post("/moisture/retrofit-impact")
async def analyze_retrofit_moisture(request: RetrofitMoistureRequest):
    """Analyze moisture impact of retrofit insulation"""
    try:
        result = analyze_retrofit_moisture_impact(
            existing_layers=request.existing_layers,
            retrofit_type=request.retrofit_type,
            insulation_material=request.insulation_material,
            insulation_thickness_mm=request.insulation_thickness_mm,
            include_vcl=request.include_vcl,
            internal_temp=request.internal_temp,
            internal_rh=request.internal_rh,
            external_temp_winter=request.external_temp_winter,
            external_rh_winter=request.external_rh_winter
        )
        return result
    except Exception as e:
        logger.error(f"Retrofit moisture analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# API ENDPOINTS - THERMAL IMAGE ANALYSIS
# =============================================================================

@api_router.post("/thermal-image/analyze")
async def analyze_thermal_image_upload(
    file: UploadFile,
    image_type: str = "exterior"  # or "interior"
):
    """
    Analyze uploaded thermal image to identify defects.
    Returns detected thermal bridges, insulation defects, and air leakage zones.
    """
    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # Analyze the image
        analyzer = ThermalImageAnalyzer()
        result = analyzer.analyze_image(image_bytes, image_type)
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Thermal image analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/thermal-image/analyze-base64")
async def analyze_thermal_image_base64(
    image_data: str = Body(..., embed=True),
    image_type: str = Body("exterior", embed=True)
):
    """
    Analyze base64-encoded thermal image.
    """
    try:
        import base64
        
        # Remove data URL prefix if present
        if "base64," in image_data:
            image_data = image_data.split("base64,")[1]
        
        image_bytes = base64.b64decode(image_data)
        
        analyzer = ThermalImageAnalyzer()
        result = analyzer.analyze_image(image_bytes, image_type)
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        logger.error(f"Thermal image base64 analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class AIThermalAnalysisRequest(BaseModel):
    """Request model for AI-powered thermal image analysis"""
    image_data: str  # Base64 encoded image
    image_format: str = "jpeg"  # jpeg or png
    indoor_temp: Optional[float] = None
    outdoor_temp: Optional[float] = None
    indoor_humidity: Optional[float] = None
    building_id: Optional[str] = None  # To get building context


@api_router.post("/thermal-image/ai-analyze")
async def ai_analyze_thermal_image(
    request: AIThermalAnalysisRequest,
    user: User = Depends(get_current_user)
):
    """
    AI-powered thermal image analysis using GPT-5.2 vision.
    
    Detects:
    - Thermal bridges
    - Cold spots / insulation gaps
    - Air leakage patterns
    - Condensation risk areas
    
    Returns detailed defects with technical explanations and retrofit recommendations.
    """
    try:
        # Get building context if building_id provided
        building_context = None
        ach50 = None
        
        if request.building_id:
            building = await db.buildings.find_one(
                {"building_id": request.building_id, "user_id": user.user_id},
                {"_id": 0}
            )
            if building:
                input_data = building.get("input_data", {})
                analysis = building.get("analysis_results", {})
                building_context = {
                    "year_built": input_data.get("year_built"),
                    "building_type": input_data.get("building_type"),
                    "wall_type": input_data.get("wall_type"),
                    "u_wall": analysis.get("u_values", {}).get("wall"),
                    "building_form": input_data.get("building_form"),
                }
                ach50 = input_data.get("airtightness_ach50")
        
        # Remove data URL prefix if present
        image_data = request.image_data
        if "base64," in image_data:
            image_data = image_data.split("base64,")[1]
        
        # Call AI analysis
        analysis = await analyze_thermal_image(
            image_data=image_data,
            image_format=request.image_format,
            building_context=building_context,
            indoor_temp=request.indoor_temp,
            outdoor_temp=request.outdoor_temp,
            indoor_humidity=request.indoor_humidity,
            ach50=ach50
        )
        
        # Convert to dict for response
        result = thermal_analysis_to_dict(analysis)
        
        # Add blower door correlation if available
        if ach50 and analysis.defects:
            correlation = correlate_thermal_with_blower_door(analysis.defects, ach50)
            result['blower_door_correlation'] = correlation
        
        # Generate retrofit sequence based on defects
        if analysis.defects:
            sequence = generate_retrofit_sequence(analysis.defects, ach50)
            result['retrofit_sequence'] = sequence
        
        return result
        
    except Exception as e:
        logger.error(f"AI thermal image analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@api_router.post("/buildings/{building_id}/thermal-images/analyze")
async def analyze_building_thermal_images(
    building_id: str,
    user: User = Depends(get_current_user)
):
    """
    Analyze all thermal images uploaded for a building.
    Returns combined analysis with retrofit recommendations.
    """
    building = await db.buildings.find_one(
        {"building_id": building_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    input_data = building.get("input_data", {})
    thermal_images = input_data.get("thermal_images", [])
    
    if not thermal_images:
        raise HTTPException(status_code=400, detail="No thermal images found for this building")
    
    # Get building context
    analysis_results = building.get("analysis_results", {})
    building_context = {
        "year_built": input_data.get("year_built"),
        "building_type": input_data.get("building_type"),
        "wall_type": input_data.get("wall_type"),
        "u_wall": analysis_results.get("u_values", {}).get("wall"),
        "building_form": input_data.get("building_form"),
    }
    ach50 = input_data.get("airtightness_ach50")
    
    # Analyze each image
    all_analyses = []
    all_defects = []
    
    for img in thermal_images:
        try:
            image_data = img.get("data", "")
            if "base64," in image_data:
                image_data = image_data.split("base64,")[1]
            
            analysis = await analyze_thermal_image(
                image_data=image_data,
                image_format=img.get("format", "jpeg"),
                building_context=building_context,
                indoor_temp=img.get("indoor_temp"),
                outdoor_temp=img.get("outdoor_temp"),
                indoor_humidity=img.get("indoor_humidity"),
                ach50=ach50
            )
            
            all_analyses.append(thermal_analysis_to_dict(analysis))
            all_defects.extend(analysis.defects)
            
        except Exception as e:
            logger.warning(f"Failed to analyze thermal image: {e}")
    
    # Generate combined results
    result = {
        "building_id": building_id,
        "images_analyzed": len(all_analyses),
        "total_defects_found": len(all_defects),
        "individual_analyses": all_analyses,
    }
    
    # Combined severity summary
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for defect in all_defects:
        severity_counts[defect.severity] = severity_counts.get(defect.severity, 0) + 1
    result["severity_summary"] = severity_counts
    
    # Overall urgency
    if severity_counts["critical"] > 0:
        result["overall_urgency"] = "critical"
    elif severity_counts["high"] > 0:
        result["overall_urgency"] = "high"
    elif severity_counts["medium"] > 0:
        result["overall_urgency"] = "medium"
    else:
        result["overall_urgency"] = "low"
    
    # Blower door correlation
    if ach50 and all_defects:
        result["blower_door_correlation"] = correlate_thermal_with_blower_door(all_defects, ach50)
    
    # Retrofit sequence
    if all_defects:
        result["retrofit_sequence"] = generate_retrofit_sequence(all_defects, ach50)
    
    # Store analysis results in building
    await db.buildings.update_one(
        {"building_id": building_id},
        {"$set": {
            "input_data.thermal_analysis_results": result,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    return result

# =============================================================================
# API ENDPOINTS - MEASUREMENT CALIBRATION ENGINE
# =============================================================================

class CalibrationRequest(BaseModel):
    ach50: Optional[float] = None
    indoor_temp_celsius: float
    outdoor_temp_celsius: float
    indoor_rh_percent: Optional[float] = None
    outdoor_rh_percent: Optional[float] = None
    floor_area_m2: float
    building_volume_m3: Optional[float] = None
    ceiling_height_m: float = 2.5
    thermal_observations: Optional[List[str]] = None
    measured_wall_u: Optional[float] = None
    measured_roof_u: Optional[float] = None
    measured_floor_u: Optional[float] = None
    measured_window_u: Optional[float] = None
    construction_period: str  # e.g., "1965_1975"
    element_areas: Dict[str, float]  # {"wall": 80, "roof": 50, "floor": 50, "window": 15}
    heating_degree_days: float = 2500

@api_router.post("/calibration/calibrate-model")
async def calibrate_model(request: CalibrationRequest):
    """
    Calibrate building performance model using real measurement data.
    """
    try:
        measurements = MeasurementData(
            ach50=request.ach50,
            indoor_temp_celsius=request.indoor_temp_celsius,
            outdoor_temp_celsius=request.outdoor_temp_celsius,
            indoor_rh_percent=request.indoor_rh_percent,
            outdoor_rh_percent=request.outdoor_rh_percent,
            floor_area_m2=request.floor_area_m2,
            building_volume_m3=request.building_volume_m3,
            ceiling_height_m=request.ceiling_height_m,
            thermal_observations=request.thermal_observations,
            measured_wall_u=request.measured_wall_u,
            measured_roof_u=request.measured_roof_u,
            measured_floor_u=request.measured_floor_u,
            measured_window_u=request.measured_window_u
        )
        
        result = run_calibration(
            measurements=measurements,
            construction_period=request.construction_period,
            element_areas=request.element_areas,
            heating_degree_days=request.heating_degree_days
        )
        return result
    except Exception as e:
        logger.error(f"Calibration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/calibration/observation-options")
async def get_observation_options():
    """Get list of thermal observation options for selection"""
    return THERMAL_OBSERVATION_OPTIONS

@api_router.get("/calibration/construction-periods")
async def get_construction_periods():
    """Get available construction period options"""
    return [
        {"id": "pre_1919", "label": "Pre-1919", "description": "Victorian/Edwardian"},
        {"id": "1919_1944", "label": "1919-1944", "description": "Inter-war"},
        {"id": "1945_1964", "label": "1945-1964", "description": "Post-war"},
        {"id": "1965_1975", "label": "1965-1975", "description": "Pre-Building Regs"},
        {"id": "1976_1990", "label": "1976-1990", "description": "Early Building Regs"},
        {"id": "1991_2002", "label": "1991-2002", "description": "Part L 1990s"},
        {"id": "2003_2013", "label": "2003-2013", "description": "Part L 2000s"},
        {"id": "post_2013", "label": "Post-2013", "description": "Part L 2013+"}
    ]

# =============================================================================
# API ENDPOINTS - RETROFIT ROADMAP GENERATOR
# =============================================================================

class RoadmapRequest(BaseModel):
    floor_area_m2: float
    wall_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    wall_type: str  # solid_brick, cavity_uninsulated, etc.
    glazing_type: str = "double"  # single, double, triple
    building_type: str = "house"
    has_loft: bool = True
    current_epc_rating: str = "D"
    annual_energy_cost_eur: float = 2000
    priorities: Optional[List[str]] = None

@api_router.post("/roadmap/generate")
async def generate_roadmap(request: RoadmapRequest):
    """
    Generate a phased retrofit roadmap for the building.
    """
    try:
        building_data = {
            "floor_area_m2": request.floor_area_m2,
            "wall_area_m2": request.wall_area_m2 or (request.floor_area_m2 * 0.8),
            "window_area_m2": request.window_area_m2 or (request.floor_area_m2 * 0.15),
            "wall_type": request.wall_type,
            "glazing_type": request.glazing_type,
            "building_type": request.building_type,
            "has_loft": request.has_loft
        }
        
        current_performance = {
            "epc_rating": request.current_epc_rating,
            "annual_cost_eur": request.annual_energy_cost_eur
        }
        
        roadmap = create_retrofit_roadmap(
            building_data=building_data,
            current_performance=current_performance,
            priorities=request.priorities
        )
        return roadmap
    except Exception as e:
        logger.error(f"Roadmap generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class PriorityMeasuresRequest(BaseModel):
    roadmap: Dict[str, Any]
    budget_eur: float
    priority: str = "payback"  # payback, savings, comfort

@api_router.post("/roadmap/prioritize")
async def prioritize_measures(request: PriorityMeasuresRequest):
    """
    Get prioritized list of measures within a budget.
    """
    try:
        result = get_priority_measures(
            roadmap=request.roadmap,
            budget_eur=request.budget_eur,
            priority=request.priority
        )
        return result
    except Exception as e:
        logger.error(f"Prioritization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/roadmap/measures")
async def list_retrofit_measures():
    """Get list of all available retrofit measures"""
    return {
        measure_id: {
            "name": m["name"],
            "description": m["description"],
            "stage": m["stage"],
            "energy_saving_percent": m["energy_saving_percent"],
            "comfort_improvement": m["comfort_improvement"],
            "disruption": m["disruption"],
            "diy_possible": m["diy_possible"]
        }
        for measure_id, m in RETROFIT_MEASURES.items()
    }

# =============================================================================
# API ENDPOINTS - COST INTELLIGENCE ENGINE
# =============================================================================

from cost_intelligence import (
    estimate_retrofit_costs, compare_retrofit_packages,
    get_labor_rate, get_material_prices
)

class CostEstimateRequest(BaseModel):
    country: str
    city: str
    floor_area_m2: float
    wall_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    package: str = "standard"
    current_energy_kwh: Optional[float] = None
    heating_fuel: str = "gas"

@api_router.post("/cost/estimate")
async def estimate_costs(request: CostEstimateRequest):
    """Estimate retrofit costs for a building"""
    try:
        result = estimate_retrofit_costs(
            country=request.country,
            city=request.city,
            floor_area_m2=request.floor_area_m2,
            wall_area_m2=request.wall_area_m2,
            window_area_m2=request.window_area_m2,
            package=request.package,
            current_energy_kwh=request.current_energy_kwh,
            heating_fuel=request.heating_fuel
        )
        return result
    except Exception as e:
        logger.error(f"Cost estimation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/cost/compare-packages")
async def compare_packages(request: CostEstimateRequest):
    """Compare all retrofit packages for a building"""
    try:
        result = compare_retrofit_packages(
            country=request.country,
            city=request.city,
            floor_area_m2=request.floor_area_m2,
            wall_area_m2=request.wall_area_m2,
            window_area_m2=request.window_area_m2,
            current_energy_kwh=request.current_energy_kwh,
            heating_fuel=request.heating_fuel
        )
        return result
    except Exception as e:
        logger.error(f"Package comparison error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/cost/labor-rates/{country}")
async def get_labor_rates(country: str, city: str = None):
    """Get labor rates for a location"""
    return get_labor_rate(country, city)

@api_router.get("/cost/materials")
async def list_materials(category: str = None):
    """Get material prices database"""
    return get_material_prices(category)

# =============================================================================
# API ENDPOINTS - CLIMATE & LOCATION ENGINE
# =============================================================================

from climate_engine import (
    get_location_data, get_regulations, check_compliance,
    get_climate_adjusted_targets, list_countries, list_cities
)

@api_router.get("/climate/locations")
async def get_locations():
    """Get list of all supported countries and cities"""
    return list_countries()

@api_router.get("/climate/locations/{country}/cities")
async def get_country_cities(country: str):
    """Get all cities for a country"""
    return list_cities(country)

@api_router.get("/climate/location/{country}/{city}")
async def get_location(country: str, city: str):
    """Get comprehensive location data"""
    return get_location_data(country, city)

@api_router.get("/climate/regulations/{country}")
async def get_country_regulations(country: str):
    """Get building regulations for a country"""
    return get_regulations(country)

class ComplianceCheckRequest(BaseModel):
    country: str
    building_type: str = "renovation"
    wall_u: Optional[float] = None
    roof_u: Optional[float] = None
    floor_u: Optional[float] = None
    window_u: Optional[float] = None

@api_router.post("/climate/check-compliance")
async def check_building_compliance(request: ComplianceCheckRequest):
    """Check if building meets regulatory requirements"""
    u_values = {}
    if request.wall_u:
        u_values["wall_u_max"] = request.wall_u
    if request.roof_u:
        u_values["roof_u_max"] = request.roof_u
    if request.floor_u:
        u_values["floor_u_max"] = request.floor_u
    if request.window_u:
        u_values["window_u_max"] = request.window_u
    
    return check_compliance(request.country, request.building_type, u_values)

@api_router.get("/climate/targets/{country}/{city}")
async def get_climate_targets(country: str, city: str):
    """Get climate-adjusted performance targets"""
    return get_climate_adjusted_targets(country, city)

# =============================================================================
# API ENDPOINTS - SOLUTIONS MARKETPLACE
# =============================================================================

from solutions_marketplace import (
    get_products_by_category, get_product_details,
    recommend_products_for_issue, get_comprehensive_retrofit_kit,
    list_all_categories
)

@api_router.get("/marketplace/categories")
async def get_marketplace_categories():
    """Get all product categories"""
    return list_all_categories()

@api_router.get("/marketplace/products/{category}")
async def get_category_products(category: str):
    """Get products by category"""
    return get_products_by_category(category)

@api_router.get("/marketplace/product/{product_id}")
async def get_product(product_id: str):
    """Get product details"""
    product = get_product_details(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@api_router.get("/marketplace/recommend/{issue_type}")
async def recommend_for_issue(issue_type: str):
    """Get product recommendations for a building issue"""
    return recommend_products_for_issue(issue_type)

@api_router.get("/marketplace/kit/{performance_target}")
async def get_retrofit_kit(performance_target: str):
    """Get comprehensive retrofit kit for a performance level"""
    return get_comprehensive_retrofit_kit(performance_target=performance_target)

# =============================================================================
# API ENDPOINTS - DIGITAL TWIN
# =============================================================================

from digital_twin import (
    create_digital_twin, compare_scenarios,
    get_standard_scenarios, run_standard_comparison
)

class DigitalTwinRequest(BaseModel):
    floor_area_m2: float
    num_floors: int = 2
    floor_height_m: float = 2.7
    wall_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    u_wall: float = 1.5
    u_roof: float = 2.0
    u_floor: float = 0.7
    u_window: float = 2.8
    airtightness_ach50: float = 12
    mvhr_efficiency: float = 0
    heating_system: str = "gas_boiler"
    heating_efficiency: float = 0.85
    heating_degree_days: float = 2800

@api_router.post("/twin/create")
async def create_building_twin(request: DigitalTwinRequest):
    """Create a digital twin and get energy analysis"""
    return create_digital_twin(request.dict())

@api_router.get("/twin/scenarios")
async def get_scenarios():
    """Get list of standard retrofit scenarios"""
    return get_standard_scenarios()

class ScenarioComparisonRequest(BaseModel):
    building: DigitalTwinRequest
    scenarios: List[Dict[str, Any]]

@api_router.post("/twin/compare")
async def compare_twin_scenarios(request: ScenarioComparisonRequest):
    """Compare multiple retrofit scenarios"""
    return compare_scenarios(request.building.dict(), request.scenarios)

@api_router.post("/twin/standard-comparison")
async def run_standard_twin_comparison(request: DigitalTwinRequest):
    """Compare building against all standard scenarios"""
    return run_standard_comparison(request.dict())

# =============================================================================
# API ENDPOINTS - RETROFIT OPTIMIZER
# =============================================================================

from retrofit_optimizer import (
    optimize_retrofit, calculate_retrofit_impact,
    get_optimization_presets, RETROFIT_MEASURES_LIBRARY
)

class OptimizationRequest(BaseModel):
    floor_area_m2: float
    wall_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    u_wall: float = 1.5
    u_roof: float = 2.0
    u_floor: float = 0.7
    u_window: float = 2.8
    airtightness_ach50: float = 12
    heating_efficiency: float = 0.85
    current_energy_kwh: Optional[float] = None
    energy_price_eur: float = 0.15
    optimization_goal: str = "balanced"
    max_budget: Optional[float] = None

@api_router.post("/optimizer/optimize")
async def run_optimization(request: OptimizationRequest):
    """Find optimal retrofit strategy"""
    building_data = request.dict()
    return optimize_retrofit(
        building=building_data,
        optimization_goal=request.optimization_goal,
        max_budget=request.max_budget
    )

@api_router.get("/optimizer/presets")
async def get_optimizer_presets():
    """Get optimization preset options"""
    return get_optimization_presets()

@api_router.get("/optimizer/measures")
async def get_available_measures():
    """Get available retrofit measures library"""
    return RETROFIT_MEASURES_LIBRARY

# =============================================================================
# API ENDPOINTS - EMBODIED CARBON
# =============================================================================

from embodied_carbon import (
    calculate_retrofit_carbon, compare_insulation_carbon,
    get_material_database, get_low_carbon_recommendations
)

class RetrofitCarbonRequest(BaseModel):
    wall_insulation: Optional[Dict[str, Any]] = None
    roof_insulation: Optional[Dict[str, Any]] = None
    windows: Optional[Dict[str, Any]] = None
    heating: Optional[Dict[str, Any]] = None
    ventilation: Optional[Dict[str, Any]] = None
    solar: Optional[Dict[str, Any]] = None
    energy_saving_kwh: Optional[float] = None

class BuildingDataForCarbon(BaseModel):
    floor_area_m2: float = 100
    wall_area_m2: float = 80
    roof_area_m2: float = 50
    window_area_m2: float = 15
    heating_fuel: str = "gas"

@api_router.post("/carbon/calculate")
async def calculate_carbon(
    retrofit: RetrofitCarbonRequest,
    building: BuildingDataForCarbon = None
):
    """Calculate embodied carbon for a retrofit specification"""
    building_data = building.dict() if building else {}
    return calculate_retrofit_carbon(retrofit.dict(), building_data)

class InsulationCompareRequest(BaseModel):
    insulation_types: List[str]
    thickness_mm: float
    area_m2: float

@api_router.post("/carbon/compare-insulation")
async def compare_insulation(request: InsulationCompareRequest):
    """Compare embodied carbon of different insulation options"""
    return compare_insulation_carbon(
        request.insulation_types,
        request.thickness_mm,
        request.area_m2
    )

@api_router.get("/carbon/materials")
async def get_carbon_materials():
    """Get the material carbon database"""
    return get_material_database()

@api_router.get("/carbon/recommendations/{element}")
async def get_carbon_recommendations(element: str):
    """Get low-carbon recommendations for a building element"""
    return get_low_carbon_recommendations(element)

# =============================================================================
# API ENDPOINTS - GLOBAL LOCATION ENGINE
# =============================================================================

from global_location import (
    get_global_location_data, get_all_countries, get_cost_factors,
    get_energy_prices, get_regulations as get_global_regulations,
    calculate_climate_adjusted_targets
)

@api_router.get("/global/countries")
async def list_all_countries():
    """Get list of all supported countries"""
    countries = get_all_countries()
    return {"countries": countries, "total": len(countries)}

@api_router.get("/global/location/{country}/{city}")
async def get_location_worldwide(country: str, city: str):
    """Get comprehensive location data for any city worldwide"""
    return await get_global_location_data(country, city)

@api_router.get("/global/cost-factors/{country}")
async def get_country_cost_factors(country: str):
    """Get construction cost factors for a country"""
    return get_cost_factors(country)

@api_router.get("/global/energy-prices/{country}")
async def get_country_energy_prices(country: str):
    """Get energy prices for a country"""
    return get_energy_prices(country)

@api_router.get("/global/regulations/{country}")
async def get_country_building_regulations(country: str):
    """Get building regulations for a country"""
    return get_global_regulations(country)

class GlobalLocationRequest(BaseModel):
    country: str
    city: str

@api_router.post("/global/analyze-location")
async def analyze_location_global(request: GlobalLocationRequest):
    """Get full location analysis including climate-adjusted targets"""
    location_data = await get_global_location_data(request.country, request.city)
    
    if location_data.get("status") == "success" or location_data.get("status") == "estimated":
        climate = location_data.get("climate", {})
        targets = calculate_climate_adjusted_targets(climate)
        location_data["performance_targets"] = targets
    
    return location_data

# =============================================================================
# API ENDPOINTS - REGIONAL SETTINGS (Currency, Units, Volume)
# =============================================================================

@api_router.get("/regional/currency/{country}")
async def get_country_currency(country: str):
    """Get currency information for a specific country"""
    currency = get_currency_for_country(country)
    unit_system = get_unit_system(country)
    return {
        "country": country,
        "currency": currency,
        "unit_system": unit_system
    }

@api_router.get("/regional/settings/{country}")
async def get_country_regional_settings(country: str):
    """Get comprehensive regional settings for a country (currency, units, display preferences)"""
    settings = get_regional_settings(country)
    return settings

@api_router.get("/regional/currencies")
async def list_all_currencies():
    """Get list of all available currencies for manual selection"""
    currencies = get_all_currencies()
    return {"currencies": currencies, "total": len(currencies)}

class VolumeCalculationRequest(BaseModel):
    floor_area: float = Field(..., description="Floor area per floor in m² or ft²")
    ceiling_height: float = Field(..., description="Average ceiling height in m or ft")
    num_floors: int = Field(default=1, description="Number of floors")
    unit_system: str = Field(default="metric", description="'metric' or 'imperial'")

@api_router.post("/regional/calculate-volume")
async def calculate_building_volume(request: VolumeCalculationRequest):
    """
    Calculate building internal volume from floor area and ceiling height.
    Useful for ventilation calculations, ACH analysis, MVHR sizing.
    """
    if request.unit_system == "imperial":
        # Input is in ft² and ft, output in ft³
        volume_ft3 = request.floor_area * request.ceiling_height * request.num_floors
        volume_m3 = convert_volume(volume_ft3, "ft3", "m3")
        return {
            "volume_ft3": round(volume_ft3, 2),
            "volume_m3": round(volume_m3, 2),
            "input_area_ft2": request.floor_area,
            "input_height_ft": request.ceiling_height,
            "input_area_m2": round(convert_area(request.floor_area, "ft2", "m2"), 2),
            "input_height_m": round(convert_length(request.ceiling_height, "ft", "m"), 2),
            "floors": request.num_floors,
            "unit_system": "imperial"
        }
    else:
        # Input is in m² and m, output in m³
        volume_m3 = calculate_volume(request.floor_area, request.ceiling_height, request.num_floors)
        volume_ft3 = convert_volume(volume_m3, "m3", "ft3")
        return {
            "volume_m3": volume_m3,
            "volume_ft3": round(volume_ft3, 2),
            "input_area_m2": request.floor_area,
            "input_height_m": request.ceiling_height,
            "input_area_ft2": round(convert_area(request.floor_area, "m2", "ft2"), 2),
            "input_height_ft": round(convert_length(request.ceiling_height, "m", "ft"), 2),
            "floors": request.num_floors,
            "unit_system": "metric"
        }

class UnitConversionRequest(BaseModel):
    value: float
    from_unit: str
    to_unit: str
    conversion_type: str = Field(..., description="'length', 'area', 'volume', 'temperature', 'u_value'")

@api_router.post("/regional/convert")
async def convert_units(request: UnitConversionRequest):
    """Convert between metric and imperial units"""
    result = None
    
    if request.conversion_type == "length":
        result = convert_length(request.value, request.from_unit, request.to_unit)
    elif request.conversion_type == "area":
        result = convert_area(request.value, request.from_unit, request.to_unit)
    elif request.conversion_type == "volume":
        result = convert_volume(request.value, request.from_unit, request.to_unit)
    elif request.conversion_type == "temperature":
        result = convert_temperature(request.value, request.from_unit, request.to_unit)
    elif request.conversion_type == "u_value":
        result = convert_u_value(request.value, request.from_unit, request.to_unit)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown conversion type: {request.conversion_type}")
    
    return {
        "original_value": request.value,
        "original_unit": request.from_unit,
        "converted_value": result,
        "converted_unit": request.to_unit,
        "conversion_type": request.conversion_type
    }

# =============================================================================
# API ENDPOINTS - ON-SITE SURVEY MODE
# =============================================================================

from survey_mode import (
    create_new_survey, add_defect_to_survey, update_survey_section,
    convert_survey_to_building_data, get_survey_templates, get_defect_categories
)

# In-memory survey storage (in production, use MongoDB)
surveys_storage = {}

@api_router.get("/survey/templates")
async def get_templates():
    """Get available survey templates"""
    return get_survey_templates()

@api_router.get("/survey/defect-categories")
async def get_defects():
    """Get defect categories for logging"""
    return get_defect_categories()

class CreateSurveyRequest(BaseModel):
    project_name: str
    template_id: str = "residential_house"
    country: Optional[str] = None
    city: Optional[str] = None

@api_router.post("/survey/create")
async def create_survey(request: CreateSurveyRequest):
    """Create a new on-site survey"""
    survey = create_new_survey(
        project_name=request.project_name,
        template_id=request.template_id,
        country=request.country,
        city=request.city
    )
    surveys_storage[survey["survey_id"]] = survey
    return survey

@api_router.get("/survey/{survey_id}")
async def get_survey(survey_id: str):
    """Get a survey by ID"""
    survey = surveys_storage.get(survey_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    return survey

class UpdateSurveySection(BaseModel):
    section_id: str
    data: Dict[str, Any]

@api_router.post("/survey/{survey_id}/update-section")
async def update_section(survey_id: str, request: UpdateSurveySection):
    """Update a section of the survey"""
    survey = surveys_storage.get(survey_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    
    update_survey_section(survey, request.section_id, request.data)
    return {"status": "updated", "section": request.section_id}

class AddDefectRequest(BaseModel):
    category: str
    severity: str
    location: str
    description: Optional[str] = None

@api_router.post("/survey/{survey_id}/add-defect")
async def add_defect(survey_id: str, request: AddDefectRequest):
    """Add a defect to the survey"""
    survey = surveys_storage.get(survey_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    
    defect = add_defect_to_survey(
        survey, request.category, request.severity,
        request.location, request.description
    )
    return defect

@api_router.get("/survey/{survey_id}/convert-to-analysis")
async def convert_survey(survey_id: str):
    """Convert survey to building analysis format"""
    survey = surveys_storage.get(survey_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    
    return convert_survey_to_building_data(survey)

# =============================================================================
# API ENDPOINTS - CLIENT REPORT GENERATOR
# =============================================================================

from report_generator import generate_client_report, generate_quick_summary_report
from fastapi.responses import FileResponse

class ClientReportRequest(BaseModel):
    building_data: Dict[str, Any]
    analysis_results: Dict[str, Any]
    retrofit_recommendations: List[Dict[str, Any]]
    cost_estimates: Optional[Dict[str, Any]] = None
    client_info: Optional[Dict[str, Any]] = None
    consultant_info: Optional[Dict[str, Any]] = None

@api_router.post("/report/generate")
async def generate_report(request: ClientReportRequest):
    """Generate a professional PDF client report"""
    try:
        filepath = generate_client_report(
            building_data=request.building_data,
            analysis_results=request.analysis_results,
            retrofit_recommendations=request.retrofit_recommendations,
            cost_estimates=request.cost_estimates,
            client_info=request.client_info,
            consultant_info=request.consultant_info
        )
        return FileResponse(
            filepath,
            media_type="application/pdf",
            filename="retrofit_report.pdf"
        )
    except Exception as e:
        logger.error(f"Report generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class QuickReportRequest(BaseModel):
    building_data: Dict[str, Any]
    analysis_results: Dict[str, Any]

@api_router.post("/report/quick-summary")
async def generate_quick_report(request: QuickReportRequest):
    """Generate a quick 1-page summary report"""
    try:
        filepath = generate_quick_summary_report(
            building_data=request.building_data,
            analysis_results=request.analysis_results
        )
        return FileResponse(
            filepath,
            media_type="application/pdf",
            filename="quick_summary.pdf"
        )
    except Exception as e:
        logger.error(f"Quick report generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# API ENDPOINTS - AIRTIGHTNESS & VENTILATION ADVISOR
# =============================================================================

from ventilation_advisor import (
    analyze_blower_door_result, assess_airtightness,
    recommend_ventilation_strategy, calculate_ventilation_heat_loss_comparison,
    AIRTIGHTNESS_BENCHMARKS, VENTILATION_STRATEGIES
)

class BlowerDoorAnalysisRequest(BaseModel):
    ach50: float
    volume_m3: float
    indoor_temp: float = 20
    outdoor_temp: float = 0
    wind_speed: str = "calm"

@api_router.post("/ventilation/analyze-blower-door")
async def analyze_blower_door(request: BlowerDoorAnalysisRequest):
    """Comprehensive analysis of blower door test results"""
    return analyze_blower_door_result(
        ach50=request.ach50,
        volume_m3=request.volume_m3,
        indoor_temp=request.indoor_temp,
        outdoor_temp=request.outdoor_temp,
        wind_speed=request.wind_speed
    )

@api_router.get("/ventilation/assess/{ach50}")
async def assess_air_tightness(ach50: float):
    """Assess airtightness level"""
    return assess_airtightness(ach50)

class VentilationRecommendRequest(BaseModel):
    ach50: float
    floor_area_m2: float
    num_occupants: int = 4
    budget: str = "medium"
    priorities: Optional[List[str]] = None

@api_router.post("/ventilation/recommend")
async def recommend_ventilation(request: VentilationRecommendRequest):
    """Get ventilation strategy recommendation"""
    return recommend_ventilation_strategy(
        ach50=request.ach50,
        floor_area_m2=request.floor_area_m2,
        num_occupants=request.num_occupants,
        budget=request.budget,
        priorities=request.priorities
    )

@api_router.get("/ventilation/benchmarks")
async def get_airtightness_benchmarks():
    """Get airtightness benchmark levels"""
    return AIRTIGHTNESS_BENCHMARKS

@api_router.get("/ventilation/strategies")
async def get_ventilation_strategies():
    """Get available ventilation strategies"""
    return VENTILATION_STRATEGIES

# =============================================================================
# API ENDPOINTS - THERMAL BRIDGE / PSI-VALUE ENGINE
# =============================================================================

@api_router.get("/thermal-bridge/junction-types")
async def get_junction_types():
    """Get all available thermal bridge junction types"""
    return get_thermal_bridge_junction_types()

@api_router.get("/thermal-bridge/psi-presets")
async def get_psi_presets():
    """Get psi-value presets for all junction types"""
    return get_psi_value_presets()

class JunctionAnalysisRequest(BaseModel):
    junction_type: str
    insulation_level: str = "uninsulated"
    detail_type: Optional[str] = None
    length_m: float = 1.0
    wall_u_value: float = 1.5

@api_router.post("/thermal-bridge/analyze-junction")
async def analyze_single_junction(request: JunctionAnalysisRequest):
    """Analyze a single thermal bridge junction"""
    try:
        junction_type = JunctionType(request.junction_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid junction type: {request.junction_type}")
    
    psi = get_psi_value(junction_type, request.insulation_level, request.detail_type)
    heat_loss = calculate_thermal_bridge_heat_loss(psi, request.length_m)
    f_rsi = calculate_surface_temperature_factor(psi, request.wall_u_value)
    condensation = assess_junction_condensation(f_rsi)
    
    return {
        "junction_type": request.junction_type,
        "psi_value": psi,
        "heat_loss": heat_loss,
        "temperature_factor": f_rsi,
        "condensation_assessment": condensation
    }

class BuildingJunctionsRequest(BaseModel):
    junctions: List[Dict[str, Any]]

@api_router.post("/thermal-bridge/analyze-building")
async def analyze_building_thermal_bridges(request: BuildingJunctionsRequest):
    """Analyze all thermal bridges in a building"""
    result = analyze_building_junctions(request.junctions)
    return result

# =============================================================================
# API ENDPOINTS - RISK PREDICTION
# =============================================================================

@api_router.get("/risk/categories")
async def get_risk_categories():
    """Get all risk assessment categories"""
    return get_all_risk_categories()

class RiskAssessmentRequest(BaseModel):
    wall_u_value: float = 1.5
    roof_u_value: float = 0.5
    window_u_value: float = 2.8
    n50: float = 10
    internal_temp: float = 20
    external_design_temp: float = 0
    internal_rh: float = 50
    ventilation_type: str = "natural"
    ventilation_rate: float = 0.5
    insulation_position: str = "external"
    wall_construction: str = "cavity"
    insulation_type: str = "mineral_wool"
    has_vapour_barrier: bool = False
    has_mvhr: bool = False
    year_built: int = 1970
    window_percentage: float = 20
    main_orientation: str = "mixed"
    has_shading: bool = False
    has_retrofit_insulation: bool = False
    junctions: Optional[List[Dict]] = None
    moisture_sources: Optional[List[str]] = None

@api_router.post("/risk/comprehensive-assessment")
async def comprehensive_risk_assessment(request: RiskAssessmentRequest):
    """Perform comprehensive building risk assessment"""
    building_data = request.dict()
    result = perform_comprehensive_risk_assessment(building_data)
    return result

# =============================================================================
# API ENDPOINTS - RETROFIT MEASURES LIBRARY
# =============================================================================

@api_router.get("/measures/all")
async def get_all_retrofit_measures():
    """Get all retrofit measures from the library"""
    return {"measures": get_all_measures(), "total": len(get_all_measures())}

@api_router.get("/measures/categories")
async def get_retrofit_categories():
    """Get all retrofit measure categories"""
    return get_measure_categories()

@api_router.get("/measures/category/{category}")
async def get_measures_in_category(category: str):
    """Get measures filtered by category"""
    measures = get_measures_by_category(category)
    return {"category": category, "measures": measures, "total": len(measures)}

@api_router.get("/measures/{measure_id}")
async def get_retrofit_measure(measure_id: str):
    """Get a specific retrofit measure by ID"""
    measure = get_measure_by_id(measure_id)
    if not measure:
        raise HTTPException(status_code=404, detail=f"Measure not found: {measure_id}")
    return measure

class MeasureRecommendationRequest(BaseModel):
    wall_u_value: float = 1.5
    roof_u_value: float = 0.5
    window_u_value: float = 2.8
    n50: float = 10
    wall_type: str = "cavity"
    loft_type: str = "accessible"
    ventilation_type: str = "natural"
    is_listed: bool = False
    has_thermal_bridge_issues: bool = False
    floor_area: float = 100
    current_energy_demand_kwh: float = 15000
    energy_price_kwh: float = 0.15
    co2_factor: float = 0.21

@api_router.post("/measures/recommend")
async def get_measure_recommendations(request: MeasureRecommendationRequest):
    """Get smart retrofit measure recommendations based on building analysis"""
    building_data = request.dict()
    result = recommend_measures(building_data)
    return result

class MeasureImpactRequest(BaseModel):
    measure_id: str
    applicable_area: float = 100
    applicable_length: float = 20
    current_energy_demand_kwh: float = 15000
    wall_condition: str = "average_wall"
    energy_price_kwh: float = 0.15
    co2_factor: float = 0.21

@api_router.post("/measures/calculate-impact")
async def calculate_retrofit_impact(request: MeasureImpactRequest):
    """Calculate the impact of a specific retrofit measure"""
    measure = get_measure_by_id(request.measure_id)
    if not measure:
        raise HTTPException(status_code=404, detail=f"Measure not found: {request.measure_id}")
    
    building_data = request.dict()
    impact = calculate_measure_impact(measure, building_data)
    return impact

# =============================================================================
# API ENDPOINTS - SCENARIO COMPARISON
# =============================================================================

@api_router.get("/scenarios/presets")
async def get_all_scenario_presets():
    """Get all available scenario presets"""
    return get_scenario_presets()

class ScenarioComparisonRequest(BaseModel):
    floor_area: float = 100
    wall_area: float = 150
    roof_area: float = 75
    window_area: float = 20
    volume: float = 250
    wall_u_value: float = 1.5
    roof_u_value: float = 0.5
    floor_u_value: float = 0.8
    window_u_value: float = 2.8
    n50: float = 10
    ventilation_type: str = "natural"
    heating_degree_days: float = 2500
    heating_efficiency: float = 0.90
    energy_price: float = 0.10
    co2_factor: float = 0.21
    building_type: str = "residential"
    year_built: int = 1970
    location: str = "Unknown"
    scenario_types: Optional[List[str]] = None

@api_router.post("/scenarios/compare")
async def compare_retrofit_scenarios(request: ScenarioComparisonRequest):
    """Compare multiple retrofit scenarios for a building"""
    building_data = request.dict()
    scenario_types = building_data.pop("scenario_types", None)
    result = compare_retrofit_scenarios_engine(building_data, scenario_types)
    return result

class CreateScenarioRequest(BaseModel):
    building_data: Dict[str, Any]
    scenario_type: str = "standard"
    custom_measures: Optional[List[str]] = None
    custom_targets: Optional[Dict[str, Any]] = None

@api_router.post("/scenarios/create")
async def create_single_scenario(request: CreateScenarioRequest):
    """Create a single retrofit scenario"""
    result = create_retrofit_scenario(
        request.building_data,
        request.scenario_type,
        request.custom_measures,
        request.custom_targets
    )
    return result

# =============================================================================
# API ENDPOINTS - RETROFIT WORK PLAN
# =============================================================================
from retrofit_work_plan import (
    generate_work_plan,
    get_work_plan_templates,
    get_contractor_checklist,
    WORK_PHASES
)

class WorkPlanRequest(BaseModel):
    selected_measures: List[str]
    building_data: Dict[str, Any]
    start_date: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None

@api_router.get("/work-plan/templates")
async def get_templates():
    """Get available work plan templates"""
    return get_work_plan_templates()

@api_router.get("/work-plan/phases")
async def get_phases():
    """Get all work phases"""
    return [
        {
            "id": k,
            "name": v["name"],
            "description": v["description"],
            "order": v["order"]
        }
        for k, v in sorted(WORK_PHASES.items(), key=lambda x: x[1]["order"])
    ]

@api_router.post("/work-plan/generate")
async def generate_plan(request: WorkPlanRequest):
    """Generate a comprehensive work plan"""
    return generate_work_plan(
        request.selected_measures,
        request.building_data,
        request.start_date,
        request.preferences
    )

@api_router.get("/work-plan/checklist/{measure_type}")
async def get_checklist(measure_type: str):
    """Get contractor checklist for a measure type"""
    return get_contractor_checklist(measure_type)

# =============================================================================
# API ENDPOINTS - AI RETROFIT STRATEGY ENGINE
# =============================================================================
from ai_strategy_engine import (
    generate_comprehensive_retrofit_strategy,
    determine_retrofit_sequence,
    optimize_scenario,
    generate_phased_roadmap
)

class ComprehensiveStrategyRequest(BaseModel):
    building: Dict[str, Any]
    thermal_analysis: Optional[Dict[str, Any]] = {}
    thermal_bridges: Optional[Dict[str, Any]] = {}
    moisture_analysis: Optional[Dict[str, Any]] = {}
    risk_assessment: Optional[Dict[str, Any]] = {}
    airtightness: Optional[Dict[str, Any]] = {}
    ventilation: Optional[Dict[str, Any]] = {}
    scenarios: Optional[List[Dict[str, Any]]] = []
    cost_analysis: Optional[Dict[str, Any]] = {}
    site_inspection: Optional[Dict[str, Any]] = {}
    preferences: Optional[Dict[str, Any]] = None

class SequenceRequest(BaseModel):
    building_data: Dict[str, Any]
    selected_measures: List[str]
    risk_assessment: Optional[Dict[str, Any]] = {}

class ScenarioOptimizationRequest(BaseModel):
    scenarios: List[Dict[str, Any]]
    optimization_criteria: str = "balanced"

class RoadmapRequest(BaseModel):
    strategy: Dict[str, Any]
    timeline_years: int = 5
    annual_budget: Optional[float] = None

@api_router.post("/ai-strategy/comprehensive")
async def generate_comprehensive_strategy(request: ComprehensiveStrategyRequest):
    """Generate comprehensive AI retrofit strategy combining ALL building data"""
    complete_data = {
        "building": request.building,
        "thermal_analysis": request.thermal_analysis,
        "thermal_bridges": request.thermal_bridges,
        "moisture_analysis": request.moisture_analysis,
        "risk_assessment": request.risk_assessment,
        "airtightness": request.airtightness,
        "ventilation": request.ventilation,
        "scenarios": request.scenarios,
        "cost_analysis": request.cost_analysis,
        "site_inspection": request.site_inspection
    }
    strategy = await generate_comprehensive_retrofit_strategy(complete_data, request.preferences)
    return strategy

@api_router.post("/ai-strategy/sequence")
async def get_retrofit_sequence(request: SequenceRequest):
    """Determine safe retrofit sequence to prevent moisture risks"""
    sequence = determine_retrofit_sequence(
        request.building_data,
        request.selected_measures,
        request.risk_assessment
    )
    return sequence

@api_router.post("/ai-strategy/optimize")
async def optimize_scenarios(request: ScenarioOptimizationRequest):
    """Find optimal retrofit scenario based on criteria"""
    result = optimize_scenario(request.scenarios, request.optimization_criteria)
    return result

@api_router.post("/ai-strategy/roadmap")
async def generate_retrofit_roadmap(request: RoadmapRequest):
    """Generate phased retrofit roadmap"""
    roadmap = generate_phased_roadmap(request.strategy, request.timeline_years, request.annual_budget)
    return roadmap

# =============================================================================
# API ENDPOINTS - CLIENT REPORT GENERATOR
# =============================================================================
from client_report_generator import generate_client_report, generate_report_base64
from fastapi.responses import Response

class ReportGenerationRequest(BaseModel):
    strategy: Dict[str, Any]
    building_data: Dict[str, Any]
    include_appendix: bool = True

@api_router.post("/reports/generate-pdf")
async def generate_pdf_report(request: ReportGenerationRequest):
    """Generate professional PDF client report"""
    try:
        pdf_bytes = generate_client_report(
            request.strategy,
            request.building_data,
            request.include_appendix
        )
        
        filename = f"RetrofitReport_{request.building_data.get('name', 'Building')}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@api_router.post("/reports/generate-base64")
async def generate_base64_report(request: ReportGenerationRequest):
    """Generate PDF report and return as base64"""
    try:
        base64_pdf = generate_report_base64(request.strategy, request.building_data)
        return {
            "success": True,
            "filename": f"RetrofitReport_{request.building_data.get('name', 'Building')}_{datetime.now().strftime('%Y%m%d')}.pdf",
            "pdf_base64": base64_pdf
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

# =============================================================================
# API ENDPOINTS - PROJECT & CLIENT MANAGEMENT
# =============================================================================
from project_management import (
    create_project, get_projects, get_project, update_project, delete_project,
    add_building_to_project, remove_building_from_project,
    add_analysis_to_project, add_report_to_project,
    get_portfolio_analytics, get_clients,
    ProjectCreate, ProjectUpdate
)

@api_router.post("/projects")
async def create_new_project(project: ProjectCreate, current_user: User = Depends(get_current_user)):
    """Create a new project"""
    result = await create_project(db, current_user.user_id, project)
    return result

@api_router.get("/projects")
async def list_projects(status: Optional[str] = None, current_user: User = Depends(get_current_user)):
    """Get all projects for the current user"""
    projects = await get_projects(db, current_user.user_id, status)
    return projects

@api_router.get("/projects/analytics")
async def get_analytics(current_user: User = Depends(get_current_user)):
    """Get portfolio analytics"""
    analytics = await get_portfolio_analytics(db, current_user.user_id)
    return analytics

@api_router.get("/projects/clients")
async def list_clients(current_user: User = Depends(get_current_user)):
    """Get list of clients"""
    clients = await get_clients(db, current_user.user_id)
    return clients

@api_router.get("/projects/{project_id}")
async def get_single_project(project_id: str, current_user: User = Depends(get_current_user)):
    """Get a single project with details"""
    project = await get_project(db, current_user.user_id, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@api_router.put("/projects/{project_id}")
async def update_existing_project(project_id: str, update_data: ProjectUpdate, current_user: User = Depends(get_current_user)):
    """Update a project"""
    project = await update_project(db, current_user.user_id, project_id, update_data)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found or update failed")
    return project

@api_router.delete("/projects/{project_id}")
async def archive_project(project_id: str, current_user: User = Depends(get_current_user)):
    """Archive a project"""
    success = await delete_project(db, current_user.user_id, project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"success": True, "message": "Project archived"}

@api_router.post("/projects/{project_id}/buildings/{building_id}")
async def add_building(project_id: str, building_id: str, current_user: User = Depends(get_current_user)):
    """Add a building to a project"""
    success = await add_building_to_project(db, current_user.user_id, project_id, building_id)
    return {"success": success}

@api_router.delete("/projects/{project_id}/buildings/{building_id}")
async def remove_building(project_id: str, building_id: str, current_user: User = Depends(get_current_user)):
    """Remove a building from a project"""
    success = await remove_building_from_project(db, current_user.user_id, project_id, building_id)
    return {"success": success}

# =============================================================================
# API ENDPOINTS - ANALYSIS MODES
# =============================================================================
from analysis_modes import (
    get_analysis_mode_info,
    get_estimated_infiltration,
    convert_ach50_to_natural_infiltration,
    calculate_infiltration_heat_loss,
    determine_accuracy_level,
    calibrate_analysis_with_measurements,
    AnalysisMode
)

@api_router.get("/analysis-modes/info")
async def get_modes_info():
    """Get information about available analysis modes"""
    return get_analysis_mode_info()

class InfiltrationEstimateRequest(BaseModel):
    year_built: int
    building_type: str = "residential"
    construction_quality: str = "typical"
    previous_improvements: Optional[List[str]] = None

@api_router.post("/analysis-modes/estimate-infiltration")
async def estimate_infiltration(request: InfiltrationEstimateRequest):
    """Estimate infiltration based on building characteristics"""
    return get_estimated_infiltration(
        request.year_built,
        request.building_type,
        request.construction_quality,
        request.previous_improvements
    )

class BlowerDoorConversionRequest(BaseModel):
    ach50: float
    building_height: float = 5.0
    wind_exposure: str = "normal"
    shielding: str = "average"

@api_router.post("/analysis-modes/convert-blower-door")
async def convert_blower_door(request: BlowerDoorConversionRequest):
    """Convert blower door ACH50 to natural infiltration rate"""
    return convert_ach50_to_natural_infiltration(
        request.ach50,
        request.building_height,
        request.wind_exposure,
        request.shielding
    )

class AccuracyLevelRequest(BaseModel):
    mode: str
    has_blower_door: bool = False
    has_thermal_imaging: bool = False
    has_site_inspection: bool = False
    data_completeness: float = 0.5

@api_router.post("/analysis-modes/accuracy-level")
async def get_accuracy_level(request: AccuracyLevelRequest):
    """Determine analysis accuracy level based on available data"""
    mode = AnalysisMode(request.mode)
    return determine_accuracy_level(
        mode,
        request.has_blower_door,
        request.has_thermal_imaging,
        request.has_site_inspection,
        request.data_completeness
    )

# =============================================================================
# API ENDPOINTS - WORK PACKAGE GENERATOR
# =============================================================================

from work_package_generator import (
    generate_work_package,
    get_available_measures,
    calculate_material_quantities,
    calculate_labour_requirements
)

class WorkPackageRequest(BaseModel):
    building_data: Dict[str, Any]
    retrofit_measures: List[Dict[str, Any]]
    project_info: Optional[Dict[str, Any]] = None

@api_router.post("/work-package/generate")
async def api_generate_work_package(request: WorkPackageRequest):
    """Generate contractor-ready work package from retrofit measures"""
    return generate_work_package(
        request.building_data,
        request.retrofit_measures,
        request.project_info
    )

@api_router.get("/work-package/available-measures")
async def api_get_available_measures():
    """Get list of available retrofit measures with cost ranges"""
    return {"measures": get_available_measures()}

class MaterialQuantityRequest(BaseModel):
    measure_type: str
    area_m2: float = 0
    num_units: int = 0
    wastage_factor: float = 1.1

@api_router.post("/work-package/calculate-materials")
async def api_calculate_materials(request: MaterialQuantityRequest):
    """Calculate material quantities for a specific measure"""
    return calculate_material_quantities(
        request.measure_type,
        request.area_m2,
        request.num_units,
        request.wastage_factor
    )

# =============================================================================
# API ENDPOINTS - BUILDING ARCHETYPES & CLIMATE DATA
# =============================================================================

from building_archetypes import (
    estimate_building_parameters,
    get_archetype_options,
    get_climate_data_for_location,
    get_age_band
)

class ArchetypeEstimateRequest(BaseModel):
    year_built: int
    wall_type: Optional[str] = None
    glazing_type: Optional[str] = None
    building_form: str = "detached"
    floor_area_m2: float = 100
    country_code: str = "GB"
    city: Optional[str] = None
    num_floors: int = 2

@api_router.post("/archetypes/estimate-parameters")
async def api_estimate_parameters(request: ArchetypeEstimateRequest):
    """Estimate building parameters based on archetype"""
    return estimate_building_parameters(
        request.year_built,
        request.wall_type,
        request.glazing_type,
        request.building_form,
        request.floor_area_m2,
        request.country_code,
        request.city,
        request.num_floors
    )

@api_router.get("/archetypes/options")
async def api_get_archetype_options():
    """Get all available archetype options for UI selection"""
    return get_archetype_options()

class ClimateDataRequest(BaseModel):
    country_code: str
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

@api_router.post("/archetypes/climate-data")
async def api_get_climate_data(request: ClimateDataRequest):
    """Get climate data for a specific location"""
    return get_climate_data_for_location(
        request.country_code,
        request.city,
        request.latitude,
        request.longitude
    )

# =============================================================================
# API ENDPOINTS - RETROFIT PRIORITY SCORING
# =============================================================================

from retrofit_priority_scoring import (
    calculate_measure_score,
    rank_retrofit_measures,
    get_available_measures_list,
    DEFAULT_WEIGHTS
)

class MeasureScoreRequest(BaseModel):
    measure_id: str
    building_data: Dict[str, Any]
    weights: Optional[Dict[str, float]] = None
    energy_price_kwh: float = 0.28
    discount_rate: float = 0.035

@api_router.post("/retrofit-priority/score-measure")
async def api_score_measure(request: MeasureScoreRequest):
    """Calculate priority score for a single retrofit measure"""
    return calculate_measure_score(
        request.measure_id,
        request.building_data,
        request.weights,
        request.energy_price_kwh,
        request.discount_rate
    )

class RankMeasuresRequest(BaseModel):
    building_data: Dict[str, Any]
    measures_to_consider: Optional[List[str]] = None
    weights: Optional[Dict[str, float]] = None
    exclude_measures: Optional[List[str]] = None

@api_router.post("/retrofit-priority/rank-measures")
async def api_rank_measures(request: RankMeasuresRequest):
    """Rank all retrofit measures for a building by priority"""
    return rank_retrofit_measures(
        request.building_data,
        request.measures_to_consider,
        request.weights,
        request.exclude_measures
    )

@api_router.get("/retrofit-priority/available-measures")
async def api_get_priority_measures():
    """Get list of measures available for priority scoring"""
    return {"measures": get_available_measures_list()}

@api_router.get("/retrofit-priority/default-weights")
async def api_get_default_weights():
    """Get default scoring weights"""
    return {"weights": DEFAULT_WEIGHTS}

# =============================================================================
# API ENDPOINTS - THERMAL DEFECT MAPPING
# =============================================================================

from thermal_defect_mapping import (
    analyze_thermal_image_data,
    get_defect_types_reference
)

class ThermalImageAnalysisRequest(BaseModel):
    min_temp: float
    max_temp: float
    avg_temp: float
    hot_spots: List[Dict[str, Any]] = []
    cold_spots: List[Dict[str, Any]] = []
    survey_type: str = "internal"

@api_router.post("/thermal-defects/analyze")
async def api_analyze_thermal_defects(request: ThermalImageAnalysisRequest):
    """Analyze thermal image data to identify building defects"""
    image_data = {
        "min_temp": request.min_temp,
        "max_temp": request.max_temp,
        "avg_temp": request.avg_temp,
        "hot_spots": request.hot_spots,
        "cold_spots": request.cold_spots
    }
    return analyze_thermal_image_data(image_data, request.survey_type)

@api_router.get("/thermal-defects/defect-types")
async def api_get_defect_types():
    """Get reference information about all thermal defect types"""
    return {"defect_types": get_defect_types_reference()}

# =============================================================================
# API ENDPOINTS - PERFORMANCE PATHWAYS
# =============================================================================

from performance_pathways import (
    generate_performance_pathways,
    get_pathway_details,
    get_all_pathways_summary
)

class PerformancePathwayRequest(BaseModel):
    total_floor_area_m2: float
    wall_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    heated_volume_m3: Optional[float] = None
    year_built: Optional[int] = None
    building_form: Optional[str] = None
    estimated_u_wall: Optional[float] = None
    estimated_u_roof: Optional[float] = None
    estimated_u_floor: Optional[float] = None
    estimated_u_window: Optional[float] = None
    estimated_ach50: Optional[float] = None
    airtightness_ach50: Optional[float] = None
    heating_degree_days: Optional[int] = 2800

@api_router.post("/performance-pathways/generate")
async def api_generate_pathways(request: PerformancePathwayRequest):
    """Generate all performance pathways for a building"""
    building_data = request.model_dump()
    return generate_performance_pathways(building_data)

@api_router.get("/performance-pathways/summary")
async def api_get_pathways_summary():
    """Get summary of all available pathways"""
    return {"pathways": get_all_pathways_summary()}

@api_router.get("/performance-pathways/{pathway_level}")
async def api_get_pathway_details(pathway_level: str):
    """Get detailed information about a specific pathway"""
    return get_pathway_details(pathway_level)

# =============================================================================
# API ENDPOINTS - RETROFIT INTELLIGENCE DATABASE
# =============================================================================

class IntelligenceRecordRequest(BaseModel):
    building_id: str
    retrofit_measures: Optional[List[str]] = None
    retrofit_results: Optional[Dict[str, Any]] = None

@api_router.post("/intelligence/record")
async def record_project_intelligence(request: IntelligenceRecordRequest, user: User = Depends(get_current_user)):
    """Store anonymized project data in intelligence database"""
    # Fetch building data
    building = await db.buildings.find_one(
        {"building_id": request.building_id, "user_id": user.user_id}, 
        {"_id": 0}
    )
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    building_data = building.get("input_data", {})
    analysis_results = building.get("analysis_results", {})
    climate_data = building.get("climate_data", {})
    
    # Create anonymized record
    record = anonymize_project_data(
        building_data=building_data,
        analysis_results=analysis_results,
        climate_data=climate_data,
        retrofit_measures=request.retrofit_measures,
        retrofit_results=request.retrofit_results,
        project_id=request.building_id,
        user_id=user.user_id
    )
    
    # Check for duplicate using source hash
    existing = await db.intelligence.find_one(
        {"source_hash": record.source_hash},
        {"_id": 0}
    )
    
    if existing:
        # Update existing record
        await db.intelligence.update_one(
            {"source_hash": record.source_hash},
            {"$set": {
                "data": record.data.model_dump(),
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        return {"status": "updated", "record_id": existing.get("record_id")}
    else:
        # Insert new record
        record_doc = {
            "record_id": record.record_id,
            "created_at": record.created_at,
            "data": record.data.model_dump(),
            "source_hash": record.source_hash
        }
        await db.intelligence.insert_one(record_doc)
        return {"status": "created", "record_id": record.record_id}

@api_router.get("/intelligence/statistics")
async def get_intelligence_statistics():
    """Get aggregate statistics from intelligence database"""
    records = await db.intelligence.find({}, {"_id": 0}).to_list(10000)
    stats = calculate_platform_statistics(records)
    return stats

@api_router.post("/intelligence/find-similar")
async def find_similar_buildings(
    building_archetype: str = Body(...),
    climate_zone: str = Body(...),
    construction_period: str = Body(...)
):
    """Find similar projects for pattern-based recommendations"""
    records = await db.intelligence.find({}, {"_id": 0}).to_list(10000)
    similar = find_similar_projects(
        archetype=building_archetype,
        climate_zone=climate_zone,
        construction_period=construction_period,
        records=records
    )
    return {"similar_projects": similar, "count": len(similar)}

@api_router.post("/intelligence/recommendations")
async def get_pattern_recommendations(building_id: str = Body(...), user: User = Depends(get_current_user)):
    """Get recommendations based on similar project outcomes"""
    # Fetch building
    building = await db.buildings.find_one(
        {"building_id": building_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    building_data = building.get("input_data", {})
    climate_data = building.get("climate_data", {})
    
    # Determine building characteristics
    year_built = building_data.get("year_built", 1970)
    building_form = building_data.get("building_form", "detached")
    wall_type = building_data.get("wall_type")
    hdd = climate_data.get("heating_degree_days", 2500)
    
    # Determine construction period
    if year_built < 1919:
        construction_period = "pre_1919"
    elif year_built < 1945:
        construction_period = "1919_1944"
    elif year_built < 1965:
        construction_period = "1945_1964"
    elif year_built < 1976:
        construction_period = "1965_1975"
    elif year_built < 1991:
        construction_period = "1976_1990"
    else:
        construction_period = "1991_2002"
    
    # Generate archetype
    decade = "1970s" if 1965 <= year_built < 1980 else "1950s_60s" if 1945 <= year_built < 1965 else "pre1919"
    archetype = f"{decade}_{building_form}"
    
    climate_zone = get_climate_zone(hdd)
    
    # Find similar projects
    records = await db.intelligence.find({}, {"_id": 0}).to_list(10000)
    similar = find_similar_projects(
        archetype=archetype,
        climate_zone=climate_zone,
        construction_period=construction_period,
        records=records
    )
    
    # Generate recommendations
    recommendations = generate_recommendations_from_patterns(similar, building_data)
    
    return {
        "building_id": building_id,
        "building_archetype": archetype,
        "climate_zone": climate_zone,
        "construction_period": construction_period,
        **recommendations
    }

@api_router.get("/intelligence/archetypes")
async def get_intelligence_archetypes():
    """Get list of archetypes in the intelligence database"""
    records = await db.intelligence.find({}, {"_id": 0, "data.building_archetype": 1}).to_list(10000)
    archetypes = {}
    for r in records:
        arch = r.get("data", {}).get("building_archetype", "unknown")
        archetypes[arch] = archetypes.get(arch, 0) + 1
    return {"archetypes": archetypes, "total": sum(archetypes.values())}

# =============================================================================
# API ENDPOINTS - COST OPTIMISATION ENGINE
# =============================================================================

class SimulationRequest(BaseModel):
    scenario_template: str
    floor_area_m2: float = 100
    wall_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    baseline_energy_kwh_m2: float = 200
    year_built: int = 1970
    energy_price_kwh: float = 0.15
    currency: str = "EUR"

@api_router.post("/cost-optimisation/simulate")
async def simulate_scenario(request: SimulationRequest):
    """Simulate a predefined retrofit scenario"""
    building_data = {
        "floor_area_m2": request.floor_area_m2,
        "wall_area_m2": request.wall_area_m2,
        "window_area_m2": request.window_area_m2,
        "roof_area_m2": request.roof_area_m2,
        "baseline_energy_kwh_m2": request.baseline_energy_kwh_m2,
        "year_built": request.year_built
    }
    return simulate_retrofit_scenario(
        request.scenario_template,
        building_data,
        request.energy_price_kwh,
        request.currency
    )

class CustomSimulationRequest(BaseModel):
    measures: List[str]
    scenario_name: str = "Custom Scenario"
    floor_area_m2: float = 100
    wall_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    baseline_energy_kwh_m2: float = 200
    year_built: int = 1970
    energy_price_kwh: float = 0.15
    currency: str = "EUR"

@api_router.post("/cost-optimisation/simulate-custom")
async def simulate_custom(request: CustomSimulationRequest):
    """Simulate a custom combination of measures"""
    building_data = {
        "floor_area_m2": request.floor_area_m2,
        "wall_area_m2": request.wall_area_m2,
        "window_area_m2": request.window_area_m2,
        "roof_area_m2": request.roof_area_m2,
        "baseline_energy_kwh_m2": request.baseline_energy_kwh_m2,
        "year_built": request.year_built
    }
    return simulate_custom_scenario(
        request.measures,
        building_data,
        request.scenario_name,
        request.energy_price_kwh,
        request.currency
    )

class CompareRequest(BaseModel):
    scenarios: Optional[List[str]] = None
    floor_area_m2: float = 100
    wall_area_m2: Optional[float] = None
    window_area_m2: Optional[float] = None
    roof_area_m2: Optional[float] = None
    baseline_energy_kwh_m2: float = 200
    year_built: int = 1970
    energy_price_kwh: float = 0.15
    currency: str = "EUR"

@api_router.post("/cost-optimisation/compare")
async def compare_scenarios_api(request: CompareRequest):
    """Compare multiple retrofit scenarios"""
    building_data = {
        "floor_area_m2": request.floor_area_m2,
        "wall_area_m2": request.wall_area_m2,
        "window_area_m2": request.window_area_m2,
        "roof_area_m2": request.roof_area_m2,
        "baseline_energy_kwh_m2": request.baseline_energy_kwh_m2,
        "year_built": request.year_built
    }
    return compare_cost_scenarios(
        building_data,
        request.scenarios,
        request.energy_price_kwh,
        request.currency
    )

@api_router.get("/cost-optimisation/measures")
async def get_measures():
    """Get all available retrofit measures with costs"""
    return {"measures": get_cost_measures()}

@api_router.get("/cost-optimisation/templates")
async def get_templates():
    """Get predefined scenario templates"""
    return {"templates": get_scenario_templates()}

# =============================================================================
# API ENDPOINTS - CONTRACTOR MATERIALS DATABASE
# =============================================================================

@api_router.get("/contractor/materials")
async def get_contractor_materials(category: Optional[str] = None):
    """Get all materials or filter by category"""
    from contractor_database import get_materials_by_category as get_mats_by_cat
    if category:
        return {"materials": get_mats_by_cat(category), "category": category}
    return {"materials": get_all_materials(), "count": len(get_all_materials())}

@api_router.get("/contractor/materials/categories")
async def get_material_categories():
    """Get available material categories"""
    return {"categories": get_available_categories()}

@api_router.get("/contractor/systems")
async def get_contractor_systems(category: Optional[str] = None):
    """Get all system assemblies or filter by category"""
    if category:
        return {"systems": get_systems_by_category(category), "category": category}
    return {"systems": get_all_system_assemblies(), "count": len(get_all_system_assemblies())}

@api_router.get("/contractor/labour-rates")
async def get_contractor_labour_rates():
    """Get labour rates by region and work type"""
    return {"labour_rates": get_labour_rates_dict()}

@api_router.get("/contractor/regions")
async def get_regions():
    """Get available regions for labour rates"""
    return {"regions": get_available_regions()}

class SystemCostRequest(BaseModel):
    system_id: str
    area_m2: float
    region: str = "midlands"

@api_router.post("/contractor/calculate-system")
async def calculate_single_system(request: SystemCostRequest):
    """Calculate detailed cost for a single system assembly"""
    result = calculate_system_cost(request.system_id, request.area_m2, request.region)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

class FullEstimateRequest(BaseModel):
    systems: List[Dict[str, Any]]  # [{"system_id": "...", "area_m2": ...}]
    region: str = "midlands"
    contingency_percent: float = 10.0

@api_router.post("/contractor/estimate")
async def calculate_retrofit_estimate(request: FullEstimateRequest):
    """Calculate full retrofit cost estimate with multiple systems"""
    return calculate_full_retrofit_estimate(
        request.systems,
        request.region,
        request.contingency_percent
    )

@api_router.get("/contractor/system/{system_id}")
async def get_system_details(system_id: str):
    """Get details of a specific system assembly"""
    systems = get_all_system_assemblies()
    for s in systems:
        if s["id"] == system_id:
            return s
    raise HTTPException(status_code=404, detail=f"System {system_id} not found")

# =============================================================================
# API ENDPOINTS - SITE INSPECTION
# =============================================================================

@api_router.post("/inspection/create")
async def create_site_inspection(
    building_id: str = Body(...),
    inspector_name: Optional[str] = Body(None),
    project_id: Optional[str] = Body(None),
    user: User = Depends(get_current_user)
):
    """Create a new site inspection"""
    inspection = create_inspection(building_id, inspector_name, project_id)
    
    # Store in database
    inspection_doc = inspection.model_dump()
    inspection_doc["user_id"] = user.user_id
    await db.inspections.insert_one(inspection_doc)
    
    return {"inspection_id": inspection.inspection_id, "status": "created"}

@api_router.get("/inspection/{inspection_id}")
async def get_inspection(inspection_id: str, user: User = Depends(get_current_user)):
    """Get inspection by ID"""
    inspection = await db.inspections.find_one(
        {"inspection_id": inspection_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return inspection

@api_router.get("/inspection/building/{building_id}")
async def get_building_inspections(building_id: str, user: User = Depends(get_current_user)):
    """Get all inspections for a building"""
    inspections = await db.inspections.find(
        {"building_id": building_id, "user_id": user.user_id},
        {"_id": 0}
    ).sort("inspection_date", -1).to_list(100)
    return {"inspections": inspections, "count": len(inspections)}

class BlowerDoorUpdate(BaseModel):
    inspection_id: str
    blower_door: BlowerDoorResult

@api_router.post("/inspection/blower-door")
async def update_blower_door(request: BlowerDoorUpdate, user: User = Depends(get_current_user)):
    """Add/update blower door test results"""
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$set": {"blower_door": request.blower_door.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "updated", "ach50": request.blower_door.ach50}

class ThermalImageUpdate(BaseModel):
    inspection_id: str
    thermal_image: ThermalImage

@api_router.post("/inspection/thermal-image")
async def add_thermal_image(request: ThermalImageUpdate, user: User = Depends(get_current_user)):
    """Add a thermal image to inspection"""
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$push": {"thermal_images": request.thermal_image.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "added", "image_id": request.thermal_image.image_id}

class AirLeakageUpdate(BaseModel):
    inspection_id: str
    air_leakage: AirLeakagePoint

@api_router.post("/inspection/air-leakage")
async def add_air_leakage(request: AirLeakageUpdate, user: User = Depends(get_current_user)):
    """Add an air leakage point"""
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$push": {"air_leakage_points": request.air_leakage.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "added"}

class ConstructionUpdate(BaseModel):
    inspection_id: str
    element: str  # wall, roof, floor
    construction: ConstructionObservation

@api_router.post("/inspection/construction")
async def update_construction(request: ConstructionUpdate, user: User = Depends(get_current_user)):
    """Update construction observation"""
    field_map = {
        "wall": "wall_construction",
        "roof": "roof_construction",
        "floor": "floor_construction"
    }
    field = field_map.get(request.element)
    if not field:
        raise HTTPException(status_code=400, detail="Invalid element type")
    
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$set": {field: request.construction.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "updated", "element": request.element}

class HumidityUpdate(BaseModel):
    inspection_id: str
    humidity: HumidityReading

@api_router.post("/inspection/humidity")
async def add_humidity_reading(request: HumidityUpdate, user: User = Depends(get_current_user)):
    """Add humidity reading"""
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$push": {"humidity_readings": request.humidity.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "added"}

class NoteUpdate(BaseModel):
    inspection_id: str
    note: InspectionNote

@api_router.post("/inspection/note")
async def add_inspection_note(request: NoteUpdate, user: User = Depends(get_current_user)):
    """Add inspection note"""
    result = await db.inspections.update_one(
        {"inspection_id": request.inspection_id, "user_id": user.user_id},
        {"$push": {"notes": request.note.model_dump()}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return {"status": "added"}

@api_router.post("/inspection/{inspection_id}/complete")
async def complete_inspection(inspection_id: str, user: User = Depends(get_current_user)):
    """Mark inspection as complete and calculate data quality"""
    inspection = await db.inspections.find_one(
        {"inspection_id": inspection_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    
    # Convert to model and calculate quality
    insp_model = SiteInspection(**inspection)
    quality_score = calculate_data_quality_score(insp_model)
    summary = get_inspection_summary(insp_model)
    
    # Update status
    await db.inspections.update_one(
        {"inspection_id": inspection_id},
        {"$set": {
            "status": "completed",
            "data_quality_score": quality_score,
            "calibration_data_complete": summary["calibration_ready"]
        }}
    )
    
    return {
        "status": "completed",
        "data_quality_score": quality_score,
        "calibration_ready": summary["calibration_ready"],
        "summary": summary
    }

@api_router.post("/inspection/{inspection_id}/calibrate")
async def run_calibration_from_inspection(inspection_id: str, user: User = Depends(get_current_user)):
    """Run calibration engine using inspection data"""
    inspection = await db.inspections.find_one(
        {"inspection_id": inspection_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    
    # Convert to model
    insp_model = SiteInspection(**inspection)
    
    # Convert to calibration input
    calibration_input = convert_inspection_to_calibration_input(insp_model)
    
    return {
        "inspection_id": inspection_id,
        "calibration_input": calibration_input,
        "data_quality_score": calibration_input.get("data_quality_score", 0),
        "ready_for_calibration": calibration_input.get("data_quality_score", 0) >= 40
    }

@api_router.get("/inspection/options/leakage-locations")
async def get_leakage_locations():
    """Get air leakage location options"""
    return {"locations": AIR_LEAKAGE_LOCATIONS}

@api_router.get("/inspection/options/construction")
async def get_construction_options():
    """Get construction type options"""
    return {"options": CONSTRUCTION_OPTIONS}

@api_router.get("/inspection/options/defect-types")
async def get_defect_types():
    """Get thermal defect type options"""
    return {"defect_types": THERMAL_DEFECT_TYPES}

@api_router.get("/inspection/options/checklist")
async def get_checklist():
    """Get inspection checklist"""
    return {"checklist": INSPECTION_CHECKLIST}

# =============================================================================
# API ENDPOINTS - PDF REPORT GENERATION
# =============================================================================

from fastapi.responses import Response

class ReportRequest(BaseModel):
    building_id: str
    include_calibration: bool = True
    include_heat_loss: bool = True
    include_strategy: bool = True
    include_scenarios: bool = True
    include_materials: bool = True
    include_costs: bool = True
    client_name: Optional[str] = None

@api_router.post("/report/generate")
async def generate_full_report(request: ReportRequest, user: User = Depends(get_current_user)):
    """Generate comprehensive PDF report for a building"""
    
    # Fetch building data
    building = await db.buildings.find_one(
        {"building_id": request.building_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    building_data = building.get("input_data", {})
    building_data["name"] = building.get("name", "Building")
    building_data["address"] = building.get("address", "")
    
    # Gather all data
    calibration_results = None
    if request.include_calibration:
        calibration_results = building.get("calibration_results", building.get("analysis_results", {}))
    
    heat_loss_data = None
    if request.include_heat_loss:
        heat_loss_data = building.get("heat_loss_data", {
            "total_heat_loss_kw": 5,
            "annual_energy_kwh": 15000,
            "energy_intensity_kwh_m2": 150,
            "heat_loss_breakdown": {
                "walls_w": 1500, "walls_percent": 30,
                "roof_w": 800, "roof_percent": 16,
                "floor_w": 600, "floor_percent": 12,
                "windows_w": 1000, "windows_percent": 20,
                "infiltration_w": 1100, "infiltration_percent": 22
            }
        })
    
    retrofit_strategy = None
    if request.include_strategy:
        retrofit_strategy = building.get("retrofit_strategy")
    
    scenario_comparison = None
    if request.include_scenarios:
        scenario_comparison = building.get("scenario_comparison", [])
    
    materials_list = None
    cost_estimate = None
    if request.include_materials or request.include_costs:
        cost_estimate = building.get("cost_estimate")
        materials_list = building.get("materials_list", [])
    
    client_info = {"name": request.client_name} if request.client_name else None
    
    # Generate PDF
    pdf_bytes = generate_retrofit_report(
        building_data=building_data,
        calibration_results=calibration_results,
        heat_loss_data=heat_loss_data,
        retrofit_strategy=retrofit_strategy,
        scenario_comparison=scenario_comparison,
        materials_list=materials_list,
        cost_estimate=cost_estimate,
        client_info=client_info
    )
    
    # Return as downloadable PDF
    filename = f"RetrofitIQ_Report_{building.get('name', 'Building').replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
    
    return Response(
        content=bytes(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@api_router.post("/report/quick-summary")
async def generate_quick_report(building_id: str = Body(...), user: User = Depends(get_current_user)):
    """Generate a quick summary PDF report"""
    
    building = await db.buildings.find_one(
        {"building_id": building_id, "user_id": user.user_id},
        {"_id": 0}
    )
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    building_data = building.get("input_data", {})
    building_data["name"] = building.get("name", "Building")
    
    analysis_results = building.get("analysis_results", {
        "epc_rating": "D",
        "energy_intensity_kwh_m2": 150,
        "recommendations": [
            "Consider wall insulation",
            "Improve airtightness",
            "Upgrade windows"
        ]
    })
    
    pdf_bytes = generate_quick_summary_report(building_data, analysis_results)
    
    filename = f"RetrofitIQ_Summary_{datetime.now().strftime('%Y%m%d')}.pdf"
    
    return Response(
        content=bytes(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

# =============================================================================
# API ENDPOINTS - HEALTH CHECK
# =============================================================================

# =============================================================================
# API ENDPOINTS - AI RETROFIT ANALYSIS
# =============================================================================
from ai_retrofit_analysis import (
    calculate_heat_loss_breakdown,
    generate_retrofit_priority_plan,
    analyze_thermal_image_with_ai,
    generate_ai_diagnosis_summary,
    get_heat_loss_breakdown_dict,
    get_recommendations_dict,
    get_thermal_defects_dict
)

class HeatLossRequest(BaseModel):
    building_data: Dict[str, Any]
    measured_data: Optional[Dict[str, Any]] = None

class RetrofitPriorityRequest(BaseModel):
    building_data: Dict[str, Any]
    measured_data: Optional[Dict[str, Any]] = None
    thermal_defects: Optional[List[Dict[str, Any]]] = None

class ThermalImageAnalysisRequest(BaseModel):
    image_base64: str
    building_context: Dict[str, Any]

class DiagnosisSummaryRequest(BaseModel):
    building_data: Dict[str, Any]
    measured_data: Optional[Dict[str, Any]] = None
    thermal_defects: Optional[List[Dict[str, Any]]] = None

@api_router.post("/analysis/heat-loss-breakdown")
async def api_heat_loss_breakdown(request: HeatLossRequest):
    """Calculate heat loss breakdown by building element"""
    try:
        breakdown = calculate_heat_loss_breakdown(
            request.building_data,
            request.measured_data
        )
        return {
            "success": True,
            "breakdown": get_heat_loss_breakdown_dict(breakdown)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/analysis/retrofit-priority")
async def api_retrofit_priority(request: RetrofitPriorityRequest):
    """Generate prioritized retrofit recommendations"""
    try:
        recommendations = generate_retrofit_priority_plan(
            request.building_data,
            request.measured_data,
            request.thermal_defects
        )
        return {
            "success": True,
            "recommendations": get_recommendations_dict(recommendations),
            "count": len(recommendations)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/analysis/thermal-image")
async def api_analyze_thermal_image(request: ThermalImageAnalysisRequest):
    """AI analysis of thermal images to detect defects"""
    try:
        defects = await analyze_thermal_image_with_ai(
            request.image_base64,
            request.building_context
        )
        return {
            "success": True,
            "defects": get_thermal_defects_dict(defects),
            "count": len(defects)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/analysis/diagnosis-summary")
async def api_diagnosis_summary(request: DiagnosisSummaryRequest):
    """Generate AI-powered building diagnostic summary"""
    try:
        # First calculate heat loss breakdown
        breakdown = calculate_heat_loss_breakdown(
            request.building_data,
            request.measured_data
        )
        
        # Convert thermal defects if provided
        thermal_defects = None
        if request.thermal_defects:
            from ai_retrofit_analysis import ThermalDefect
            thermal_defects = [
                ThermalDefect(**d) for d in request.thermal_defects
            ]
        
        # Generate AI summary
        summary = await generate_ai_diagnosis_summary(
            request.building_data,
            request.measured_data,
            thermal_defects,
            breakdown
        )
        
        return {
            "success": True,
            "summary": summary,
            "heat_loss_breakdown": get_heat_loss_breakdown_dict(breakdown)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/")
async def root():
    return {"message": "RetrofitIQ API", "version": "2.0.0"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# Include router and middleware
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

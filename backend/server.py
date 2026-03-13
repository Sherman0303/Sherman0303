from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Response, Request, Query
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
from pdf_generator import create_pdf_report
from thermal_analysis import analyze_thermal_image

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

app = FastAPI(title="Building Performance Diagnostic Platform")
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
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"retrofit_{building_id}_{uuid.uuid4().hex[:8]}",
            system_message="""You are an expert building physics consultant specializing in energy retrofit. 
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
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.files.insert_one(file_doc)
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "file_type": file_type,
        "message": "File uploaded successfully"
    }

@api_router.get("/buildings/{building_id}/files")
async def list_files(building_id: str, user: User = Depends(get_current_user)):
    """List uploaded files for a building"""
    files = await db.files.find({"building_id": building_id, "user_id": user.user_id}, {"_id": 0, "content": 0}).to_list(100)
    return files

# =============================================================================
# API ENDPOINTS - HEALTH CHECK
# =============================================================================

@api_router.get("/")
async def root():
    return {"message": "Building Performance Diagnostic Platform API", "version": "1.0.0"}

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

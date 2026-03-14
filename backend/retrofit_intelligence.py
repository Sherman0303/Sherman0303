# Retrofit Intelligence Database
# Stores anonymized project data to improve recommendations over time
# All personally identifiable information (PII) is stripped before storage

from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel
import hashlib


class AnonymizedProjectData(BaseModel):
    """Schema for anonymized project storage"""
    # Building characteristics (anonymized)
    building_archetype: str  # e.g., "1960s_semi_detached"
    building_form: str  # detached, semi, terrace, flat
    floor_area_band: str  # "50-75", "75-100", "100-150", "150-200", "200+"
    construction_period: str  # pre_1919, 1919_1944, etc.
    wall_type: Optional[str] = None
    glazing_type: Optional[str] = None
    
    # Location (anonymized to region level only)
    climate_zone: str  # "mild", "moderate", "cold", "very_cold"
    country_code: str  # GB, DE, FR, etc.
    region_type: str  # "urban", "suburban", "rural"
    
    # Pre-retrofit performance
    pre_retrofit: Dict[str, Any]  # U-values, ACH50, EPC, energy intensity
    
    # Retrofit measures applied
    measures_applied: List[str]
    
    # Post-retrofit performance (if available)
    post_retrofit: Optional[Dict[str, Any]] = None
    
    # Costs and outcomes
    total_investment: Optional[float] = None
    currency: str = "EUR"
    actual_energy_savings_percent: Optional[float] = None
    actual_payback_years: Optional[float] = None
    
    # Quality indicators
    calibration_quality: str  # high, medium, low
    data_completeness: float  # 0-100%


class IntelligenceRecord(BaseModel):
    """Full intelligence record with metadata"""
    record_id: str
    created_at: str
    data: AnonymizedProjectData
    source_hash: str  # Hash of original project for deduplication


# Climate zone classification based on heating degree days
CLIMATE_ZONES = {
    "mild": (0, 2000),      # HDD < 2000 (e.g., Southern Spain, Portugal)
    "moderate": (2000, 2800),  # HDD 2000-2800 (e.g., UK, Netherlands)
    "cold": (2800, 4000),   # HDD 2800-4000 (e.g., Germany, Poland)
    "very_cold": (4000, 10000)  # HDD > 4000 (e.g., Scandinavia, Alps)
}

# Floor area bands for anonymization
FLOOR_AREA_BANDS = [
    (0, 50, "under_50"),
    (50, 75, "50_75"),
    (75, 100, "75_100"),
    (100, 150, "100_150"),
    (150, 200, "150_200"),
    (200, 300, "200_300"),
    (300, float('inf'), "over_300")
]


def get_climate_zone(heating_degree_days: float) -> str:
    """Classify climate zone from HDD"""
    for zone, (min_hdd, max_hdd) in CLIMATE_ZONES.items():
        if min_hdd <= heating_degree_days < max_hdd:
            return zone
    return "moderate"


def get_floor_area_band(floor_area: float) -> str:
    """Anonymize floor area to band"""
    for min_area, max_area, band in FLOOR_AREA_BANDS:
        if min_area <= floor_area < max_area:
            return band
    return "100_150"


def classify_region_type(city: str, population: Optional[int] = None) -> str:
    """Classify region type - simplified"""
    major_cities = [
        "london", "paris", "berlin", "madrid", "rome", "amsterdam", 
        "brussels", "vienna", "stockholm", "oslo", "copenhagen",
        "dublin", "edinburgh", "manchester", "birmingham", "munich",
        "hamburg", "frankfurt", "barcelona", "milan", "warsaw"
    ]
    if city and city.lower() in major_cities:
        return "urban"
    return "suburban"


def generate_building_archetype(year_built: int, building_form: str, wall_type: Optional[str] = None) -> str:
    """Generate archetype string for pattern matching"""
    # Decade classification
    if year_built < 1919:
        decade = "pre1919"
    elif year_built < 1945:
        decade = "1920s_40s"
    elif year_built < 1965:
        decade = "1950s_60s"
    elif year_built < 1980:
        decade = "1970s"
    elif year_built < 1995:
        decade = "1980s_90s"
    elif year_built < 2010:
        decade = "2000s"
    else:
        decade = "2010s_plus"
    
    # Normalize building form
    form_map = {
        "detached": "detached",
        "semi_detached": "semi",
        "mid_terrace": "terrace",
        "end_terrace": "terrace",
        "flat_ground": "flat",
        "flat_mid": "flat",
        "flat_top": "flat",
        "bungalow": "bungalow"
    }
    form = form_map.get(building_form, building_form)
    
    archetype = f"{decade}_{form}"
    if wall_type:
        archetype += f"_{wall_type}"
    
    return archetype


def create_source_hash(project_id: str, user_id: str) -> str:
    """Create hash for deduplication without storing original IDs"""
    combined = f"{project_id}:{user_id}"
    return hashlib.sha256(combined.encode()).hexdigest()[:16]


def anonymize_project_data(
    building_data: Dict[str, Any],
    analysis_results: Dict[str, Any],
    climate_data: Dict[str, Any],
    retrofit_measures: List[str] = None,
    retrofit_results: Dict[str, Any] = None,
    project_id: str = "",
    user_id: str = ""
) -> IntelligenceRecord:
    """
    Anonymize project data for storage in intelligence database.
    Strips all PII while preserving technical patterns.
    """
    
    # Extract and anonymize building characteristics
    year_built = building_data.get("year_built", 1970)
    building_form = building_data.get("building_form", "detached")
    floor_area = building_data.get("total_floor_area_m2", 100)
    wall_type = building_data.get("wall_type")
    glazing_type = building_data.get("glazing_type")
    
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
    elif year_built < 2003:
        construction_period = "1991_2002"
    elif year_built < 2013:
        construction_period = "2003_2012"
    else:
        construction_period = "post_2013"
    
    # Extract climate data
    hdd = climate_data.get("heating_degree_days", 2500)
    country_code = climate_data.get("country", building_data.get("country", "GB"))
    city = climate_data.get("city", building_data.get("city", ""))
    
    # Pre-retrofit performance
    u_values = analysis_results.get("u_values", {})
    energy = analysis_results.get("energy", {})
    health_score = analysis_results.get("building_health_score", {})
    
    pre_retrofit = {
        "wall_u_value": u_values.get("wall"),
        "roof_u_value": u_values.get("roof", 0.25),
        "floor_u_value": u_values.get("floor", 0.35),
        "window_u_value": u_values.get("window_avg"),
        "ach50": building_data.get("airtightness_ach50"),
        "energy_intensity_kwh_m2": energy.get("energy_intensity_kwh_m2"),
        "epc_rating": analysis_results.get("epc_rating"),
        "health_score": health_score.get("overall")
    }
    
    # Post-retrofit performance (if available)
    post_retrofit = None
    if retrofit_results:
        post_retrofit = {
            "energy_intensity_kwh_m2": retrofit_results.get("energy_intensity_kwh_m2"),
            "epc_rating": retrofit_results.get("epc_rating"),
            "energy_savings_percent": retrofit_results.get("energy_savings_percent"),
            "ach50": retrofit_results.get("ach50")
        }
    
    # Calculate data completeness
    completeness_factors = [
        pre_retrofit.get("wall_u_value") is not None,
        pre_retrofit.get("ach50") is not None,
        pre_retrofit.get("energy_intensity_kwh_m2") is not None,
        building_data.get("has_thermal_imaging", False),
        building_data.get("has_site_inspection", False),
        retrofit_measures is not None and len(retrofit_measures) > 0,
        post_retrofit is not None
    ]
    data_completeness = (sum(completeness_factors) / len(completeness_factors)) * 100
    
    # Determine calibration quality
    has_blower_door = building_data.get("airtightness_ach50") is not None
    has_heat_flux = building_data.get("heat_flux_u_value") is not None
    has_observations = building_data.get("has_thermal_imaging") or building_data.get("has_site_inspection")
    
    if has_blower_door and has_heat_flux:
        calibration_quality = "high"
    elif has_blower_door or has_heat_flux or has_observations:
        calibration_quality = "medium"
    else:
        calibration_quality = "low"
    
    # Create anonymized data
    anonymized = AnonymizedProjectData(
        building_archetype=generate_building_archetype(year_built, building_form, wall_type),
        building_form=building_form,
        floor_area_band=get_floor_area_band(floor_area),
        construction_period=construction_period,
        wall_type=wall_type,
        glazing_type=glazing_type,
        climate_zone=get_climate_zone(hdd),
        country_code=country_code[:2].upper() if country_code else "GB",
        region_type=classify_region_type(city),
        pre_retrofit=pre_retrofit,
        measures_applied=retrofit_measures or [],
        post_retrofit=post_retrofit,
        total_investment=retrofit_results.get("total_investment") if retrofit_results else None,
        currency=building_data.get("currency", "EUR"),
        actual_energy_savings_percent=retrofit_results.get("actual_energy_savings_percent") if retrofit_results else None,
        actual_payback_years=retrofit_results.get("actual_payback_years") if retrofit_results else None,
        calibration_quality=calibration_quality,
        data_completeness=round(data_completeness, 1)
    )
    
    # Create record
    record = IntelligenceRecord(
        record_id=f"INT-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        created_at=datetime.now(timezone.utc).isoformat(),
        data=anonymized,
        source_hash=create_source_hash(project_id, user_id)
    )
    
    return record


def find_similar_projects(
    archetype: str,
    climate_zone: str,
    construction_period: str,
    records: List[Dict[str, Any]],
    min_completeness: float = 50.0
) -> List[Dict[str, Any]]:
    """Find similar projects for pattern matching"""
    similar = []
    
    for record in records:
        data = record.get("data", {})
        
        # Skip low completeness records
        if data.get("data_completeness", 0) < min_completeness:
            continue
        
        # Match criteria (with flexibility)
        archetype_match = data.get("building_archetype", "").startswith(archetype.split("_")[0])
        climate_match = data.get("climate_zone") == climate_zone
        period_match = data.get("construction_period") == construction_period
        
        # Score similarity
        score = 0
        if archetype_match:
            score += 40
        if climate_match:
            score += 30
        if period_match:
            score += 30
        
        if score >= 60:  # At least 60% match
            similar.append({
                **record,
                "similarity_score": score
            })
    
    # Sort by similarity score
    similar.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
    
    return similar[:10]  # Return top 10


def calculate_platform_statistics(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate aggregate statistics from intelligence database"""
    if not records:
        return {
            "total_projects": 0,
            "message": "No data available yet"
        }
    
    total = len(records)
    
    # Count by archetype
    archetypes = {}
    for r in records:
        arch = r.get("data", {}).get("building_archetype", "unknown")
        archetypes[arch] = archetypes.get(arch, 0) + 1
    
    # Count by climate zone
    climate_zones = {}
    for r in records:
        zone = r.get("data", {}).get("climate_zone", "unknown")
        climate_zones[zone] = climate_zones.get(zone, 0) + 1
    
    # Count by construction period
    periods = {}
    for r in records:
        period = r.get("data", {}).get("construction_period", "unknown")
        periods[period] = periods.get(period, 0) + 1
    
    # Average energy savings (where available)
    savings_values = [
        r.get("data", {}).get("actual_energy_savings_percent")
        for r in records
        if r.get("data", {}).get("actual_energy_savings_percent") is not None
    ]
    avg_savings = sum(savings_values) / len(savings_values) if savings_values else None
    
    # Most common measures
    measure_counts = {}
    for r in records:
        measures = r.get("data", {}).get("measures_applied", [])
        for m in measures:
            measure_counts[m] = measure_counts.get(m, 0) + 1
    
    top_measures = sorted(measure_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    # Average data completeness
    completeness_values = [r.get("data", {}).get("data_completeness", 0) for r in records]
    avg_completeness = sum(completeness_values) / len(completeness_values) if completeness_values else 0
    
    return {
        "total_projects": total,
        "by_archetype": archetypes,
        "by_climate_zone": climate_zones,
        "by_construction_period": periods,
        "average_energy_savings_percent": round(avg_savings, 1) if avg_savings else None,
        "top_measures": [{"measure": m, "count": c} for m, c in top_measures],
        "average_data_completeness": round(avg_completeness, 1),
        "high_quality_records": len([r for r in records if r.get("data", {}).get("calibration_quality") == "high"]),
        "records_with_outcomes": len([r for r in records if r.get("data", {}).get("post_retrofit") is not None])
    }


def generate_recommendations_from_patterns(
    similar_projects: List[Dict[str, Any]],
    current_building: Dict[str, Any]
) -> Dict[str, Any]:
    """Generate recommendations based on similar project outcomes"""
    if not similar_projects:
        return {
            "available": False,
            "message": "Not enough similar projects for pattern-based recommendations"
        }
    
    # Aggregate successful measures
    measure_success = {}
    for project in similar_projects:
        data = project.get("data", {})
        savings = data.get("actual_energy_savings_percent")
        measures = data.get("measures_applied", [])
        
        if savings and savings > 20:  # Consider >20% savings as successful
            for measure in measures:
                if measure not in measure_success:
                    measure_success[measure] = {"count": 0, "avg_savings": []}
                measure_success[measure]["count"] += 1
                measure_success[measure]["avg_savings"].append(savings)
    
    # Calculate average savings per measure
    recommended_measures = []
    for measure, stats in measure_success.items():
        if stats["count"] >= 2:  # At least 2 successful projects
            avg = sum(stats["avg_savings"]) / len(stats["avg_savings"])
            recommended_measures.append({
                "measure": measure,
                "success_count": stats["count"],
                "average_savings_percent": round(avg, 1)
            })
    
    recommended_measures.sort(key=lambda x: x["average_savings_percent"], reverse=True)
    
    # Calculate expected outcomes
    all_savings = [
        p.get("data", {}).get("actual_energy_savings_percent")
        for p in similar_projects
        if p.get("data", {}).get("actual_energy_savings_percent")
    ]
    
    expected_savings = None
    if all_savings:
        expected_savings = {
            "min": round(min(all_savings), 1),
            "max": round(max(all_savings), 1),
            "average": round(sum(all_savings) / len(all_savings), 1)
        }
    
    return {
        "available": True,
        "similar_projects_count": len(similar_projects),
        "recommended_measures": recommended_measures[:5],
        "expected_savings": expected_savings,
        "confidence": "high" if len(similar_projects) >= 5 else "medium" if len(similar_projects) >= 2 else "low"
    }

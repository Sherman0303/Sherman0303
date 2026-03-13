# Construction Detail Generator
# Generates practical retrofit construction details and guidance

from typing import Dict, List, Any

# Construction detail templates
CONSTRUCTION_DETAILS = {
    "window_installation": {
        "title": "Window Installation to Passive House Standard",
        "category": "Windows & Doors",
        "description": "High-performance window installation with continuous airtight and weather seals",
        "layers": [
            {"name": "External weather seal (compriband)", "position": "outer", "purpose": "Weather protection"},
            {"name": "Window frame", "position": "middle", "purpose": "Structural support"},
            {"name": "Insulation zone (frame cavity)", "position": "middle", "purpose": "Thermal break"},
            {"name": "Internal airtight seal", "position": "inner", "purpose": "Air barrier continuity"}
        ],
        "installation_sequence": [
            "1. Remove old window and clean opening thoroughly",
            "2. Check opening for squareness and level (max 3mm deviation)",
            "3. Apply compriband tape to window frame outer edge",
            "4. Position window in opening using appropriate packers",
            "5. Check level, plumb and square before fixing",
            "6. Fix frame with approved fixings (min 150mm from corners, max 700mm spacing)",
            "7. Apply internal airtight tape connecting frame to wall airtight layer",
            "8. Apply external weather tape connecting to external render/cladding",
            "9. Insulate reveal gap with appropriate insulation",
            "10. Install internal and external sills with proper drainage",
            "11. Test operation of all opening lights"
        ],
        "critical_details": [
            "Tape overlap at corners minimum 50mm",
            "No gaps or fish-mouths in tape application",
            "Continuous seal around entire frame perimeter",
            "Compriband must be compressed by 20-33%",
            "Allow 24 hours before plastering over tapes"
        ],
        "thermal_bridge_prevention": [
            "Insulate window reveal to minimum 40mm",
            "Use thermal break packers (not timber)",
            "Position window in insulation plane where possible",
            "Insulated window sill to prevent cold bridge"
        ],
        "airtightness_checklist": [
            "Internal tape bonded to clean, dust-free surface",
            "Continuous seal with no gaps",
            "Tape corners properly formed with folded overlaps",
            "Connection to wall airtight layer verified",
            "Smoke test after installation"
        ],
        "quality_verification": [
            "Visual inspection of all seals",
            "Smoke pencil test around frame",
            "Thermal imaging after heating season starts",
            "Blower door test contribution check"
        ]
    },
    "external_wall_insulation": {
        "title": "External Wall Insulation (EWI/ETICS)",
        "category": "Wall Insulation",
        "description": "External insulation system with render finish",
        "layers": [
            {"name": "Existing wall substrate", "position": "inner", "purpose": "Structural"},
            {"name": "Adhesive mortar", "position": "middle", "purpose": "Fixing"},
            {"name": "Insulation board (mineral wool/EPS)", "position": "middle", "purpose": "Thermal"},
            {"name": "Mechanical fixings", "position": "middle", "purpose": "Fixing"},
            {"name": "Base coat with mesh", "position": "middle", "purpose": "Reinforcement"},
            {"name": "Primer", "position": "outer", "purpose": "Adhesion"},
            {"name": "Finish coat", "position": "outer", "purpose": "Weather protection"}
        ],
        "installation_sequence": [
            "1. Survey existing wall - check for damp, loose material, services",
            "2. Install starter track at base with thermal break",
            "3. Apply adhesive to insulation boards (dot-dab or full bed)",
            "4. Fix boards from bottom up, staggering vertical joints",
            "5. Ensure boards are flat and joints tight (max 2mm gap)",
            "6. Cut and fit around openings with no joints at corners",
            "7. Install mechanical fixings (min 6/m² body, 12/m² edges)",
            "8. Apply corner beads and movement joints",
            "9. Apply base coat embedding reinforcing mesh",
            "10. Allow curing (min 7 days depending on conditions)",
            "11. Apply primer coat",
            "12. Apply final render finish"
        ],
        "critical_details": [
            "Starter track thermal break to prevent cold bridge",
            "Diagonal cuts at window corners to prevent cracking",
            "Extra mesh layer at corners and openings",
            "Fire barriers at floor levels (as required)",
            "Adequate ventilation gap if over existing render"
        ],
        "thermal_bridge_prevention": [
            "Continuous insulation around window reveals",
            "Insulation return at window and door openings",
            "Thermal break at base track",
            "Junction treatment at roof/eaves",
            "Service penetration insulation"
        ],
        "airtightness_checklist": [
            "Seal around all service penetrations",
            "Junction with windows properly taped",
            "Base track sealed to foundation",
            "Roof/wall junction treatment complete"
        ],
        "quality_verification": [
            "Adhesive coverage check (min 40%)",
            "Flatness check (2m rule - max 3mm deviation)",
            "Fixing pull-out test (sample)",
            "Mesh overlap verification (min 100mm)",
            "Render thickness check"
        ]
    },
    "internal_wall_insulation": {
        "title": "Internal Wall Insulation (IWI)",
        "category": "Wall Insulation",
        "description": "Internal insulation with intelligent vapour control",
        "layers": [
            {"name": "Existing wall", "position": "outer", "purpose": "Structural"},
            {"name": "Adhesive (if direct fix)", "position": "middle", "purpose": "Fixing"},
            {"name": "Insulation board", "position": "middle", "purpose": "Thermal"},
            {"name": "Vapour control layer", "position": "inner", "purpose": "Moisture management"},
            {"name": "Service void (optional)", "position": "inner", "purpose": "Services"},
            {"name": "Plasterboard finish", "position": "inner", "purpose": "Surface finish"}
        ],
        "installation_sequence": [
            "1. Survey wall for damp and treat any rising/penetrating damp first",
            "2. Remove skirting, radiators, electrical fittings",
            "3. Apply insulation boards with adhesive (ensure full contact)",
            "4. Or install timber/metal battens and fit insulation between",
            "5. Install vapour control layer (VCL) on warm side",
            "6. Tape all VCL joints with 50mm overlap",
            "7. Seal VCL at all edges - floor, ceiling, corners",
            "8. Install service void battens if required",
            "9. Run services in void (not through VCL)",
            "10. Install plasterboard and finish",
            "11. Seal at all service penetrations"
        ],
        "critical_details": [
            "Address any damp issues BEFORE insulating",
            "Use breathable insulation for solid walls",
            "Intelligent membrane preferred over standard VCL",
            "Maintain airtight seal at all edges and penetrations",
            "Allow 40-50mm insulation minimum"
        ],
        "thermal_bridge_prevention": [
            "Return insulation at window reveals",
            "Party wall junction treatment",
            "Floor-wall junction insulation",
            "Ceiling junction treatment"
        ],
        "airtightness_checklist": [
            "VCL continuous across all internal faces",
            "All joints taped with compatible tape",
            "Sealed at floor with sealant or tape",
            "Sealed at ceiling junction",
            "Service penetrations sealed with grommets"
        ],
        "quality_verification": [
            "VCL integrity test (visual and smoke)",
            "Tape adhesion check",
            "Thermal imaging to verify coverage",
            "Monitor humidity after completion"
        ],
        "moisture_warnings": [
            "CRITICAL: Interstitial condensation risk with solid walls",
            "Use hygroscopic insulation (wood fibre) where possible",
            "Intelligent membranes allow summer drying",
            "Monitor internal humidity - maintain below 60%",
            "Ensure adequate ventilation post-retrofit"
        ]
    },
    "roof_wall_junction": {
        "title": "Roof to Wall Junction (Warm Roof)",
        "category": "Junctions",
        "description": "Continuous insulation and airtightness at roof-wall junction",
        "layers": [
            {"name": "Wall insulation", "position": "vertical", "purpose": "Thermal continuity"},
            {"name": "Junction insulation", "position": "corner", "purpose": "Thermal bridge mitigation"},
            {"name": "Roof insulation", "position": "horizontal", "purpose": "Thermal continuity"},
            {"name": "Airtight layer connection", "position": "continuous", "purpose": "Air barrier"}
        ],
        "installation_sequence": [
            "1. Plan junction detail before starting wall or roof insulation",
            "2. Install wall insulation up to eaves level",
            "3. Install blocking between rafters at wall plate",
            "4. Apply airtight membrane across junction",
            "5. Connect wall airtight layer to roof airtight layer",
            "6. Tape all joints with compatible tape",
            "7. Install roof insulation over/between rafters",
            "8. Verify continuous insulation envelope"
        ],
        "critical_details": [
            "No gaps at junction - cold air bypass route",
            "Airtight layer MUST be continuous",
            "Allow for ventilation above insulation if cold roof",
            "Fire stopping may be required"
        ],
        "thermal_bridge_prevention": [
            "Insulation overlap at junction minimum 100mm",
            "No gaps between wall and roof insulation",
            "Seal around rafters/trusses at wall plate"
        ],
        "airtightness_checklist": [
            "Membrane continuous from wall to roof",
            "All tape joints accessible and verifiable",
            "Services sealed where passing through junction"
        ],
        "quality_verification": [
            "Visual inspection of membrane continuity",
            "Thermal imaging at eaves externally",
            "Blower door smoke test at junction"
        ]
    },
    "floor_wall_junction": {
        "title": "Floor to Wall Junction",
        "category": "Junctions",
        "description": "Ground floor to external wall thermal and airtight junction",
        "layers": [
            {"name": "Foundation/floor slab", "position": "horizontal", "purpose": "Structural"},
            {"name": "Floor insulation", "position": "horizontal", "purpose": "Thermal"},
            {"name": "Wall insulation", "position": "vertical", "purpose": "Thermal"},
            {"name": "Perimeter insulation", "position": "edge", "purpose": "Thermal bridge mitigation"},
            {"name": "Airtight seal", "position": "junction", "purpose": "Air barrier"}
        ],
        "installation_sequence": [
            "1. If EWI: extend insulation below DPC level",
            "2. Install perimeter insulation at floor edge",
            "3. Install floor insulation with tight fit to perimeter",
            "4. Apply airtight seal at wall-floor junction",
            "5. Tape membrane to floor slab/screed",
            "6. Continue wall insulation to meet floor insulation",
            "7. Ensure no thermal bridge at junction"
        ],
        "critical_details": [
            "Below-ground insulation must be moisture resistant (XPS)",
            "Insect mesh at base of EWI system",
            "Maintain DPC integrity",
            "Allow for ground movement with flexible seal"
        ],
        "thermal_bridge_prevention": [
            "Floor edge insulation minimum 50mm",
            "EWI continues 150mm below ground level",
            "Thermal break at floor slab edge"
        ],
        "airtightness_checklist": [
            "Continuous seal at wall-floor junction",
            "Membrane dressed over slab edge",
            "Flexible sealant at movement joints"
        ],
        "quality_verification": [
            "Thermal imaging at skirting level",
            "Visual check of below-ground insulation",
            "Smoke test at wall-floor junction"
        ]
    },
    "service_penetrations": {
        "title": "Service Penetrations Sealing",
        "category": "Airtightness",
        "description": "Airtight sealing of pipes, cables and ducts passing through the building envelope",
        "installation_sequence": [
            "1. Identify all penetration locations before finishing",
            "2. Use pre-formed grommets for cables (e.g., SIGA Rissan)",
            "3. Use EPDM sleeves for pipes",
            "4. Seal duct penetrations with tape and mastic",
            "5. Multiple cables through single large grommet",
            "6. Allow for thermal movement on hot pipes",
            "7. Install service penetrations AFTER airtight layer where possible"
        ],
        "critical_details": [
            "Plan penetrations to minimize number",
            "Group services to reduce penetration points",
            "Use oversize sleeves for future access",
            "Label all sealed penetrations for future reference"
        ],
        "airtightness_checklist": [
            "All cables through appropriate grommets",
            "Pipes sleeved with EPDM seals",
            "Ducts sealed with compatible tape/mastic",
            "No penetrations through VCL without sealing"
        ],
        "quality_verification": [
            "Visual inspection of all seals",
            "Smoke test each penetration",
            "Document locations for maintenance"
        ]
    }
}

# Retrofit grant database by country
RETROFIT_GRANTS = {
    "GB": {
        "country_name": "United Kingdom",
        "programs": [
            {
                "name": "Great British Insulation Scheme",
                "description": "Insulation grants for eligible households",
                "eligible_measures": ["Cavity wall insulation", "Loft insulation", "Solid wall insulation", "Flat roof insulation"],
                "eligibility": "Households in Council Tax bands A-D, or receiving certain benefits",
                "max_funding": "Up to 100% for eligible households",
                "website": "https://www.gov.uk/apply-great-british-insulation-scheme"
            },
            {
                "name": "Boiler Upgrade Scheme",
                "description": "Grants for heat pump installation",
                "eligible_measures": ["Air source heat pump", "Ground source heat pump"],
                "eligibility": "Homeowners with valid EPC, replacing fossil fuel heating",
                "max_funding": "£7,500 for air source, £7,500 for ground source",
                "website": "https://www.gov.uk/apply-boiler-upgrade-scheme"
            },
            {
                "name": "Home Upgrade Grant (HUG2)",
                "description": "Energy efficiency upgrades for low-income households",
                "eligible_measures": ["Insulation", "Heating", "Solar PV"],
                "eligibility": "Low income households in off-gas-grid properties",
                "max_funding": "Up to £25,000",
                "website": "https://www.gov.uk/apply-home-upgrade-grant"
            }
        ],
        "regulations": [
            {"name": "Building Regulations Part L", "description": "Thermal performance requirements for new and retrofit work"},
            {"name": "PAS 2035", "description": "Retrofit standard for domestic buildings"},
            {"name": "EPC Requirements", "description": "Minimum EPC E for rental properties"}
        ]
    },
    "DE": {
        "country_name": "Germany",
        "programs": [
            {
                "name": "BEG (Bundesförderung für effiziente Gebäude)",
                "description": "Federal funding for efficient buildings",
                "eligible_measures": ["Insulation", "Windows", "Heating systems", "Building automation"],
                "eligibility": "Homeowners and landlords",
                "max_funding": "Up to 45% of eligible costs for individual measures",
                "website": "https://www.bafa.de/DE/Energie/Effiziente_Gebaeude/"
            },
            {
                "name": "KfW Efficiency House Funding",
                "description": "Low-interest loans for comprehensive retrofits",
                "eligible_measures": ["Full retrofit to efficiency house standard"],
                "eligibility": "Achieving defined efficiency house levels",
                "max_funding": "Up to €150,000 loan with grants",
                "website": "https://www.kfw.de/"
            }
        ],
        "regulations": [
            {"name": "GEG (Gebäudeenergiegesetz)", "description": "Building Energy Act requirements"},
            {"name": "EnEV Standards", "description": "Energy saving regulations for buildings"}
        ]
    },
    "IE": {
        "country_name": "Ireland",
        "programs": [
            {
                "name": "SEAI Better Energy Homes",
                "description": "Grants for home energy upgrades",
                "eligible_measures": ["Insulation", "Heat pumps", "Solar PV", "Heating controls"],
                "eligibility": "Homeowners of properties built before 2011",
                "max_funding": "€3,000-€6,500 depending on measure",
                "website": "https://www.seai.ie/grants/home-energy-grants/"
            },
            {
                "name": "SEAI National Home Energy Upgrade Scheme",
                "description": "Comprehensive deep retrofit support",
                "eligible_measures": ["Full home energy upgrade to B2 BER"],
                "eligibility": "All homeowners",
                "max_funding": "50% of costs, up to €25,000",
                "website": "https://www.seai.ie/grants/national-home-energy-upgrade/"
            }
        ],
        "regulations": [
            {"name": "Part L Building Regulations", "description": "Conservation of fuel and energy"},
            {"name": "NZEB Requirements", "description": "Nearly Zero Energy Building standards"}
        ]
    },
    "FR": {
        "country_name": "France",
        "programs": [
            {
                "name": "MaPrimeRénov'",
                "description": "Main retrofit grant program",
                "eligible_measures": ["Insulation", "Heating", "Ventilation", "Windows"],
                "eligibility": "All homeowners and landlords",
                "max_funding": "€2,000-€10,000 depending on income and measures",
                "website": "https://www.maprimerenov.gouv.fr/"
            },
            {
                "name": "Éco-prêt à taux zéro",
                "description": "Interest-free eco-loan",
                "eligible_measures": ["Comprehensive retrofit packages"],
                "eligibility": "Properties built before 1990",
                "max_funding": "Up to €50,000 loan at 0% interest",
                "website": "https://www.service-public.fr/particuliers/vosdroits/F19905"
            }
        ],
        "regulations": [
            {"name": "RE2020", "description": "Environmental regulation for new buildings"},
            {"name": "DPE Audit", "description": "Energy performance diagnosis requirements"}
        ]
    },
    "NL": {
        "country_name": "Netherlands",
        "programs": [
            {
                "name": "ISDE (Investeringssubsidie duurzame energie)",
                "description": "Sustainable energy investment subsidy",
                "eligible_measures": ["Heat pumps", "Solar water heating", "Insulation"],
                "eligibility": "Homeowners",
                "max_funding": "€1,000-€3,000 per measure",
                "website": "https://www.rvo.nl/subsidies-financiering/isde"
            },
            {
                "name": "Nationaal Warmtefonds",
                "description": "National Heat Fund loans",
                "eligible_measures": ["Comprehensive home improvements"],
                "eligibility": "All homeowners",
                "max_funding": "Low-interest loans up to €65,000",
                "website": "https://www.warmtefonds.nl/"
            }
        ],
        "regulations": [
            {"name": "BENG Requirements", "description": "Nearly energy-neutral building standards"},
            {"name": "Energy Label Requirements", "description": "Minimum C label for rental by 2030"}
        ]
    }
}


def get_construction_detail(detail_type: str) -> Dict[str, Any]:
    """Get construction detail guidance"""
    detail = CONSTRUCTION_DETAILS.get(detail_type)
    if not detail:
        return {"error": f"Detail type '{detail_type}' not found"}
    return detail


def get_all_construction_details() -> List[Dict[str, Any]]:
    """Get list of all available construction details"""
    return [
        {"id": key, "title": val["title"], "category": val["category"]}
        for key, val in CONSTRUCTION_DETAILS.items()
    ]


def get_junction_detail(junction_type: str) -> Dict[str, Any]:
    """Get construction detail for a specific junction type (alias for get_construction_detail)"""
    return get_construction_detail(junction_type)


def get_all_junction_types() -> List[Dict[str, Any]]:
    """Get list of all available junction detail types"""
    return get_all_construction_details()


def get_retrofit_detail(detail_type: str) -> Dict[str, Any]:
    """Get retrofit construction detail"""
    return get_construction_detail(detail_type)


def get_all_retrofit_details() -> List[Dict[str, Any]]:
    """Get list of all retrofit detail types"""
    return get_all_construction_details()


def generate_construction_package(
    building_type: str,
    retrofit_type: str,
    selected_junctions: List[str]
) -> Dict[str, Any]:
    """Generate complete construction package for a retrofit project"""
    package = {
        "project_summary": {
            "building_type": building_type,
            "retrofit_type": retrofit_type,
            "junctions_included": selected_junctions
        },
        "junction_details": [],
        "materials_schedule": [],
        "quality_checklist": []
    }
    
    all_materials = set()
    all_checks = set()
    
    for junction in selected_junctions:
        detail = CONSTRUCTION_DETAILS.get(junction)
        if detail:
            package["junction_details"].append({
                "junction_type": junction,
                "title": detail["title"],
                "installation_sequence": detail.get("installation_sequence", []),
                "critical_details": detail.get("critical_details", []),
                "airtightness_checklist": detail.get("airtightness_checklist", [])
            })
            # Collect materials
            for layer in detail.get("layers", []):
                all_materials.add(layer.get("name", ""))
            # Collect quality checks
            for check in detail.get("quality_verification", []):
                all_checks.add(check)
    
    package["materials_schedule"] = list(all_materials)
    package["quality_checklist"] = list(all_checks)
    
    return package


def get_airtightness_checklist() -> Dict[str, Any]:
    """Get comprehensive airtightness installation checklist"""
    return {
        "pre_installation": [
            "Identify airtight line on all drawings",
            "Plan membrane/tape connections at all junctions",
            "Order all airtight products in advance",
            "Brief all trades on airtightness requirements",
            "Plan penetration locations to minimize through airtight layer"
        ],
        "wall_to_ceiling": [
            "Install VCL on warm side of insulation",
            "Extend VCL minimum 100mm onto ceiling",
            "Tape all overlaps with acrylic airtight tape",
            "Use corner pieces at wall-ceiling junction",
            "Avoid stapling through VCL where possible"
        ],
        "wall_to_floor": [
            "Connect VCL or airtight layer to floor",
            "DPM in floor can form airtight layer if connected",
            "Seal around all service penetrations",
            "Use perimeter strips behind skirting"
        ],
        "windows_and_doors": [
            "Install airtight tape from frame to wall",
            "Use compriband in frame gap (middle seal)",
            "Install weather tape externally",
            "Overlap tapes at corners minimum 50mm",
            "Test each window with smoke pencil"
        ],
        "penetrations": [
            "Use proprietary grommets for cables",
            "Use EPDM collars for pipes",
            "Plan penetration locations during design",
            "Install grommets before cables/pipes",
            "Test all penetrations individually"
        ],
        "final_checks": [
            "Visual inspection of all taped joints",
            "Smoke pencil test at all junctions",
            "Blower door test at 50Pa",
            "Target: <3 ACH50 for new build, <5 for retrofit",
            "Document all airtightness details with photos"
        ]
    }


def get_retrofit_grants(country_code: str) -> Dict[str, Any]:
    """Get retrofit grant information for a country"""
    grants = RETROFIT_GRANTS.get(country_code)
    if not grants:
        return {
            "country_code": country_code,
            "message": "Grant information not available for this country",
            "suggestion": "Contact local energy agency for retrofit funding information"
        }
    return grants


def get_available_grant_countries() -> List[Dict[str, str]]:
    """Get list of countries with grant information"""
    return [
        {"code": code, "name": data["country_name"]}
        for code, data in RETROFIT_GRANTS.items()
    ]

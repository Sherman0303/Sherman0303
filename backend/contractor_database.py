# Contractor Materials & Cost Database
# Real UK retrofit materials, labour rates, and system assemblies
# Integrates with Cost Optimisation Engine for contractor-level estimates

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import math


class MaterialCategory(str, Enum):
    PIR_PHENOLIC = "pir_phenolic"
    MINERAL_WOOL = "mineral_wool"
    EPS_XPS = "eps_xps"
    NATURAL_INSULATION = "natural_insulation"
    AIRTIGHTNESS = "airtightness"
    VAPOUR_CONTROL = "vapour_control"
    PLASTERBOARD = "plasterboard"
    FIXINGS = "fixings"
    ADHESIVES_RENDER = "adhesives_render"
    MVHR = "mvhr"
    WINDOWS_DOORS = "windows_doors"
    FLOOR_INSULATION = "floor_insulation"
    ROOF_INSULATION = "roof_insulation"
    MEMBRANES = "membranes"
    ACCESSORIES = "accessories"


class WorkType(str, Enum):
    IWI_INSTALLATION = "iwi_installation"
    EWI_INSTALLATION = "ewi_installation"
    LOFT_INSULATION = "loft_insulation"
    FLOOR_INSULATION = "floor_insulation"
    AIRTIGHTNESS_WORK = "airtightness_work"
    MVHR_INSTALLATION = "mvhr_installation"
    WINDOW_INSTALLATION = "window_installation"
    PLASTERBOARD_FIXING = "plasterboard_fixing"
    PLASTERING = "plastering"
    SCAFFOLDING = "scaffolding"
    RENDER_APPLICATION = "render_application"
    GENERAL_LABOUR = "general_labour"


class Region(str, Enum):
    LONDON = "london"
    SOUTH_EAST = "south_east"
    SOUTH_WEST = "south_west"
    MIDLANDS = "midlands"
    NORTH_WEST = "north_west"
    NORTH_EAST = "north_east"
    SCOTLAND = "scotland"
    WALES = "wales"
    NORTHERN_IRELAND = "northern_ireland"


@dataclass
class Material:
    id: str
    category: str
    product_name: str
    manufacturer: str
    thickness_mm: Optional[float]
    lambda_value: Optional[float]  # W/mK
    vapour_resistance: Optional[float]  # MNs/g
    unit: str  # m², board, roll, unit, pack, litre, kg
    coverage_per_unit: float  # m² or units per pack
    price_min: float  # GBP
    price_max: float  # GBP
    notes: str = ""
    supplier_links: Optional[Dict[str, str]] = None  # {"jewson": url, "travis_perkins": url, "ccf": url}


# Supplier URL generators
SUPPLIER_BASE_URLS = {
    "jewson": "https://www.jewson.co.uk/search?q=",
    "travis_perkins": "https://www.travisperkins.co.uk/search?text=",
    "ccf": "https://www.ccfltd.co.uk/search?q=",
    "screwfix": "https://www.screwfix.com/search?search=",
    "toolstation": "https://www.toolstation.com/search?q=",
    "insulation_superstore": "https://www.insulationsuperstore.co.uk/search/?query=",
    "builderdepot": "https://www.builderdepot.co.uk/catalogsearch/result/?q="
}


def generate_supplier_links(product_name: str, manufacturer: str = "") -> Dict[str, str]:
    """Generate search URLs for major UK suppliers"""
    search_term = f"{manufacturer} {product_name}".strip().replace(" ", "+")
    return {
        supplier: f"{base_url}{search_term}"
        for supplier, base_url in SUPPLIER_BASE_URLS.items()
    }


@dataclass
class LabourRate:
    work_type: str
    unit: str  # m², unit, day, hour
    labour_rate_min: float  # GBP
    labour_rate_max: float  # GBP
    difficulty_factor: float  # 1.0 = standard, 1.2 = complex, 1.5 = very complex
    region: str


@dataclass
class SystemAssembly:
    id: str
    name: str
    description: str
    category: str  # iwi, ewi, loft, floor, airtightness, mvhr, windows
    components: List[Dict[str, Any]]  # List of {material_id, quantity_per_m2}
    labour_type: str
    u_value_achieved: float  # W/m²K
    notes: str = ""


# =============================================================================
# MATERIALS DATABASE - 150 UK RETROFIT MATERIALS
# =============================================================================

MATERIALS_DATABASE: List[Material] = [
    # PIR / PHENOLIC BOARDS (Category: pir_phenolic)
    Material("PIR-K-25", "pir_phenolic", "Kingspan Kooltherm K18 25mm", "Kingspan", 25, 0.020, 125, "board", 2.88, 18.50, 22.00, "High-performance PIR for IWI"),
    Material("PIR-K-50", "pir_phenolic", "Kingspan Kooltherm K18 50mm", "Kingspan", 50, 0.020, 250, "board", 2.88, 32.00, 38.00, "High-performance PIR for IWI"),
    Material("PIR-K-75", "pir_phenolic", "Kingspan Kooltherm K18 75mm", "Kingspan", 75, 0.020, 375, "board", 2.88, 45.00, 52.00, "High-performance PIR for IWI"),
    Material("PIR-K-100", "pir_phenolic", "Kingspan Kooltherm K18 100mm", "Kingspan", 100, 0.020, 500, "board", 2.88, 58.00, 66.00, "High-performance PIR for IWI"),
    Material("PIR-K-120", "pir_phenolic", "Kingspan Kooltherm K18 120mm", "Kingspan", 120, 0.020, 600, "board", 2.88, 72.00, 82.00, "High-performance PIR for IWI"),
    Material("PIR-C-25", "pir_phenolic", "Celotex GA4025 25mm", "Celotex", 25, 0.022, 100, "board", 2.88, 16.00, 19.50, "General purpose PIR"),
    Material("PIR-C-50", "pir_phenolic", "Celotex GA4050 50mm", "Celotex", 50, 0.022, 200, "board", 2.88, 28.00, 33.00, "General purpose PIR"),
    Material("PIR-C-75", "pir_phenolic", "Celotex GA4075 75mm", "Celotex", 75, 0.022, 300, "board", 2.88, 40.00, 46.00, "General purpose PIR"),
    Material("PIR-C-100", "pir_phenolic", "Celotex GA4100 100mm", "Celotex", 100, 0.022, 400, "board", 2.88, 52.00, 60.00, "General purpose PIR"),
    Material("PIR-C-120", "pir_phenolic", "Celotex GA4120 120mm", "Celotex", 120, 0.022, 480, "board", 2.88, 65.00, 74.00, "General purpose PIR"),
    Material("PIR-R-50", "pir_phenolic", "Recticel Eurowall+ 50mm", "Recticel", 50, 0.020, 225, "board", 2.88, 30.00, 35.00, "Premium PIR with foil facing"),
    Material("PIR-R-100", "pir_phenolic", "Recticel Eurowall+ 100mm", "Recticel", 100, 0.020, 450, "board", 2.88, 56.00, 64.00, "Premium PIR with foil facing"),
    Material("PHE-K-50", "pir_phenolic", "Kingspan Kooltherm K5 EWI 50mm", "Kingspan", 50, 0.021, 225, "board", 2.88, 35.00, 42.00, "For external wall insulation"),
    Material("PHE-K-100", "pir_phenolic", "Kingspan Kooltherm K5 EWI 100mm", "Kingspan", 100, 0.021, 450, "board", 2.88, 62.00, 72.00, "For external wall insulation"),
    Material("PHE-K-150", "pir_phenolic", "Kingspan Kooltherm K5 EWI 150mm", "Kingspan", 150, 0.021, 675, "board", 2.88, 88.00, 100.00, "For deep retrofit EWI"),
    
    # MINERAL WOOL INSULATION (Category: mineral_wool)
    Material("MW-R-100", "mineral_wool", "Rockwool Flexi 100mm", "Rockwool", 100, 0.035, 1, "pack", 5.76, 42.00, 48.00, "Flexible batts for timber frame"),
    Material("MW-R-150", "mineral_wool", "Rockwool Flexi 150mm", "Rockwool", 150, 0.035, 1.5, "pack", 4.32, 52.00, 60.00, "Flexible batts for timber frame"),
    Material("MW-R-200", "mineral_wool", "Rockwool Flexi 200mm", "Rockwool", 200, 0.035, 2, "pack", 3.24, 58.00, 66.00, "Flexible batts for timber frame"),
    Material("MW-K-50", "mineral_wool", "Knauf Earthwool 50mm", "Knauf", 50, 0.044, 1, "roll", 13.89, 28.00, 33.00, "Loft insulation roll"),
    Material("MW-K-100", "mineral_wool", "Knauf Earthwool 100mm", "Knauf", 100, 0.044, 1, "roll", 8.30, 32.00, 38.00, "Loft insulation roll"),
    Material("MW-K-170", "mineral_wool", "Knauf Earthwool 170mm", "Knauf", 170, 0.044, 1.7, "roll", 5.88, 45.00, 52.00, "Loft insulation roll"),
    Material("MW-K-200", "mineral_wool", "Knauf Earthwool 200mm", "Knauf", 200, 0.044, 2, "roll", 5.00, 52.00, 60.00, "Top-up loft insulation"),
    Material("MW-K-270", "mineral_wool", "Knauf Earthwool 270mm", "Knauf", 270, 0.044, 2.7, "roll", 3.87, 62.00, 70.00, "Deep loft insulation"),
    Material("MW-IS-50", "mineral_wool", "Isover Metac 50mm", "Isover", 50, 0.034, 1, "pack", 6.48, 35.00, 40.00, "Acoustic and thermal slab"),
    Material("MW-IS-100", "mineral_wool", "Isover Metac 100mm", "Isover", 100, 0.034, 1, "pack", 3.24, 45.00, 52.00, "Acoustic and thermal slab"),
    Material("MW-RW-80", "mineral_wool", "Rockwool RWA45 80mm", "Rockwool", 80, 0.035, 1, "pack", 4.32, 55.00, 62.00, "Rigid acoustic slab"),
    Material("MW-RW-100", "mineral_wool", "Rockwool Hardrock 100mm", "Rockwool", 100, 0.038, 1, "pack", 2.88, 65.00, 75.00, "High-density roof board"),
    Material("MW-SUP-100", "mineral_wool", "Superglass Multi-Roll 100mm", "Superglass", 100, 0.044, 1, "roll", 9.6, 26.00, 30.00, "Budget loft roll"),
    Material("MW-SUP-200", "mineral_wool", "Superglass Multi-Roll 200mm", "Superglass", 200, 0.044, 2, "roll", 4.8, 48.00, 55.00, "Budget loft roll"),
    
    # EPS / XPS INSULATION (Category: eps_xps)
    Material("EPS-JAB-50", "eps_xps", "Jablite EPS70 50mm", "Jablite", 50, 0.038, 75, "board", 2.88, 8.50, 11.00, "Standard EPS board"),
    Material("EPS-JAB-100", "eps_xps", "Jablite EPS70 100mm", "Jablite", 100, 0.038, 150, "board", 2.88, 15.00, 19.00, "Standard EPS board"),
    Material("EPS-KAY-100", "eps_xps", "Kay-Metzeler Stylite 100mm", "Kay-Metzeler", 100, 0.030, 200, "board", 2.88, 28.00, 34.00, "Grey EPS with graphite"),
    Material("EPS-KAY-150", "eps_xps", "Kay-Metzeler Stylite 150mm", "Kay-Metzeler", 150, 0.030, 300, "board", 2.88, 42.00, 50.00, "Grey EPS with graphite"),
    Material("XPS-DOW-50", "eps_xps", "Dow Styrofoam 300SL 50mm", "Dow", 50, 0.034, 150, "board", 2.88, 22.00, 28.00, "High-compression XPS"),
    Material("XPS-DOW-100", "eps_xps", "Dow Styrofoam 300SL 100mm", "Dow", 100, 0.034, 300, "board", 2.88, 42.00, 50.00, "High-compression XPS"),
    Material("XPS-RAV-50", "eps_xps", "Ravatherm XPS X 300SL 50mm", "Ravatherm", 50, 0.033, 150, "board", 2.88, 20.00, 26.00, "Below-ground XPS"),
    Material("XPS-RAV-100", "eps_xps", "Ravatherm XPS X 300SL 100mm", "Ravatherm", 100, 0.033, 300, "board", 2.88, 38.00, 46.00, "Below-ground XPS"),
    
    # NATURAL / SUSTAINABLE INSULATION (Category: natural_insulation)
    Material("NAT-TF-100", "natural_insulation", "Thermafleece CosyWool 100mm", "Thermafleece", 100, 0.039, 5, "roll", 5.5, 48.00, 56.00, "Sheep wool insulation"),
    Material("NAT-TF-140", "natural_insulation", "Thermafleece CosyWool 140mm", "Thermafleece", 140, 0.039, 7, "roll", 3.93, 62.00, 72.00, "Sheep wool insulation"),
    Material("NAT-STX-100", "natural_insulation", "Steico Flex 100mm", "Steico", 100, 0.038, 5, "pack", 2.7, 55.00, 65.00, "Wood fibre flexible"),
    Material("NAT-STX-160", "natural_insulation", "Steico Flex 160mm", "Steico", 160, 0.038, 8, "pack", 1.69, 75.00, 88.00, "Wood fibre flexible"),
    Material("NAT-PVA-80", "natural_insulation", "Pavatherm Plus 80mm", "Pavatex", 80, 0.042, 10, "board", 2.05, 42.00, 50.00, "Wood fibre board"),
    Material("NAT-PVA-120", "natural_insulation", "Pavatherm Plus 120mm", "Pavatex", 120, 0.042, 15, "board", 1.37, 62.00, 72.00, "Wood fibre board"),
    Material("NAT-HEM-100", "natural_insulation", "Hempcrete Blocks 100mm", "UK Hemp", 100, 0.065, 3, "block", 0.09, 6.50, 8.50, "Lime-hemp block"),
    Material("NAT-CEL-100", "natural_insulation", "Warmcel 500 Cellulose", "Warmcel", 100, 0.040, 2, "bag", 12.5, 28.00, 34.00, "Blown cellulose (per bag)"),
    
    # AIRTIGHTNESS PRODUCTS (Category: airtightness)
    Material("AIR-PRO-60", "airtightness", "Pro Clima Tescon Vana 60mm", "Pro Clima", None, None, None, "roll", 30, 45.00, 52.00, "Airtightness tape 30m"),
    Material("AIR-PRO-100", "airtightness", "Pro Clima Tescon No.1 100mm", "Pro Clima", None, None, None, "roll", 30, 65.00, 75.00, "Premium airtight tape 30m"),
    Material("AIR-SIG-60", "airtightness", "Siga Wigluv 60mm", "Siga", None, None, None, "roll", 40, 55.00, 65.00, "High-performance tape 40m"),
    Material("AIR-SIG-100", "airtightness", "Siga Wigluv 100mm", "Siga", None, None, None, "roll", 40, 75.00, 88.00, "High-performance tape 40m"),
    Material("AIR-ISO-50", "airtightness", "Isocell Airstop Flex 50mm", "Isocell", None, None, None, "roll", 25, 35.00, 42.00, "Flexible airtight tape"),
    Material("AIR-3M-50", "airtightness", "3M 8067 All Weather 50mm", "3M", None, None, None, "roll", 23, 28.00, 34.00, "Multi-purpose tape"),
    Material("AIR-INT-PR", "airtightness", "Intello Plus Membrane", "Pro Clima", None, None, 0.25, "roll", 75, 185.00, 210.00, "Smart vapour check 1.5x50m"),
    Material("AIR-INT-50", "airtightness", "Intello Plus Membrane 50m²", "Pro Clima", None, None, 0.25, "roll", 50, 125.00, 145.00, "Smart vapour check 1.5x33m"),
    Material("AIR-SIG-M", "airtightness", "Siga Majpell 5 Membrane", "Siga", None, None, 0.2, "roll", 75, 195.00, 220.00, "Airtight membrane 1.5x50m"),
    Material("AIR-PRM-G", "airtightness", "Primer G Adhesive", "Pro Clima", None, None, None, "litre", 0.1, 32.00, 38.00, "Surface primer per litre"),
    Material("AIR-ORN-P", "airtightness", "Orcon F Sealant Paste", "Pro Clima", None, None, None, "tube", 0.3, 12.00, 15.00, "Gap sealant 310ml"),
    Material("AIR-GRO-T", "airtightness", "Grommet Tape for Services", "Pro Clima", None, None, None, "roll", 10, 25.00, 30.00, "Service penetration tape"),
    
    # VAPOUR CONTROL LAYERS (Category: vapour_control)
    Material("VCL-VIS-500", "vapour_control", "Visqueen Vapour Check 500g", "Visqueen", None, None, 250, "roll", 50, 65.00, 75.00, "Standard VCL 2.7x18.5m"),
    Material("VCL-VIS-1000", "vapour_control", "Visqueen 1000g VCL", "Visqueen", None, None, 500, "roll", 50, 95.00, 110.00, "Heavy-duty VCL"),
    Material("VCL-PRO-DB", "vapour_control", "Pro Clima DB+ Membrane", "Pro Clima", None, None, 100, "roll", 75, 145.00, 165.00, "Reinforced vapour barrier"),
    Material("VCL-SIG-V", "vapour_control", "Siga Majvap 200", "Siga", None, None, 200, "roll", 50, 125.00, 145.00, "High-performance VCL"),
    Material("VCL-CEL-V", "vapour_control", "Celotex VB50 VCL", "Celotex", None, None, 250, "roll", 45, 55.00, 65.00, "Foil-faced VCL"),
    Material("VCL-DPM-300", "vapour_control", "DPM 300mu Polythene", "Generic", None, None, 300, "roll", 60, 35.00, 42.00, "Standard DPM 4x15m"),
    
    # PLASTERBOARD & FINISHING (Category: plasterboard)
    Material("PB-BG-12.5", "plasterboard", "British Gypsum Gyproc 12.5mm", "British Gypsum", 12.5, 0.25, 60, "board", 2.88, 6.50, 8.00, "Standard wallboard"),
    Material("PB-BG-15", "plasterboard", "British Gypsum Gyproc 15mm", "British Gypsum", 15, 0.25, 72, "board", 2.88, 8.50, 10.50, "Thicker wallboard"),
    Material("PB-BG-VR", "plasterboard", "British Gypsum Glasroc H VR", "British Gypsum", 12.5, 0.25, 250, "board", 2.88, 18.00, 22.00, "Vapour resistant board"),
    Material("PB-BG-MR", "plasterboard", "British Gypsum Moisture Shield", "British Gypsum", 12.5, 0.25, 75, "board", 2.88, 9.50, 12.00, "Moisture resistant"),
    Material("PB-BG-FR", "plasterboard", "British Gypsum Fireline 12.5mm", "British Gypsum", 12.5, 0.25, 60, "board", 2.88, 8.00, 10.00, "Fire resistant"),
    Material("PB-BG-SB", "plasterboard", "British Gypsum Soundbloc", "British Gypsum", 12.5, 0.25, 60, "board", 2.88, 12.00, 15.00, "Acoustic board"),
    Material("PB-KN-12.5", "plasterboard", "Knauf Standard 12.5mm", "Knauf", 12.5, 0.25, 60, "board", 2.88, 6.00, 7.50, "Standard wallboard"),
    Material("PB-KN-VR", "plasterboard", "Knauf Vapour Panel", "Knauf", 12.5, 0.25, 300, "board", 2.88, 16.00, 20.00, "Vapour check board"),
    Material("PB-MF-C", "plasterboard", "MF Ceiling System Channel", "British Gypsum", None, None, None, "m", 1, 2.20, 2.80, "Metal furring channel"),
    Material("PB-TAPE", "plasterboard", "Jointing Tape 150m", "Generic", None, None, None, "roll", 150, 8.00, 11.00, "Paper jointing tape"),
    Material("PB-FILL-J", "plasterboard", "Joint Filler 12.5kg", "British Gypsum", None, None, None, "bag", 25, 12.00, 15.00, "Joint compound"),
    Material("PB-FILL-F", "plasterboard", "Finishing Compound 17L", "British Gypsum", None, None, None, "tub", 20, 22.00, 28.00, "Ready-mixed finish"),
    
    # MECHANICAL FIXINGS & ANCHORS (Category: fixings)
    Material("FIX-INSO-90", "fixings", "Insulation Anchor 90mm", "Fischer", None, None, None, "pack", 100, 35.00, 42.00, "EWI fixing anchor 100 pack"),
    Material("FIX-INSO-140", "fixings", "Insulation Anchor 140mm", "Fischer", None, None, None, "pack", 100, 42.00, 50.00, "EWI fixing anchor 100 pack"),
    Material("FIX-INSO-200", "fixings", "Insulation Anchor 200mm", "Fischer", None, None, None, "pack", 100, 52.00, 62.00, "Deep fix anchor 100 pack"),
    Material("FIX-SFS-6", "fixings", "Self-drill Screw 6x65mm", "Generic", None, None, None, "box", 200, 18.00, 24.00, "Plasterboard screw box"),
    Material("FIX-SFS-8", "fixings", "Self-drill Screw 8x100mm", "Generic", None, None, None, "box", 100, 22.00, 28.00, "Long fixing screw box"),
    Material("FIX-FRAM-70", "fixings", "Frame Fixing 8x70mm", "Fischer", None, None, None, "pack", 50, 15.00, 19.00, "Concrete frame fixing"),
    Material("FIX-FRAM-100", "fixings", "Frame Fixing 8x100mm", "Fischer", None, None, None, "pack", 50, 18.00, 23.00, "Concrete frame fixing"),
    Material("FIX-BATT-CL", "fixings", "Batten Clip for IWI", "Generic", None, None, None, "pack", 100, 28.00, 35.00, "Metal batten fixing"),
    Material("FIX-THERM-B", "fixings", "Thermally Broken Bracket", "Ancon", None, None, None, "unit", 1, 8.50, 12.00, "Thermal bridge breaker"),
    Material("FIX-RAWL-10", "fixings", "Rawlplug 10mm x 100", "Rawlplug", None, None, None, "pack", 100, 12.00, 16.00, "Wall plug pack"),
    
    # ADHESIVES & RENDER SYSTEMS (Category: adhesives_render)
    Material("ADH-K-BASE", "adhesives_render", "K-Rend Base Coat 25kg", "K-Rend", None, None, None, "bag", 5, 18.00, 22.00, "EWI base coat"),
    Material("ADH-K-TOP", "adhesives_render", "K-Rend Silicone TC30 25kg", "K-Rend", None, None, None, "bag", 4, 45.00, 55.00, "Silicone topcoat render"),
    Material("ADH-K-FIN", "adhesives_render", "K-Rend HPX Finish 25kg", "K-Rend", None, None, None, "bag", 3.5, 35.00, 42.00, "Acrylic finish render"),
    Material("ADH-STO-AD", "adhesives_render", "Sto Levell Uni Adhesive 25kg", "Sto", None, None, None, "bag", 4, 28.00, 35.00, "Premium EWI adhesive"),
    Material("ADH-STO-REN", "adhesives_render", "Sto Silco Render 25kg", "Sto", None, None, None, "bag", 2.5, 65.00, 78.00, "Silicone render"),
    Material("ADH-WEB-AD", "adhesives_render", "Weber.therm XM Adhesive", "Weber", None, None, None, "bag", 5, 22.00, 28.00, "Standard EWI adhesive"),
    Material("ADH-WEB-REN", "adhesives_render", "Weber.pral M Monocouche", "Weber", None, None, None, "bag", 1.5, 42.00, 50.00, "Through-colour render"),
    Material("ADH-MESH-160", "adhesives_render", "Glass Fibre Mesh 160g", "Generic", None, None, None, "roll", 50, 55.00, 68.00, "EWI reinforcement mesh"),
    Material("ADH-BEAD-ST", "adhesives_render", "Stop Bead 3m", "Generic", None, None, None, "length", 3, 4.50, 6.00, "Render stop bead"),
    Material("ADH-BEAD-CR", "adhesives_render", "Corner Bead Mesh 2.5m", "Generic", None, None, None, "length", 2.5, 3.50, 5.00, "Corner reinforcement"),
    Material("ADH-PRIME-S", "adhesives_render", "Silicone Primer 15L", "K-Rend", None, None, None, "bucket", 100, 85.00, 100.00, "Render primer"),
    
    # MVHR SYSTEMS (Category: mvhr)
    Material("MVHR-ZEH-Q350", "mvhr", "Zehnder ComfoAir Q350", "Zehnder", None, None, None, "unit", 1, 2400.00, 2800.00, "Premium MVHR unit 350m³/h"),
    Material("MVHR-ZEH-Q450", "mvhr", "Zehnder ComfoAir Q450", "Zehnder", None, None, None, "unit", 1, 2800.00, 3200.00, "Premium MVHR unit 450m³/h"),
    Material("MVHR-BLU-L", "mvhr", "Blauberg Komfort EC L350", "Blauberg", None, None, None, "unit", 1, 1400.00, 1700.00, "Mid-range MVHR 350m³/h"),
    Material("MVHR-VEN-200", "mvhr", "Vent-Axia Sentinel Kinetic B", "Vent-Axia", None, None, None, "unit", 1, 1200.00, 1500.00, "Compact MVHR 200m³/h"),
    Material("MVHR-VEN-350", "mvhr", "Vent-Axia Sentinel Kinetic Plus", "Vent-Axia", None, None, None, "unit", 1, 1800.00, 2200.00, "Standard MVHR 350m³/h"),
    Material("MVHR-NUB-S11", "mvhr", "Nuaire MRXBOX95-WH1", "Nuaire", None, None, None, "unit", 1, 1100.00, 1400.00, "Budget MVHR unit"),
    Material("MVHR-DUCT-125", "mvhr", "Semi-rigid Duct 125mm 10m", "Generic", None, None, None, "pack", 10, 85.00, 100.00, "Main duct run"),
    Material("MVHR-DUCT-75", "mvhr", "Semi-rigid Duct 75mm 25m", "Generic", None, None, None, "pack", 25, 95.00, 115.00, "Branch duct"),
    Material("MVHR-VALVE-S", "mvhr", "Supply Air Valve 125mm", "Generic", None, None, None, "unit", 1, 25.00, 32.00, "Room supply valve"),
    Material("MVHR-VALVE-E", "mvhr", "Extract Air Valve 125mm", "Generic", None, None, None, "unit", 1, 25.00, 32.00, "Room extract valve"),
    Material("MVHR-SILEN-125", "mvhr", "Silencer 125mm", "Generic", None, None, None, "unit", 1, 45.00, 58.00, "Inline duct silencer"),
    Material("MVHR-TERM-EXT", "mvhr", "External Terminal 160mm", "Generic", None, None, None, "unit", 1, 65.00, 85.00, "Roof/wall terminal"),
    Material("MVHR-COND-KIT", "mvhr", "Condensate Kit", "Generic", None, None, None, "kit", 1, 35.00, 45.00, "Drainage kit"),
    
    # WINDOWS & DOORS (Category: windows_doors)
    Material("WIN-TRI-WH", "windows_doors", "Triple Glazed uPVC Window", "Generic", None, None, None, "m2", 1, 380.00, 480.00, "Triple glazed U=0.8 W/m²K"),
    Material("WIN-TRI-AL", "windows_doors", "Triple Glazed Aluminium Window", "Schuco", None, None, None, "m2", 1, 650.00, 850.00, "Premium triple U=0.7 W/m²K"),
    Material("WIN-TRI-TIM", "windows_doors", "Triple Glazed Timber Window", "Velfac", None, None, None, "m2", 1, 750.00, 950.00, "Timber-alu U=0.7 W/m²K"),
    Material("WIN-DBL-WH", "windows_doors", "Double Glazed uPVC Window", "Generic", None, None, None, "m2", 1, 220.00, 300.00, "A+ rated double glazing"),
    Material("WIN-PASS-TIM", "windows_doors", "Passivhaus Certified Window", "Internorm", None, None, None, "m2", 1, 900.00, 1200.00, "Certified U≤0.8 W/m²K"),
    Material("DOOR-COMP-S", "windows_doors", "Composite Front Door", "Generic", None, None, None, "unit", 1, 950.00, 1400.00, "Insulated composite door"),
    Material("DOOR-PASS", "windows_doors", "Passivhaus Certified Door", "Internorm", None, None, None, "unit", 1, 2800.00, 4000.00, "Certified entrance door"),
    Material("WIN-SEAL-P", "windows_doors", "Window Seal Pro", "Tremco", None, None, None, "tube", 0.3, 8.00, 12.00, "Window installation sealant"),
    Material("WIN-FOAM-LM", "windows_doors", "Low-expansion Window Foam", "Soudal", None, None, None, "can", 0.5, 9.00, 13.00, "Window frame foam"),
    Material("WIN-TAPE-AIR", "windows_doors", "Window Airtight Tape", "Siga", None, None, None, "roll", 25, 45.00, 55.00, "Window perimeter tape"),
    
    # FLOOR INSULATION (Category: floor_insulation)
    Material("FLR-PIR-75", "floor_insulation", "Celotex TB4075 Floor 75mm", "Celotex", 75, 0.022, 250, "board", 2.88, 42.00, 50.00, "Below screed PIR"),
    Material("FLR-PIR-100", "floor_insulation", "Celotex TB4100 Floor 100mm", "Celotex", 100, 0.022, 333, "board", 2.88, 55.00, 65.00, "Below screed PIR"),
    Material("FLR-PIR-150", "floor_insulation", "Celotex TB4150 Floor 150mm", "Celotex", 150, 0.022, 500, "board", 2.88, 78.00, 90.00, "Below screed PIR"),
    Material("FLR-EPS-100", "floor_insulation", "Jablite Flooring EPS 100mm", "Jablite", 100, 0.038, 150, "board", 2.88, 18.00, 24.00, "Standard floor EPS"),
    Material("FLR-EPS-150", "floor_insulation", "Jablite Flooring EPS 150mm", "Jablite", 150, 0.038, 225, "board", 2.88, 26.00, 32.00, "Standard floor EPS"),
    Material("FLR-XPS-100", "floor_insulation", "Ravatherm Floor XPS 100mm", "Ravatherm", 100, 0.034, 300, "board", 2.88, 45.00, 55.00, "High-compression floor"),
    Material("FLR-SUB-50", "floor_insulation", "Kingspan Kooltherm K103 50mm", "Kingspan", 50, 0.020, 200, "board", 2.88, 38.00, 45.00, "Suspended floor insulation"),
    Material("FLR-SUB-100", "floor_insulation", "Kingspan Kooltherm K103 100mm", "Kingspan", 100, 0.020, 400, "board", 2.88, 65.00, 75.00, "Suspended floor insulation"),
    Material("FLR-PERIM-50", "floor_insulation", "Perimeter Insulation Strip", "Generic", 50, 0.030, None, "roll", 10, 15.00, 20.00, "Edge insulation strip 10m"),
    
    # ROOF INSULATION (Category: roof_insulation)
    Material("ROF-PIR-100", "roof_insulation", "Celotex XR4100 Pitched Roof 100mm", "Celotex", 100, 0.022, 400, "board", 2.88, 52.00, 62.00, "Between rafter PIR"),
    Material("ROF-PIR-150", "roof_insulation", "Celotex XR4150 Pitched Roof 150mm", "Celotex", 150, 0.022, 600, "board", 2.88, 75.00, 88.00, "Between rafter PIR"),
    Material("ROF-FR-140", "roof_insulation", "Rockwool Flexi Rafter 140mm", "Rockwool", 140, 0.035, 2, "pack", 3.24, 58.00, 68.00, "Flexible rafter roll"),
    Material("ROF-SAR-62", "roof_insulation", "Kingspan Therma TR27 62mm", "Kingspan", 62, 0.022, 250, "board", 2.88, 35.00, 42.00, "Over-rafter sarking"),
    Material("ROF-SAR-120", "roof_insulation", "Kingspan Therma TR27 120mm", "Kingspan", 120, 0.022, 480, "board", 2.88, 62.00, 72.00, "Over-rafter sarking"),
    Material("ROF-FLAT-100", "roof_insulation", "Kingspan Therma TR26 100mm", "Kingspan", 100, 0.022, 400, "board", 2.88, 55.00, 65.00, "Flat roof PIR"),
    Material("ROF-FLAT-150", "roof_insulation", "Kingspan Therma TR26 150mm", "Kingspan", 150, 0.022, 600, "board", 2.88, 78.00, 92.00, "Flat roof PIR"),
    Material("ROF-BRTH-M", "roof_insulation", "Roofshield Breather Membrane", "A. Proctor", None, None, 0.02, "roll", 50, 95.00, 115.00, "Breathable underlay 1x50m"),
    
    # BREATHER MEMBRANES (Category: membranes)
    Material("MEM-TYV-H", "membranes", "Tyvek Housewrap", "DuPont", None, None, 0.015, "roll", 75, 125.00, 145.00, "Breather membrane 1.5x50m"),
    Material("MEM-PRO-S", "membranes", "Solitex Plus Membrane", "Pro Clima", None, None, 0.02, "roll", 75, 195.00, 225.00, "Premium breather 1.5x50m"),
    Material("MEM-SIG-M", "membranes", "Siga Majcoat SOB", "Siga", None, None, 0.015, "roll", 75, 185.00, 210.00, "Self-adhesive membrane"),
    Material("MEM-RAD-125", "membranes", "Actis Boost'R Hybrid 125mm", "Actis", 125, None, None, "roll", 10, 115.00, 135.00, "Multifoil insulation 10m²"),
    Material("MEM-RAD-35", "membranes", "TLX Gold Multifoil", "TLX", 35, None, None, "roll", 12, 85.00, 100.00, "Budget multifoil 12m²"),
    
    # ACCESSORIES & SUNDRIES (Category: accessories)
    Material("ACC-BATT-TIM", "accessories", "Treated Timber Batten 25x50mm", "Generic", None, None, None, "m", 1, 0.95, 1.40, "Per metre run"),
    Material("ACC-BATT-TIM2", "accessories", "Treated Timber Batten 50x50mm", "Generic", None, None, None, "m", 1, 1.60, 2.20, "Per metre run"),
    Material("ACC-NAIL-75", "accessories", "Galvanised Nails 75mm", "Generic", None, None, None, "kg", 0.25, 6.00, 8.00, "Per kg"),
    Material("ACC-SCREW-50", "accessories", "Wood Screws 50mm box", "Generic", None, None, None, "box", 200, 12.00, 16.00, "200 pack"),
    Material("ACC-MAST-DEC", "accessories", "Decorators Caulk Tube", "Generic", None, None, None, "tube", 0.3, 2.50, 4.00, "310ml tube"),
    Material("ACC-MAST-SIL", "accessories", "Silicone Sealant Clear", "Generic", None, None, None, "tube", 0.3, 5.00, 7.50, "310ml tube"),
    Material("ACC-DUST-SHT", "accessories", "Heavy Duty Dust Sheet", "Generic", None, None, None, "unit", 1, 8.00, 12.00, "4x3m sheet"),
    Material("ACC-TAPE-MSK", "accessories", "Masking Tape 50mm", "Generic", None, None, None, "roll", 50, 3.50, 5.00, "50m roll"),
]


# =============================================================================
# LABOUR RATES DATABASE
# =============================================================================

def get_labour_rates() -> List[LabourRate]:
    """Get labour rates for different work types and regions"""
    base_rates = {
        WorkType.IWI_INSTALLATION: (35, 55, 1.0),
        WorkType.EWI_INSTALLATION: (40, 65, 1.2),
        WorkType.LOFT_INSULATION: (25, 40, 0.8),
        WorkType.FLOOR_INSULATION: (45, 70, 1.3),
        WorkType.AIRTIGHTNESS_WORK: (50, 80, 1.2),
        WorkType.MVHR_INSTALLATION: (250, 400, 1.5),
        WorkType.WINDOW_INSTALLATION: (120, 200, 1.2),
        WorkType.PLASTERBOARD_FIXING: (18, 28, 1.0),
        WorkType.PLASTERING: (22, 35, 1.1),
        WorkType.SCAFFOLDING: (15, 25, 1.0),
        WorkType.RENDER_APPLICATION: (30, 50, 1.2),
        WorkType.GENERAL_LABOUR: (15, 22, 1.0),
    }
    
    region_multipliers = {
        Region.LONDON: 1.35,
        Region.SOUTH_EAST: 1.15,
        Region.SOUTH_WEST: 1.05,
        Region.MIDLANDS: 1.00,
        Region.NORTH_WEST: 0.95,
        Region.NORTH_EAST: 0.90,
        Region.SCOTLAND: 0.95,
        Region.WALES: 0.92,
        Region.NORTHERN_IRELAND: 0.88,
    }
    
    rates = []
    for work_type, (min_rate, max_rate, difficulty) in base_rates.items():
        for region, multiplier in region_multipliers.items():
            unit = "day" if work_type == WorkType.MVHR_INSTALLATION else "m2"
            if work_type == WorkType.WINDOW_INSTALLATION:
                unit = "unit"
            
            rates.append(LabourRate(
                work_type=work_type.value,
                unit=unit,
                labour_rate_min=round(min_rate * multiplier, 2),
                labour_rate_max=round(max_rate * multiplier, 2),
                difficulty_factor=difficulty,
                region=region.value
            ))
    
    return rates


# =============================================================================
# SYSTEM ASSEMBLIES
# =============================================================================

SYSTEM_ASSEMBLIES: List[SystemAssembly] = [
    # Internal Wall Insulation Systems
    SystemAssembly(
        id="IWI-PIR-50-STD",
        name="Standard IWI - PIR 50mm",
        description="50mm PIR boards with vapour control and plasterboard finish",
        category="iwi",
        components=[
            {"material_id": "PIR-K-50", "qty_per_m2": 0.35},
            {"material_id": "AIR-INT-50", "qty_per_m2": 0.02},
            {"material_id": "PB-BG-12.5", "qty_per_m2": 0.35},
            {"material_id": "FIX-SFS-6", "qty_per_m2": 0.05},
            {"material_id": "PB-FILL-J", "qty_per_m2": 0.02},
        ],
        labour_type="iwi_installation",
        u_value_achieved=0.30,
        notes="Suitable for solid walls. Reduces room width by ~65mm."
    ),
    SystemAssembly(
        id="IWI-PIR-100-PREM",
        name="Premium IWI - PIR 100mm",
        description="100mm Kingspan K18 with Intello smart vapour check",
        category="iwi",
        components=[
            {"material_id": "PIR-K-100", "qty_per_m2": 0.35},
            {"material_id": "AIR-INT-PR", "qty_per_m2": 0.014},
            {"material_id": "AIR-PRO-60", "qty_per_m2": 0.05},
            {"material_id": "PB-BG-VR", "qty_per_m2": 0.35},
            {"material_id": "FIX-BATT-CL", "qty_per_m2": 0.04},
            {"material_id": "PB-FILL-F", "qty_per_m2": 0.02},
        ],
        labour_type="iwi_installation",
        u_value_achieved=0.18,
        notes="High-performance IWI for deep retrofit. Professional installation recommended."
    ),
    SystemAssembly(
        id="IWI-MW-100-BUD",
        name="Budget IWI - Mineral Wool 100mm",
        description="Stud frame with mineral wool and plasterboard",
        category="iwi",
        components=[
            {"material_id": "MW-R-100", "qty_per_m2": 0.18},
            {"material_id": "VCL-VIS-500", "qty_per_m2": 0.022},
            {"material_id": "ACC-BATT-TIM", "qty_per_m2": 2.5},
            {"material_id": "PB-KN-12.5", "qty_per_m2": 0.35},
            {"material_id": "FIX-SFS-6", "qty_per_m2": 0.05},
        ],
        labour_type="iwi_installation",
        u_value_achieved=0.32,
        notes="Cost-effective option. Greater room depth loss ~125mm."
    ),
    
    # External Wall Insulation Systems
    SystemAssembly(
        id="EWI-PIR-100-REN",
        name="EWI System - PIR 100mm with Render",
        description="External PIR insulation with silicone render finish",
        category="ewi",
        components=[
            {"material_id": "PHE-K-100", "qty_per_m2": 0.35},
            {"material_id": "ADH-WEB-AD", "qty_per_m2": 0.2},
            {"material_id": "FIX-INSO-140", "qty_per_m2": 0.06},
            {"material_id": "ADH-MESH-160", "qty_per_m2": 0.022},
            {"material_id": "ADH-K-BASE", "qty_per_m2": 0.2},
            {"material_id": "ADH-PRIME-S", "qty_per_m2": 0.01},
            {"material_id": "ADH-K-TOP", "qty_per_m2": 0.25},
        ],
        labour_type="ewi_installation",
        u_value_achieved=0.22,
        notes="Full EWI system. Requires scaffolding. External appearance change."
    ),
    SystemAssembly(
        id="EWI-PIR-150-DEEP",
        name="Deep Retrofit EWI - PIR 150mm",
        description="150mm external PIR for Passivhaus-level performance",
        category="ewi",
        components=[
            {"material_id": "PHE-K-150", "qty_per_m2": 0.35},
            {"material_id": "ADH-STO-AD", "qty_per_m2": 0.25},
            {"material_id": "FIX-INSO-200", "qty_per_m2": 0.08},
            {"material_id": "ADH-MESH-160", "qty_per_m2": 0.022},
            {"material_id": "ADH-STO-REN", "qty_per_m2": 0.4},
        ],
        labour_type="ewi_installation",
        u_value_achieved=0.13,
        notes="Premium deep retrofit EWI. May require planning permission."
    ),
    SystemAssembly(
        id="EWI-EPS-100-ECO",
        name="Economy EWI - EPS 100mm",
        description="Grey EPS with acrylic render finish",
        category="ewi",
        components=[
            {"material_id": "EPS-KAY-100", "qty_per_m2": 0.35},
            {"material_id": "ADH-WEB-AD", "qty_per_m2": 0.2},
            {"material_id": "FIX-INSO-140", "qty_per_m2": 0.06},
            {"material_id": "ADH-MESH-160", "qty_per_m2": 0.022},
            {"material_id": "ADH-WEB-REN", "qty_per_m2": 0.7},
        ],
        labour_type="ewi_installation",
        u_value_achieved=0.28,
        notes="Cost-effective EWI option. Good thermal performance."
    ),
    
    # Loft Insulation Systems
    SystemAssembly(
        id="LOFT-MW-270-STD",
        name="Standard Loft Insulation 270mm",
        description="Mineral wool roll at joist level",
        category="loft",
        components=[
            {"material_id": "MW-K-170", "qty_per_m2": 0.17},
            {"material_id": "MW-K-100", "qty_per_m2": 0.12},
        ],
        labour_type="loft_insulation",
        u_value_achieved=0.16,
        notes="Standard cold roof insulation. Non-habitable loft space."
    ),
    SystemAssembly(
        id="LOFT-MW-400-DEEP",
        name="Deep Loft Insulation 400mm",
        description="Multiple layers of mineral wool for maximum performance",
        category="loft",
        components=[
            {"material_id": "MW-K-200", "qty_per_m2": 0.21},
            {"material_id": "MW-K-200", "qty_per_m2": 0.21},
        ],
        labour_type="loft_insulation",
        u_value_achieved=0.10,
        notes="Deep retrofit loft insulation. Excellent thermal performance."
    ),
    SystemAssembly(
        id="LOFT-PIR-BOARD",
        name="Loft Boarding System with PIR",
        description="Raised loft boards with 100mm PIR between",
        category="loft",
        components=[
            {"material_id": "PIR-C-100", "qty_per_m2": 0.35},
            {"material_id": "MW-K-100", "qty_per_m2": 0.12},
            {"material_id": "ACC-BATT-TIM2", "qty_per_m2": 3},
        ],
        labour_type="loft_insulation",
        u_value_achieved=0.14,
        notes="Maintains storage access. More expensive but practical."
    ),
    
    # Floor Insulation Systems
    SystemAssembly(
        id="FLR-SOLID-100",
        name="Solid Floor Insulation 100mm",
        description="PIR insulation below screed for solid floors",
        category="floor",
        components=[
            {"material_id": "FLR-PIR-100", "qty_per_m2": 0.35},
            {"material_id": "VCL-DPM-300", "qty_per_m2": 0.018},
            {"material_id": "FLR-PERIM-50", "qty_per_m2": 0.04},
        ],
        labour_type="floor_insulation",
        u_value_achieved=0.20,
        notes="Requires floor excavation or raising floor level."
    ),
    SystemAssembly(
        id="FLR-SUSP-100",
        name="Suspended Floor Insulation 100mm",
        description="Between-joist insulation for timber floors",
        category="floor",
        components=[
            {"material_id": "FLR-SUB-100", "qty_per_m2": 0.35},
            {"material_id": "MEM-TYV-H", "qty_per_m2": 0.014},
        ],
        labour_type="floor_insulation",
        u_value_achieved=0.18,
        notes="Access from below required. Preserves original floors."
    ),
    
    # Airtightness Systems
    SystemAssembly(
        id="AIR-RETRO-STD",
        name="Standard Airtightness Retrofit",
        description="Taping and sealing package for typical dwelling",
        category="airtightness",
        components=[
            {"material_id": "AIR-PRO-60", "qty_per_m2": 0.1},
            {"material_id": "AIR-ORN-P", "qty_per_m2": 0.15},
            {"material_id": "AIR-GRO-T", "qty_per_m2": 0.02},
            {"material_id": "AIR-PRM-G", "qty_per_m2": 0.05},
        ],
        labour_type="airtightness_work",
        u_value_achieved=0,
        notes="Targets ACH50 < 5. Suitable for standard retrofit."
    ),
    SystemAssembly(
        id="AIR-RETRO-PREM",
        name="Premium Airtightness System",
        description="Full airtight layer installation for deep retrofit",
        category="airtightness",
        components=[
            {"material_id": "AIR-INT-PR", "qty_per_m2": 0.014},
            {"material_id": "AIR-SIG-60", "qty_per_m2": 0.08},
            {"material_id": "AIR-ORN-P", "qty_per_m2": 0.2},
            {"material_id": "AIR-GRO-T", "qty_per_m2": 0.03},
            {"material_id": "AIR-PRM-G", "qty_per_m2": 0.1},
        ],
        labour_type="airtightness_work",
        u_value_achieved=0,
        notes="Targets ACH50 < 1. EnerPHit/Passivhaus level."
    ),
    
    # MVHR Systems
    SystemAssembly(
        id="MVHR-SMALL-HOME",
        name="MVHR System - Small Home",
        description="Complete MVHR installation for homes up to 120m²",
        category="mvhr",
        components=[
            {"material_id": "MVHR-BLU-L", "qty_per_m2": 0.0083},
            {"material_id": "MVHR-DUCT-125", "qty_per_m2": 0.15},
            {"material_id": "MVHR-DUCT-75", "qty_per_m2": 0.25},
            {"material_id": "MVHR-VALVE-S", "qty_per_m2": 0.05},
            {"material_id": "MVHR-VALVE-E", "qty_per_m2": 0.04},
            {"material_id": "MVHR-SILEN-125", "qty_per_m2": 0.02},
            {"material_id": "MVHR-TERM-EXT", "qty_per_m2": 0.02},
            {"material_id": "MVHR-COND-KIT", "qty_per_m2": 0.01},
        ],
        labour_type="mvhr_installation",
        u_value_achieved=0,
        notes="Full ducted MVHR system. Heat recovery >85%."
    ),
    SystemAssembly(
        id="MVHR-MED-HOME",
        name="MVHR System - Medium Home",
        description="Complete MVHR installation for homes 120-200m²",
        category="mvhr",
        components=[
            {"material_id": "MVHR-VEN-350", "qty_per_m2": 0.0056},
            {"material_id": "MVHR-DUCT-125", "qty_per_m2": 0.2},
            {"material_id": "MVHR-DUCT-75", "qty_per_m2": 0.3},
            {"material_id": "MVHR-VALVE-S", "qty_per_m2": 0.05},
            {"material_id": "MVHR-VALVE-E", "qty_per_m2": 0.04},
            {"material_id": "MVHR-SILEN-125", "qty_per_m2": 0.03},
            {"material_id": "MVHR-TERM-EXT", "qty_per_m2": 0.015},
            {"material_id": "MVHR-COND-KIT", "qty_per_m2": 0.008},
        ],
        labour_type="mvhr_installation",
        u_value_achieved=0,
        notes="Full ducted MVHR system for medium dwellings."
    ),
    SystemAssembly(
        id="MVHR-PREM-HOME",
        name="MVHR System - Premium",
        description="High-end Zehnder system for large or demanding projects",
        category="mvhr",
        components=[
            {"material_id": "MVHR-ZEH-Q450", "qty_per_m2": 0.004},
            {"material_id": "MVHR-DUCT-125", "qty_per_m2": 0.25},
            {"material_id": "MVHR-DUCT-75", "qty_per_m2": 0.35},
            {"material_id": "MVHR-VALVE-S", "qty_per_m2": 0.06},
            {"material_id": "MVHR-VALVE-E", "qty_per_m2": 0.05},
            {"material_id": "MVHR-SILEN-125", "qty_per_m2": 0.04},
            {"material_id": "MVHR-TERM-EXT", "qty_per_m2": 0.012},
            {"material_id": "MVHR-COND-KIT", "qty_per_m2": 0.006},
        ],
        labour_type="mvhr_installation",
        u_value_achieved=0,
        notes="Premium system with >90% heat recovery efficiency."
    ),
    
    # Window Systems
    SystemAssembly(
        id="WIN-TRIPLE-STD",
        name="Triple Glazing - Standard uPVC",
        description="A-rated triple glazed uPVC windows",
        category="windows",
        components=[
            {"material_id": "WIN-TRI-WH", "qty_per_m2": 1.0},
            {"material_id": "WIN-SEAL-P", "qty_per_m2": 0.5},
            {"material_id": "WIN-FOAM-LM", "qty_per_m2": 0.3},
            {"material_id": "WIN-TAPE-AIR", "qty_per_m2": 0.15},
        ],
        labour_type="window_installation",
        u_value_achieved=0.80,
        notes="Good performance at affordable price. 10-year warranty."
    ),
    SystemAssembly(
        id="WIN-TRIPLE-PREM",
        name="Triple Glazing - Timber-Aluminium",
        description="Premium triple glazed timber-alu windows",
        category="windows",
        components=[
            {"material_id": "WIN-TRI-TIM", "qty_per_m2": 1.0},
            {"material_id": "WIN-SEAL-P", "qty_per_m2": 0.5},
            {"material_id": "WIN-FOAM-LM", "qty_per_m2": 0.3},
            {"material_id": "WIN-TAPE-AIR", "qty_per_m2": 0.2},
        ],
        labour_type="window_installation",
        u_value_achieved=0.70,
        notes="Premium option for heritage or high-end projects."
    ),
    SystemAssembly(
        id="WIN-PASS-CERT",
        name="Passivhaus Certified Windows",
        description="PHI certified triple glazed window system",
        category="windows",
        components=[
            {"material_id": "WIN-PASS-TIM", "qty_per_m2": 1.0},
            {"material_id": "WIN-SEAL-P", "qty_per_m2": 0.6},
            {"material_id": "WIN-FOAM-LM", "qty_per_m2": 0.4},
            {"material_id": "AIR-SIG-60", "qty_per_m2": 0.15},
        ],
        labour_type="window_installation",
        u_value_achieved=0.65,
        notes="Passivhaus Institute certified. Best thermal performance."
    ),
]


# =============================================================================
# ESTIMATE CALCULATION FUNCTIONS
# =============================================================================

def get_material_by_id(material_id: str) -> Optional[Material]:
    """Get material by ID"""
    for m in MATERIALS_DATABASE:
        if m.id == material_id:
            return m
    return None


def calculate_system_cost(
    system_id: str,
    area_m2: float,
    region: str = "midlands"
) -> Dict[str, Any]:
    """Calculate detailed cost breakdown for a system assembly"""
    # Find system
    system = None
    for s in SYSTEM_ASSEMBLIES:
        if s.id == system_id:
            system = s
            break
    
    if not system:
        return {"error": f"System {system_id} not found"}
    
    # Calculate material costs
    material_breakdown = []
    total_material_min = 0
    total_material_max = 0
    
    for comp in system.components:
        material = get_material_by_id(comp["material_id"])
        if not material:
            continue
        
        qty_needed = comp["qty_per_m2"] * area_m2
        cost_min = qty_needed * material.price_min
        cost_max = qty_needed * material.price_max
        
        material_breakdown.append({
            "material_id": material.id,
            "product_name": material.product_name,
            "manufacturer": material.manufacturer,
            "quantity": round(qty_needed, 2),
            "unit": material.unit,
            "cost_min": round(cost_min, 2),
            "cost_max": round(cost_max, 2)
        })
        
        total_material_min += cost_min
        total_material_max += cost_max
    
    # Get labour rates
    labour_rates = get_labour_rates()
    matching_rates = [r for r in labour_rates if r.work_type == system.labour_type and r.region == region]
    
    if matching_rates:
        rate = matching_rates[0]
        if rate.unit == "m2":
            labour_min = rate.labour_rate_min * area_m2
            labour_max = rate.labour_rate_max * area_m2
        elif rate.unit == "day":
            # Estimate days based on area
            days = math.ceil(area_m2 / 15)  # ~15m² per day for complex work
            labour_min = rate.labour_rate_min * days
            labour_max = rate.labour_rate_max * days
        else:
            labour_min = rate.labour_rate_min * area_m2
            labour_max = rate.labour_rate_max * area_m2
    else:
        # Fallback labour estimate
        labour_min = area_m2 * 25
        labour_max = area_m2 * 45
    
    # Apply difficulty factor
    difficulty = matching_rates[0].difficulty_factor if matching_rates else 1.0
    labour_min *= difficulty
    labour_max *= difficulty
    
    # Calculate totals
    total_min = total_material_min + labour_min
    total_max = total_material_max + labour_max
    
    return {
        "system_id": system.id,
        "system_name": system.name,
        "description": system.description,
        "category": system.category,
        "area_m2": area_m2,
        "region": region,
        "u_value_achieved": system.u_value_achieved,
        "materials": {
            "breakdown": material_breakdown,
            "total_min": round(total_material_min, 2),
            "total_max": round(total_material_max, 2),
            "cost_per_m2_min": round(total_material_min / area_m2, 2),
            "cost_per_m2_max": round(total_material_max / area_m2, 2)
        },
        "labour": {
            "type": system.labour_type,
            "total_min": round(labour_min, 2),
            "total_max": round(labour_max, 2),
            "cost_per_m2_min": round(labour_min / area_m2, 2),
            "cost_per_m2_max": round(labour_max / area_m2, 2),
            "difficulty_factor": difficulty
        },
        "total": {
            "cost_min": round(total_min, 2),
            "cost_max": round(total_max, 2),
            "cost_per_m2_min": round(total_min / area_m2, 2),
            "cost_per_m2_max": round(total_max / area_m2, 2)
        },
        "notes": system.notes
    }


def calculate_full_retrofit_estimate(
    systems: List[Dict[str, Any]],  # [{"system_id": "...", "area_m2": ...}]
    region: str = "midlands",
    contingency_percent: float = 10.0
) -> Dict[str, Any]:
    """Calculate complete retrofit cost estimate with multiple systems"""
    
    system_estimates = []
    grand_total_min = 0
    grand_total_max = 0
    
    for sys_req in systems:
        system_id = sys_req.get("system_id")
        area = sys_req.get("area_m2", 0)
        
        if not system_id or area <= 0:
            continue
        
        estimate = calculate_system_cost(system_id, area, region)
        if "error" not in estimate:
            system_estimates.append(estimate)
            grand_total_min += estimate["total"]["cost_min"]
            grand_total_max += estimate["total"]["cost_max"]
    
    # Add contingency
    contingency_min = grand_total_min * (contingency_percent / 100)
    contingency_max = grand_total_max * (contingency_percent / 100)
    
    final_min = grand_total_min + contingency_min
    final_max = grand_total_max + contingency_max
    
    return {
        "region": region,
        "systems": system_estimates,
        "subtotal": {
            "min": round(grand_total_min, 2),
            "max": round(grand_total_max, 2)
        },
        "contingency": {
            "percent": contingency_percent,
            "min": round(contingency_min, 2),
            "max": round(contingency_max, 2)
        },
        "grand_total": {
            "min": round(final_min, 2),
            "max": round(final_max, 2),
            "mid": round((final_min + final_max) / 2, 2)
        },
        "currency": "GBP",
        "disclaimer": "Estimates are indicative and based on typical UK retrofit costs. Actual costs may vary based on site conditions, access, and specification changes."
    }


def get_all_materials() -> List[Dict[str, Any]]:
    """Get all materials as dictionaries"""
    return [asdict(m) for m in MATERIALS_DATABASE]


def get_materials_by_category(category: str) -> List[Dict[str, Any]]:
    """Get materials filtered by category"""
    return [asdict(m) for m in MATERIALS_DATABASE if m.category == category]


def get_materials_with_supplier_links() -> List[Dict[str, Any]]:
    """Get all materials with generated supplier links"""
    materials = []
    for m in MATERIALS_DATABASE:
        mat_dict = asdict(m)
        mat_dict["supplier_links"] = generate_supplier_links(m.product_name, m.manufacturer)
        materials.append(mat_dict)
    return materials


def get_material_with_links(material_id: str) -> Optional[Dict[str, Any]]:
    """Get a single material with supplier links"""
    for m in MATERIALS_DATABASE:
        if m.id == material_id:
            mat_dict = asdict(m)
            mat_dict["supplier_links"] = generate_supplier_links(m.product_name, m.manufacturer)
            return mat_dict
    return None


def get_all_system_assemblies() -> List[Dict[str, Any]]:
    """Get all system assemblies as dictionaries"""
    return [asdict(s) for s in SYSTEM_ASSEMBLIES]


def get_systems_by_category(category: str) -> List[Dict[str, Any]]:
    """Get systems filtered by category"""
    return [asdict(s) for s in SYSTEM_ASSEMBLIES if s.category == category]


def get_labour_rates_dict() -> List[Dict[str, Any]]:
    """Get labour rates as dictionaries"""
    return [asdict(r) for r in get_labour_rates()]


def get_available_regions() -> List[str]:
    """Get list of available regions"""
    return [r.value for r in Region]


def get_available_categories() -> List[str]:
    """Get list of available material categories"""
    return [c.value for c in MaterialCategory]


def get_supplier_list() -> List[Dict[str, str]]:
    """Get list of supported suppliers"""
    return [
        {"id": "jewson", "name": "Jewson", "url": "https://www.jewson.co.uk"},
        {"id": "travis_perkins", "name": "Travis Perkins", "url": "https://www.travisperkins.co.uk"},
        {"id": "ccf", "name": "CCF", "url": "https://www.ccfltd.co.uk"},
        {"id": "screwfix", "name": "Screwfix", "url": "https://www.screwfix.com"},
        {"id": "toolstation", "name": "Toolstation", "url": "https://www.toolstation.com"},
        {"id": "insulation_superstore", "name": "Insulation Superstore", "url": "https://www.insulationsuperstore.co.uk"},
        {"id": "builderdepot", "name": "Builder Depot", "url": "https://www.builderdepot.co.uk"}
    ]

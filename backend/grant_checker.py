# Retrofit Grant and Regulation Checker for RetrofitIQ
# Provides information on available grants and building regulations by country

from typing import Dict, Any, List, Optional

# Grant programs by country
RETROFIT_GRANTS = {
    "GB": {
        "country_name": "United Kingdom",
        "currency": "GBP",
        "grants": [
            {
                "name": "Boiler Upgrade Scheme (BUS)",
                "description": "Grants for heat pump installations to replace fossil fuel heating",
                "max_amount": 7500,
                "eligible_measures": ["air_source_heat_pump", "ground_source_heat_pump", "biomass_boiler"],
                "eligibility": [
                    "Property must have valid EPC",
                    "Replacing fossil fuel heating system",
                    "Loft insulation to 270mm if accessible loft",
                    "Cavity wall insulation if applicable"
                ],
                "application_url": "https://www.gov.uk/apply-boiler-upgrade-scheme",
                "status": "active",
                "valid_until": "2028-03-31"
            },
            {
                "name": "Great British Insulation Scheme",
                "description": "Free or subsidised insulation for eligible households",
                "max_amount": 0,
                "eligible_measures": ["cavity_wall_insulation", "loft_insulation", "solid_wall_insulation", "underfloor_insulation"],
                "eligibility": [
                    "Household income below threshold OR",
                    "Receiving qualifying benefits OR",
                    "EPC rating D-G in specific council areas"
                ],
                "application_url": "https://www.gov.uk/apply-great-british-insulation-scheme",
                "status": "active",
                "valid_until": "2026-03-31"
            },
            {
                "name": "Home Upgrade Grant (HUG2)",
                "description": "Grants for energy efficiency improvements in off-gas-grid homes",
                "max_amount": 25000,
                "eligible_measures": ["insulation", "heat_pumps", "solar_pv", "heating_controls"],
                "eligibility": [
                    "Off gas grid property",
                    "EPC rating D, E, F or G",
                    "Household income below £36,000",
                    "Property in eligible local authority area"
                ],
                "application_url": "https://www.gov.uk/apply-home-upgrade-grant",
                "status": "active",
                "valid_until": "2025-03-31"
            },
            {
                "name": "ECO4 (Energy Company Obligation)",
                "description": "Energy company funded improvements for vulnerable households",
                "max_amount": 0,
                "eligible_measures": ["insulation", "heating", "renewables"],
                "eligibility": [
                    "Receiving qualifying benefits",
                    "Low income and vulnerable to cold",
                    "Fuel poor household"
                ],
                "application_url": "https://www.gov.uk/energy-company-obligation",
                "status": "active",
                "valid_until": "2026-03-31"
            }
        ],
        "regulations": {
            "building_regs_part_l": {
                "name": "Building Regulations Part L",
                "description": "Conservation of fuel and power requirements",
                "requirements": {
                    "new_build_wall_u_value": 0.18,
                    "new_build_roof_u_value": 0.11,
                    "new_build_floor_u_value": 0.13,
                    "new_build_window_u_value": 1.2,
                    "retrofit_wall_u_value": 0.30,
                    "retrofit_roof_u_value": 0.16,
                    "retrofit_floor_u_value": 0.25,
                    "airtightness_ach50": 5.0
                },
                "notes": "Notifiable building work requires Building Control approval"
            },
            "minimum_energy_efficiency": {
                "name": "MEES (Minimum Energy Efficiency Standards)",
                "description": "Minimum EPC rating for rented properties",
                "requirements": {
                    "minimum_epc_domestic": "E",
                    "minimum_epc_commercial": "E",
                    "proposed_minimum_2028": "C",
                    "proposed_minimum_2030": "B"
                },
                "penalties": {
                    "domestic_per_property": 5000,
                    "commercial_max": 150000
                }
            }
        }
    },
    "IE": {
        "country_name": "Ireland",
        "currency": "EUR",
        "grants": [
            {
                "name": "Better Energy Homes Scheme",
                "description": "Grants for home energy upgrades",
                "max_amount": 25000,
                "eligible_measures": ["cavity_insulation", "attic_insulation", "wall_insulation", "heat_pump", "solar_pv", "windows"],
                "eligibility": [
                    "Home built before 2011",
                    "Home must be occupied",
                    "Valid BER certificate"
                ],
                "application_url": "https://www.seai.ie/grants/home-energy-grants/",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "National Home Energy Upgrade Scheme",
                "description": "Deep retrofit grants for homes achieving B2 BER",
                "max_amount": 35000,
                "eligible_measures": ["deep_retrofit", "fabric_upgrade", "heat_pump", "ventilation"],
                "eligibility": [
                    "Pre-2011 home",
                    "Achieving B2 BER rating minimum",
                    "Using SEAI registered contractor"
                ],
                "application_url": "https://www.seai.ie/grants/home-energy-grants/national-home-energy-upgrade/",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "Warmer Homes Scheme",
                "description": "Free energy upgrades for eligible homeowners",
                "max_amount": 0,
                "eligible_measures": ["insulation", "heating", "windows"],
                "eligibility": [
                    "Owner occupier",
                    "Receiving qualifying benefits",
                    "Home built before 2006"
                ],
                "application_url": "https://www.seai.ie/grants/home-energy-grants/free-upgrades/",
                "status": "active",
                "valid_until": "2025-12-31"
            }
        ],
        "regulations": {
            "building_regs_part_l": {
                "name": "Building Regulations Part L (TGD L)",
                "description": "Conservation of fuel and energy",
                "requirements": {
                    "new_build_wall_u_value": 0.18,
                    "new_build_roof_u_value": 0.16,
                    "new_build_floor_u_value": 0.18,
                    "new_build_window_u_value": 1.4,
                    "nzeb_requirement": True,
                    "renewable_contribution": 0.20
                }
            },
            "ber_requirements": {
                "name": "BER (Building Energy Rating)",
                "description": "Energy performance certification requirements",
                "requirements": {
                    "sale_or_rental": "mandatory",
                    "minimum_rating_new_build": "A2"
                }
            }
        }
    },
    "DE": {
        "country_name": "Germany",
        "currency": "EUR",
        "grants": [
            {
                "name": "BEG (Bundesförderung für effiziente Gebäude)",
                "description": "Federal funding for efficient buildings",
                "max_amount": 150000,
                "eligible_measures": ["insulation", "windows", "heating", "ventilation", "building_automation"],
                "eligibility": [
                    "Building older than 2002",
                    "Minimum 15% energy saving",
                    "Using certified energy consultant"
                ],
                "application_url": "https://www.kfw.de/inlandsfoerderung/Privatpersonen/Bestandsimmobilie/",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "Heat Pump Funding",
                "description": "Subsidy for heat pump installations",
                "max_amount": 23500,
                "eligible_measures": ["heat_pump"],
                "eligibility": [
                    "Replacing fossil fuel heating",
                    "Property owner",
                    "Building permit if required"
                ],
                "application_url": "https://www.bafa.de/",
                "status": "active",
                "valid_until": "2025-12-31"
            }
        ],
        "regulations": {
            "geg": {
                "name": "GEG (Gebäudeenergiegesetz)",
                "description": "Building Energy Act requirements",
                "requirements": {
                    "new_build_primary_energy": 0.55,
                    "new_build_transmission_heat_loss": 0.70,
                    "renewable_heating_share": 0.65,
                    "replacement_heating_renewable": True
                }
            }
        }
    },
    "FR": {
        "country_name": "France",
        "currency": "EUR",
        "grants": [
            {
                "name": "MaPrimeRénov'",
                "description": "Main renovation grant based on income and works",
                "max_amount": 70000,
                "eligible_measures": ["insulation", "heating", "ventilation", "windows", "audit"],
                "eligibility": [
                    "Owner occupier or landlord",
                    "Property over 15 years old",
                    "Using RGE certified contractor"
                ],
                "application_url": "https://www.maprimerenov.gouv.fr/",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "Éco-prêt à taux zéro",
                "description": "Interest-free loan for energy renovation",
                "max_amount": 50000,
                "eligible_measures": ["all_renovation_works"],
                "eligibility": [
                    "Primary residence",
                    "Built before 1990",
                    "Minimum 2 renovation actions"
                ],
                "application_url": "https://www.service-public.fr/particuliers/vosdroits/F19905",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "CEE (Certificats d'économie d'énergie)",
                "description": "Energy savings certificates from energy suppliers",
                "max_amount": 0,
                "eligible_measures": ["insulation", "heating", "equipment"],
                "eligibility": [
                    "All property types",
                    "Standard renovation works"
                ],
                "application_url": "https://www.ecologie.gouv.fr/dispositif-des-certificats-deconomies-denergie",
                "status": "active",
                "valid_until": "2025-12-31"
            }
        ],
        "regulations": {
            "re2020": {
                "name": "RE2020",
                "description": "Environmental Regulation 2020",
                "requirements": {
                    "carbon_threshold": True,
                    "bioclimatic_coefficient": True,
                    "summer_comfort": True,
                    "renewable_heating": True
                }
            },
            "dpe": {
                "name": "DPE (Diagnostic de Performance Énergétique)",
                "description": "Energy performance diagnostic",
                "requirements": {
                    "rental_minimum_2025": "G",
                    "rental_minimum_2028": "F",
                    "rental_minimum_2034": "E"
                }
            }
        }
    },
    "NL": {
        "country_name": "Netherlands",
        "currency": "EUR",
        "grants": [
            {
                "name": "ISDE (Investeringssubsidie Duurzame Energie)",
                "description": "Investment subsidy for sustainable energy",
                "max_amount": 30000,
                "eligible_measures": ["heat_pump", "solar_boiler", "insulation", "ventilation"],
                "eligibility": [
                    "Existing building",
                    "Using certified installer",
                    "Meeting minimum requirements"
                ],
                "application_url": "https://www.rvo.nl/subsidies-financiering/isde",
                "status": "active",
                "valid_until": "2025-12-31"
            },
            {
                "name": "SEEH (Subsidie Energiebesparing Eigen Huis)",
                "description": "Energy saving subsidy for homeowners",
                "max_amount": 4000,
                "eligible_measures": ["insulation", "glass", "doors"],
                "eligibility": [
                    "Owner-occupied home",
                    "Minimum 2 measures combined"
                ],
                "application_url": "https://www.rvo.nl/subsidies-financiering/seeh",
                "status": "active",
                "valid_until": "2025-12-31"
            }
        ],
        "regulations": {
            "beng": {
                "name": "BENG (Bijna Energieneutrale Gebouwen)",
                "description": "Nearly zero energy building requirements",
                "requirements": {
                    "max_energy_demand": 70,
                    "max_primary_energy": 50,
                    "min_renewable_share": 0.50
                }
            }
        }
    }
}


def get_grants_by_country(country_code: str) -> Dict[str, Any]:
    """Get available grants for a specific country"""
    country_data = RETROFIT_GRANTS.get(country_code.upper())
    if not country_data:
        return {"error": f"No grant data available for country: {country_code}"}
    return country_data


def get_all_grant_countries() -> List[Dict[str, str]]:
    """Get list of countries with grant data"""
    return [
        {"code": code, "name": data["country_name"], "currency": data["currency"]}
        for code, data in RETROFIT_GRANTS.items()
    ]


def get_regulations_by_country(country_code: str) -> Dict[str, Any]:
    """Get building regulations for a specific country"""
    country_data = RETROFIT_GRANTS.get(country_code.upper())
    if not country_data:
        return {"error": f"No regulation data available for country: {country_code}"}
    return {
        "country": country_data["country_name"],
        "regulations": country_data.get("regulations", {})
    }


def check_grant_eligibility(
    country_code: str,
    building_type: str,
    epc_rating: str,
    year_built: int,
    planned_measures: List[str],
    household_income: Optional[float] = None,
    receives_benefits: bool = False,
    on_gas_grid: bool = True
) -> Dict[str, Any]:
    """
    Check eligibility for available grants based on building and household details.
    Returns list of potentially eligible grants with notes.
    """
    country_data = RETROFIT_GRANTS.get(country_code.upper())
    if not country_data:
        return {"error": f"No data available for country: {country_code}"}
    
    eligible_grants = []
    
    for grant in country_data.get("grants", []):
        if grant["status"] != "active":
            continue
            
        eligibility_score = 0
        eligibility_notes = []
        barriers = []
        
        # Check measure eligibility
        matching_measures = set(planned_measures) & set(grant["eligible_measures"])
        if matching_measures or "all_renovation_works" in grant["eligible_measures"]:
            eligibility_score += 1
            eligibility_notes.append(f"Eligible measures: {', '.join(matching_measures) if matching_measures else 'All works eligible'}")
        else:
            barriers.append("No matching eligible measures")
        
        # Check specific eligibility criteria (simplified check)
        eligibility_criteria = grant.get("eligibility", [])
        for criterion in eligibility_criteria:
            criterion_lower = criterion.lower()
            
            # Check benefits
            if "benefit" in criterion_lower and receives_benefits:
                eligibility_score += 1
                eligibility_notes.append("Receives qualifying benefits")
            
            # Check income
            if "income" in criterion_lower and household_income:
                if "36,000" in criterion and household_income <= 36000:
                    eligibility_score += 1
                    eligibility_notes.append("Meets income threshold")
            
            # Check gas grid
            if "off gas" in criterion_lower and not on_gas_grid:
                eligibility_score += 1
                eligibility_notes.append("Property is off gas grid")
            elif "off gas" in criterion_lower and on_gas_grid:
                barriers.append("Property is on gas grid")
            
            # Check EPC rating
            if "epc" in criterion_lower or "d-g" in criterion_lower:
                if epc_rating in ['D', 'E', 'F', 'G']:
                    eligibility_score += 1
                    eligibility_notes.append(f"EPC rating {epc_rating} may qualify")
            
            # Check building age
            if "2011" in criterion or "2006" in criterion or "2002" in criterion:
                threshold_year = 2011 if "2011" in criterion else (2006 if "2006" in criterion else 2002)
                if year_built < threshold_year:
                    eligibility_score += 1
                    eligibility_notes.append(f"Built before {threshold_year}")
        
        # Only include grants with some eligibility
        if eligibility_score > 0 and len(barriers) < 2:
            eligible_grants.append({
                "name": grant["name"],
                "description": grant["description"],
                "max_amount": grant["max_amount"],
                "eligibility_score": eligibility_score,
                "eligibility_notes": eligibility_notes,
                "barriers": barriers,
                "application_url": grant["application_url"],
                "valid_until": grant["valid_until"],
                "likelihood": "high" if eligibility_score >= 3 else "medium" if eligibility_score >= 2 else "possible"
            })
    
    # Sort by eligibility score
    eligible_grants.sort(key=lambda x: x["eligibility_score"], reverse=True)
    
    return {
        "country": country_data["country_name"],
        "currency": country_data["currency"],
        "eligible_grants": eligible_grants,
        "total_potential_funding": sum(g["max_amount"] for g in eligible_grants if g["max_amount"] > 0),
        "disclaimer": "Eligibility assessment is indicative only. Please verify with official grant providers."
    }


def check_regulation_compliance(
    country_code: str,
    element_type: str,  # wall, roof, floor, window
    u_value: float,
    is_new_build: bool = False
) -> Dict[str, Any]:
    """
    Check if a building element meets regulatory requirements.
    """
    country_data = RETROFIT_GRANTS.get(country_code.upper())
    if not country_data:
        return {"error": f"No data available for country: {country_code}"}
    
    regulations = country_data.get("regulations", {})
    results = []
    
    for reg_id, reg_data in regulations.items():
        requirements = reg_data.get("requirements", {})
        
        # Map element type to requirement keys
        prefix = "new_build_" if is_new_build else "retrofit_"
        key = f"{prefix}{element_type}_u_value"
        
        if key in requirements:
            target_u = requirements[key]
            compliant = u_value <= target_u
            
            results.append({
                "regulation": reg_data["name"],
                "element": element_type,
                "current_u_value": u_value,
                "required_u_value": target_u,
                "compliant": compliant,
                "improvement_needed": max(0, u_value - target_u) if not compliant else 0
            })
    
    return {
        "country": country_data["country_name"],
        "element_type": element_type,
        "is_new_build": is_new_build,
        "compliance_results": results,
        "overall_compliant": all(r["compliant"] for r in results)
    }

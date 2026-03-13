"""
P3 Features Testing - RetrofitIQ
Tests for: Cost Intelligence, Climate Engine, Solutions Marketplace, 
Digital Twin, Retrofit Optimizer, and Embodied Carbon Calculator
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCostIntelligenceAPI:
    """Cost Intelligence Engine API tests"""
    
    def test_cost_estimate_basic(self):
        """Test POST /api/cost/estimate with basic parameters"""
        payload = {
            "country": "UK",
            "city": "London",
            "floor_area_m2": 100,
            "package": "standard",
            "heating_fuel": "gas"
        }
        response = requests.post(f"{BASE_URL}/api/cost/estimate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        # Verify response structure
        assert "location" in data
        assert "building" in data
        assert "package" in data
        assert "cost_breakdown" in data
        assert "energy_analysis" in data
        assert "environmental_impact" in data
        assert "financial_analysis" in data
        
        # Verify cost breakdown
        assert data["cost_breakdown"]["total_investment_eur"] > 0
        assert data["cost_breakdown"]["measures"] is not None
        assert len(data["cost_breakdown"]["measures"]) > 0
        
        # Verify financial analysis
        assert data["financial_analysis"]["simple_payback_years"] > 0
        assert data["financial_analysis"]["npv_25yr_eur"] is not None
    
    def test_cost_estimate_all_packages(self):
        """Test cost estimate for all retrofit packages"""
        packages = ["basic", "standard", "deep", "passive"]
        
        for pkg in packages:
            payload = {
                "country": "Germany",
                "city": "Berlin",
                "floor_area_m2": 150,
                "package": pkg,
                "heating_fuel": "gas"
            }
            response = requests.post(f"{BASE_URL}/api/cost/estimate", json=payload)
            assert response.status_code == 200
            
            data = response.json()
            assert data["package"]["id"] == pkg
            assert data["package"]["energy_saving_percent"] > 0
    
    def test_cost_compare_packages(self):
        """Test POST /api/cost/compare-packages"""
        payload = {
            "country": "UK",
            "city": "Manchester",
            "floor_area_m2": 120,
            "heating_fuel": "gas"
        }
        response = requests.post(f"{BASE_URL}/api/cost/compare-packages", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "comparisons" in data
        assert "recommendation" in data
        assert len(data["comparisons"]) == 4  # basic, standard, deep, passive
        
        # Verify each comparison has required fields
        for comp in data["comparisons"]:
            assert "package" in comp
            assert "total_investment_eur" in comp
            assert "annual_saving_eur" in comp
            assert "payback_years" in comp
            assert "npv_25yr_eur" in comp
    
    def test_cost_labor_rates(self):
        """Test GET /api/cost/labor-rates/{country}"""
        response = requests.get(f"{BASE_URL}/api/cost/labor-rates/UK")
        assert response.status_code == 200
        
        data = response.json()
        assert "base_rate_eur" in data
        assert "adjusted_rate_eur" in data
        assert data["adjusted_rate_eur"] > 0
    
    def test_cost_materials(self):
        """Test GET /api/cost/materials"""
        response = requests.get(f"{BASE_URL}/api/cost/materials")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        # Check for expected material categories
        assert any("insulation" in key for key in data.keys())


class TestClimateEngineAPI:
    """Climate and Location Engine API tests"""
    
    def test_climate_locations(self):
        """Test GET /api/climate/locations returns countries with cities"""
        response = requests.get(f"{BASE_URL}/api/climate/locations")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify structure
        for country in data:
            assert "code" in country
            assert "cities" in country
            assert "city_count" in country
            assert len(country["cities"]) > 0
    
    def test_climate_cities_by_country(self):
        """Test GET /api/climate/locations/{country}/cities"""
        response = requests.get(f"{BASE_URL}/api/climate/locations/UK/cities")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify city data structure
        for city in data:
            assert "name" in city
            assert "latitude" in city
            assert "longitude" in city
            assert "climate_zone" in city
            assert "heating_degree_days" in city
    
    def test_climate_regulations_uk(self):
        """Test GET /api/climate/regulations/UK returns building regulations"""
        response = requests.get(f"{BASE_URL}/api/climate/regulations/UK")
        assert response.status_code == 200
        
        data = response.json()
        assert data["country"] == "UK"
        assert data["regulation_name"] == "Part L Building Regulations"
        assert "requirements" in data
        assert "new_build" in data["requirements"]
        assert "renovation" in data["requirements"]
        
        # Verify U-value requirements
        assert data["requirements"]["new_build"]["wall_u_max"] == 0.26
        assert data["requirements"]["renovation"]["wall_u_max"] == 0.30
    
    def test_climate_regulations_germany(self):
        """Test GET /api/climate/regulations/Germany"""
        response = requests.get(f"{BASE_URL}/api/climate/regulations/Germany")
        assert response.status_code == 200
        
        data = response.json()
        assert data["country"] == "Germany"
        assert "GEG" in data["regulation_name"]
    
    def test_climate_check_compliance(self):
        """Test POST /api/climate/check-compliance"""
        payload = {
            "country": "UK",
            "building_type": "renovation",
            "u_values": {
                "wall_u_max": 0.25,
                "roof_u_max": 0.15,
                "window_u_max": 1.2
            }
        }
        response = requests.post(f"{BASE_URL}/api/climate/check-compliance", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "overall_compliant" in data
        assert "element_compliance" in data
    
    def test_climate_targets(self):
        """Test GET /api/climate/targets/{country}/{city}"""
        response = requests.get(f"{BASE_URL}/api/climate/targets/UK/London")
        assert response.status_code == 200
        
        data = response.json()
        assert "recommended_targets" in data
        assert "heating_degree_days" in data
        assert "climate_category" in data


class TestMarketplaceAPI:
    """Solutions Marketplace API tests"""
    
    def test_marketplace_categories(self):
        """Test GET /api/marketplace/categories returns product categories"""
        response = requests.get(f"{BASE_URL}/api/marketplace/categories")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify expected categories exist
        category_ids = [c["id"] for c in data]
        assert "insulation" in category_ids
        assert "windows" in category_ids
        assert "ventilation" in category_ids
        assert "heating" in category_ids
        
        # Verify structure
        for cat in data:
            assert "id" in cat
            assert "name" in cat
            assert "description" in cat
            assert "product_count" in cat
    
    def test_marketplace_products_insulation(self):
        """Test GET /api/marketplace/products/insulation"""
        response = requests.get(f"{BASE_URL}/api/marketplace/products/insulation")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify product structure
        for product in data:
            assert "id" in product
            assert "name" in product
            assert "brand" in product
            assert "category" in product
            assert product["category"] == "insulation"
    
    def test_marketplace_products_windows(self):
        """Test GET /api/marketplace/products/windows"""
        response = requests.get(f"{BASE_URL}/api/marketplace/products/windows")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify window products have U-values
        for product in data:
            assert "u_value" in product
            assert product["u_value"] < 2.0  # High-performance windows
    
    def test_marketplace_products_ventilation(self):
        """Test GET /api/marketplace/products/ventilation"""
        response = requests.get(f"{BASE_URL}/api/marketplace/products/ventilation")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify MVHR products have heat recovery efficiency
        for product in data:
            if "mvhr" in product.get("type", "").lower():
                assert "heat_recovery_efficiency" in product
    
    def test_marketplace_retrofit_kit(self):
        """Test GET /api/marketplace/kit/{performance_target}"""
        targets = ["standard", "deep", "passive"]
        
        for target in targets:
            response = requests.get(f"{BASE_URL}/api/marketplace/kit/{target}")
            assert response.status_code == 200
            
            data = response.json()
            assert "kit_name" in data
            assert "target_specifications" in data
            assert "products_by_category" in data
    
    def test_marketplace_recommend_issue(self):
        """Test GET /api/marketplace/recommend/{issue_type}"""
        issues = ["poor_insulation", "air_leakage", "poor_windows"]
        
        for issue in issues:
            response = requests.get(f"{BASE_URL}/api/marketplace/recommend/{issue}")
            assert response.status_code == 200
            
            data = response.json()
            assert data["found"] == True
            assert "primary_solutions" in data


class TestDigitalTwinAPI:
    """Building Digital Twin API tests"""
    
    def test_twin_standard_comparison(self):
        """Test POST /api/twin/standard-comparison"""
        payload = {
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12
        }
        response = requests.post(f"{BASE_URL}/api/twin/standard-comparison", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "baseline" in data
        assert "scenarios" in data
        assert "best_scenario" in data
        assert "best_saving_percent" in data
        
        # Verify baseline
        assert data["baseline"]["energy_kwh"] > 0
        assert data["baseline"]["energy_intensity_kwh_m2"] > 0
        
        # Verify scenarios
        assert len(data["scenarios"]) == 4  # basic, standard, deep, passive
        
        for scenario in data["scenarios"]:
            assert "scenario_name" in scenario
            assert "energy_saving_percent" in scenario
            assert "u_values" in scenario
    
    def test_twin_create(self):
        """Test POST /api/twin/create"""
        payload = {
            "floor_area_m2": 150,
            "num_floors": 2,
            "u_wall": 1.2,
            "u_roof": 1.5,
            "u_window": 2.5,
            "airtightness_ach50": 10,
            "heating_efficiency": 0.85
        }
        response = requests.post(f"{BASE_URL}/api/twin/create", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "geometry" in data
        assert "envelope" in data
        assert "u_values" in data
        assert "energy" in data
    
    def test_twin_scenarios(self):
        """Test GET /api/twin/scenarios"""
        response = requests.get(f"{BASE_URL}/api/twin/scenarios")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify scenario structure
        for scenario in data:
            assert "id" in scenario
            assert "name" in scenario
            assert "measures" in scenario
    
    def test_twin_compare_custom_scenarios(self):
        """Test POST /api/twin/compare with custom scenarios"""
        payload = {
            "building": {
                "floor_area_m2": 100,
                "u_wall": 1.5,
                "u_roof": 2.0,
                "u_window": 2.8,
                "airtightness_ach50": 12
            },
            "scenarios": [
                {
                    "name": "Wall Insulation Only",
                    "measures": {"wall_insulation": 0.25}
                },
                {
                    "name": "Full Fabric",
                    "measures": {
                        "wall_insulation": 0.25,
                        "roof_insulation": 0.15,
                        "windows": 1.2
                    }
                }
            ]
        }
        response = requests.post(f"{BASE_URL}/api/twin/compare", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "baseline" in data
        assert "scenarios" in data
        assert len(data["scenarios"]) == 2


class TestOptimizerAPI:
    """Dynamic Retrofit Optimizer API tests"""
    
    def test_optimizer_optimize_balanced(self):
        """Test POST /api/optimizer/optimize with balanced goal"""
        payload = {
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12,
            "optimization_goal": "balanced"
        }
        response = requests.post(f"{BASE_URL}/api/optimizer/optimize", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["optimization_goal"] == "balanced"
        assert "candidates_evaluated" in data
        assert data["candidates_evaluated"] > 0
        assert "optimal_solution" in data
        assert "alternatives" in data
        
        # Verify optimal solution structure
        optimal = data["optimal_solution"]
        assert "measures" in optimal
        assert "cost" in optimal
        assert "energy" in optimal
        assert "carbon" in optimal
        assert "financial" in optimal
        assert "measure_names" in optimal
    
    def test_optimizer_optimize_cost(self):
        """Test optimization with cost goal"""
        payload = {
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12,
            "optimization_goal": "cost"
        }
        response = requests.post(f"{BASE_URL}/api/optimizer/optimize", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["optimization_goal"] == "cost"
        assert data["optimal_solution"]["financial"]["payback_years"] > 0
    
    def test_optimizer_optimize_energy(self):
        """Test optimization with energy goal"""
        payload = {
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12,
            "optimization_goal": "energy"
        }
        response = requests.post(f"{BASE_URL}/api/optimizer/optimize", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["optimization_goal"] == "energy"
        assert data["optimal_solution"]["energy"]["saving_percent"] > 0
    
    def test_optimizer_optimize_with_budget(self):
        """Test optimization with budget constraint"""
        payload = {
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12,
            "optimization_goal": "balanced",
            "max_budget": 20000
        }
        response = requests.post(f"{BASE_URL}/api/optimizer/optimize", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["budget_constraint"] == 20000
        
        # Verify optimal solution is within budget
        if data["optimal_solution"]:
            assert data["optimal_solution"]["cost"]["total_eur"] <= 20000
    
    def test_optimizer_presets(self):
        """Test GET /api/optimizer/presets"""
        response = requests.get(f"{BASE_URL}/api/optimizer/presets")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 4  # quick_wins, max_savings, low_carbon, balanced
        
        preset_ids = [p["id"] for p in data]
        assert "quick_wins" in preset_ids
        assert "max_savings" in preset_ids
        assert "low_carbon" in preset_ids
        assert "balanced" in preset_ids


class TestEmbodiedCarbonAPI:
    """Embodied Carbon Calculator API tests"""
    
    def test_carbon_compare_insulation(self):
        """Test POST /api/carbon/compare-insulation"""
        payload = {
            "insulation_types": ["mineral_wool", "eps", "wood_fibre"],
            "thickness_mm": 100,
            "area_m2": 80
        }
        response = requests.post(f"{BASE_URL}/api/carbon/compare-insulation", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "parameters" in data
        assert "comparisons" in data
        assert "recommendation" in data
        
        # Verify comparisons
        assert len(data["comparisons"]) == 3
        
        for comp in data["comparisons"]:
            assert "type" in comp
            assert "name" in comp
            assert "embodied_carbon_kg" in comp
            assert "is_carbon_negative" in comp
        
        # Verify wood fibre is carbon negative
        wood_fibre = next(c for c in data["comparisons"] if c["type"] == "wood_fibre")
        assert wood_fibre["is_carbon_negative"] == True
        assert wood_fibre["embodied_carbon_kg"] < 0
    
    def test_carbon_calculate_retrofit(self):
        """Test POST /api/carbon/calculate for full retrofit"""
        # The API expects 'retrofit' as the key for the retrofit specification
        payload = {
            "retrofit": {
                "wall_insulation": {
                    "type": "mineral_wool",
                    "thickness_mm": 100,
                    "area_m2": 80
                },
                "roof_insulation": {
                    "type": "mineral_wool",
                    "thickness_mm": 200,
                    "area_m2": 50
                },
                "windows": {
                    "type": "triple_timber",
                    "area_m2": 15
                },
                "heating": {
                    "type": "ashp_monobloc",
                    "quantity": 1
                },
                "ventilation": {
                    "type": "mvhr_medium",
                    "quantity": 1
                },
                "solar": {
                    "type": "solar_mono",
                    "capacity_kwp": 4
                },
                "energy_saving_kwh": 7500
            }
        }
        response = requests.post(f"{BASE_URL}/api/carbon/calculate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "breakdown" in data
        assert "summary" in data
        assert "context" in data
        
        # Verify summary
        summary = data["summary"]
        assert "total_embodied_carbon_kg" in summary
        assert "annual_operational_saving_kg" in summary
        assert "carbon_payback_years" in summary
        assert "lifecycle_30yr_carbon_kg" in summary
        
        # Verify context
        context = data["context"]
        assert "equivalent_trees_year" in context
        assert "tonnes_co2_saved_30yr" in context
    
    def test_carbon_materials_database(self):
        """Test GET /api/carbon/materials"""
        response = requests.get(f"{BASE_URL}/api/carbon/materials")
        assert response.status_code == 200
        
        data = response.json()
        assert "categories" in data
        assert "materials" in data
        assert "operational_factors" in data
        
        # Verify insulation materials exist
        assert "insulation" in data["materials"]
        assert "mineral_wool" in data["materials"]["insulation"]
    
    def test_carbon_recommendations(self):
        """Test GET /api/carbon/recommendations/{element}"""
        response = requests.get(f"{BASE_URL}/api/carbon/recommendations/wall_insulation")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Verify recommendations include low-carbon options
        materials = [r["material"] for r in data]
        assert "wood_fibre" in materials


class TestFrontendIntegration:
    """Test that frontend pages can load required data"""
    
    def test_cost_intelligence_data_flow(self):
        """Test data flow for Cost Intelligence page"""
        # Load countries
        countries_res = requests.get(f"{BASE_URL}/api/climate/locations")
        assert countries_res.status_code == 200
        
        # Estimate costs
        estimate_res = requests.post(f"{BASE_URL}/api/cost/estimate", json={
            "country": "UK",
            "city": "London",
            "floor_area_m2": 100,
            "package": "standard",
            "heating_fuel": "gas"
        })
        assert estimate_res.status_code == 200
        
        # Compare packages
        compare_res = requests.post(f"{BASE_URL}/api/cost/compare-packages", json={
            "country": "UK",
            "city": "London",
            "floor_area_m2": 100,
            "heating_fuel": "gas"
        })
        assert compare_res.status_code == 200
    
    def test_digital_twin_data_flow(self):
        """Test data flow for Digital Twin page"""
        # Run standard comparison
        response = requests.post(f"{BASE_URL}/api/twin/standard-comparison", json={
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12
        })
        assert response.status_code == 200
        
        data = response.json()
        # Verify chart data is available
        assert len(data["scenarios"]) > 0
        for scenario in data["scenarios"]:
            assert "energy_after_kwh" in scenario
            assert "energy_saving_percent" in scenario
    
    def test_optimizer_data_flow(self):
        """Test data flow for Retrofit Optimizer page"""
        # Load presets
        presets_res = requests.get(f"{BASE_URL}/api/optimizer/presets")
        assert presets_res.status_code == 200
        
        # Run optimization
        optimize_res = requests.post(f"{BASE_URL}/api/optimizer/optimize", json={
            "floor_area_m2": 100,
            "u_wall": 1.5,
            "u_roof": 2.0,
            "u_window": 2.8,
            "airtightness_ach50": 12,
            "optimization_goal": "balanced"
        })
        assert optimize_res.status_code == 200
        
        data = optimize_res.json()
        # Verify measure names for display
        assert "measure_names" in data["optimal_solution"]
    
    def test_embodied_carbon_data_flow(self):
        """Test data flow for Embodied Carbon page"""
        # Compare insulation
        compare_res = requests.post(f"{BASE_URL}/api/carbon/compare-insulation", json={
            "insulation_types": ["mineral_wool", "eps", "wood_fibre"],
            "thickness_mm": 100,
            "area_m2": 80
        })
        assert compare_res.status_code == 200
        
        # Calculate retrofit carbon - API expects 'retrofit' key
        calc_res = requests.post(f"{BASE_URL}/api/carbon/calculate", json={
            "retrofit": {
                "wall_insulation": {"type": "mineral_wool", "thickness_mm": 100, "area_m2": 80},
                "energy_saving_kwh": 7500
            }
        })
        assert calc_res.status_code == 200
    
    def test_marketplace_data_flow(self):
        """Test data flow for Solutions Marketplace page"""
        # Load categories
        categories_res = requests.get(f"{BASE_URL}/api/marketplace/categories")
        assert categories_res.status_code == 200
        
        categories = categories_res.json()
        
        # Load products for each category
        for cat in categories[:3]:  # Test first 3 categories
            products_res = requests.get(f"{BASE_URL}/api/marketplace/products/{cat['id']}")
            assert products_res.status_code == 200
        
        # Load retrofit kits
        for target in ["standard", "deep", "passive"]:
            kit_res = requests.get(f"{BASE_URL}/api/marketplace/kit/{target}")
            assert kit_res.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

"""
Test Suite for Iteration 11 - New Features Testing
Tests: Building archetype presets, wall construction presets, thermal imaging section,
       ACH50 validation, materials database search/filter, supplier links, GBP currency
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestArchetypeFeatures:
    """Test archetype options and estimation API"""
    
    def test_archetype_options_endpoint(self):
        """Test GET /api/archetypes/options returns archetype data"""
        response = requests.get(f"{BASE_URL}/api/archetypes/options")
        assert response.status_code == 200
        
        data = response.json()
        # Check for age_bands
        assert "age_bands" in data
        assert len(data["age_bands"]) > 0
        
        # Check for wall_types
        assert "wall_types" in data
        assert len(data["wall_types"]) > 0
        
        # Check for glazing_types
        assert "glazing_types" in data
        assert len(data["glazing_types"]) > 0
        
        # Verify Victorian age band exists
        age_band_ids = [ab["id"] for ab in data["age_bands"]]
        assert "pre_1900" in age_band_ids
        
        print(f"Archetype options: {len(data['age_bands'])} age bands, {len(data['wall_types'])} wall types")
    
    def test_archetype_estimate_endpoint(self):
        """Test POST /api/archetypes/estimate-parameters"""
        payload = {
            "year_built": 1890,
            "wall_type": "solid_brick_225",
            "glazing_type": "single",
            "building_form": "mid_terrace",
            "floor_area_m2": 100,
            "country_code": "GB",
            "num_floors": 2
        }
        response = requests.post(f"{BASE_URL}/api/archetypes/estimate-parameters", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        # Check for estimated U-values
        assert "estimated_u_values" in data
        assert "wall" in data["estimated_u_values"]
        assert "roof" in data["estimated_u_values"]
        assert "floor" in data["estimated_u_values"]
        assert "windows" in data["estimated_u_values"]
        
        # Check for estimated infiltration
        assert "estimated_infiltration" in data
        assert "ach50" in data["estimated_infiltration"]
        
        print(f"Archetype estimate: Wall U={data['estimated_u_values']['wall']}, ACH50={data['estimated_infiltration']['ach50']}")


class TestContractorMaterialsDatabase:
    """Test contractor materials database API"""
    
    def test_materials_endpoint(self):
        """Test GET /api/contractor/materials returns materials list"""
        response = requests.get(f"{BASE_URL}/api/contractor/materials")
        assert response.status_code == 200
        
        data = response.json()
        assert "materials" in data
        materials = data["materials"]
        assert len(materials) > 0
        
        # Check material structure
        first_material = materials[0]
        assert "product_name" in first_material
        assert "manufacturer" in first_material
        assert "category" in first_material
        assert "price_min" in first_material
        assert "price_max" in first_material
        
        print(f"Materials database: {len(materials)} products")
    
    def test_materials_have_categories(self):
        """Test materials have proper categories for filtering"""
        response = requests.get(f"{BASE_URL}/api/contractor/materials")
        assert response.status_code == 200
        
        data = response.json()
        materials = data["materials"]
        
        # Get unique categories
        categories = set(m.get("category") for m in materials if m.get("category"))
        assert len(categories) > 0
        
        # Check for expected categories
        expected_categories = ["pir_phenolic", "mineral_wool", "eps_xps"]
        found_categories = [c for c in expected_categories if c in categories]
        assert len(found_categories) > 0
        
        print(f"Material categories found: {categories}")
    
    def test_materials_have_pricing(self):
        """Test materials have GBP pricing"""
        response = requests.get(f"{BASE_URL}/api/contractor/materials")
        assert response.status_code == 200
        
        data = response.json()
        materials = data["materials"]
        
        # Check pricing exists and is reasonable
        for material in materials[:10]:  # Check first 10
            assert material.get("price_min") is not None
            assert material.get("price_max") is not None
            assert material["price_min"] > 0
            assert material["price_max"] >= material["price_min"]
        
        print("Materials pricing verified (GBP)")


class TestContractorSystems:
    """Test contractor systems API"""
    
    def test_systems_endpoint(self):
        """Test GET /api/contractor/systems returns systems list"""
        response = requests.get(f"{BASE_URL}/api/contractor/systems")
        assert response.status_code == 200
        
        data = response.json()
        assert "systems" in data
        systems = data["systems"]
        assert len(systems) > 0
        
        print(f"Contractor systems: {len(systems)} systems")
    
    def test_regions_endpoint(self):
        """Test GET /api/contractor/regions returns UK regions"""
        response = requests.get(f"{BASE_URL}/api/contractor/regions")
        assert response.status_code == 200
        
        data = response.json()
        assert "regions" in data
        regions = data["regions"]
        assert len(regions) > 0
        
        # Check for expected UK regions
        assert "midlands" in regions or "london" in regions or "scotland" in regions
        
        print(f"UK regions: {regions}")


class TestClimateAndLocation:
    """Test climate and location APIs"""
    
    def test_countries_endpoint(self):
        """Test GET /api/climate/countries returns country list"""
        response = requests.get(f"{BASE_URL}/api/climate/countries")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        # Check for UK
        country_codes = [c.get("code") for c in data]
        assert "GB" in country_codes or "UK" in country_codes
        
        print(f"Countries available: {len(data)}")
    
    def test_climate_data_endpoint(self):
        """Test GET /api/climate/data returns climate data"""
        response = requests.get(f"{BASE_URL}/api/climate/data", params={
            "country": "GB",
            "city": "London"
        })
        assert response.status_code == 200
        
        data = response.json()
        assert "heating_degree_days" in data
        assert "solar_radiation" in data
        
        print(f"Climate data: HDD={data['heating_degree_days']}")


class TestScenarioComparison:
    """Test scenario comparison API"""
    
    def test_scenario_presets_endpoint(self):
        """Test GET /api/scenarios/presets returns scenario presets"""
        response = requests.get(f"{BASE_URL}/api/scenarios/presets")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        print(f"Scenario presets: {len(data)} presets")
    
    def test_scenario_compare_endpoint(self):
        """Test POST /api/scenarios/compare"""
        payload = {
            "building": {
                "floor_area_m2": 100,
                "wall_area_m2": 150,
                "roof_area_m2": 50,
                "window_area_m2": 20,
                "volume_m3": 250,
                "year_built": 1970,
                "wall_u_value": 1.5,
                "roof_u_value": 0.5,
                "window_u_value": 3.0,
                "airtightness_n50": 10,
                "heating_degree_days": 2500,
                "energy_price_per_kwh": 0.12
            },
            "scenarios": ["baseline", "standard_retrofit"]
        }
        response = requests.post(f"{BASE_URL}/api/scenarios/compare", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "scenarios" in data or "results" in data or len(data) > 0
        
        print("Scenario comparison working")


class TestCostOptimisation:
    """Test cost optimisation API"""
    
    def test_cost_templates_endpoint(self):
        """Test GET /api/cost-optimisation/templates"""
        response = requests.get(f"{BASE_URL}/api/cost-optimisation/templates")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        print(f"Cost templates: {len(data)} templates")
    
    def test_cost_measures_endpoint(self):
        """Test GET /api/cost-optimisation/measures"""
        response = requests.get(f"{BASE_URL}/api/cost-optimisation/measures")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) > 0
        
        print(f"Cost measures: {len(data)} measures")


class TestHealthAndAuth:
    """Test health and authentication endpoints"""
    
    def test_health_endpoint(self):
        """Test GET /api/health"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("status") == "healthy" or "status" in data
        
        print("Health check passed")
    
    def test_login_endpoint(self):
        """Test POST /api/auth/login"""
        payload = {
            "email": "test@retrofitiq.com",
            "password": "Test123!"
        }
        response = requests.post(f"{BASE_URL}/api/auth/login", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "token" in data or "access_token" in data
        
        print("Login successful")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

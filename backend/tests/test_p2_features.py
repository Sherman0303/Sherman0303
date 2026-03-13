"""
P2 Features Test Suite for RetrofitIQ
Tests: Quick Assessment PDF, Grant Checker, Comfort Simulator, Moisture Simulation
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestQuickDiagnosticPDF:
    """Tests for Quick Assessment PDF generation"""
    
    def test_quick_diagnostic_pdf_generation(self):
        """Test PDF generation for quick diagnostic"""
        payload = {
            "city": "London",
            "country": "GB",
            "building_type": "semi_detached",
            "year_built": 1960,
            "floor_area_m2": 120,
            "wall_type": "solid_brick"
        }
        response = requests.post(f"{BASE_URL}/api/quick-diagnostic/pdf", json=payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        assert response.headers.get('content-type') == 'application/pdf'
        assert len(response.content) > 1000, "PDF content should be substantial"
        
    def test_quick_diagnostic_pdf_with_different_building_types(self):
        """Test PDF generation with different building types"""
        building_types = ["detached_house", "terraced", "flat_low_rise"]
        for btype in building_types:
            payload = {
                "city": "Manchester",
                "country": "GB",
                "building_type": btype,
                "year_built": 1970,
                "floor_area_m2": 100,
                "wall_type": "cavity_uninsulated"
            }
            response = requests.post(f"{BASE_URL}/api/quick-diagnostic/pdf", json=payload)
            assert response.status_code == 200, f"PDF generation failed for {btype}"


class TestGrantChecker:
    """Tests for Grant Checker functionality"""
    
    def test_get_grant_countries(self):
        """Test getting list of countries with grant data"""
        response = requests.get(f"{BASE_URL}/api/grants/countries")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 5, "Should have at least 5 countries"
        
        # Check structure
        country_codes = [c['code'] for c in data]
        assert 'GB' in country_codes, "UK should be in the list"
        assert 'IE' in country_codes, "Ireland should be in the list"
        assert 'DE' in country_codes, "Germany should be in the list"
        assert 'FR' in country_codes, "France should be in the list"
        assert 'NL' in country_codes, "Netherlands should be in the list"
        
    def test_get_uk_grants(self):
        """Test getting UK grants"""
        response = requests.get(f"{BASE_URL}/api/grants/GB")
        assert response.status_code == 200
        data = response.json()
        assert 'country_name' in data
        assert data['country_name'] == 'United Kingdom'
        assert 'grants' in data
        assert len(data['grants']) > 0
        
        # Check grant structure
        grant = data['grants'][0]
        assert 'name' in grant
        assert 'description' in grant
        assert 'max_amount' in grant
        assert 'eligible_measures' in grant
        
    def test_get_ireland_grants(self):
        """Test getting Ireland grants"""
        response = requests.get(f"{BASE_URL}/api/grants/IE")
        assert response.status_code == 200
        data = response.json()
        assert data['country_name'] == 'Ireland'
        assert data['currency'] == 'EUR'
        
    def test_get_germany_grants(self):
        """Test getting Germany grants"""
        response = requests.get(f"{BASE_URL}/api/grants/DE")
        assert response.status_code == 200
        data = response.json()
        assert data['country_name'] == 'Germany'
        
    def test_get_france_grants(self):
        """Test getting France grants"""
        response = requests.get(f"{BASE_URL}/api/grants/FR")
        assert response.status_code == 200
        data = response.json()
        assert data['country_name'] == 'France'
        
    def test_get_netherlands_grants(self):
        """Test getting Netherlands grants"""
        response = requests.get(f"{BASE_URL}/api/grants/NL")
        assert response.status_code == 200
        data = response.json()
        assert data['country_name'] == 'Netherlands'
        
    def test_invalid_country_code(self):
        """Test with invalid country code"""
        response = requests.get(f"{BASE_URL}/api/grants/XX")
        assert response.status_code == 404
        
    def test_check_grant_eligibility_uk(self):
        """Test grant eligibility check for UK"""
        payload = {
            "country_code": "GB",
            "building_type": "house",
            "epc_rating": "D",
            "year_built": 1970,
            "planned_measures": ["air_source_heat_pump", "cavity_wall_insulation"],
            "household_income": 30000,
            "receives_benefits": False,
            "on_gas_grid": True
        }
        response = requests.post(f"{BASE_URL}/api/grants/check-eligibility", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert 'country' in data
        assert 'eligible_grants' in data
        assert 'total_potential_funding' in data
        assert 'disclaimer' in data
        
    def test_check_grant_eligibility_off_gas_grid(self):
        """Test eligibility for off-gas-grid property"""
        payload = {
            "country_code": "GB",
            "building_type": "house",
            "epc_rating": "E",
            "year_built": 1960,
            "planned_measures": ["air_source_heat_pump", "solid_wall_insulation"],
            "household_income": 25000,
            "receives_benefits": True,
            "on_gas_grid": False
        }
        response = requests.post(f"{BASE_URL}/api/grants/check-eligibility", json=payload)
        assert response.status_code == 200
        data = response.json()
        # Off-gas-grid properties should qualify for HUG2
        assert len(data['eligible_grants']) > 0
        
    def test_check_grant_eligibility_ireland(self):
        """Test grant eligibility check for Ireland"""
        payload = {
            "country_code": "IE",
            "building_type": "house",
            "epc_rating": "D",
            "year_built": 2000,
            "planned_measures": ["heat_pump", "attic_insulation"],
            "household_income": None,
            "receives_benefits": False,
            "on_gas_grid": True
        }
        response = requests.post(f"{BASE_URL}/api/grants/check-eligibility", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data['currency'] == 'EUR'


class TestComfortSimulator:
    """Tests for Comfort Simulator functionality"""
    
    def test_simulate_retrofit_comfort(self):
        """Test comfort simulation with retrofit parameters"""
        payload = {
            "current_wall_u": 2.0,
            "current_roof_u": 1.5,
            "current_window_u": 3.0,
            "current_ach50": 15,
            "retrofit_wall_u": 0.3,
            "retrofit_roof_u": 0.15,
            "retrofit_window_u": 1.2,
            "retrofit_ach50": 3,
            "floor_area": 100,
            "external_temp_winter": 0,
            "external_temp_summer": 28,
            "internal_temp": 21,
            "relative_humidity": 50,
            "occupants": 3,
            "ceiling_height": 2.5,
            "install_mvhr": False
        }
        response = requests.post(f"{BASE_URL}/api/comfort/simulate-retrofit", json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Check summary
        assert 'summary' in data
        assert 'comfort_score_before' in data['summary']
        assert 'comfort_score_after' in data['summary']
        assert 'comfort_improvement' in data['summary']
        assert data['summary']['comfort_score_after'] > data['summary']['comfort_score_before']
        
        # Check surface temperatures
        assert 'surface_temperatures' in data
        assert 'before' in data['surface_temperatures']
        assert 'after' in data['surface_temperatures']
        
        # Check mould risk
        assert 'mould_risk' in data
        assert 'before' in data['mould_risk']
        assert 'after' in data['mould_risk']
        
        # Check air quality
        assert 'air_quality' in data
        
    def test_simulate_retrofit_with_mvhr(self):
        """Test comfort simulation with MVHR installation"""
        payload = {
            "current_wall_u": 2.0,
            "current_roof_u": 1.5,
            "current_window_u": 3.0,
            "current_ach50": 15,
            "retrofit_wall_u": 0.2,
            "retrofit_roof_u": 0.12,
            "retrofit_window_u": 0.8,
            "retrofit_ach50": 1,
            "floor_area": 120,
            "external_temp_winter": -5,
            "external_temp_summer": 30,
            "internal_temp": 21,
            "relative_humidity": 50,
            "occupants": 4,
            "ceiling_height": 2.5,
            "install_mvhr": True
        }
        response = requests.post(f"{BASE_URL}/api/comfort/simulate-retrofit", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data['air_quality']['mvhr_installed'] == True
        
    def test_surface_temperature_calculation(self):
        """Test surface temperature endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/comfort/surface-temp",
            params={"internal_temp": 21, "external_temp": 0, "u_value": 1.5}
        )
        assert response.status_code == 200
        data = response.json()
        assert 'surface_temperature' in data
        assert 'mould_risk' in data
        assert data['surface_temperature'] < 21  # Surface should be cooler than air
        assert data['surface_temperature'] > 0   # But warmer than outside


class TestMoistureSimulation:
    """Tests for Moisture Simulation (Glaser method)"""
    
    def test_glaser_analysis_solid_brick(self):
        """Test Glaser analysis for solid brick wall"""
        payload = {
            "layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Brick", "thickness_mm": 215, "lambda": 0.77, "mu": 10},
                {"name": "Render", "thickness_mm": 20, "lambda": 1.0, "mu": 20}
            ],
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp": 0,
            "external_rh": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/glaser-analysis", json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Check analysis structure
        assert 'analysis_method' in data
        assert data['analysis_method'] == 'Glaser (ISO 13788)'
        assert 'conditions' in data
        assert 'thermal_resistance_total' in data
        assert 'vapour_resistance_sd_total' in data
        assert 'interfaces' in data
        assert 'condensation_zones' in data
        assert 'overall_risk' in data
        assert 'interstitial_condensation_risk' in data
        assert 'dewpoint_internal' in data
        
    def test_glaser_analysis_cavity_wall(self):
        """Test Glaser analysis for cavity wall"""
        payload = {
            "layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Block inner leaf", "thickness_mm": 100, "lambda": 0.38, "mu": 10},
                {"name": "Air gap", "thickness_mm": 50, "lambda": 0.18, "mu": 1},
                {"name": "Brick outer leaf", "thickness_mm": 102, "lambda": 0.77, "mu": 10}
            ],
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp": 0,
            "external_rh": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/glaser-analysis", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert 'overall_risk' in data
        assert data['overall_risk'] in ['low', 'moderate', 'high']
        
    def test_glaser_analysis_timber_frame(self):
        """Test Glaser analysis for timber frame wall"""
        payload = {
            "layers": [
                {"name": "Plasterboard", "thickness_mm": 12.5, "lambda": 0.21, "mu": 8},
                {"name": "Mineral wool", "thickness_mm": 140, "lambda": 0.035, "mu": 1},
                {"name": "OSB sheathing", "thickness_mm": 9, "lambda": 0.13, "mu": 50},
                {"name": "Air gap", "thickness_mm": 25, "lambda": 0.18, "mu": 1},
                {"name": "Cladding", "thickness_mm": 20, "lambda": 0.25, "mu": 50}
            ],
            "internal_temp": 20,
            "internal_rh": 60,
            "external_temp": -5,
            "external_rh": 95
        }
        response = requests.post(f"{BASE_URL}/api/moisture/glaser-analysis", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert len(data['interfaces']) > 0
        
    def test_retrofit_moisture_impact_ewi(self):
        """Test retrofit moisture impact for External Wall Insulation"""
        payload = {
            "existing_layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Brick", "thickness_mm": 215, "lambda": 0.77, "mu": 10}
            ],
            "retrofit_type": "ewi",
            "insulation_material": "mineral_wool",
            "insulation_thickness_mm": 100,
            "include_vcl": True,
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp_winter": 0,
            "external_rh_winter": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/retrofit-impact", json=payload)
        assert response.status_code == 200
        data = response.json()
        
        assert 'retrofit_type' in data
        assert data['retrofit_type'] == 'ewi'
        assert 'insulation' in data
        assert 'existing_assembly_risk' in data
        assert 'retrofit_assembly_risk' in data
        assert 'risk_change' in data
        assert 'warnings' in data
        assert 'recommendations' in data
        
    def test_retrofit_moisture_impact_iwi(self):
        """Test retrofit moisture impact for Internal Wall Insulation"""
        payload = {
            "existing_layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Brick", "thickness_mm": 215, "lambda": 0.77, "mu": 10}
            ],
            "retrofit_type": "iwi",
            "insulation_material": "pir",
            "insulation_thickness_mm": 80,
            "include_vcl": True,
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp_winter": 0,
            "external_rh_winter": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/retrofit-impact", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data['retrofit_type'] == 'iwi'
        
    def test_retrofit_moisture_impact_iwi_without_vcl(self):
        """Test IWI without VCL should show warnings"""
        payload = {
            "existing_layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Brick", "thickness_mm": 215, "lambda": 0.77, "mu": 10}
            ],
            "retrofit_type": "iwi",
            "insulation_material": "mineral_wool",
            "insulation_thickness_mm": 100,
            "include_vcl": False,
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp_winter": 0,
            "external_rh_winter": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/retrofit-impact", json=payload)
        assert response.status_code == 200
        data = response.json()
        # IWI without VCL should generate warnings
        assert len(data['warnings']) > 0 or len(data['recommendations']) > 0
        
    def test_retrofit_moisture_impact_cavity(self):
        """Test retrofit moisture impact for cavity fill"""
        payload = {
            "existing_layers": [
                {"name": "Plaster", "thickness_mm": 13, "lambda": 0.5, "mu": 10},
                {"name": "Block", "thickness_mm": 100, "lambda": 0.38, "mu": 10},
                {"name": "Brick", "thickness_mm": 102, "lambda": 0.77, "mu": 10}
            ],
            "retrofit_type": "cavity",
            "insulation_material": "eps",
            "insulation_thickness_mm": 50,
            "include_vcl": False,
            "internal_temp": 20,
            "internal_rh": 50,
            "external_temp_winter": 0,
            "external_rh_winter": 90
        }
        response = requests.post(f"{BASE_URL}/api/moisture/retrofit-impact", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data['retrofit_type'] == 'cavity'


class TestDashboardP2Tools:
    """Tests for Dashboard showing P2 tools"""
    
    def test_api_health(self):
        """Test API health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

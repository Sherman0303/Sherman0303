"""
Test suite for RetrofitIQ new features:
- Thermal Bridge Analysis
- Risk Assessment
- Scenario Comparison
- Retrofit Work Plan
- Measures Library
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://building-retrofit-2.preview.emergentagent.com')
API = f"{BASE_URL}/api"


class TestHealthCheck:
    """Basic health check tests"""
    
    def test_health_endpoint(self):
        """Test API health endpoint"""
        response = requests.get(f"{API}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestWorkPlanAPI:
    """Tests for Retrofit Work Plan endpoints"""
    
    def test_get_work_plan_templates(self):
        """GET /api/work-plan/templates - Get available templates"""
        response = requests.get(f"{API}/work-plan/templates")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3  # At least basic, standard, deep
        # Verify template structure
        for template in data:
            assert "id" in template
            assert "name" in template
    
    def test_get_work_plan_phases(self):
        """GET /api/work-plan/phases - Get all work phases"""
        response = requests.get(f"{API}/work-plan/phases")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 5  # Multiple phases expected
        # Verify phase structure
        for phase in data:
            assert "id" in phase
            assert "name" in phase
            assert "order" in phase
    
    def test_generate_work_plan(self):
        """POST /api/work-plan/generate - Generate a work plan"""
        payload = {
            "selected_measures": ["ewi_mineral_wool", "triple_glazing"],
            "building_data": {
                "floor_area": 100,
                "wall_area": 80,
                "window_area": 20,
                "country": "GB"
            },
            "start_date": "2026-04-01"
        }
        response = requests.post(f"{API}/work-plan/generate", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "plan_id" in data
        assert "phases" in data
        assert "building_summary" in data
    
    def test_get_work_plan_checklist(self):
        """GET /api/work-plan/checklist/{measure_type} - Get contractor checklist"""
        response = requests.get(f"{API}/work-plan/checklist/wall_insulation")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestThermalBridgeAPI:
    """Tests for Thermal Bridge Analysis endpoints"""
    
    def test_get_junction_types(self):
        """GET /api/thermal-bridge/junction-types - Get all junction types"""
        response = requests.get(f"{API}/thermal-bridge/junction-types")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 10  # Multiple junction types expected
        # Verify junction type structure
        for jt in data:
            assert "id" in jt
            assert "name" in jt
    
    def test_get_psi_presets(self):
        """GET /api/thermal-bridge/psi-presets - Get psi value presets"""
        response = requests.get(f"{API}/thermal-bridge/psi-presets")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
    
    def test_analyze_single_junction(self):
        """POST /api/thermal-bridge/analyze-junction - Analyze single junction"""
        payload = {
            "junction_type": "wall_floor",
            "insulation_level": "uninsulated",
            "detail_type": "standard",
            "length_m": 10,
            "wall_u_value": 1.5
        }
        response = requests.post(f"{API}/thermal-bridge/analyze-junction", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "junction_type" in data
        assert "psi_value" in data
        assert "heat_loss" in data
        assert "temperature_factor" in data
    
    def test_analyze_building_junctions(self):
        """POST /api/thermal-bridge/analyze-building - Analyze all building junctions"""
        payload = {
            "junctions": [
                {"type": "wall_floor", "length_m": 10, "insulation_level": "uninsulated"},
                {"type": "wall_roof", "length_m": 8, "insulation_level": "standard"}
            ]
        }
        response = requests.post(f"{API}/thermal-bridge/analyze-building", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "junctions" in data
        assert "summary" in data
        assert "total_heat_loss_w" in data["summary"]


class TestRiskAssessmentAPI:
    """Tests for Risk Assessment endpoints"""
    
    def test_get_risk_categories(self):
        """GET /api/risk/categories - Get all risk categories"""
        response = requests.get(f"{API}/risk/categories")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 5  # Multiple risk categories expected
        # Verify category structure
        for cat in data:
            assert "id" in cat
            assert "name" in cat
    
    def test_comprehensive_risk_assessment(self):
        """POST /api/risk/comprehensive-assessment - Run full risk assessment"""
        payload = {
            "wall_u_value": 1.5,
            "roof_u_value": 0.5,
            "window_u_value": 2.8,
            "n50": 10,
            "internal_temp": 20,
            "external_design_temp": 0,
            "internal_rh": 50,
            "ventilation_type": "natural"
        }
        response = requests.post(f"{API}/risk/comprehensive-assessment", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "overall_risk_score" in data["summary"]
        assert "overall_risk_level" in data["summary"]
        assert "assessments" in data


class TestMeasuresLibraryAPI:
    """Tests for Retrofit Measures Library endpoints"""
    
    def test_get_all_measures(self):
        """GET /api/measures/all - Get all retrofit measures"""
        response = requests.get(f"{API}/measures/all")
        assert response.status_code == 200
        data = response.json()
        assert "measures" in data
        assert "total" in data
        assert len(data["measures"]) >= 10  # Multiple measures expected
    
    def test_get_measure_categories(self):
        """GET /api/measures/categories - Get all measure categories"""
        response = requests.get(f"{API}/measures/categories")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 5  # Multiple categories expected
        # Verify category structure
        for cat in data:
            assert "id" in cat
            assert "name" in cat
    
    def test_get_measures_by_category(self):
        """GET /api/measures/category/{category} - Get measures by category"""
        response = requests.get(f"{API}/measures/category/wall_insulation")
        assert response.status_code == 200
        data = response.json()
        assert "category" in data
        assert "measures" in data
        assert data["category"] == "wall_insulation"
    
    def test_recommend_measures(self):
        """POST /api/measures/recommend - Get measure recommendations"""
        payload = {
            "wall_u_value": 1.5,
            "roof_u_value": 0.5,
            "window_u_value": 2.8,
            "n50": 10,
            "wall_type": "cavity",
            "floor_area": 100
        }
        response = requests.post(f"{API}/measures/recommend", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert "summary" in data
        assert len(data["recommendations"]) >= 1


class TestScenarioComparisonAPI:
    """Tests for Scenario Comparison endpoints"""
    
    def test_get_scenario_presets(self):
        """GET /api/scenarios/presets - Get scenario presets"""
        response = requests.get(f"{API}/scenarios/presets")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 4  # At least baseline, basic, standard, deep
        # Verify preset structure
        for preset in data:
            assert "id" in preset
            assert "name" in preset
    
    def test_compare_scenarios(self):
        """POST /api/scenarios/compare - Compare multiple scenarios"""
        payload = {
            "building_data": {
                "floor_area": 100,
                "wall_area": 80,
                "roof_area": 50,
                "window_area": 20,
                "wall_u_value": 1.5,
                "roof_u_value": 0.5,
                "window_u_value": 2.8,
                "n50": 10,
                "heating_degree_days": 2500,
                "energy_price_kwh": 0.12
            },
            "scenarios": ["baseline", "basic", "standard", "deep"]
        }
        response = requests.post(f"{API}/scenarios/compare", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "scenarios" in data
        assert len(data["scenarios"]) == 4
        # Verify scenario structure
        for scenario in data["scenarios"]:
            assert "name" in scenario
            assert "results" in scenario
            assert "epc_rating" in scenario["results"]


class TestAuthenticationAPI:
    """Tests for Authentication endpoints"""
    
    def test_login_success(self):
        """POST /api/auth/login - Login with valid credentials"""
        payload = {
            "email": "test@retrofitiq.com",
            "password": "Test123!"
        }
        response = requests.post(f"{API}/auth/login", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert data["user"]["email"] == "test@retrofitiq.com"
    
    def test_login_invalid_credentials(self):
        """POST /api/auth/login - Login with invalid credentials"""
        payload = {
            "email": "invalid@test.com",
            "password": "wrongpassword"
        }
        response = requests.post(f"{API}/auth/login", json=payload)
        assert response.status_code == 401


class TestNavigationFlow:
    """Tests for navigation flow between pages"""
    
    def test_dashboard_tools_count(self):
        """Verify all 22 tools are accessible via API"""
        # Test key endpoints that correspond to dashboard tools
        endpoints = [
            "/quick-diagnostic/wall-types",  # Quick Diagnostic
            "/wall-assembly/templates",  # Wall Assembly Builder
            "/thermal-bridge/junction-types",  # Thermal Bridge Analysis
            "/risk/categories",  # Risk Assessment
            "/scenarios/presets",  # Scenario Comparison
            "/work-plan/templates",  # Retrofit Work Plan
            "/construction-details/junctions",  # Construction Details
            "/grants/countries",  # Grant Checker
            "/measures/categories",  # Measures Library
            "/marketplace/categories",  # Solutions Marketplace
            "/optimizer/presets",  # Retrofit Optimizer
            "/carbon/materials",  # Embodied Carbon
        ]
        
        for endpoint in endpoints:
            response = requests.get(f"{API}{endpoint}")
            assert response.status_code == 200, f"Endpoint {endpoint} failed with status {response.status_code}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

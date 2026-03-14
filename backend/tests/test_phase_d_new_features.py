"""
Phase D New Features Tests - Work Package Generator, Building Archetypes, 
Retrofit Priority Scoring, and Thermal Defect Mapping

Tests for:
1. Work Package Generator - /api/work-package/* endpoints
2. Building Archetypes - /api/archetypes/* endpoints
3. Retrofit Priority Scoring - /api/retrofit-priority/* endpoints
4. Thermal Defect Mapping - /api/thermal-defects/* endpoints
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestWorkPackageGenerator:
    """Test Work Package Generator API endpoints"""
    
    def test_get_available_measures_returns_15_measures(self):
        """Test GET /api/work-package/available-measures returns 15 measures"""
        response = requests.get(f"{BASE_URL}/api/work-package/available-measures")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "measures" in data, "Response should contain 'measures' key"
        
        measures = data["measures"]
        assert len(measures) == 15, f"Expected 15 measures, got {len(measures)}"
        
        # Verify measure structure
        for measure in measures:
            assert "id" in measure, "Each measure should have 'id'"
            assert "name" in measure, "Each measure should have 'name'"
            assert "unit" in measure, "Each measure should have 'unit'"
            assert "cost_range" in measure, "Each measure should have 'cost_range'"
            assert "skill_level" in measure, "Each measure should have 'skill_level'"
        
        # Verify specific measures exist
        measure_ids = [m["id"] for m in measures]
        assert "external_wall_insulation_eps" in measure_ids
        assert "loft_insulation_mineral_wool" in measure_ids
        assert "mvhr_installation" in measure_ids
        assert "heat_pump_ashp" in measure_ids
        
        print(f"✓ Available measures returned: {len(measures)} measures")
    
    def test_generate_work_package(self):
        """Test POST /api/work-package/generate creates work package"""
        payload = {
            "building_data": {
                "address": "123 Test Street, London",
                "floor_area_m2": 100,
                "wall_area_m2": 150,
                "roof_area_m2": 50,
                "window_count": 8
            },
            "retrofit_measures": [
                {"measure_id": "external_wall_insulation_eps", "area_m2": 150},
                {"measure_id": "loft_insulation_mineral_wool", "area_m2": 50}
            ],
            "project_info": {
                "project_name": "Test Retrofit Project",
                "client_name": "Test Client"
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/work-package/generate",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify response structure
        assert "generated_at" in data, "Should have generated_at timestamp"
        assert "building_summary" in data, "Should have building_summary"
        assert "total_costs" in data, "Should have total_costs"
        assert "assumptions" in data, "Should have assumptions"
        
        print(f"✓ Work package generated successfully")
    
    def test_calculate_materials(self):
        """Test POST /api/work-package/calculate-materials"""
        payload = {
            "measure_type": "external_wall_insulation_eps",
            "area_m2": 100,
            "num_units": 0,
            "wastage_factor": 1.1
        }
        
        response = requests.post(
            f"{BASE_URL}/api/work-package/calculate-materials",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "materials" in data or "measure_type" in data, "Should return material calculations"
        
        print(f"✓ Material quantities calculated")


class TestBuildingArchetypes:
    """Test Building Archetype API endpoints"""
    
    def test_get_archetype_options(self):
        """Test GET /api/archetypes/options returns age bands and wall types"""
        response = requests.get(f"{BASE_URL}/api/archetypes/options")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify structure
        assert "age_bands" in data, "Should have age_bands"
        assert "wall_types" in data, "Should have wall_types"
        assert "glazing_types" in data, "Should have glazing_types"
        assert "building_forms" in data, "Should have building_forms"
        
        # Verify age bands
        age_bands = data["age_bands"]
        assert len(age_bands) >= 10, f"Expected at least 10 age bands, got {len(age_bands)}"
        
        # Verify wall types
        wall_types = data["wall_types"]
        assert len(wall_types) >= 5, f"Expected at least 5 wall types, got {len(wall_types)}"
        
        # Verify each wall type has u_value
        for wall in wall_types:
            assert "id" in wall
            assert "name" in wall
            assert "u_value" in wall
        
        print(f"✓ Archetype options returned: {len(age_bands)} age bands, {len(wall_types)} wall types")
    
    def test_estimate_parameters_1970s_building(self):
        """Test POST /api/archetypes/estimate-parameters for 1970s building"""
        payload = {
            "year_built": 1970,
            "wall_type": "solid_brick_225",
            "building_form": "semi_detached",
            "floor_area_m2": 100,
            "country_code": "GB",
            "num_floors": 2
        }
        
        response = requests.post(
            f"{BASE_URL}/api/archetypes/estimate-parameters",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify response structure
        assert "archetype" in data, "Should have archetype info"
        assert "estimated_u_values" in data, "Should have estimated_u_values"
        assert "estimated_geometry" in data, "Should have estimated_geometry"
        assert "estimated_infiltration" in data, "Should have estimated_infiltration"
        assert "estimated_performance" in data, "Should have estimated_performance"
        assert "confidence" in data, "Should have confidence info"
        
        # Verify U-values are reasonable
        u_values = data["estimated_u_values"]
        assert u_values["wall"] > 0, "Wall U-value should be positive"
        assert u_values["roof"] > 0, "Roof U-value should be positive"
        
        # Verify confidence level
        assert data["confidence"]["level"] == "estimated"
        assert "50-80%" in data["confidence"]["accuracy_range"]
        
        print(f"✓ Building parameters estimated: Wall U={u_values['wall']}, EPC={data['estimated_performance']['estimated_epc']}")
    
    def test_estimate_parameters_modern_building(self):
        """Test estimate for modern building (2020)"""
        payload = {
            "year_built": 2020,
            "wall_type": "cavity_full",
            "building_form": "detached",
            "floor_area_m2": 150,
            "country_code": "GB",
            "num_floors": 2
        }
        
        response = requests.post(
            f"{BASE_URL}/api/archetypes/estimate-parameters",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Modern building should have better U-values
        u_values = data["estimated_u_values"]
        assert u_values["wall"] <= 0.35, f"Modern wall U-value should be <= 0.35, got {u_values['wall']}"
        
        print(f"✓ Modern building estimated: Wall U={u_values['wall']}")
    
    def test_get_climate_data(self):
        """Test POST /api/archetypes/climate-data"""
        payload = {
            "country_code": "GB",
            "city": "London"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/archetypes/climate-data",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "heating_degree_days" in data or "hdd" in data or "climate" in data
        
        print(f"✓ Climate data retrieved for {payload['city']}")


class TestRetrofitPriorityScoring:
    """Test Retrofit Priority Scoring API endpoints"""
    
    def test_rank_measures_returns_all_measures(self):
        """Test POST /api/retrofit-priority/rank-measures ranks all measures"""
        payload = {
            "building_data": {
                "year_built": 1970,
                "wall_u_value": 2.1,
                "roof_u_value": 2.0,
                "floor_area_m2": 100,
                "wall_area_m2": 150,
                "roof_area_m2": 50,
                "window_u_value": 5.0,
                "window_area_m2": 20,
                "heating_system": "gas_boiler",
                "ventilation_type": "natural",
                "airtightness_ach50": 12
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/retrofit-priority/rank-measures",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify structure
        assert "ranked_measures" in data, "Should have ranked_measures"
        assert "summary" in data, "Should have summary"
        assert "recommendations" in data, "Should have recommendations"
        
        # Verify measures are ranked
        measures = data["ranked_measures"]
        assert len(measures) >= 10, f"Expected at least 10 measures, got {len(measures)}"
        
        # Verify ranking order
        for i, measure in enumerate(measures):
            assert measure["rank"] == i + 1, f"Measure at index {i} should have rank {i+1}"
            assert "priority_tier" in measure, "Each measure should have priority_tier"
            assert "scores" in measure, "Each measure should have scores"
            assert "financial_analysis" in measure, "Each measure should have financial_analysis"
        
        print(f"✓ Ranked {len(measures)} measures")
    
    def test_rank_measures_returns_priority_tiers(self):
        """Test that rank-measures returns high/medium/low priority tiers"""
        payload = {
            "building_data": {
                "year_built": 1970,
                "wall_u_value": 2.1,
                "roof_u_value": 2.0,
                "floor_area_m2": 100,
                "wall_area_m2": 150,
                "roof_area_m2": 50,
                "window_u_value": 5.0,
                "window_area_m2": 20,
                "heating_system": "gas_boiler",
                "ventilation_type": "natural",
                "airtightness_ach50": 12
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/retrofit-priority/rank-measures",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Collect all priority tiers
        tiers = set(m["priority_tier"] for m in data["ranked_measures"])
        
        # Should have at least high and medium tiers
        assert "high" in tiers, "Should have high priority measures"
        assert "medium" in tiers or "low" in tiers, "Should have medium or low priority measures"
        
        # Verify summary counts
        summary = data["summary"]
        assert "high_priority_count" in summary
        assert "medium_priority_count" in summary
        assert "low_priority_count" in summary
        
        print(f"✓ Priority tiers: high={summary['high_priority_count']}, medium={summary['medium_priority_count']}, low={summary['low_priority_count']}")
    
    def test_score_single_measure(self):
        """Test POST /api/retrofit-priority/score-measure for single measure"""
        payload = {
            "measure_id": "external_wall_insulation",
            "building_data": {
                "year_built": 1970,
                "wall_u_value": 2.1,
                "floor_area_m2": 100,
                "wall_area_m2": 150
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/retrofit-priority/score-measure",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "scores" in data or "score" in data or "measure_id" in data
        
        print(f"✓ Single measure scored")
    
    def test_get_available_measures_list(self):
        """Test GET /api/retrofit-priority/available-measures"""
        response = requests.get(f"{BASE_URL}/api/retrofit-priority/available-measures")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "measures" in data
        
        print(f"✓ Available measures for priority scoring: {len(data['measures'])} measures")
    
    def test_get_default_weights(self):
        """Test GET /api/retrofit-priority/default-weights"""
        response = requests.get(f"{BASE_URL}/api/retrofit-priority/default-weights")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "weights" in data
        
        weights = data["weights"]
        assert "energy_savings" in weights
        assert "risk_reduction" in weights or "cost_effectiveness" in weights
        
        print(f"✓ Default weights retrieved")


class TestThermalDefectMapping:
    """Test Thermal Defect Mapping API endpoints"""
    
    def test_get_defect_types_returns_6_types(self):
        """Test GET /api/thermal-defects/defect-types returns 6 defect types"""
        response = requests.get(f"{BASE_URL}/api/thermal-defects/defect-types")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "defect_types" in data, "Response should contain 'defect_types' key"
        
        defect_types = data["defect_types"]
        assert len(defect_types) == 6, f"Expected 6 defect types, got {len(defect_types)}"
        
        # Verify defect type structure
        for defect in defect_types:
            assert "type" in defect, "Each defect should have 'type'"
            assert "name" in defect, "Each defect should have 'name'"
            assert "description" in defect, "Each defect should have 'description'"
            assert "typical_patterns" in defect, "Each defect should have 'typical_patterns'"
            assert "common_locations" in defect, "Each defect should have 'common_locations'"
            assert "remediation_options" in defect, "Each defect should have 'remediation_options'"
        
        # Verify specific defect types exist
        defect_type_ids = [d["type"] for d in defect_types]
        assert "thermal_bridge" in defect_type_ids
        assert "insulation_gap" in defect_type_ids
        assert "air_leakage" in defect_type_ids
        assert "moisture_area" in defect_type_ids
        assert "window_seal" in defect_type_ids
        assert "roof_defect" in defect_type_ids
        
        print(f"✓ Defect types returned: {len(defect_types)} types")
    
    def test_analyze_thermal_image_internal_survey(self):
        """Test POST /api/thermal-defects/analyze for internal survey"""
        payload = {
            "min_temp": 8.5,
            "max_temp": 22.3,
            "avg_temp": 15.2,
            "hot_spots": [
                {"x": 100, "y": 50, "temp": 22.3, "area_pixels": 500}
            ],
            "cold_spots": [
                {"x": 200, "y": 150, "temp": 8.5, "area_pixels": 1200}
            ],
            "survey_type": "internal"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/thermal-defects/analyze",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify response structure
        assert "defects_found" in data, "Should have defects_found count"
        assert "defects" in data, "Should have defects list"
        assert "temperature_summary" in data, "Should have temperature_summary"
        assert "overall_assessment" in data, "Should have overall_assessment"
        assert "survey_type" in data, "Should have survey_type"
        
        # Verify temperature summary
        temp_summary = data["temperature_summary"]
        assert temp_summary["min"] == 8.5
        assert temp_summary["max"] == 22.3
        assert temp_summary["average"] == 15.2
        
        # Verify overall assessment structure
        assessment = data["overall_assessment"]
        assert "condition" in assessment
        assert "description" in assessment
        assert "recommended_action" in assessment
        assert "priority" in assessment
        
        print(f"✓ Thermal analysis completed: {data['defects_found']} defects found, condition: {assessment['condition']}")
    
    def test_analyze_thermal_image_external_survey(self):
        """Test thermal analysis for external survey"""
        payload = {
            "min_temp": 5.0,
            "max_temp": 18.5,
            "avg_temp": 10.2,
            "hot_spots": [
                {"x": 150, "y": 100, "temp": 18.5, "area_pixels": 800}
            ],
            "cold_spots": [],
            "survey_type": "external"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/thermal-defects/analyze",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["survey_type"] == "external"
        
        print(f"✓ External survey analysis completed")
    
    def test_analyze_thermal_image_with_significant_defects(self):
        """Test thermal analysis with significant temperature differences"""
        payload = {
            "min_temp": 2.0,
            "max_temp": 25.0,
            "avg_temp": 12.0,
            "hot_spots": [
                {"x": 50, "y": 50, "temp": 25.0, "area_pixels": 2000},
                {"x": 300, "y": 200, "temp": 23.0, "area_pixels": 1500}
            ],
            "cold_spots": [
                {"x": 100, "y": 300, "temp": 2.0, "area_pixels": 3000},
                {"x": 400, "y": 100, "temp": 4.0, "area_pixels": 2500}
            ],
            "survey_type": "internal"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/thermal-defects/analyze",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Large temperature range should indicate issues
        temp_range = data["temperature_summary"]["range"]
        assert temp_range == 23.0, f"Temperature range should be 23.0, got {temp_range}"
        
        print(f"✓ Analysis with significant defects: range={temp_range}°C")


class TestAuthentication:
    """Test authentication for protected endpoints"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test@retrofitiq.com", "password": "Test123!"}
        )
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Authentication failed")
    
    def test_login_with_test_credentials(self):
        """Test login with provided test credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test@retrofitiq.com", "password": "Test123!"}
        )
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "token" in data, "Should return token"
        
        print(f"✓ Login successful")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

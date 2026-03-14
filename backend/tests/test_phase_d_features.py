"""
Phase D Feature Tests - Analysis Mode Selector and Address Autocomplete
Tests for:
1. Analysis Mode Info endpoint
2. Estimate Infiltration endpoint
3. Convert Blower Door endpoint
4. Accuracy Level endpoint
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAnalysisModeEndpoints:
    """Test Analysis Mode API endpoints"""
    
    def test_get_analysis_modes_info(self):
        """Test GET /api/analysis-modes/info returns mode definitions"""
        response = requests.get(f"{BASE_URL}/api/analysis-modes/info")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify structure
        assert "modes" in data, "Response should contain 'modes' key"
        assert "accuracy_levels" in data, "Response should contain 'accuracy_levels' key"
        assert "recommendation" in data, "Response should contain 'recommendation' key"
        
        # Verify modes
        modes = data["modes"]
        assert len(modes) == 2, "Should have 2 analysis modes"
        
        mode_ids = [m["id"] for m in modes]
        assert "estimated" in mode_ids, "Should have 'estimated' mode"
        assert "measurement_based" in mode_ids, "Should have 'measurement_based' mode"
        
        # Verify estimated mode details
        estimated_mode = next(m for m in modes if m["id"] == "estimated")
        assert "accuracy" in estimated_mode, "Estimated mode should have accuracy"
        assert "50-80%" in estimated_mode["accuracy"], "Estimated mode accuracy should be 50-80%"
        assert "data_required" in estimated_mode, "Should have data_required list"
        
        # Verify measurement_based mode details
        measurement_mode = next(m for m in modes if m["id"] == "measurement_based")
        assert "accuracy" in measurement_mode, "Measurement mode should have accuracy"
        assert "75-95%" in measurement_mode["accuracy"], "Measurement mode accuracy should be 75-95%"
        
        print(f"✓ Analysis modes info returned correctly with {len(modes)} modes")
    
    def test_estimate_infiltration_with_year_built(self):
        """Test POST /api/analysis-modes/estimate-infiltration with year_built parameter"""
        payload = {
            "year_built": 1970,
            "building_type": "residential",
            "construction_quality": "typical"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/estimate-infiltration",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify response structure
        assert "estimated_ach50" in data, "Should have estimated_ach50"
        assert "ach_natural" in data, "Should have ach_natural"
        assert "age_category" in data, "Should have age_category"
        assert "base_assumption" in data, "Should have base_assumption"
        assert "adjustments" in data, "Should have adjustments"
        
        # Verify values are reasonable
        assert 5 <= data["estimated_ach50"] <= 15, f"ACH50 should be between 5-15 for 1970 building, got {data['estimated_ach50']}"
        assert data["ach_natural"] > 0, "Natural ACH should be positive"
        
        print(f"✓ Infiltration estimate for 1970 building: ACH50={data['estimated_ach50']}, Natural={data['ach_natural']}")
    
    def test_estimate_infiltration_old_building(self):
        """Test infiltration estimate for pre-1920 building"""
        payload = {
            "year_built": 1900,
            "building_type": "residential",
            "construction_quality": "typical"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/estimate-infiltration",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Old buildings should have higher ACH50
        assert data["estimated_ach50"] >= 15, f"Pre-1920 building should have ACH50 >= 15, got {data['estimated_ach50']}"
        assert data["age_category"] == "pre_1920", f"Age category should be pre_1920, got {data['age_category']}"
        
        print(f"✓ Pre-1920 building infiltration: ACH50={data['estimated_ach50']}")
    
    def test_estimate_infiltration_new_building(self):
        """Test infiltration estimate for modern building"""
        payload = {
            "year_built": 2020,
            "building_type": "residential",
            "construction_quality": "good"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/estimate-infiltration",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # New buildings should have lower ACH50
        assert data["estimated_ach50"] <= 5, f"2020 building should have ACH50 <= 5, got {data['estimated_ach50']}"
        
        print(f"✓ Modern building infiltration: ACH50={data['estimated_ach50']}")
    
    def test_convert_blower_door_ach50(self):
        """Test POST /api/analysis-modes/convert-blower-door converts ACH50 to natural infiltration"""
        payload = {
            "ach50": 10.0,
            "building_height": 5.0,
            "wind_exposure": "normal",
            "shielding": "average"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/convert-blower-door",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify response structure
        assert "ach50_measured" in data, "Should have ach50_measured"
        assert "ach_natural_average" in data, "Should have ach_natural_average"
        assert "ach_natural_winter" in data, "Should have ach_natural_winter"
        assert "ach_natural_summer" in data, "Should have ach_natural_summer"
        assert "n_factor_used" in data, "Should have n_factor_used"
        assert "conversion_method" in data, "Should have conversion_method"
        
        # Verify values
        assert data["ach50_measured"] == 10.0, "ACH50 should match input"
        assert 0.3 <= data["ach_natural_average"] <= 1.0, f"Natural ACH should be between 0.3-1.0, got {data['ach_natural_average']}"
        assert data["ach_natural_winter"] > data["ach_natural_average"], "Winter ACH should be higher than average"
        assert data["ach_natural_summer"] < data["ach_natural_average"], "Summer ACH should be lower than average"
        
        print(f"✓ Blower door conversion: ACH50=10 -> Natural={data['ach_natural_average']}")
    
    def test_convert_blower_door_different_exposures(self):
        """Test blower door conversion with different wind exposures"""
        base_payload = {
            "ach50": 10.0,
            "building_height": 5.0,
            "shielding": "average"
        }
        
        results = {}
        for exposure in ["sheltered", "normal", "exposed"]:
            payload = {**base_payload, "wind_exposure": exposure}
            response = requests.post(
                f"{BASE_URL}/api/analysis-modes/convert-blower-door",
                json=payload
            )
            assert response.status_code == 200
            results[exposure] = response.json()["ach_natural_average"]
        
        # Exposed buildings should have higher natural infiltration
        assert results["exposed"] > results["normal"] > results["sheltered"], \
            f"Exposed > Normal > Sheltered expected, got {results}"
        
        print(f"✓ Wind exposure affects infiltration: Sheltered={results['sheltered']}, Normal={results['normal']}, Exposed={results['exposed']}")
    
    def test_accuracy_level_estimated_mode(self):
        """Test accuracy level determination for estimated mode"""
        payload = {
            "mode": "estimated",
            "has_blower_door": False,
            "has_thermal_imaging": False,
            "has_site_inspection": False,
            "data_completeness": 0.5
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/accuracy-level",
            json=payload
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify structure
        assert "level" in data, "Should have level"
        assert "confidence" in data, "Should have confidence"
        assert "data_sources" in data, "Should have data_sources"
        assert "recommendations" in data, "Should have recommendations"
        
        # Estimated mode with low completeness should be low accuracy
        assert data["level"] == "low", f"Expected 'low' level, got {data['level']}"
        assert "50-65%" in data["confidence"], f"Expected 50-65% confidence, got {data['confidence']}"
        
        print(f"✓ Estimated mode accuracy: {data['level']} ({data['confidence']})")
    
    def test_accuracy_level_measurement_mode_with_blower_door(self):
        """Test accuracy level for measurement mode with blower door data"""
        payload = {
            "mode": "measurement_based",
            "has_blower_door": True,
            "has_thermal_imaging": False,
            "has_site_inspection": False,
            "data_completeness": 0.8
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/accuracy-level",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Measurement mode with partial data should be medium-high
        assert data["level"] == "medium-high", f"Expected 'medium-high' level, got {data['level']}"
        assert "75-85%" in data["confidence"], f"Expected 75-85% confidence, got {data['confidence']}"
        
        print(f"✓ Measurement mode (partial) accuracy: {data['level']} ({data['confidence']})")
    
    def test_accuracy_level_measurement_mode_full_data(self):
        """Test accuracy level for measurement mode with full data"""
        payload = {
            "mode": "measurement_based",
            "has_blower_door": True,
            "has_thermal_imaging": True,
            "has_site_inspection": True,
            "data_completeness": 1.0
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis-modes/accuracy-level",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Full measurement data should be high accuracy
        assert data["level"] == "high", f"Expected 'high' level, got {data['level']}"
        assert "85-95%" in data["confidence"], f"Expected 85-95% confidence, got {data['confidence']}"
        
        print(f"✓ Measurement mode (full) accuracy: {data['level']} ({data['confidence']})")


class TestAuthenticationAndBuildings:
    """Test authentication and building creation with analysis mode"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test@retrofitiq.com", "password": "Test123!"}
        )
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    def test_login_with_test_credentials(self):
        """Test login with provided test credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test@retrofitiq.com", "password": "Test123!"}
        )
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "access_token" in data, "Should return access_token"
        
        print(f"✓ Login successful")
    
    def test_create_building_with_analysis_mode(self, auth_token):
        """Test creating a building with analysis mode field"""
        payload = {
            "name": "TEST_Phase_D_Building",
            "address": "123 Test Street",
            "postcode": "SW1A 1AA",
            "country": "UK",
            "city": "London",
            "country_code": "GB",
            "latitude": 51.5074,
            "longitude": -0.1278,
            "building_type": "residential",
            "year_built": 1970,
            "total_floor_area_m2": 150,
            "heated_volume_m3": 375,
            "wall_area_m2": 200,
            "roof_area_m2": 75,
            "floor_area_m2": 75,
            "wall_layers": [
                {"material": "Brick", "thickness_mm": 100, "thermal_conductivity": 0.77}
            ],
            "windows": [
                {"orientation": "S", "area_m2": 8, "u_value": 2.8, "g_value": 0.6, "frame_type": "Timber"}
            ],
            "airtightness_ach50": None,
            "blower_door_measured": False,
            "has_thermal_imaging": False,
            "has_site_inspection": False,
            "ventilation_type": "natural",
            "ventilation_rate": 0.5,
            "indoor_temp_setpoint": 20,
            "analysis_mode": "estimated"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/buildings",
            json=payload,
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        
        assert response.status_code == 200, f"Building creation failed: {response.text}"
        data = response.json()
        assert "building_id" in data, "Should return building_id"
        
        print(f"✓ Building created with ID: {data['building_id']}")
        
        # Cleanup - delete the test building
        building_id = data["building_id"]
        delete_response = requests.delete(
            f"{BASE_URL}/api/buildings/{building_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        print(f"✓ Test building cleaned up")
    
    def test_create_building_with_measurement_data(self, auth_token):
        """Test creating a building with blower door measurement data"""
        payload = {
            "name": "TEST_Measured_Building",
            "address": "456 Measured Street",
            "postcode": "M1 1AA",
            "country": "UK",
            "city": "Manchester",
            "country_code": "GB",
            "latitude": 53.4808,
            "longitude": -2.2426,
            "building_type": "residential",
            "year_built": 1985,
            "total_floor_area_m2": 120,
            "heated_volume_m3": 300,
            "wall_area_m2": 180,
            "roof_area_m2": 60,
            "floor_area_m2": 60,
            "wall_layers": [
                {"material": "Brick", "thickness_mm": 100, "thermal_conductivity": 0.77}
            ],
            "windows": [
                {"orientation": "S", "area_m2": 6, "u_value": 2.8, "g_value": 0.6, "frame_type": "Timber"}
            ],
            "airtightness_ach50": 8.5,
            "blower_door_measured": True,
            "has_thermal_imaging": True,
            "has_site_inspection": False,
            "ventilation_type": "natural",
            "ventilation_rate": 0.5,
            "indoor_temp_setpoint": 20,
            "analysis_mode": "measurement_based"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/buildings",
            json=payload,
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        
        assert response.status_code == 200, f"Building creation failed: {response.text}"
        data = response.json()
        assert "building_id" in data, "Should return building_id"
        
        print(f"✓ Building with measurement data created with ID: {data['building_id']}")
        
        # Cleanup
        building_id = data["building_id"]
        requests.delete(
            f"{BASE_URL}/api/buildings/{building_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        print(f"✓ Test building cleaned up")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

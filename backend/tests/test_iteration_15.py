"""
Iteration 15 - Testing AI Endpoints and Address Search Fixes
Tests for:
1. POST /api/analysis/diagnosis-summary - AI-generated diagnosis summary
2. POST /api/analysis/retrofit-priority - AI retrofit recommendations
3. POST /api/analysis/thermal-image - Thermal image defect analysis
4. Health check endpoint
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthCheck:
    """Health check endpoint tests"""
    
    def test_health_endpoint(self):
        """Test that health endpoint returns healthy status"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print(f"✅ Health check passed: {data}")


class TestAIDiagnosisSummary:
    """Tests for POST /api/analysis/diagnosis-summary endpoint"""
    
    def test_diagnosis_summary_basic(self):
        """Test diagnosis summary with basic building data"""
        payload = {
            "building_data": {
                "year_built": 1960,
                "wall_type": "solid_brick",
                "u_wall": 1.8,
                "u_roof": 0.5,
                "u_window": 3.0,
                "u_floor": 0.8,
                "total_floor_area_m2": 120,
                "wall_area_m2": 180,
                "window_area_m2": 25,
                "roof_area_m2": 60,
                "floor_area_m2": 60,
                "heated_volume_m3": 300
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/diagnosis-summary",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert data.get("success") == True
        assert "summary" in data
        assert "heat_loss_breakdown" in data
        
        # Verify summary contains expected fields
        summary = data["summary"]
        assert "main_heat_loss_causes" in summary
        assert "key_building_weaknesses" in summary
        assert "combined_interpretation" in summary
        assert "recommended_strategy" in summary
        assert "confidence_statement" in summary
        assert "data_quality" in summary
        
        print(f"✅ Diagnosis summary returned with {len(summary['main_heat_loss_causes'])} heat loss causes")
        print(f"   Recommended strategy: {summary['recommended_strategy'][:100]}...")
    
    def test_diagnosis_summary_with_measured_data(self):
        """Test diagnosis summary with measured data (ACH50, heat flux)"""
        payload = {
            "building_data": {
                "year_built": 1970,
                "wall_type": "cavity_uninsulated",
                "u_wall": 1.5,
                "u_roof": 0.6,
                "u_window": 2.8,
                "u_floor": 0.8,
                "total_floor_area_m2": 100,
                "wall_area_m2": 150,
                "window_area_m2": 20,
                "roof_area_m2": 50,
                "floor_area_m2": 50,
                "heated_volume_m3": 250
            },
            "measured_data": {
                "ach50": 12,
                "heat_flux_u_value": 1.9
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/diagnosis-summary",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        
        # Verify heat loss breakdown
        breakdown = data.get("heat_loss_breakdown", {})
        assert "walls_percent" in breakdown
        assert "windows_percent" in breakdown
        assert "roof_percent" in breakdown
        assert "floor_percent" in breakdown
        assert "infiltration_percent" in breakdown
        assert "thermal_bridges_percent" in breakdown
        assert "total_heat_loss_w" in breakdown
        
        # Verify percentages sum to approximately 100%
        total_percent = (
            breakdown["walls_percent"] +
            breakdown["windows_percent"] +
            breakdown["roof_percent"] +
            breakdown["floor_percent"] +
            breakdown["infiltration_percent"] +
            breakdown["thermal_bridges_percent"]
        )
        assert 99 <= total_percent <= 101, f"Percentages should sum to ~100%, got {total_percent}"
        
        print(f"✅ Diagnosis with measured data: Total heat loss = {breakdown['total_heat_loss_w']}W")
        print(f"   Walls: {breakdown['walls_percent']}%, Infiltration: {breakdown['infiltration_percent']}%")


class TestAIRetrofitPriority:
    """Tests for POST /api/analysis/retrofit-priority endpoint"""
    
    def test_retrofit_priority_basic(self):
        """Test retrofit priority recommendations"""
        payload = {
            "building_data": {
                "year_built": 1960,
                "wall_type": "solid_brick",
                "u_wall": 1.8,
                "u_roof": 0.5,
                "u_window": 3.0,
                "u_floor": 0.8,
                "total_floor_area_m2": 120,
                "wall_area_m2": 180,
                "window_area_m2": 25,
                "roof_area_m2": 60,
                "floor_area_m2": 60,
                "heated_volume_m3": 300
            },
            "measured_data": {
                "ach50": 12,
                "heat_flux_u_value": 1.9
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/retrofit-priority",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("success") == True
        assert "recommendations" in data
        assert "count" in data
        
        recommendations = data["recommendations"]
        assert len(recommendations) > 0, "Should return at least one recommendation"
        
        # Verify recommendation structure
        first_rec = recommendations[0]
        assert "priority" in first_rec
        assert "level" in first_rec
        assert "measure" in first_rec
        assert "description" in first_rec
        assert "expected_energy_impact" in first_rec
        assert "estimated_cost_range" in first_rec
        assert "payback_years" in first_rec
        assert "explanation" in first_rec
        
        # Verify priority levels are valid
        valid_levels = ["critical", "high", "medium", "low"]
        for rec in recommendations:
            assert rec["level"] in valid_levels, f"Invalid priority level: {rec['level']}"
        
        print(f"✅ Retrofit priority returned {len(recommendations)} recommendations")
        for rec in recommendations[:3]:
            print(f"   {rec['priority']}. [{rec['level'].upper()}] {rec['measure']}")
    
    def test_retrofit_priority_high_airtightness(self):
        """Test that high ACH50 triggers airtightness recommendation"""
        payload = {
            "building_data": {
                "year_built": 1950,
                "wall_type": "solid_brick",
                "u_wall": 2.0,
                "u_roof": 0.8,
                "u_window": 4.0,
                "u_floor": 1.0,
                "total_floor_area_m2": 100,
                "wall_area_m2": 160,
                "window_area_m2": 20,
                "roof_area_m2": 50,
                "floor_area_m2": 50,
                "heated_volume_m3": 250
            },
            "measured_data": {
                "ach50": 18  # Very high air leakage
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/retrofit-priority",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        recommendations = data.get("recommendations", [])
        
        # Check that airtightness is recommended
        airtightness_rec = next(
            (r for r in recommendations if "airtightness" in r["measure"].lower()),
            None
        )
        assert airtightness_rec is not None, "Should recommend airtightness improvement for high ACH50"
        assert airtightness_rec["level"] in ["critical", "high"], "Airtightness should be high priority"
        
        print(f"✅ High ACH50 correctly triggers airtightness recommendation")
        print(f"   Level: {airtightness_rec['level']}, Impact: {airtightness_rec['expected_energy_impact']}")


class TestAIThermalImage:
    """Tests for POST /api/analysis/thermal-image endpoint"""
    
    def test_thermal_image_requires_image(self):
        """Test that thermal image endpoint requires image_base64 field"""
        payload = {
            "building_context": {
                "year_built": 1960,
                "wall_type": "solid_brick",
                "u_wall": 1.8,
                "ach50": 12
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/thermal-image",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        # Should return 422 (validation error) because image_base64 is required
        assert response.status_code == 422
        data = response.json()
        
        # Verify error mentions missing field
        assert "detail" in data
        error_detail = str(data["detail"])
        assert "image_base64" in error_detail.lower() or "missing" in error_detail.lower()
        
        print(f"✅ Thermal image endpoint correctly requires image_base64 field")
    
    def test_thermal_image_with_placeholder(self):
        """Test thermal image endpoint with placeholder image data"""
        # Small valid base64 encoded 1x1 pixel PNG
        placeholder_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        payload = {
            "image_base64": placeholder_image,
            "building_context": {
                "year_built": 1960,
                "wall_type": "solid_brick",
                "u_wall": 1.8,
                "ach50": 12
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analysis/thermal-image",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("success") == True
        assert "defects" in data
        
        # Defects should be a list
        defects = data["defects"]
        assert isinstance(defects, list)
        
        print(f"✅ Thermal image analysis returned {len(defects)} defects")
        if defects:
            for defect in defects[:2]:
                print(f"   - {defect.get('defect_type', 'unknown')}: {defect.get('description', '')[:50]}...")


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_login_with_test_credentials(self):
        """Test login with test account"""
        payload = {
            "email": "test@retrofitiq.com",
            "password": "Test123!"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "token" in data
        assert "user" in data
        assert data["user"]["email"] == "test@retrofitiq.com"
        
        print(f"✅ Login successful for test@retrofitiq.com")
        return data["token"]
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        payload = {
            "email": "invalid@test.com",
            "password": "wrongpassword"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 401
        print(f"✅ Invalid credentials correctly rejected")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

"""
Test Phase 4 Features for RetrofitIQ
- Thermal Analysis API (numpy serialization fix)
- Global Location API (204 countries, Arges/Romania mapping)
- On-Site Survey API
- Client Report Generator API
"""

import pytest
import requests
import os
import base64
from PIL import Image
import io

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://building-retrofit-1.preview.emergentagent.com')

# Test credentials
TEST_EMAIL = "test@retrofitiq.com"
TEST_PASSWORD = "Test123!"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    if response.status_code == 200:
        return response.json().get("token")
    pytest.skip("Authentication failed - skipping authenticated tests")


@pytest.fixture(scope="module")
def test_building_id(auth_token):
    """Create a test building for testing"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create a test building
    building_data = {
        "name": "Test Building Phase4",
        "country": "Romania",
        "city": "Bucharest",
        "building_type": "residential",
        "year_built": 1980,
        "total_floor_area_m2": 150,
        "heated_volume_m3": 375,
        "wall_area_m2": 200,
        "roof_area_m2": 75,
        "floor_area_m2": 75,
        "wall_layers": [
            {"material": "Brick", "thickness_mm": 250, "thermal_conductivity": 0.77}
        ],
        "windows": [
            {"orientation": "S", "area_m2": 10, "u_value": 2.8, "g_value": 0.6, "frame_type": "wood"}
        ],
        "airtightness_ach50": 8,
        "indoor_temp_setpoint": 20,
        "ventilation_type": "natural",
        "ventilation_rate": 0.5
    }
    
    response = requests.post(f"{BASE_URL}/api/buildings", json=building_data, headers=headers)
    if response.status_code == 200:
        return response.json().get("building_id")
    pytest.skip("Failed to create test building")


class TestGlobalLocationAPI:
    """Test Global Location API - 204 countries and geocoding"""
    
    def test_countries_list_returns_204_countries(self):
        """Test that /api/global/countries returns 204 countries"""
        response = requests.get(f"{BASE_URL}/api/global/countries")
        assert response.status_code == 200
        
        data = response.json()
        assert "countries" in data
        assert "total" in data
        assert data["total"] == 204, f"Expected 204 countries, got {data['total']}"
        print(f"SUCCESS: Global countries API returns {data['total']} countries")
    
    def test_arges_maps_to_romania(self):
        """Test that Arges correctly maps to Romania (not UK)"""
        response = requests.get(f"{BASE_URL}/api/global/location/Romania/Arges")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "success"
        
        # Check that location is in Romania
        location = data.get("location", {})
        assert location.get("country") == "Romania", f"Expected Romania, got {location.get('country')}"
        
        # Check that region is Arges
        assert "Arges" in str(location.get("region", "")), f"Expected Arges region, got {location.get('region')}"
        
        # Check coordinates are in Romania (roughly 44-48°N, 22-30°E)
        coords = location.get("coordinates", {})
        lat = coords.get("latitude", 0)
        lon = coords.get("longitude", 0)
        assert 43 < lat < 49, f"Latitude {lat} not in Romania range"
        assert 20 < lon < 31, f"Longitude {lon} not in Romania range"
        
        print(f"SUCCESS: Arges correctly maps to Romania at {lat}, {lon}")
    
    def test_global_location_returns_climate_data(self):
        """Test that global location returns climate data"""
        response = requests.get(f"{BASE_URL}/api/global/location/Romania/Bucharest")
        assert response.status_code == 200
        
        data = response.json()
        assert "climate" in data
        
        climate = data["climate"]
        assert "heating_degree_days" in climate
        assert "cooling_degree_days" in climate
        assert "average_temperature" in climate
        
        print(f"SUCCESS: Climate data returned - HDD: {climate['heating_degree_days']}")
    
    def test_global_location_returns_cost_factors(self):
        """Test that global location returns cost factors"""
        response = requests.get(f"{BASE_URL}/api/global/location/Romania/Bucharest")
        assert response.status_code == 200
        
        data = response.json()
        assert "cost_factors" in data
        
        cost = data["cost_factors"]
        assert cost["region"] == "eastern_europe"
        assert "labor_factor" in cost
        assert "material_factor" in cost
        
        print(f"SUCCESS: Cost factors returned - Region: {cost['region']}")


class TestThermalAnalysisAPI:
    """Test Thermal Analysis API - numpy serialization fix"""
    
    def create_test_thermal_image(self):
        """Create a simple test thermal image"""
        img = Image.new('RGB', (100, 100))
        for x in range(100):
            for y in range(100):
                r = int(255 * x / 100)
                b = int(255 * (100 - x) / 100)
                img.putpixel((x, y), (r, 0, b))
        
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer
    
    def test_thermal_analysis_returns_success(self, auth_token, test_building_id):
        """Test that thermal analysis API returns success (was failing with numpy serialization)"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Create test image
        img_buffer = self.create_test_thermal_image()
        
        # Upload and analyze
        files = {"file": ("test_thermal.png", img_buffer, "image/png")}
        response = requests.post(
            f"{BASE_URL}/api/buildings/{test_building_id}/upload?file_type=thermal_image",
            headers=headers,
            files=files
        )
        
        assert response.status_code == 200, f"Upload failed: {response.text}"
        
        data = response.json()
        assert "thermal_analysis" in data
        
        analysis = data["thermal_analysis"]
        assert analysis["status"] == "success", f"Analysis failed: {analysis}"
        
        # Verify all fields are JSON serializable (no numpy types)
        assert isinstance(analysis["performance_score"], (int, float))
        assert isinstance(analysis["image_dimensions"]["width"], int)
        assert isinstance(analysis["image_dimensions"]["height"], int)
        
        temp_analysis = analysis["temperature_analysis"]
        assert isinstance(temp_analysis["average_temperature_index"], (int, float))
        assert isinstance(temp_analysis["cold_area_percentage"], (int, float))
        
        summary = analysis["summary"]
        assert isinstance(summary["total_defects"], int)
        assert isinstance(summary["requires_attention"], bool)
        
        print(f"SUCCESS: Thermal analysis returned with score {analysis['performance_score']}")
    
    def test_thermal_analysis_returns_recommendations(self, auth_token, test_building_id):
        """Test that thermal analysis returns recommendations"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Create test image
        img_buffer = self.create_test_thermal_image()
        
        # Upload and analyze
        files = {"file": ("test_thermal2.png", img_buffer, "image/png")}
        response = requests.post(
            f"{BASE_URL}/api/buildings/{test_building_id}/upload?file_type=thermal_image",
            headers=headers,
            files=files
        )
        
        assert response.status_code == 200
        
        data = response.json()
        analysis = data["thermal_analysis"]
        
        assert "recommendations" in analysis
        assert isinstance(analysis["recommendations"], list)
        assert len(analysis["recommendations"]) > 0
        
        print(f"SUCCESS: Thermal analysis returned {len(analysis['recommendations'])} recommendations")


class TestOnSiteSurveyAPI:
    """Test On-Site Survey API"""
    
    def test_survey_templates_endpoint(self):
        """Test that survey templates endpoint works"""
        response = requests.get(f"{BASE_URL}/api/survey/templates")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Check template structure
        template = data[0]
        assert "id" in template
        assert "name" in template
        
        print(f"SUCCESS: Survey templates returned {len(data)} templates")
    
    def test_defect_categories_endpoint(self):
        """Test that defect categories endpoint works"""
        response = requests.get(f"{BASE_URL}/api/survey/defect-categories")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Check category structure
        category = data[0]
        assert "id" in category
        assert "name" in category
        assert "severity_options" in category
        
        # Check for expected categories
        category_ids = [c["id"] for c in data]
        assert "thermal_bridge" in category_ids
        assert "insulation_defect" in category_ids
        assert "air_leakage" in category_ids
        assert "moisture" in category_ids
        
        print(f"SUCCESS: Defect categories returned {len(data)} categories")
    
    def test_create_survey(self):
        """Test creating a new survey"""
        response = requests.post(f"{BASE_URL}/api/survey/create", json={
            "project_name": "Test Survey API",
            "template_id": "residential_house",
            "country": "Romania",
            "city": "Bucharest"
        })
        
        assert response.status_code == 200
        
        data = response.json()
        assert "survey_id" in data
        assert data["project_name"] == "Test Survey API"
        
        print(f"SUCCESS: Survey created with ID {data['survey_id']}")


class TestClientReportAPI:
    """Test Client Report Generator API"""
    
    def test_pdf_report_generation(self, auth_token, test_building_id):
        """Test that PDF report can be generated"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(
            f"{BASE_URL}/api/buildings/{test_building_id}/report/pdf",
            headers=headers
        )
        
        assert response.status_code == 200
        assert response.headers.get("content-type") == "application/pdf"
        
        # Check that we got actual PDF content
        content = response.content
        assert len(content) > 0
        assert content[:4] == b'%PDF', "Response is not a valid PDF"
        
        print(f"SUCCESS: PDF report generated, size: {len(content)} bytes")
    
    def test_report_json_endpoint(self, auth_token, test_building_id):
        """Test that JSON report endpoint works"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(
            f"{BASE_URL}/api/buildings/{test_building_id}/report?report_type=technical",
            headers=headers
        )
        
        assert response.status_code == 200
        
        data = response.json()
        assert "title" in data
        assert "building_summary" in data
        assert "thermal_analysis" in data
        assert "energy_performance" in data
        
        print(f"SUCCESS: JSON report generated with title: {data['title']}")


class TestDashboardNavigation:
    """Test that dashboard has navigation to new pages"""
    
    def test_buildings_list(self, auth_token):
        """Test that buildings list endpoint works"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/buildings", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        
        print(f"SUCCESS: Buildings list returned {len(data)} buildings")


# Cleanup fixture
@pytest.fixture(scope="module", autouse=True)
def cleanup(auth_token, test_building_id):
    """Cleanup test data after tests"""
    yield
    
    # Delete test building
    if test_building_id and auth_token:
        headers = {"Authorization": f"Bearer {auth_token}"}
        requests.delete(f"{BASE_URL}/api/buildings/{test_building_id}", headers=headers)
        print(f"Cleaned up test building: {test_building_id}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

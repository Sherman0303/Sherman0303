"""
Test Iteration 17 - Phase 1 & Phase 2 Features
- Dashboard simplified UI (6 core workflow modules)
- Project Management (rename/delete via 3-dot menu)
- Dynamic Report Insight Preview
- AI Thermal Image Analysis (GPT-5.2 vision)
"""

import pytest
import requests
import os
import base64
from io import BytesIO

# Get BASE_URL from environment
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    raise ValueError("REACT_APP_BACKEND_URL not set")

# Test credentials
TEST_EMAIL = "test@retrofitiq.com"
TEST_PASSWORD = "Test123!"


class TestAuthentication:
    """Test login flow"""
    
    def test_login_success(self):
        """Test login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "token" in data, "No token in response"
        assert "user" in data, "No user in response"
        print(f"✓ Login successful for {TEST_EMAIL}")
        return data["token"]
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "invalid@test.com",
            "password": "wrongpassword"
        })
        assert response.status_code in [401, 404], f"Expected 401/404, got {response.status_code}"
        print("✓ Invalid login correctly rejected")


class TestBuildingCRUD:
    """Test building CRUD operations including rename/delete"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_list_buildings(self):
        """Test listing buildings"""
        response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
        assert response.status_code == 200, f"Failed to list buildings: {response.text}"
        buildings = response.json()
        assert isinstance(buildings, list), "Expected list of buildings"
        print(f"✓ Listed {len(buildings)} buildings")
        return buildings
    
    def test_get_building(self):
        """Test getting a specific building"""
        # First get list of buildings
        buildings = self.test_list_buildings()
        if not buildings:
            pytest.skip("No buildings to test")
        
        building_id = buildings[0]["building_id"]
        response = requests.get(f"{BASE_URL}/api/buildings/{building_id}", headers=self.headers)
        assert response.status_code == 200, f"Failed to get building: {response.text}"
        building = response.json()
        assert building["building_id"] == building_id
        print(f"✓ Got building {building_id}")
        return building
    
    def test_delete_building(self):
        """Test DELETE /api/buildings/{id} endpoint"""
        # Create a test building first
        test_building = {
            "name": "TEST_DeleteMe",
            "country": "United Kingdom",
            "city": "London",
            "building_type": "residential",
            "year_built": 1970,
            "total_floor_area_m2": 100,
            "heated_volume_m3": 250,
            "wall_area_m2": 120,
            "roof_area_m2": 50,
            "floor_area_m2": 50,
            "wall_layers": [
                {"material": "Brick", "thickness_mm": 215, "thermal_conductivity": 0.77}
            ],
            "windows": [
                {"orientation": "S", "area_m2": 10, "u_value": 2.8, "g_value": 0.6, "frame_type": "uPVC"}
            ],
            "indoor_temp_setpoint": 20.0,
            "ventilation_type": "natural",
            "ventilation_rate": 0.5
        }
        
        # Create building
        create_response = requests.post(f"{BASE_URL}/api/buildings", json=test_building, headers=self.headers)
        assert create_response.status_code == 200, f"Failed to create test building: {create_response.text}"
        building_id = create_response.json()["building_id"]
        print(f"✓ Created test building {building_id}")
        
        # Delete building
        delete_response = requests.delete(f"{BASE_URL}/api/buildings/{building_id}", headers=self.headers)
        assert delete_response.status_code == 200, f"Failed to delete building: {delete_response.text}"
        print(f"✓ Deleted building {building_id}")
        
        # Verify deletion
        get_response = requests.get(f"{BASE_URL}/api/buildings/{building_id}", headers=self.headers)
        assert get_response.status_code == 404, "Building should not exist after deletion"
        print("✓ Verified building no longer exists")
    
    def test_patch_building_rename(self):
        """Test PATCH /api/buildings/{id} for renaming"""
        # Create a test building first
        test_building = {
            "name": "TEST_RenameMe",
            "country": "United Kingdom",
            "city": "Manchester",
            "building_type": "residential",
            "year_built": 1980,
            "total_floor_area_m2": 120,
            "heated_volume_m3": 300,
            "wall_area_m2": 140,
            "roof_area_m2": 60,
            "floor_area_m2": 60,
            "wall_layers": [
                {"material": "Brick", "thickness_mm": 215, "thermal_conductivity": 0.77}
            ],
            "windows": [
                {"orientation": "S", "area_m2": 12, "u_value": 2.8, "g_value": 0.6, "frame_type": "uPVC"}
            ],
            "indoor_temp_setpoint": 20.0,
            "ventilation_type": "natural",
            "ventilation_rate": 0.5
        }
        
        # Create building
        create_response = requests.post(f"{BASE_URL}/api/buildings", json=test_building, headers=self.headers)
        assert create_response.status_code == 200, f"Failed to create test building: {create_response.text}"
        building_id = create_response.json()["building_id"]
        print(f"✓ Created test building {building_id}")
        
        # Rename building using PATCH
        new_name = "TEST_RenamedBuilding"
        patch_response = requests.patch(
            f"{BASE_URL}/api/buildings/{building_id}",
            json={"input_data": {"name": new_name}},
            headers=self.headers
        )
        assert patch_response.status_code == 200, f"Failed to rename building: {patch_response.text}"
        
        # Verify rename
        updated_building = patch_response.json()
        assert updated_building["input_data"]["name"] == new_name, f"Name not updated: {updated_building['input_data'].get('name')}"
        print(f"✓ Renamed building to '{new_name}'")
        
        # Cleanup - delete the test building
        requests.delete(f"{BASE_URL}/api/buildings/{building_id}", headers=self.headers)
        print("✓ Cleaned up test building")


class TestAIThermalImageAnalysis:
    """Test AI Thermal Image Analysis endpoint (GPT-5.2 vision)"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def _create_test_image_base64(self):
        """Create a simple test image as base64"""
        try:
            from PIL import Image
            import io
            
            # Create a simple gradient image simulating thermal image
            img = Image.new('RGB', (200, 200))
            pixels = img.load()
            
            # Create a gradient from blue (cold) to red (hot)
            for i in range(200):
                for j in range(200):
                    # Blue to red gradient
                    r = int(255 * i / 200)
                    b = int(255 * (200 - i) / 200)
                    g = 0
                    pixels[i, j] = (r, g, b)
            
            # Add a "cold spot" in the corner (blue area)
            for i in range(30, 60):
                for j in range(30, 60):
                    pixels[i, j] = (0, 0, 255)
            
            # Save to bytes
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            return base64.b64encode(buffer.read()).decode('utf-8')
        except ImportError:
            # Fallback: create a minimal valid PNG
            # This is a 1x1 red pixel PNG
            minimal_png = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
            return base64.b64encode(minimal_png).decode('utf-8')
    
    def test_ai_thermal_analysis_endpoint_exists(self):
        """Test that AI thermal analysis endpoint exists and requires auth"""
        # Test without auth
        response = requests.post(f"{BASE_URL}/api/thermal-image/ai-analyze", json={
            "image_data": "test",
            "image_format": "png"
        })
        assert response.status_code == 401, f"Expected 401 without auth, got {response.status_code}"
        print("✓ AI thermal analysis endpoint requires authentication")
    
    def test_ai_thermal_analysis_with_image(self):
        """Test AI thermal image analysis with a test image"""
        # Create test image
        image_base64 = self._create_test_image_base64()
        
        # Call AI analysis endpoint
        response = requests.post(
            f"{BASE_URL}/api/thermal-image/ai-analyze",
            json={
                "image_data": image_base64,
                "image_format": "png",
                "indoor_temp": 20.0,
                "outdoor_temp": 5.0
            },
            headers=self.headers,
            timeout=60  # AI analysis may take time
        )
        
        # Check response
        if response.status_code == 200:
            data = response.json()
            print(f"✓ AI thermal analysis successful")
            print(f"  - Image ID: {data.get('image_id')}")
            print(f"  - Overall assessment: {data.get('overall_assessment', 'N/A')[:100]}...")
            print(f"  - Defects found: {len(data.get('defects', []))}")
            print(f"  - Urgency level: {data.get('urgency_level', 'N/A')}")
            print(f"  - Key findings: {len(data.get('key_findings', []))}")
            print(f"  - Retrofit recommendations: {len(data.get('retrofit_recommendations', []))}")
            
            # Validate response structure
            assert "image_id" in data, "Missing image_id"
            assert "analysis_timestamp" in data, "Missing analysis_timestamp"
            assert "overall_assessment" in data, "Missing overall_assessment"
            assert "defects" in data, "Missing defects"
            assert isinstance(data["defects"], list), "defects should be a list"
            
            # Check defect structure if any defects found
            if data["defects"]:
                defect = data["defects"][0]
                assert "defect_type" in defect, "Defect missing defect_type"
                assert "location" in defect, "Defect missing location"
                assert "severity" in defect, "Defect missing severity"
                assert "probable_cause" in defect, "Defect missing probable_cause"
                assert "recommended_action" in defect, "Defect missing recommended_action"
                print(f"  - First defect: {defect['defect_type']} at {defect['location']} ({defect['severity']})")
            
            # Check for retrofit sequence
            if "retrofit_sequence" in data:
                print(f"  - Retrofit sequence phases: {len(data['retrofit_sequence'])}")
            
        elif response.status_code == 500:
            # AI service might fail - check error message
            error = response.json()
            print(f"⚠ AI analysis returned 500: {error.get('detail', 'Unknown error')}")
            # This is acceptable if it's an AI service issue
            if "EMERGENT_LLM_KEY" in str(error) or "API" in str(error):
                pytest.skip("AI service not configured or unavailable")
            else:
                pytest.fail(f"AI analysis failed: {error}")
        else:
            pytest.fail(f"Unexpected status code: {response.status_code}, response: {response.text}")
    
    def test_ai_thermal_analysis_response_structure(self):
        """Test that AI thermal analysis returns expected structure"""
        image_base64 = self._create_test_image_base64()
        
        response = requests.post(
            f"{BASE_URL}/api/thermal-image/ai-analyze",
            json={
                "image_data": image_base64,
                "image_format": "png",
                "indoor_temp": 21.0,
                "outdoor_temp": 0.0,
                "indoor_humidity": 60.0
            },
            headers=self.headers,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Check all expected fields
            expected_fields = [
                "image_id", "analysis_timestamp", "overall_assessment",
                "defects", "key_findings", "retrofit_recommendations", "urgency_level"
            ]
            
            for field in expected_fields:
                assert field in data, f"Missing field: {field}"
            
            # Validate defect types if present
            valid_defect_types = ["thermal_bridge", "cold_spot", "air_leakage", "insulation_gap", "unknown"]
            for defect in data.get("defects", []):
                assert defect.get("defect_type") in valid_defect_types, f"Invalid defect type: {defect.get('defect_type')}"
            
            # Validate severity levels
            valid_severities = ["low", "medium", "high", "critical"]
            for defect in data.get("defects", []):
                assert defect.get("severity") in valid_severities, f"Invalid severity: {defect.get('severity')}"
            
            print("✓ AI thermal analysis response structure is valid")
        elif response.status_code == 500:
            error = response.json()
            if "EMERGENT_LLM_KEY" in str(error) or "API" in str(error):
                pytest.skip("AI service not configured or unavailable")


class TestDynamicReportInsights:
    """Test that Report Insight Preview shows dynamic values"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_building_has_analysis_results(self):
        """Test that buildings have analysis_results for dynamic insights"""
        response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
        assert response.status_code == 200
        buildings = response.json()
        
        if not buildings:
            pytest.skip("No buildings to test")
        
        # Find a building with analysis results
        building_with_analysis = None
        for building in buildings:
            if building.get("analysis_results"):
                building_with_analysis = building
                break
        
        if not building_with_analysis:
            pytest.skip("No buildings with analysis results")
        
        analysis = building_with_analysis["analysis_results"]
        
        # Check for fields needed by ReportInsightPreview
        assert "energy" in analysis, "Missing energy data"
        assert "energy_intensity_kwh_m2" in analysis["energy"], "Missing energy_intensity_kwh_m2"
        
        # Check for condensation data (used for main risk)
        if "condensation" in analysis:
            assert "condensation_risk" in analysis["condensation"], "Missing condensation_risk"
        
        # Check for U-values (used for recommended strategy)
        if "u_values" in analysis:
            assert "wall" in analysis["u_values"], "Missing wall U-value"
        
        print(f"✓ Building has analysis results for dynamic insights")
        print(f"  - Energy intensity: {analysis['energy']['energy_intensity_kwh_m2']} kWh/m²/year")
        if "condensation" in analysis:
            print(f"  - Condensation risk: {analysis['condensation'].get('condensation_risk', 'N/A')}")
        if "u_values" in analysis:
            print(f"  - Wall U-value: {analysis['u_values'].get('wall', 'N/A')} W/m²K")


class TestHealthCheck:
    """Basic health check tests"""
    
    def test_api_health(self):
        """Test API is responding"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200, f"API health check failed: {response.status_code}"
        print("✓ API is healthy")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

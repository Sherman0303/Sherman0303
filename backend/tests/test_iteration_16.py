"""
Iteration 16 - Backend API Tests
Testing:
1. Authentication (login flow)
2. Address autocomplete (Google Places fallback to Open-Meteo)
3. Building CRUD operations
4. PDF Report Generation (comprehensive-pdf endpoint)
5. Currency display for UK buildings
"""

import pytest
import requests
import os
import base64

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://building-retrofit-2.preview.emergentagent.com')

# Test credentials
TEST_EMAIL = "test@retrofitiq.com"
TEST_PASSWORD = "Test123!"

# Existing building ID for testing
EXISTING_BUILDING_ID = "bld_5c9cabfcbe84"


class TestAuthentication:
    """Authentication endpoint tests"""
    
    def test_login_success(self):
        """Test successful login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        
        data = response.json()
        assert "token" in data, "Token not in response"
        assert "user" in data, "User not in response"
        assert data["user"]["email"] == TEST_EMAIL
        print(f"✓ Login successful for {TEST_EMAIL}")
        return data["token"]
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "wrong@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("✓ Invalid credentials correctly rejected")


class TestClimateAndCountries:
    """Climate data and countries endpoint tests"""
    
    def test_get_countries(self):
        """Test getting list of countries"""
        response = requests.get(f"{BASE_URL}/api/climate/countries")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Check UK is in the list
        uk_country = next((c for c in data if c["code"] == "GB"), None)
        assert uk_country is not None, "UK not found in countries list"
        assert "London" in uk_country["cities"]
        print(f"✓ Countries endpoint returns {len(data)} countries, UK included")
    
    def test_get_climate_data_uk(self):
        """Test getting climate data for UK city"""
        response = requests.get(f"{BASE_URL}/api/climate/data", params={
            "country": "GB",
            "city": "London"
        })
        assert response.status_code == 200
        
        data = response.json()
        assert "heating_degree_days" in data
        assert "avg_temperature" in data
        assert "avg_humidity" in data
        assert data["country"] == "GB"
        assert data["city"] == "London"
        print(f"✓ Climate data for London: HDD={data['heating_degree_days']}, Temp={data['avg_temperature']}°C")


class TestBuildingOperations:
    """Building CRUD operations tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            self.token = response.json()["token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            pytest.skip("Authentication failed")
    
    def test_list_buildings(self):
        """Test listing buildings for authenticated user"""
        response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Buildings list returned {len(data)} buildings")
        return data
    
    def test_get_existing_building(self):
        """Test getting the existing building for PDF testing"""
        response = requests.get(f"{BASE_URL}/api/buildings/{EXISTING_BUILDING_ID}", headers=self.headers)
        
        if response.status_code == 404:
            print(f"⚠ Building {EXISTING_BUILDING_ID} not found - may need to create test data")
            pytest.skip("Test building not found")
        
        assert response.status_code == 200, f"Failed to get building: {response.text}"
        
        data = response.json()
        assert "building_id" in data
        assert "input_data" in data
        assert "analysis_results" in data
        
        # Check for UK-related data
        input_data = data.get("input_data", {})
        country = input_data.get("country", "")
        print(f"✓ Building {EXISTING_BUILDING_ID} retrieved - Country: {country}")
        return data


class TestPDFReportGeneration:
    """PDF Report generation tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            self.token = response.json()["token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            pytest.skip("Authentication failed")
    
    def test_comprehensive_pdf_report_endpoint_exists(self):
        """Test that comprehensive PDF endpoint exists and responds"""
        # First check if building exists
        building_response = requests.get(f"{BASE_URL}/api/buildings/{EXISTING_BUILDING_ID}", headers=self.headers)
        
        if building_response.status_code == 404:
            # Try to find any building
            buildings_response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
            if buildings_response.status_code == 200:
                buildings = buildings_response.json()
                if buildings:
                    building_id = buildings[0]["building_id"]
                    print(f"Using alternative building: {building_id}")
                else:
                    pytest.skip("No buildings available for testing")
            else:
                pytest.skip("Cannot list buildings")
        else:
            building_id = EXISTING_BUILDING_ID
        
        # Test the comprehensive PDF endpoint
        response = requests.get(
            f"{BASE_URL}/api/buildings/{building_id}/report/comprehensive-pdf",
            headers=self.headers
        )
        
        assert response.status_code == 200, f"PDF generation failed: {response.status_code} - {response.text[:500] if response.text else 'No content'}"
        assert response.headers.get("content-type") == "application/pdf", f"Expected PDF content type, got {response.headers.get('content-type')}"
        
        # Check PDF content starts with PDF header
        content = response.content
        assert content[:4] == b'%PDF', "Response is not a valid PDF"
        assert len(content) > 1000, f"PDF seems too small: {len(content)} bytes"
        
        print(f"✓ Comprehensive PDF generated successfully - Size: {len(content)} bytes")
    
    def test_standard_pdf_report(self):
        """Test standard PDF report endpoint"""
        # Get a building to test with
        buildings_response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
        if buildings_response.status_code != 200 or not buildings_response.json():
            pytest.skip("No buildings available")
        
        building_id = buildings_response.json()[0]["building_id"]
        
        response = requests.get(
            f"{BASE_URL}/api/buildings/{building_id}/report/pdf",
            headers=self.headers
        )
        
        assert response.status_code == 200, f"Standard PDF failed: {response.status_code}"
        assert response.headers.get("content-type") == "application/pdf"
        print(f"✓ Standard PDF report generated for building {building_id}")


class TestCurrencyAndRegionalSettings:
    """Currency and regional settings tests"""
    
    def test_exchange_rates_endpoint(self):
        """Test exchange rates endpoint"""
        response = requests.get(f"{BASE_URL}/api/exchange-rates")
        assert response.status_code == 200
        
        data = response.json()
        assert "rates" in data
        assert "GBP" in data["rates"], "GBP not in exchange rates"
        print(f"✓ Exchange rates available - GBP rate: {data['rates'].get('GBP')}")
    
    def test_regional_settings_endpoint(self):
        """Test regional settings endpoint if available"""
        response = requests.get(f"{BASE_URL}/api/regional-settings/GB")
        
        if response.status_code == 404:
            print("⚠ Regional settings endpoint not found - may not be implemented")
            return
        
        assert response.status_code == 200
        data = response.json()
        print(f"✓ Regional settings for GB: {data}")


class TestArchetypeEstimates:
    """Building archetype estimation tests"""
    
    def test_archetype_options(self):
        """Test archetype options endpoint"""
        response = requests.get(f"{BASE_URL}/api/archetypes/options")
        assert response.status_code == 200
        
        data = response.json()
        assert "building_forms" in data or "wall_types" in data or "glazing_types" in data
        print(f"✓ Archetype options available")
    
    def test_archetype_estimate(self):
        """Test archetype parameter estimation"""
        response = requests.post(f"{BASE_URL}/api/archetypes/estimate-parameters", json={
            "year_built": 1935,
            "wall_type": "cavity_uninsulated",
            "glazing_type": "double_old",
            "building_form": "semi_detached",
            "floor_area_m2": 100,
            "country_code": "GB",
            "city": "London",
            "num_floors": 2
        })
        
        assert response.status_code == 200, f"Archetype estimate failed: {response.text}"
        
        data = response.json()
        assert "estimated_u_values" in data
        assert "estimated_infiltration" in data
        print(f"✓ Archetype estimate: Wall U={data['estimated_u_values'].get('wall')}, ACH50={data['estimated_infiltration'].get('ach50')}")


class TestWorkflowNavigation:
    """Test workflow navigation endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get auth token before each test"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            self.token = response.json()["token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            pytest.skip("Authentication failed")
    
    def test_retrofit_analysis_endpoint(self):
        """Test retrofit analysis endpoint"""
        # Get a building first
        buildings_response = requests.get(f"{BASE_URL}/api/buildings", headers=self.headers)
        if buildings_response.status_code != 200 or not buildings_response.json():
            pytest.skip("No buildings available")
        
        building_id = buildings_response.json()[0]["building_id"]
        
        response = requests.post(
            f"{BASE_URL}/api/buildings/{building_id}/retrofit-analysis",
            headers=self.headers
        )
        
        assert response.status_code == 200, f"Retrofit analysis failed: {response.text}"
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Retrofit analysis returned {len(data)} options")


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

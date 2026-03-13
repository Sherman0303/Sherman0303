import requests
import sys
import json
from datetime import datetime
import uuid

class BuildingPerformanceAPITester:
    def __init__(self, base_url="https://deep-retrofit-tool.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.building_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details and not success:
            print(f"    Details: {details}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}, Expected: {expected_status}"
            
            if not success:
                try:
                    error_detail = response.json().get('detail', 'No error detail')
                    details += f", Error: {error_detail}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return response.json()
                except:
                    return {"status": "success"}
            return None

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return None

    def test_health_check(self):
        """Test API health endpoints"""
        print("\n🔍 Testing Health Check Endpoints...")
        
        # Test root endpoint
        self.run_test("API Root", "GET", "", 200)
        
        # Test health endpoint
        self.run_test("Health Check", "GET", "health", 200)

    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n🔍 Testing Authentication...")
        
        # Generate unique test user
        timestamp = datetime.now().strftime('%H%M%S')
        test_email = f"test_user_{timestamp}@example.com"
        test_password = "TestPass123!"
        test_name = f"Test User {timestamp}"
        
        # Test registration
        register_data = {
            "email": test_email,
            "password": test_password,
            "name": test_name
        }
        
        response = self.run_test("User Registration", "POST", "auth/register", 200, register_data)
        if response:
            self.token = response.get('token')
            self.user_id = response.get('user', {}).get('user_id')
            print(f"    Registered user: {test_email}")
        
        # Test login with same credentials
        login_data = {
            "email": test_email,
            "password": test_password
        }
        
        login_response = self.run_test("User Login", "POST", "auth/login", 200, login_data)
        if login_response:
            print(f"    Login successful for: {test_email}")
        
        # Test get current user
        if self.token:
            self.run_test("Get Current User", "GET", "auth/me", 200)

    def test_climate_data(self):
        """Test climate data endpoints"""
        print("\n🔍 Testing Climate Data...")
        
        # Test get countries
        countries_response = self.run_test("Get Countries", "GET", "climate/countries", 200)
        if countries_response and len(countries_response) > 0:
            print(f"    Found {len(countries_response)} countries")
        
        # Test get climate data for London, UK
        params = "country=GB&city=London"
        self.run_test("Get Climate Data", "GET", f"climate/data?{params}", 200)

    def test_exchange_rates(self):
        """Test exchange rates endpoint"""
        print("\n🔍 Testing Exchange Rates...")
        
        self.run_test("Get Exchange Rates", "GET", "exchange-rates", 200)
        self.run_test("Get USD Exchange Rates", "GET", "exchange-rates?base=USD", 200)

    def test_building_operations(self):
        """Test building CRUD operations"""
        print("\n🔍 Testing Building Operations...")
        
        if not self.token:
            self.log_test("Building Operations", False, "No authentication token available")
            return
        
        # Test create building
        building_data = {
            "name": f"Test Building {datetime.now().strftime('%H%M%S')}",
            "country": "GB",
            "city": "London",
            "building_type": "residential",
            "year_built": 1970,
            "total_floor_area_m2": 150,
            "heated_volume_m3": 375,
            "wall_area_m2": 200,
            "roof_area_m2": 75,
            "floor_area_m2": 75,
            "wall_layers": [
                {"material": "Brick", "thickness_mm": 100, "thermal_conductivity": 0.77},
                {"material": "Insulation", "thickness_mm": 50, "thermal_conductivity": 0.04},
                {"material": "Block", "thickness_mm": 100, "thermal_conductivity": 1.0}
            ],
            "windows": [
                {"orientation": "S", "area_m2": 8, "u_value": 2.8, "g_value": 0.6, "frame_type": "Timber"}
            ],
            "airtightness_ach50": 10,
            "indoor_temp_setpoint": 20,
            "ventilation_type": "natural",
            "ventilation_rate": 0.5
        }
        
        create_response = self.run_test("Create Building", "POST", "buildings", 200, building_data)
        if create_response:
            self.building_id = create_response.get('building_id')
            print(f"    Created building: {self.building_id}")
        
        # Test list buildings
        buildings_response = self.run_test("List Buildings", "GET", "buildings", 200)
        if buildings_response:
            print(f"    Found {len(buildings_response)} buildings")
        
        # Test get specific building
        if self.building_id:
            self.run_test("Get Building", "GET", f"buildings/{self.building_id}", 200)
            
            # Test update building
            updated_data = building_data.copy()
            updated_data["name"] = f"Updated {updated_data['name']}"
            self.run_test("Update Building", "PUT", f"buildings/{self.building_id}", 200, updated_data)

    def test_retrofit_analysis(self):
        """Test retrofit analysis endpoints"""
        print("\n🔍 Testing Retrofit Analysis...")
        
        if not self.building_id:
            self.log_test("Retrofit Analysis", False, "No building ID available")
            return
        
        # Test retrofit analysis
        self.run_test("Run Retrofit Analysis", "POST", f"buildings/{self.building_id}/retrofit-analysis", 200)
        
        # Test passive house feasibility
        self.run_test("Passive House Feasibility", "GET", f"buildings/{self.building_id}/passive-house-feasibility", 200)

    def test_contractor_guidance(self):
        """Test contractor guidance endpoints"""
        print("\n🔍 Testing Contractor Guidance...")
        
        # Test get guidance list
        guidance_response = self.run_test("Get Guidance List", "GET", "contractor/guidance", 200)
        
        if guidance_response and len(guidance_response) > 0:
            # Test get specific guidance
            guidance_id = guidance_response[0].get('id')
            if guidance_id:
                self.run_test("Get Specific Guidance", "GET", f"contractor/guidance/{guidance_id}", 200)

    def test_ai_recommendations(self):
        """Test AI recommendations"""
        print("\n🔍 Testing AI Recommendations...")
        
        if not self.building_id:
            self.log_test("AI Recommendations", False, "No building ID available")
            return
        
        # Test AI recommendations (may fail if LLM key is invalid)
        ai_response = self.run_test("Get AI Recommendations", "POST", f"buildings/{self.building_id}/ai-recommendations", 200)
        if not ai_response:
            # Try again with expected error status if LLM service is not available
            self.run_test("AI Recommendations (Service Check)", "POST", f"buildings/{self.building_id}/ai-recommendations", 503)

    def test_reports(self):
        """Test report generation"""
        print("\n🔍 Testing Reports...")
        
        if not self.building_id:
            self.log_test("Reports", False, "No building ID available")
            return
        
        # Test technical report
        self.run_test("Technical Report", "GET", f"buildings/{self.building_id}/report?report_type=technical", 200)
        
        # Test homeowner report
        self.run_test("Homeowner Report", "GET", f"buildings/{self.building_id}/report?report_type=homeowner", 200)

    def test_file_operations(self):
        """Test file upload operations"""
        print("\n🔍 Testing File Operations...")
        
        if not self.building_id:
            self.log_test("File Operations", False, "No building ID available")
            return
        
        # Test list files (should be empty initially)
        self.run_test("List Files", "GET", f"buildings/{self.building_id}/files", 200)

    def cleanup(self):
        """Clean up test data"""
        print("\n🧹 Cleaning up...")
        
        if self.building_id:
            delete_response = self.run_test("Delete Building", "DELETE", f"buildings/{self.building_id}", 200)
            if delete_response:
                print(f"    Deleted building: {self.building_id}")

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Building Performance Diagnostic Platform API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        try:
            # Core API tests
            self.test_health_check()
            self.test_authentication()
            self.test_climate_data()
            self.test_exchange_rates()
            
            # Building-related tests
            self.test_building_operations()
            self.test_retrofit_analysis()
            self.test_contractor_guidance()
            self.test_ai_recommendations()
            self.test_reports()
            self.test_file_operations()
            
            # Cleanup
            self.cleanup()
            
        except KeyboardInterrupt:
            print("\n⚠️ Tests interrupted by user")
        except Exception as e:
            print(f"\n💥 Unexpected error: {str(e)}")
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%" if self.tests_run > 0 else "0%")
        
        # Show failed tests
        failed_tests = [t for t in self.test_results if not t['success']]
        if failed_tests:
            print(f"\n❌ Failed Tests ({len(failed_tests)}):")
            for test in failed_tests:
                print(f"  - {test['test']}: {test['details']}")
        
        return self.tests_passed == self.tests_run

def main():
    tester = BuildingPerformanceAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
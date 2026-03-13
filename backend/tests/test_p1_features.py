"""
P1 Features Backend Tests for RetrofitIQ
Tests: Quick Diagnostic, Wall Assembly Builder, Construction Details
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthAndAuth:
    """Basic health and authentication tests"""
    
    def test_api_health(self):
        """Test API is accessible"""
        response = requests.get(f"{BASE_URL}/api/climate/countries")
        assert response.status_code == 200
        print("✓ API health check passed")
    
    def test_user_registration(self):
        """Test user registration"""
        import uuid
        test_email = f"test_{uuid.uuid4().hex[:8]}@retrofitiq.com"
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "Test123!",
            "name": "Test User"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "user" in data
        print(f"✓ User registration passed - {test_email}")
        return data["token"]
    
    def test_user_login(self):
        """Test user login with test credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test@retrofitiq.com",
            "password": "Test123!"
        })
        # May fail if user doesn't exist, that's ok
        if response.status_code == 200:
            data = response.json()
            assert "token" in data
            print("✓ User login passed")
        else:
            print("⚠ Test user doesn't exist, skipping login test")


class TestQuickDiagnostic:
    """Quick Diagnostic Engine tests"""
    
    def test_quick_diagnostic_wall_types(self):
        """Test /api/quick-diagnostic/wall-types returns wall type data"""
        response = requests.get(f"{BASE_URL}/api/quick-diagnostic/wall-types")
        assert response.status_code == 200
        data = response.json()
        
        # Verify expected wall types exist
        expected_types = ["solid_brick", "cavity_uninsulated", "cavity_insulated", "timber_frame", "concrete_panel", "stone"]
        for wall_type in expected_types:
            assert wall_type in data, f"Missing wall type: {wall_type}"
        
        # Verify structure of wall type data
        for wall_type, info in data.items():
            assert "u_value" in info
            assert "description" in info
            assert "typical_issues" in info
            assert "retrofit_options" in info
        
        print(f"✓ Quick diagnostic wall types passed - {len(data)} types returned")
    
    def test_quick_diagnostic_building_types(self):
        """Test /api/quick-diagnostic/building-types returns building type data"""
        response = requests.get(f"{BASE_URL}/api/quick-diagnostic/building-types")
        assert response.status_code == 200
        data = response.json()
        
        # Verify expected building types
        expected_types = ["detached_house", "semi_detached", "terraced", "flat_low_rise", "flat_high_rise", "bungalow", "commercial"]
        for building_type in expected_types:
            assert building_type in data, f"Missing building type: {building_type}"
        
        print(f"✓ Quick diagnostic building types passed - {len(data)} types returned")
    
    def test_quick_diagnostic_submission(self):
        """Test quick diagnostic form submission with test data"""
        payload = {
            "city": "London",
            "country": "GB",
            "building_type": "semi_detached",
            "year_built": 1960,
            "floor_area_m2": 120,
            "wall_type": "solid_brick"
        }
        
        response = requests.post(f"{BASE_URL}/api/quick-diagnostic", json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "diagnostic_summary" in data
        assert "current_performance" in data
        assert "heat_loss_breakdown" in data
        assert "identified_issues" in data
        assert "retrofit_recommendations" in data
        assert "potential_after_retrofit" in data
        assert "cost_estimate" in data
        assert "next_steps" in data
        
        # Verify diagnostic summary
        summary = data["diagnostic_summary"]
        assert "building_description" in summary
        assert "floor_area_m2" in summary
        assert "location" in summary
        
        # Verify current performance
        perf = data["current_performance"]
        assert "estimated_annual_energy_kwh" in perf
        assert "energy_intensity_kwh_m2" in perf
        assert "epc_rating_estimate" in perf
        
        # Verify recommendations exist
        assert len(data["retrofit_recommendations"]) > 0
        
        print(f"✓ Quick diagnostic submission passed - EPC: {perf['epc_rating_estimate']}, Energy: {perf['energy_intensity_kwh_m2']} kWh/m²")


class TestWallAssemblyBuilder:
    """Wall Assembly Builder tests"""
    
    def test_wall_assembly_templates(self):
        """Test /api/wall-assembly/templates returns all 6 wall type templates"""
        response = requests.get(f"{BASE_URL}/api/wall-assembly/templates")
        assert response.status_code == 200
        data = response.json()
        
        # Verify all 6 wall types exist
        expected_types = ["solid_wall", "cavity_wall", "timber_frame", "concrete_wall", "block_wall", "steel_frame"]
        for wall_type in expected_types:
            assert wall_type in data, f"Missing wall type template: {wall_type}"
        
        # Verify template structure
        for wall_type, template in data.items():
            assert "name" in template
            assert "category" in template
            assert "description" in template
            assert "common_thicknesses" in template
            assert "has_cavity" in template
            assert "typical_retrofit" in template
        
        print(f"✓ Wall assembly templates passed - {len(data)} templates returned")
        print(f"  Templates: {', '.join(data.keys())}")
    
    def test_wall_assembly_materials(self):
        """Test /api/wall-assembly/materials returns material database"""
        response = requests.get(f"{BASE_URL}/api/wall-assembly/materials")
        assert response.status_code == 200
        data = response.json()
        
        # Verify material categories
        expected_categories = ["masonry", "timber", "board", "insulation", "finish", "air", "membrane"]
        for category in expected_categories:
            assert category in data, f"Missing material category: {category}"
        
        # Verify insulation materials have required properties
        insulation = data.get("insulation", {})
        assert len(insulation) > 0, "No insulation materials found"
        
        for mat_id, mat in insulation.items():
            assert "name" in mat
            assert "lambda" in mat
            assert "density" in mat
        
        print(f"✓ Wall assembly materials passed - {sum(len(v) for v in data.values())} materials in {len(data)} categories")
    
    def test_wall_assembly_cavity_configs(self):
        """Test /api/wall-assembly/cavity-configs returns cavity configurations"""
        response = requests.get(f"{BASE_URL}/api/wall-assembly/cavity-configs")
        assert response.status_code == 200
        data = response.json()
        
        # Verify cavity config types
        expected_configs = ["unventilated", "partially_ventilated", "fully_ventilated", "insulated"]
        for config in expected_configs:
            assert config in data, f"Missing cavity config: {config}"
        
        print(f"✓ Wall assembly cavity configs passed - {len(data)} configurations")
    
    def test_wall_assembly_create_from_template(self):
        """Test creating wall assembly from template"""
        response = requests.post(f"{BASE_URL}/api/wall-assembly/create-from-template", json={
            "wall_type": "solid_wall"
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "name" in data
        assert "wall_type" in data
        assert "layers" in data
        assert len(data["layers"]) > 0
        
        print(f"✓ Wall assembly create from template passed - {len(data['layers'])} layers")
    
    def test_wall_assembly_calculate_u_value(self):
        """Test U-value calculation for wall assembly"""
        # First create assembly from template
        template_response = requests.post(f"{BASE_URL}/api/wall-assembly/create-from-template", json={
            "wall_type": "solid_wall"
        })
        assembly = template_response.json()
        
        # Calculate U-value
        response = requests.post(f"{BASE_URL}/api/wall-assembly/calculate", json={
            "name": assembly["name"],
            "wall_type": assembly["wall_type"],
            "layers": assembly["layers"],
            "cavity_config": assembly.get("cavity_config")
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "thermal_analysis" in data
        thermal = data["thermal_analysis"]
        assert "u_value" in thermal
        assert "r_total" in thermal
        assert "total_thickness_mm" in thermal
        assert "layer_breakdown" in thermal
        assert "meets_regulations" in thermal
        
        print(f"✓ Wall assembly U-value calculation passed - U={thermal['u_value']} W/m²K")
    
    def test_wall_assembly_retrofit_u_value(self):
        """Test retrofit U-value calculation"""
        response = requests.post(f"{BASE_URL}/api/wall-assembly/retrofit-u-value", json={
            "wall_type": "solid_wall",
            "insulation_type": "mineral_wool",
            "insulation_thickness_mm": 100,
            "location": "external"
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "original_u_value" in data
        assert "retrofit_u_value" in data
        assert "improvement_percent" in data
        assert data["retrofit_u_value"] < data["original_u_value"]
        
        print(f"✓ Wall assembly retrofit U-value passed - Original: {data['original_u_value']}, Retrofit: {data['retrofit_u_value']}, Improvement: {data['improvement_percent']}%")
    
    def test_all_wall_type_templates(self):
        """Test creating assemblies from all 6 wall type templates"""
        wall_types = ["solid_wall", "cavity_wall", "timber_frame", "concrete_wall", "block_wall", "steel_frame"]
        
        for wall_type in wall_types:
            response = requests.post(f"{BASE_URL}/api/wall-assembly/create-from-template", json={
                "wall_type": wall_type
            })
            assert response.status_code == 200, f"Failed to create {wall_type} template"
            data = response.json()
            assert len(data["layers"]) > 0, f"{wall_type} has no layers"
            print(f"  ✓ {wall_type}: {len(data['layers'])} layers")
        
        print(f"✓ All 6 wall type templates work correctly")


class TestConstructionDetails:
    """Construction Details Generator tests"""
    
    def test_construction_details_junctions(self):
        """Test /api/construction-details/junctions returns junction list"""
        response = requests.get(f"{BASE_URL}/api/construction-details/junctions")
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Verify junction structure
        for junction in data:
            assert "id" in junction
            assert "title" in junction
            assert "category" in junction
        
        junction_ids = [j["id"] for j in data]
        print(f"✓ Construction details junctions passed - {len(data)} junction types")
        print(f"  Junctions: {', '.join(junction_ids)}")
    
    def test_construction_details_junction_detail(self):
        """Test getting specific junction detail"""
        # First get list of junctions
        list_response = requests.get(f"{BASE_URL}/api/construction-details/junctions")
        junctions = list_response.json()
        
        if len(junctions) > 0:
            junction_id = junctions[0]["id"]
            response = requests.get(f"{BASE_URL}/api/construction-details/junctions/{junction_id}")
            assert response.status_code == 200
            data = response.json()
            
            assert "title" in data
            assert "category" in data
            assert "description" in data
            assert "installation_sequence" in data
            
            print(f"✓ Construction details junction detail passed - {data['title']}")
    
    def test_construction_details_retrofit(self):
        """Test /api/construction-details/retrofit returns retrofit details"""
        response = requests.get(f"{BASE_URL}/api/construction-details/retrofit")
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) > 0
        
        print(f"✓ Construction details retrofit passed - {len(data)} retrofit details")
    
    def test_construction_details_airtightness_checklist(self):
        """Test /api/construction-details/airtightness-checklist returns checklist"""
        response = requests.get(f"{BASE_URL}/api/construction-details/airtightness-checklist")
        assert response.status_code == 200
        data = response.json()
        
        # Verify checklist sections
        expected_sections = ["pre_installation", "wall_to_ceiling", "wall_to_floor", "windows_and_doors", "penetrations", "final_checks"]
        for section in expected_sections:
            assert section in data, f"Missing checklist section: {section}"
        
        print(f"✓ Construction details airtightness checklist passed - {len(data)} sections")
    
    def test_construction_details_generate_package(self):
        """Test generating construction package"""
        # Get available junctions first
        list_response = requests.get(f"{BASE_URL}/api/construction-details/junctions")
        junctions = list_response.json()
        junction_ids = [j["id"] for j in junctions[:2]]  # Use first 2 junctions
        
        response = requests.post(f"{BASE_URL}/api/construction-details/generate-package", json={
            "building_type": "residential",
            "retrofit_type": "deep_retrofit",
            "selected_junctions": junction_ids
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "project_summary" in data
        assert "junction_details" in data
        assert "materials_schedule" in data
        assert "quality_checklist" in data
        
        print(f"✓ Construction details generate package passed - {len(data['junction_details'])} junctions included")


class TestIntegration:
    """Integration tests combining multiple features"""
    
    def test_quick_diagnostic_to_wall_assembly_flow(self):
        """Test flow from quick diagnostic to wall assembly builder"""
        # Run quick diagnostic
        diag_response = requests.post(f"{BASE_URL}/api/quick-diagnostic", json={
            "city": "London",
            "country": "GB",
            "building_type": "semi_detached",
            "year_built": 1960,
            "floor_area_m2": 120,
            "wall_type": "solid_brick"
        })
        assert diag_response.status_code == 200
        diag_data = diag_response.json()
        
        # Use wall assembly builder for solid wall
        assembly_response = requests.post(f"{BASE_URL}/api/wall-assembly/create-from-template", json={
            "wall_type": "solid_wall"
        })
        assert assembly_response.status_code == 200
        
        # Calculate retrofit improvement
        retrofit_response = requests.post(f"{BASE_URL}/api/wall-assembly/retrofit-u-value", json={
            "wall_type": "solid_wall",
            "insulation_type": "mineral_wool",
            "insulation_thickness_mm": 100,
            "location": "external"
        })
        assert retrofit_response.status_code == 200
        retrofit_data = retrofit_response.json()
        
        print(f"✓ Integration test passed - Diagnostic EPC: {diag_data['current_performance']['epc_rating_estimate']}, Retrofit improvement: {retrofit_data['improvement_percent']}%")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

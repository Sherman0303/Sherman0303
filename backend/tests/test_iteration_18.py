"""
Iteration 18 - Address Lookup and Climate Autofill Tests
Tests for:
1. Address search with UK postcode (E15 4DE) returns results
2. Climate by coordinates API works: GET /api/climate/by-coordinates
3. Full address search works via Nominatim
4. City search works via Open-Meteo
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://building-retrofit-2.preview.emergentagent.com')

class TestClimateByCoordinates:
    """Test the /api/climate/by-coordinates endpoint"""
    
    def test_climate_by_coordinates_e15_4de(self):
        """Test climate data for E15 4DE coordinates (Stratford, London)"""
        # E15 4DE coordinates from postcodes.io
        latitude = 51.541298
        longitude = 0.007911
        
        response = requests.get(
            f"{BASE_URL}/api/climate/by-coordinates",
            params={"latitude": latitude, "longitude": longitude}
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        
        # Verify response structure
        assert "country" in data, "Response should contain 'country'"
        assert "city" in data, "Response should contain 'city'"
        assert "latitude" in data, "Response should contain 'latitude'"
        assert "longitude" in data, "Response should contain 'longitude'"
        assert "heating_degree_days" in data, "Response should contain 'heating_degree_days'"
        assert "cooling_degree_days" in data, "Response should contain 'cooling_degree_days'"
        assert "avg_temperature" in data, "Response should contain 'avg_temperature'"
        assert "avg_humidity" in data, "Response should contain 'avg_humidity'"
        assert "solar_radiation" in data, "Response should contain 'solar_radiation'"
        assert "wind_speed" in data, "Response should contain 'wind_speed'"
        
        # Verify UK location
        assert data["country"] == "United Kingdom", f"Expected 'United Kingdom', got {data['country']}"
        
        # Verify coordinates are close to input
        assert abs(data["latitude"] - latitude) < 0.01, "Latitude should match input"
        assert abs(data["longitude"] - longitude) < 0.01, "Longitude should match input"
        
        # Verify reasonable climate values for London
        assert 1500 < data["heating_degree_days"] < 3500, f"HDD {data['heating_degree_days']} out of expected range for London"
        assert 5 < data["avg_temperature"] < 15, f"Avg temp {data['avg_temperature']} out of expected range for London"
        
        print(f"✓ Climate data for E15 4DE: {data['city']}, HDD={data['heating_degree_days']}")
    
    def test_climate_by_coordinates_sw1a_1aa(self):
        """Test climate data for SW1A 1AA coordinates (Westminster, London)"""
        # SW1A 1AA coordinates (Buckingham Palace area)
        latitude = 51.501009
        longitude = -0.141588
        
        response = requests.get(
            f"{BASE_URL}/api/climate/by-coordinates",
            params={"latitude": latitude, "longitude": longitude}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["country"] == "United Kingdom"
        assert "heating_degree_days" in data
        
        print(f"✓ Climate data for SW1A 1AA: {data['city']}, HDD={data['heating_degree_days']}")
    
    def test_climate_by_coordinates_manchester(self):
        """Test climate data for Manchester coordinates"""
        # Manchester city center
        latitude = 53.4808
        longitude = -2.2426
        
        response = requests.get(
            f"{BASE_URL}/api/climate/by-coordinates",
            params={"latitude": latitude, "longitude": longitude}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["country"] == "United Kingdom"
        # Manchester should have higher HDD than London (colder)
        assert data["heating_degree_days"] > 2000, "Manchester should have significant HDD"
        
        print(f"✓ Climate data for Manchester: {data['city']}, HDD={data['heating_degree_days']}")
    
    def test_climate_by_coordinates_birmingham(self):
        """Test climate data for Birmingham coordinates"""
        latitude = 52.4862
        longitude = -1.8904
        
        response = requests.get(
            f"{BASE_URL}/api/climate/by-coordinates",
            params={"latitude": latitude, "longitude": longitude}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["country"] == "United Kingdom"
        assert "heating_degree_days" in data
        
        print(f"✓ Climate data for Birmingham: {data['city']}, HDD={data['heating_degree_days']}")


class TestPostcodesIOIntegration:
    """Test postcodes.io API integration (external API used by frontend)"""
    
    def test_postcode_autocomplete_e15(self):
        """Test postcodes.io autocomplete for E15"""
        response = requests.get(
            "https://api.postcodes.io/postcodes/E15/autocomplete"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == 200
        assert data["result"] is not None
        assert len(data["result"]) > 0
        assert any("E15" in pc for pc in data["result"])
        
        print(f"✓ Postcodes.io autocomplete for E15: {len(data['result'])} results")
    
    def test_postcode_lookup_e15_4de(self):
        """Test postcodes.io direct lookup for E15 4DE"""
        response = requests.get(
            "https://api.postcodes.io/postcodes/E15%204DE"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == 200
        result = data["result"]
        
        # Verify postcode details
        assert result["postcode"] == "E15 4DE"
        assert result["admin_district"] == "Newham"
        assert result["region"] == "London"
        assert "latitude" in result
        assert "longitude" in result
        
        # Verify coordinates are in London area
        assert 51.4 < result["latitude"] < 51.7
        assert -0.5 < result["longitude"] < 0.5
        
        print(f"✓ Postcodes.io lookup for E15 4DE: {result['admin_district']}, {result['region']}")
    
    def test_postcode_lookup_sw1a_1aa(self):
        """Test postcodes.io lookup for SW1A 1AA"""
        response = requests.get(
            "https://api.postcodes.io/postcodes/SW1A%201AA"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == 200
        result = data["result"]
        
        assert result["postcode"] == "SW1A 1AA"
        assert "Westminster" in result["admin_district"]
        
        print(f"✓ Postcodes.io lookup for SW1A 1AA: {result['admin_district']}")
    
    def test_postcode_lookup_m1_1ae(self):
        """Test postcodes.io lookup for M1 1AE (Manchester)"""
        response = requests.get(
            "https://api.postcodes.io/postcodes/M1%201AE"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == 200
        result = data["result"]
        
        assert result["postcode"] == "M1 1AE"
        assert "Manchester" in result["admin_district"]
        
        print(f"✓ Postcodes.io lookup for M1 1AE: {result['admin_district']}")


class TestOpenMeteoGeocodingIntegration:
    """Test Open-Meteo geocoding API integration (external API used by frontend)"""
    
    def test_city_search_manchester(self):
        """Test Open-Meteo geocoding for Manchester"""
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": "Manchester United Kingdom", "count": 10, "language": "en", "format": "json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        results = data["results"]
        
        # Find UK Manchester
        uk_results = [r for r in results if r.get("country_code") == "GB"]
        assert len(uk_results) > 0, "Should find Manchester in UK"
        
        manchester = uk_results[0]
        assert "latitude" in manchester
        assert "longitude" in manchester
        
        print(f"✓ Open-Meteo geocoding for Manchester: lat={manchester['latitude']}, lon={manchester['longitude']}")
    
    def test_city_search_birmingham(self):
        """Test Open-Meteo geocoding for Birmingham"""
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": "Birmingham United Kingdom", "count": 10, "language": "en", "format": "json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        uk_results = [r for r in data["results"] if r.get("country_code") == "GB"]
        assert len(uk_results) > 0
        
        print(f"✓ Open-Meteo geocoding for Birmingham: found {len(uk_results)} UK results")


class TestNominatimIntegration:
    """Test Nominatim (OpenStreetMap) geocoding API integration"""
    
    def test_address_search_london(self):
        """Test Nominatim address search for London"""
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": "10 Downing Street London",
                "format": "json",
                "addressdetails": 1,
                "countrycodes": "gb",
                "limit": 5
            },
            headers={"User-Agent": "RetrofitIQ Testing"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert len(data) > 0, "Should find results for 10 Downing Street"
        
        result = data[0]
        assert "lat" in result
        assert "lon" in result
        assert "address" in result
        
        print(f"✓ Nominatim search for 10 Downing Street: found at {result['lat']}, {result['lon']}")


class TestClimateDataEndpoint:
    """Test the standard /api/climate/data endpoint"""
    
    def test_climate_data_london(self):
        """Test climate data for London via country/city"""
        response = requests.get(
            f"{BASE_URL}/api/climate/data",
            params={"country": "GB", "city": "London"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["city"] == "London"
        assert "heating_degree_days" in data
        
        print(f"✓ Climate data for London: HDD={data['heating_degree_days']}")
    
    def test_climate_data_manchester(self):
        """Test climate data for Manchester via country/city"""
        response = requests.get(
            f"{BASE_URL}/api/climate/data",
            params={"country": "GB", "city": "Manchester"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["city"] == "Manchester"
        assert "heating_degree_days" in data
        
        print(f"✓ Climate data for Manchester: HDD={data['heating_degree_days']}")


class TestCountriesEndpoint:
    """Test the /api/climate/countries endpoint"""
    
    def test_get_countries(self):
        """Test getting list of countries with cities"""
        response = requests.get(f"{BASE_URL}/api/climate/countries")
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Find UK
        uk = next((c for c in data if c["code"] == "GB"), None)
        assert uk is not None, "Should have UK in countries list"
        assert uk["name"] == "United Kingdom"
        assert "London" in uk["cities"]
        assert "Manchester" in uk["cities"]
        assert "Birmingham" in uk["cities"]
        
        print(f"✓ Countries endpoint: {len(data)} countries, UK has {len(uk['cities'])} cities")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

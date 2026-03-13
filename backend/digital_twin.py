# Building Digital Twin for RetrofitIQ
# Simplified digital twin for scenario comparison and simulation

from typing import Dict, Any, List, Optional
import math

class BuildingDigitalTwin:
    """
    A simplified digital twin representation of a building
    for energy simulation and retrofit scenario comparison
    """
    
    def __init__(self, building_data: Dict[str, Any]):
        # Core geometry - use 'or' to handle None values
        self.floor_area = building_data.get("floor_area_m2") or 100
        self.num_floors = building_data.get("num_floors") or 2
        self.floor_height = building_data.get("floor_height_m") or 2.7
        self.form_factor = building_data.get("form_factor") or 1.0  # Compactness ratio
        
        # Envelope - use 'or' to handle None values
        self.wall_area = building_data.get("wall_area_m2") or (self.floor_area * 0.8)
        self.roof_area = building_data.get("roof_area_m2") or (self.floor_area / self.num_floors)
        self.floor_exposed_area = building_data.get("floor_exposed_area_m2") or (self.floor_area / self.num_floors * 0.5)
        self.window_area = building_data.get("window_area_m2") or (self.floor_area * 0.15)
        self.door_area = building_data.get("door_area_m2") or 4
        
        # Current U-values - use 'or' to handle None values
        self.u_wall = building_data.get("u_wall") or 1.5
        self.u_roof = building_data.get("u_roof") or 2.0
        self.u_floor = building_data.get("u_floor") or 0.7
        self.u_window = building_data.get("u_window") or 2.8
        self.u_door = building_data.get("u_door") or 3.0
        
        # Airtightness & Ventilation - use 'or' to handle None values
        self.airtightness_ach50 = building_data.get("airtightness_ach50") or 12
        self.ventilation_rate = building_data.get("ventilation_rate_ach") or 0.5
        self.mvhr_efficiency = building_data.get("mvhr_efficiency") if building_data.get("mvhr_efficiency") is not None else 0  # 0 = no MVHR
        
        # Thermal mass and solar gains
        self.thermal_mass = building_data.get("thermal_mass") or "medium"  # light, medium, heavy
        self.window_orientation = building_data.get("window_orientation") or {"N": 0.2, "E": 0.2, "S": 0.4, "W": 0.2}
        self.shading_factor = building_data.get("shading_factor") or 0.8
        
        # Heating system - use 'or' to handle None values
        self.heating_system = building_data.get("heating_system") or "gas_boiler"
        self.heating_efficiency = building_data.get("heating_efficiency") or 0.85
        self.hot_water_demand = building_data.get("hot_water_demand_kwh") or 2500
        
        # Climate data - use 'or' to handle None values
        self.heating_degree_days = building_data.get("heating_degree_days") or 2800
        self.design_external_temp = building_data.get("design_external_temp") if building_data.get("design_external_temp") is not None else -2
        self.average_external_temp = building_data.get("average_external_temp") or 10
        
        # Internal conditions - use 'or' to handle None values
        self.internal_temp = building_data.get("internal_temp") or 20
        self.internal_gains = building_data.get("internal_gains_w") or (self.floor_area * 5)
        
        # Calculate volume
        self.volume = self.floor_area * self.floor_height
    
    def calculate_fabric_heat_loss(self) -> Dict[str, float]:
        """Calculate heat loss through building fabric"""
        delta_t = self.internal_temp - self.design_external_temp
        
        wall_loss = self.u_wall * self.wall_area * delta_t
        roof_loss = self.u_roof * self.roof_area * delta_t
        floor_loss = self.u_floor * self.floor_exposed_area * delta_t
        window_loss = self.u_window * self.window_area * delta_t
        door_loss = self.u_door * self.door_area * delta_t
        
        total_fabric_loss = wall_loss + roof_loss + floor_loss + window_loss + door_loss
        
        return {
            "wall_loss_w": round(wall_loss, 1),
            "roof_loss_w": round(roof_loss, 1),
            "floor_loss_w": round(floor_loss, 1),
            "window_loss_w": round(window_loss, 1),
            "door_loss_w": round(door_loss, 1),
            "total_fabric_loss_w": round(total_fabric_loss, 1)
        }
    
    def calculate_ventilation_heat_loss(self) -> Dict[str, float]:
        """Calculate heat loss from ventilation and infiltration"""
        delta_t = self.internal_temp - self.design_external_temp
        
        # Infiltration (based on ACH50)
        # Rule of thumb: infiltration at natural pressure ≈ ACH50 / 20
        infiltration_ach = self.airtightness_ach50 / 20
        infiltration_loss = 0.33 * self.volume * infiltration_ach * delta_t
        
        # Ventilation loss (accounting for MVHR)
        effective_ventilation_rate = self.ventilation_rate * (1 - self.mvhr_efficiency / 100)
        ventilation_loss = 0.33 * self.volume * effective_ventilation_rate * delta_t
        
        return {
            "infiltration_loss_w": round(infiltration_loss, 1),
            "ventilation_loss_w": round(ventilation_loss, 1),
            "total_ventilation_loss_w": round(infiltration_loss + ventilation_loss, 1),
            "effective_air_change_rate": round(infiltration_ach + effective_ventilation_rate, 2)
        }
    
    def calculate_annual_energy_demand(self) -> Dict[str, float]:
        """Calculate annual energy demand"""
        fabric_loss = self.calculate_fabric_heat_loss()
        vent_loss = self.calculate_ventilation_heat_loss()
        
        # Total design heat loss
        total_design_loss_w = fabric_loss["total_fabric_loss_w"] + vent_loss["total_ventilation_loss_w"]
        
        # Annual heating demand using degree days method
        # Q = (24 * HDD * total_loss_coefficient) / 1000
        total_loss_coefficient = total_design_loss_w / (self.internal_temp - self.design_external_temp)
        annual_heat_demand_kwh = (24 * self.heating_degree_days * total_loss_coefficient) / 1000
        
        # Account for internal gains (reduce heating demand)
        annual_internal_gains_kwh = self.internal_gains * 8760 / 1000  # Assume 24/7
        useable_gains = annual_internal_gains_kwh * 0.5  # Only 50% useable
        net_heating_demand = max(0, annual_heat_demand_kwh - useable_gains)
        
        # Primary energy (accounting for system efficiency)
        primary_energy_heating = net_heating_demand / self.heating_efficiency
        primary_energy_hot_water = self.hot_water_demand / self.heating_efficiency
        
        return {
            "total_design_heat_loss_w": round(total_design_loss_w),
            "annual_heating_demand_kwh": round(net_heating_demand),
            "annual_hot_water_demand_kwh": round(self.hot_water_demand),
            "primary_energy_heating_kwh": round(primary_energy_heating),
            "primary_energy_hot_water_kwh": round(primary_energy_hot_water),
            "total_primary_energy_kwh": round(primary_energy_heating + primary_energy_hot_water),
            "energy_intensity_kwh_m2": round((primary_energy_heating + primary_energy_hot_water) / self.floor_area, 1)
        }
    
    def apply_retrofit_scenario(self, scenario: Dict[str, Any]) -> 'BuildingDigitalTwin':
        """Create a new twin with retrofit measures applied"""
        # Copy current data
        new_data = {
            "floor_area_m2": self.floor_area,
            "num_floors": self.num_floors,
            "floor_height_m": self.floor_height,
            "wall_area_m2": self.wall_area,
            "roof_area_m2": self.roof_area,
            "floor_exposed_area_m2": self.floor_exposed_area,
            "window_area_m2": self.window_area,
            "door_area_m2": self.door_area,
            "u_wall": self.u_wall,
            "u_roof": self.u_roof,
            "u_floor": self.u_floor,
            "u_window": self.u_window,
            "u_door": self.u_door,
            "airtightness_ach50": self.airtightness_ach50,
            "ventilation_rate_ach": self.ventilation_rate,
            "mvhr_efficiency": self.mvhr_efficiency,
            "heating_system": self.heating_system,
            "heating_efficiency": self.heating_efficiency,
            "hot_water_demand_kwh": self.hot_water_demand,
            "heating_degree_days": self.heating_degree_days,
            "design_external_temp": self.design_external_temp,
            "internal_temp": self.internal_temp,
            "internal_gains_w": self.internal_gains
        }
        
        # Apply scenario changes
        if "wall_insulation" in scenario:
            new_data["u_wall"] = scenario["wall_insulation"]
        if "roof_insulation" in scenario:
            new_data["u_roof"] = scenario["roof_insulation"]
        if "floor_insulation" in scenario:
            new_data["u_floor"] = scenario["floor_insulation"]
        if "windows" in scenario:
            new_data["u_window"] = scenario["windows"]
        if "airtightness" in scenario:
            new_data["airtightness_ach50"] = scenario["airtightness"]
        if "mvhr" in scenario:
            new_data["mvhr_efficiency"] = scenario["mvhr"]
            new_data["ventilation_rate_ach"] = 0.5  # Controlled ventilation
        if "heat_pump" in scenario:
            new_data["heating_system"] = "heat_pump"
            new_data["heating_efficiency"] = scenario["heat_pump"]  # COP
        
        return BuildingDigitalTwin(new_data)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the building twin"""
        fabric_loss = self.calculate_fabric_heat_loss()
        vent_loss = self.calculate_ventilation_heat_loss()
        energy = self.calculate_annual_energy_demand()
        
        return {
            "geometry": {
                "floor_area_m2": self.floor_area,
                "volume_m3": self.volume,
                "num_floors": self.num_floors
            },
            "envelope": {
                "wall_area_m2": self.wall_area,
                "roof_area_m2": self.roof_area,
                "window_area_m2": self.window_area,
                "window_to_wall_ratio": round(self.window_area / self.wall_area * 100, 1)
            },
            "u_values": {
                "wall": self.u_wall,
                "roof": self.u_roof,
                "floor": self.u_floor,
                "window": self.u_window
            },
            "airtightness": {
                "ach50": self.airtightness_ach50,
                "mvhr_efficiency": self.mvhr_efficiency
            },
            "heating": {
                "system": self.heating_system,
                "efficiency": self.heating_efficiency
            },
            "heat_loss": fabric_loss,
            "ventilation_loss": vent_loss,
            "energy": energy
        }


def create_digital_twin(building_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a digital twin and return summary"""
    twin = BuildingDigitalTwin(building_data)
    return twin.get_summary()


def compare_scenarios(
    building_data: Dict[str, Any],
    scenarios: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Compare multiple retrofit scenarios"""
    
    # Create baseline twin
    baseline = BuildingDigitalTwin(building_data)
    baseline_summary = baseline.get_summary()
    baseline_energy = baseline_summary["energy"]["total_primary_energy_kwh"]
    
    # Compare scenarios
    comparisons = []
    for i, scenario in enumerate(scenarios):
        retrofitted = baseline.apply_retrofit_scenario(scenario.get("measures", {}))
        retrofitted_summary = retrofitted.get_summary()
        retrofitted_energy = retrofitted_summary["energy"]["total_primary_energy_kwh"]
        
        saving_kwh = baseline_energy - retrofitted_energy
        saving_percent = (saving_kwh / baseline_energy * 100) if baseline_energy > 0 else 0
        
        comparisons.append({
            "scenario_name": scenario.get("name", f"Scenario {i+1}"),
            "measures": scenario.get("measures", {}),
            "energy_after_kwh": retrofitted_energy,
            "energy_saving_kwh": round(saving_kwh),
            "energy_saving_percent": round(saving_percent, 1),
            "energy_intensity_kwh_m2": retrofitted_summary["energy"]["energy_intensity_kwh_m2"],
            "u_values": retrofitted_summary["u_values"],
            "design_heat_loss_w": retrofitted_summary["heat_loss"]["total_fabric_loss_w"] + retrofitted_summary["ventilation_loss"]["total_ventilation_loss_w"]
        })
    
    # Find best scenario
    best_scenario = max(comparisons, key=lambda x: x["energy_saving_percent"])
    
    return {
        "baseline": {
            "energy_kwh": baseline_energy,
            "energy_intensity_kwh_m2": baseline_summary["energy"]["energy_intensity_kwh_m2"],
            "design_heat_loss_w": baseline_summary["heat_loss"]["total_fabric_loss_w"] + baseline_summary["ventilation_loss"]["total_ventilation_loss_w"]
        },
        "scenarios": comparisons,
        "best_scenario": best_scenario["scenario_name"],
        "best_saving_percent": best_scenario["energy_saving_percent"]
    }


# Predefined retrofit scenarios
STANDARD_SCENARIOS = {
    "basic": {
        "name": "Basic Retrofit",
        "description": "Essential improvements with quick payback",
        "measures": {
            "wall_insulation": 0.35,
            "roof_insulation": 0.20,
            "airtightness": 7.0
        }
    },
    "standard": {
        "name": "Standard Retrofit",
        "description": "Comprehensive fabric-first approach",
        "measures": {
            "wall_insulation": 0.25,
            "roof_insulation": 0.15,
            "floor_insulation": 0.20,
            "windows": 1.4,
            "airtightness": 5.0
        }
    },
    "deep": {
        "name": "Deep Retrofit",
        "description": "High-performance whole house upgrade",
        "measures": {
            "wall_insulation": 0.18,
            "roof_insulation": 0.12,
            "floor_insulation": 0.15,
            "windows": 1.0,
            "airtightness": 3.0,
            "mvhr": 90,
            "heat_pump": 3.5
        }
    },
    "passive": {
        "name": "Passive House Standard",
        "description": "Ultra-low energy to Passive House level",
        "measures": {
            "wall_insulation": 0.10,
            "roof_insulation": 0.08,
            "floor_insulation": 0.10,
            "windows": 0.70,
            "airtightness": 0.6,
            "mvhr": 95,
            "heat_pump": 4.0
        }
    }
}


def get_standard_scenarios() -> List[Dict[str, Any]]:
    """Get list of predefined scenarios"""
    return [
        {"id": k, **v} for k, v in STANDARD_SCENARIOS.items()
    ]


def run_standard_comparison(building_data: Dict[str, Any]) -> Dict[str, Any]:
    """Run comparison against all standard scenarios"""
    scenarios = [
        {"name": s["name"], "measures": s["measures"]}
        for s in STANDARD_SCENARIOS.values()
    ]
    return compare_scenarios(building_data, scenarios)

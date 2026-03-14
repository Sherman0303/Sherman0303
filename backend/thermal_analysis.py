# Thermal Image Analysis Service
# Analyzes thermal images to identify defects, thermal bridges, and air leakage zones

from PIL import Image
import io
import base64
from typing import Dict, List, Any, Optional
import numpy as np


class ThermalImageAnalyzer:
    """
    Analyzes thermal images to identify building defects.
    Uses color analysis and pattern recognition to detect:
    - Thermal bridges
    - Insulation defects
    - Air leakage zones
    """
    
    # Temperature ranges for typical thermal imaging (°C)
    COLD_THRESHOLD = 15.0  # Below this indicates significant heat loss
    WARM_THRESHOLD = 25.0  # Above this on exterior indicates insulation failure
    
    # Color mapping for standard thermal palettes
    THERMAL_PALETTE = {
        'cold': [(0, 0, 0), (0, 0, 128), (0, 0, 255)],  # Black to blue (cold)
        'cool': [(0, 128, 255), (0, 255, 255)],  # Cyan (cool)
        'neutral': [(0, 255, 0), (128, 255, 0)],  # Green (moderate)
        'warm': [(255, 255, 0), (255, 128, 0)],  # Yellow to orange (warm)
        'hot': [(255, 0, 0), (255, 255, 255)]  # Red to white (hot)
    }
    
    def __init__(self):
        self.defects = []
        self.thermal_bridges = []
        self.air_leakage_zones = []
        self.insulation_defects = []
        
    def analyze_image(self, image_bytes: bytes, image_type: str = "exterior") -> Dict[str, Any]:
        """
        Analyze a thermal image and identify defects.
        
        Args:
            image_bytes: Raw image bytes
            image_type: 'exterior' or 'interior' - affects analysis logic
            
        Returns:
            Analysis results with defects, scores, and recommendations
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Get image dimensions
            width, height = image.size
            
            # Convert to numpy array for analysis
            img_array = np.array(image)
            
            # Analyze temperature distribution
            temp_analysis = self._analyze_temperature_distribution(img_array, image_type)
            
            # Detect thermal bridges
            thermal_bridges = self._detect_thermal_bridges(img_array, image_type)
            
            # Detect insulation defects
            insulation_defects = self._detect_insulation_defects(img_array, image_type)
            
            # Detect air leakage zones
            air_leakage = self._detect_air_leakage(img_array, image_type)
            
            # Generate defect map
            defect_map = self._generate_defect_map(
                img_array, thermal_bridges, insulation_defects, air_leakage
            )
            
            # Calculate overall thermal performance score
            performance_score = self._calculate_performance_score(
                temp_analysis, thermal_bridges, insulation_defects, air_leakage
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                thermal_bridges, insulation_defects, air_leakage
            )
            
            return {
                "status": "success",
                "image_dimensions": {"width": int(width), "height": int(height)},
                "image_type": image_type,
                "temperature_analysis": temp_analysis,
                "thermal_bridges": thermal_bridges,
                "insulation_defects": insulation_defects,
                "air_leakage_zones": air_leakage,
                "defect_map": defect_map,
                "performance_score": float(performance_score),
                "recommendations": recommendations,
                "summary": {
                    "total_defects": len(thermal_bridges) + len(insulation_defects) + len(air_leakage),
                    "severity": self._get_severity(float(performance_score)),
                    "requires_attention": bool(performance_score < 70)
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "Failed to analyze thermal image"
            }
    
    def _analyze_temperature_distribution(self, img_array: np.ndarray, image_type: str) -> Dict:
        """Analyze the temperature distribution in the image"""
        # Convert RGB to perceived temperature (simplified model)
        # Blue = cold, Green = moderate, Red = warm, White = hot
        
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        
        # Calculate temperature proxy (0-100 scale)
        # Higher red = warmer, higher blue = colder
        temp_proxy = (r.astype(float) - b.astype(float) + 255) / 5.1
        
        avg_temp = float(np.mean(temp_proxy))
        min_temp = float(np.min(temp_proxy))
        max_temp = float(np.max(temp_proxy))
        std_temp = float(np.std(temp_proxy))
        
        # Calculate hot and cold spot percentages
        cold_pixels = float(np.sum(temp_proxy < 30) / temp_proxy.size * 100)
        hot_pixels = float(np.sum(temp_proxy > 70) / temp_proxy.size * 100)
        
        return {
            "average_temperature_index": round(avg_temp, 1),
            "min_temperature_index": round(min_temp, 1),
            "max_temperature_index": round(max_temp, 1),
            "temperature_variance": round(std_temp, 1),
            "cold_area_percentage": round(cold_pixels, 1),
            "hot_area_percentage": round(hot_pixels, 1),
            "uniformity_score": round(max(0, 100 - std_temp * 2), 1)
        }
    
    def _detect_thermal_bridges(self, img_array: np.ndarray, image_type: str) -> List[Dict]:
        """Detect thermal bridges based on linear temperature patterns"""
        thermal_bridges = []
        
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        temp_proxy = (r.astype(float) - b.astype(float) + 255) / 5.1
        
        height, width = temp_proxy.shape
        
        # Check for horizontal linear patterns (floor/ceiling junctions)
        for y in range(0, height - 10, 20):
            row_avg = float(np.mean(temp_proxy[y:y+5, :]))
            adjacent_avg = float(np.mean(temp_proxy[max(0,y-10):y, :]))
            
            if image_type == "interior":
                # Cold lines on interior indicate thermal bridges
                if row_avg < adjacent_avg - 15:
                    thermal_bridges.append({
                        "type": "horizontal",
                        "location": {"y": int(y), "width": int(width)},
                        "severity": "high" if row_avg < adjacent_avg - 25 else "medium",
                        "description": "Potential floor/ceiling junction thermal bridge"
                    })
            else:
                # Hot lines on exterior indicate thermal bridges
                if row_avg > adjacent_avg + 15:
                    thermal_bridges.append({
                        "type": "horizontal",
                        "location": {"y": int(y), "width": int(width)},
                        "severity": "high" if row_avg > adjacent_avg + 25 else "medium",
                        "description": "Potential floor slab thermal bridge (heat escaping)"
                    })
        
        # Check for vertical linear patterns (corners, structural elements)
        for x in range(0, width - 10, 20):
            col_avg = float(np.mean(temp_proxy[:, x:x+5]))
            adjacent_avg = float(np.mean(temp_proxy[:, max(0,x-10):x]))
            
            if image_type == "interior":
                if col_avg < adjacent_avg - 15:
                    thermal_bridges.append({
                        "type": "vertical",
                        "location": {"x": int(x), "height": int(height)},
                        "severity": "high" if col_avg < adjacent_avg - 25 else "medium",
                        "description": "Potential corner or structural thermal bridge"
                    })
            else:
                if col_avg > adjacent_avg + 15:
                    thermal_bridges.append({
                        "type": "vertical",
                        "location": {"x": int(x), "height": int(height)},
                        "severity": "high" if col_avg > adjacent_avg + 25 else "medium",
                        "description": "Potential structural thermal bridge (heat escaping)"
                    })
        
        return thermal_bridges[:10]  # Limit to top 10 detected bridges
    
    def _detect_insulation_defects(self, img_array: np.ndarray, image_type: str) -> List[Dict]:
        """Detect areas of poor insulation"""
        defects = []
        
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        temp_proxy = (r.astype(float) - b.astype(float) + 255) / 5.1
        
        height, width = temp_proxy.shape
        avg_temp = float(np.mean(temp_proxy))
        
        # Divide image into grid and check for anomalies
        grid_size = 50
        
        for y in range(0, height - grid_size, grid_size):
            for x in range(0, width - grid_size, grid_size):
                region = temp_proxy[y:y+grid_size, x:x+grid_size]
                region_avg = float(np.mean(region))
                
                if image_type == "interior":
                    # Cold spots on interior indicate poor insulation
                    if region_avg < avg_temp - 20:
                        defects.append({
                            "type": "cold_spot",
                            "location": {"x": int(x), "y": int(y), "width": int(grid_size), "height": int(grid_size)},
                            "severity": "high" if region_avg < avg_temp - 30 else "medium",
                            "temperature_difference": round(avg_temp - region_avg, 1),
                            "description": "Cold spot indicating possible insulation gap or failure"
                        })
                else:
                    # Hot spots on exterior indicate heat escaping
                    if region_avg > avg_temp + 20:
                        defects.append({
                            "type": "hot_spot",
                            "location": {"x": int(x), "y": int(y), "width": int(grid_size), "height": int(grid_size)},
                            "severity": "high" if region_avg > avg_temp + 30 else "medium",
                            "temperature_difference": round(region_avg - avg_temp, 1),
                            "description": "Hot spot indicating heat loss through envelope"
                        })
        
        return defects[:15]  # Limit results
    
    def _detect_air_leakage(self, img_array: np.ndarray, image_type: str) -> List[Dict]:
        """Detect potential air leakage zones"""
        leakage_zones = []
        
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        temp_proxy = (r.astype(float) - b.astype(float) + 255) / 5.1
        
        height, width = temp_proxy.shape
        
        # Check edges and corners (common air leakage points)
        edge_margin = 30
        
        # Top edge (roof junction)
        top_avg = float(np.mean(temp_proxy[:edge_margin, :]))
        interior_avg = float(np.mean(temp_proxy[edge_margin:height//3, :]))
        
        if image_type == "interior" and top_avg < interior_avg - 10:
            leakage_zones.append({
                "type": "edge",
                "location": "top_edge",
                "severity": "medium",
                "description": "Potential air infiltration at wall-ceiling junction"
            })
        
        # Bottom edge (floor junction)
        bottom_avg = float(np.mean(temp_proxy[-edge_margin:, :]))
        
        if image_type == "interior" and bottom_avg < interior_avg - 10:
            leakage_zones.append({
                "type": "edge",
                "location": "bottom_edge",
                "severity": "medium",
                "description": "Potential air infiltration at wall-floor junction"
            })
        
        # Check for high variance areas (turbulent air patterns)
        grid_size = 40
        for y in range(0, height - grid_size, grid_size):
            for x in range(0, width - grid_size, grid_size):
                region = temp_proxy[y:y+grid_size, x:x+grid_size]
                region_std = float(np.std(region))
                
                if region_std > 25:  # High variance indicates air movement
                    leakage_zones.append({
                        "type": "turbulence",
                        "location": {"x": int(x), "y": int(y), "width": int(grid_size), "height": int(grid_size)},
                        "severity": "high" if region_std > 35 else "medium",
                        "description": "High temperature variance - possible air leakage or draft"
                    })
        
        return leakage_zones[:10]
    
    def _generate_defect_map(self, img_array: np.ndarray, 
                             thermal_bridges: List, 
                             insulation_defects: List, 
                             air_leakage: List) -> Dict:
        """Generate a defect map overlay"""
        height, width = img_array.shape[:2]
        
        # Create zones for defect visualization
        zones = []
        
        for tb in thermal_bridges:
            loc = tb.get('location', {})
            zones.append({
                "type": "thermal_bridge",
                "color": "#EF4444",  # Red
                "coordinates": loc,
                "label": tb.get('description', 'Thermal bridge')[:30]
            })
        
        for defect in insulation_defects:
            loc = defect.get('location', {})
            zones.append({
                "type": "insulation_defect",
                "color": "#F59E0B",  # Orange/Warning
                "coordinates": loc,
                "label": defect.get('description', 'Insulation defect')[:30]
            })
        
        for leak in air_leakage:
            loc = leak.get('location', {})
            if isinstance(loc, dict):
                zones.append({
                    "type": "air_leakage",
                    "color": "#3B82F6",  # Blue
                    "coordinates": loc,
                    "label": leak.get('description', 'Air leakage')[:30]
                })
        
        return {
            "image_dimensions": {"width": int(width), "height": int(height)},
            "defect_zones": zones,
            "total_zones": len(zones)
        }
    
    def _calculate_performance_score(self, temp_analysis: Dict,
                                    thermal_bridges: List,
                                    insulation_defects: List,
                                    air_leakage: List) -> float:
        """Calculate overall thermal performance score (0-100)"""
        score = 100.0
        
        # Deduct for temperature uniformity issues
        uniformity = float(temp_analysis.get('uniformity_score', 100))
        score -= (100 - uniformity) * 0.3
        
        # Deduct for thermal bridges
        for tb in thermal_bridges:
            if tb.get('severity') == 'high':
                score -= 8
            else:
                score -= 4
        
        # Deduct for insulation defects
        for defect in insulation_defects:
            if defect.get('severity') == 'high':
                score -= 6
            else:
                score -= 3
        
        # Deduct for air leakage
        for leak in air_leakage:
            if leak.get('severity') == 'high':
                score -= 5
            else:
                score -= 2
        
        return float(max(0, min(100, round(score, 1))))
    
    def _get_severity(self, score: float) -> str:
        """Get severity level from score"""
        if score >= 80:
            return "good"
        elif score >= 60:
            return "moderate"
        elif score >= 40:
            return "significant"
        else:
            return "severe"
    
    def _generate_recommendations(self, thermal_bridges: List,
                                  insulation_defects: List,
                                  air_leakage: List) -> List[str]:
        """Generate recommendations based on detected issues"""
        recommendations = []
        
        if thermal_bridges:
            high_severity = sum(1 for tb in thermal_bridges if tb.get('severity') == 'high')
            if high_severity > 0:
                recommendations.append(
                    f"Address {high_severity} significant thermal bridge(s). Consider installing thermal break elements or additional insulation at junctions."
                )
            else:
                recommendations.append(
                    "Minor thermal bridging detected. Monitor and consider addressing during next renovation."
                )
        
        if insulation_defects:
            high_severity = sum(1 for d in insulation_defects if d.get('severity') == 'high')
            if high_severity > 0:
                recommendations.append(
                    f"Investigate {high_severity} significant insulation defect(s). May indicate gaps, compression, or moisture damage in insulation."
                )
            else:
                recommendations.append(
                    "Some temperature anomalies detected. Verify insulation continuity in affected areas."
                )
        
        if air_leakage:
            high_severity = sum(1 for a in air_leakage if a.get('severity') == 'high')
            if high_severity > 0:
                recommendations.append(
                    f"Air leakage detected in {high_severity} area(s). Perform blower door test and seal identified penetrations."
                )
            else:
                recommendations.append(
                    "Minor air leakage patterns observed. Check seals around windows, doors, and service penetrations."
                )
        
        if not recommendations:
            recommendations.append(
                "Thermal image shows generally good performance. Continue regular monitoring."
            )
        
        return recommendations


# Singleton instance
thermal_analyzer = ThermalImageAnalyzer()


def analyze_thermal_image(image_bytes: bytes, image_type: str = "exterior") -> Dict[str, Any]:
    """Convenience function to analyze a thermal image"""
    return thermal_analyzer.analyze_image(image_bytes, image_type)

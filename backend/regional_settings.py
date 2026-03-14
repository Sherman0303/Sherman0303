# Regional Settings and Utilities
# Handles currency, units, and automatic conversions based on location

from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass

# Comprehensive country to currency mapping
COUNTRY_CURRENCY_MAP = {
    # Europe - Eurozone
    "Austria": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Belgium": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Cyprus": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Estonia": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Finland": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "France": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Germany": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Greece": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Ireland": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Italy": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Latvia": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Lithuania": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Luxembourg": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Malta": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Netherlands": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Portugal": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Slovakia": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Slovenia": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Spain": {"code": "EUR", "symbol": "€", "name": "Euro"},
    "Croatia": {"code": "EUR", "symbol": "€", "name": "Euro"},
    
    # Europe - Non-Eurozone
    "United Kingdom": {"code": "GBP", "symbol": "£", "name": "British Pound"},
    "UK": {"code": "GBP", "symbol": "£", "name": "British Pound"},
    "Switzerland": {"code": "CHF", "symbol": "CHF", "name": "Swiss Franc"},
    "Norway": {"code": "NOK", "symbol": "kr", "name": "Norwegian Krone"},
    "Sweden": {"code": "SEK", "symbol": "kr", "name": "Swedish Krona"},
    "Denmark": {"code": "DKK", "symbol": "kr", "name": "Danish Krone"},
    "Poland": {"code": "PLN", "symbol": "zł", "name": "Polish Zloty"},
    "Czech Republic": {"code": "CZK", "symbol": "Kč", "name": "Czech Koruna"},
    "Czechia": {"code": "CZK", "symbol": "Kč", "name": "Czech Koruna"},
    "Hungary": {"code": "HUF", "symbol": "Ft", "name": "Hungarian Forint"},
    "Romania": {"code": "RON", "symbol": "lei", "name": "Romanian Leu"},
    "Bulgaria": {"code": "BGN", "symbol": "лв", "name": "Bulgarian Lev"},
    "Serbia": {"code": "RSD", "symbol": "din", "name": "Serbian Dinar"},
    "Albania": {"code": "ALL", "symbol": "L", "name": "Albanian Lek"},
    "North Macedonia": {"code": "MKD", "symbol": "ден", "name": "Macedonian Denar"},
    "Bosnia and Herzegovina": {"code": "BAM", "symbol": "KM", "name": "Convertible Mark"},
    "Moldova": {"code": "MDL", "symbol": "L", "name": "Moldovan Leu"},
    "Ukraine": {"code": "UAH", "symbol": "₴", "name": "Ukrainian Hryvnia"},
    "Russia": {"code": "RUB", "symbol": "₽", "name": "Russian Ruble"},
    "Belarus": {"code": "BYN", "symbol": "Br", "name": "Belarusian Ruble"},
    "Iceland": {"code": "ISK", "symbol": "kr", "name": "Icelandic Krona"},
    "Turkey": {"code": "TRY", "symbol": "₺", "name": "Turkish Lira"},
    
    # North America
    "United States": {"code": "USD", "symbol": "$", "name": "US Dollar"},
    "USA": {"code": "USD", "symbol": "$", "name": "US Dollar"},
    "Canada": {"code": "CAD", "symbol": "C$", "name": "Canadian Dollar"},
    "Mexico": {"code": "MXN", "symbol": "$", "name": "Mexican Peso"},
    
    # South America
    "Brazil": {"code": "BRL", "symbol": "R$", "name": "Brazilian Real"},
    "Argentina": {"code": "ARS", "symbol": "$", "name": "Argentine Peso"},
    "Chile": {"code": "CLP", "symbol": "$", "name": "Chilean Peso"},
    "Colombia": {"code": "COP", "symbol": "$", "name": "Colombian Peso"},
    "Peru": {"code": "PEN", "symbol": "S/", "name": "Peruvian Sol"},
    "Venezuela": {"code": "VES", "symbol": "Bs", "name": "Venezuelan Bolivar"},
    "Ecuador": {"code": "USD", "symbol": "$", "name": "US Dollar"},
    "Uruguay": {"code": "UYU", "symbol": "$", "name": "Uruguayan Peso"},
    "Paraguay": {"code": "PYG", "symbol": "₲", "name": "Paraguayan Guarani"},
    "Bolivia": {"code": "BOB", "symbol": "Bs", "name": "Bolivian Boliviano"},
    
    # Asia Pacific
    "Japan": {"code": "JPY", "symbol": "¥", "name": "Japanese Yen"},
    "China": {"code": "CNY", "symbol": "¥", "name": "Chinese Yuan"},
    "South Korea": {"code": "KRW", "symbol": "₩", "name": "South Korean Won"},
    "India": {"code": "INR", "symbol": "₹", "name": "Indian Rupee"},
    "Indonesia": {"code": "IDR", "symbol": "Rp", "name": "Indonesian Rupiah"},
    "Thailand": {"code": "THB", "symbol": "฿", "name": "Thai Baht"},
    "Vietnam": {"code": "VND", "symbol": "₫", "name": "Vietnamese Dong"},
    "Philippines": {"code": "PHP", "symbol": "₱", "name": "Philippine Peso"},
    "Malaysia": {"code": "MYR", "symbol": "RM", "name": "Malaysian Ringgit"},
    "Singapore": {"code": "SGD", "symbol": "S$", "name": "Singapore Dollar"},
    "Hong Kong": {"code": "HKD", "symbol": "HK$", "name": "Hong Kong Dollar"},
    "Taiwan": {"code": "TWD", "symbol": "NT$", "name": "New Taiwan Dollar"},
    "Pakistan": {"code": "PKR", "symbol": "₨", "name": "Pakistani Rupee"},
    "Bangladesh": {"code": "BDT", "symbol": "৳", "name": "Bangladeshi Taka"},
    "Sri Lanka": {"code": "LKR", "symbol": "Rs", "name": "Sri Lankan Rupee"},
    "Nepal": {"code": "NPR", "symbol": "Rs", "name": "Nepalese Rupee"},
    "Myanmar": {"code": "MMK", "symbol": "K", "name": "Myanmar Kyat"},
    "Cambodia": {"code": "KHR", "symbol": "៛", "name": "Cambodian Riel"},
    
    # Middle East
    "Saudi Arabia": {"code": "SAR", "symbol": "ر.س", "name": "Saudi Riyal"},
    "United Arab Emirates": {"code": "AED", "symbol": "د.إ", "name": "UAE Dirham"},
    "UAE": {"code": "AED", "symbol": "د.إ", "name": "UAE Dirham"},
    "Israel": {"code": "ILS", "symbol": "₪", "name": "Israeli Shekel"},
    "Qatar": {"code": "QAR", "symbol": "ر.ق", "name": "Qatari Riyal"},
    "Kuwait": {"code": "KWD", "symbol": "د.ك", "name": "Kuwaiti Dinar"},
    "Bahrain": {"code": "BHD", "symbol": "د.ب", "name": "Bahraini Dinar"},
    "Oman": {"code": "OMR", "symbol": "ر.ع", "name": "Omani Rial"},
    "Jordan": {"code": "JOD", "symbol": "د.ا", "name": "Jordanian Dinar"},
    "Lebanon": {"code": "LBP", "symbol": "ل.ل", "name": "Lebanese Pound"},
    "Iraq": {"code": "IQD", "symbol": "ع.د", "name": "Iraqi Dinar"},
    "Iran": {"code": "IRR", "symbol": "﷼", "name": "Iranian Rial"},
    "Egypt": {"code": "EGP", "symbol": "£", "name": "Egyptian Pound"},
    
    # Oceania
    "Australia": {"code": "AUD", "symbol": "A$", "name": "Australian Dollar"},
    "New Zealand": {"code": "NZD", "symbol": "NZ$", "name": "New Zealand Dollar"},
    
    # Africa
    "South Africa": {"code": "ZAR", "symbol": "R", "name": "South African Rand"},
    "Nigeria": {"code": "NGN", "symbol": "₦", "name": "Nigerian Naira"},
    "Kenya": {"code": "KES", "symbol": "KSh", "name": "Kenyan Shilling"},
    "Morocco": {"code": "MAD", "symbol": "د.م.", "name": "Moroccan Dirham"},
    "Algeria": {"code": "DZD", "symbol": "د.ج", "name": "Algerian Dinar"},
    "Tunisia": {"code": "TND", "symbol": "د.ت", "name": "Tunisian Dinar"},
    "Ghana": {"code": "GHS", "symbol": "₵", "name": "Ghanaian Cedi"},
    "Ethiopia": {"code": "ETB", "symbol": "Br", "name": "Ethiopian Birr"},
    "Tanzania": {"code": "TZS", "symbol": "TSh", "name": "Tanzanian Shilling"},
    "Uganda": {"code": "UGX", "symbol": "USh", "name": "Ugandan Shilling"},
}

# Countries that use Imperial units (primarily USA, UK uses a mix)
IMPERIAL_COUNTRIES = {
    "United States", "USA", "Liberia", "Myanmar"
}

# Countries that use a mix of metric and imperial
MIXED_UNIT_COUNTRIES = {
    "United Kingdom", "UK", "Canada"
}

# Default currency for unknown countries
DEFAULT_CURRENCY = {"code": "EUR", "symbol": "€", "name": "Euro"}

# Unit conversion factors
CONVERSIONS = {
    # Length
    "m_to_ft": 3.28084,
    "ft_to_m": 0.3048,
    "mm_to_in": 0.0393701,
    "in_to_mm": 25.4,
    "cm_to_in": 0.393701,
    "in_to_cm": 2.54,
    
    # Area
    "m2_to_ft2": 10.7639,
    "ft2_to_m2": 0.092903,
    
    # Volume
    "m3_to_ft3": 35.3147,
    "ft3_to_m3": 0.0283168,
    
    # Temperature
    # C_to_F: (C * 9/5) + 32
    # F_to_C: (F - 32) * 5/9
    
    # Energy
    "kwh_to_btu": 3412.14,
    "btu_to_kwh": 0.000293071,
    
    # U-value (W/m²K to BTU/hr·ft²·°F)
    "w_m2k_to_btu": 0.176110,
    "btu_to_w_m2k": 5.678263,
}


def get_currency_for_country(country: str) -> Dict[str, str]:
    """Get currency information for a given country"""
    return COUNTRY_CURRENCY_MAP.get(country, DEFAULT_CURRENCY)


def get_unit_system(country: str) -> str:
    """
    Determine the preferred unit system for a country
    Returns: 'metric', 'imperial', or 'mixed'
    """
    if country in IMPERIAL_COUNTRIES:
        return "imperial"
    elif country in MIXED_UNIT_COUNTRIES:
        return "mixed"
    return "metric"


def calculate_volume(floor_area: float, ceiling_height: float, num_floors: int = 1) -> float:
    """
    Calculate building internal volume in cubic meters
    
    Args:
        floor_area: Total floor area in m² (per floor)
        ceiling_height: Average ceiling height in meters
        num_floors: Number of floors
    
    Returns:
        Volume in m³
    """
    return round(floor_area * ceiling_height * num_floors, 2)


def calculate_volume_imperial(floor_area_ft2: float, ceiling_height_ft: float, num_floors: int = 1) -> float:
    """
    Calculate building internal volume in cubic feet
    
    Args:
        floor_area_ft2: Total floor area in ft² (per floor)
        ceiling_height_ft: Average ceiling height in feet
        num_floors: Number of floors
    
    Returns:
        Volume in ft³
    """
    return round(floor_area_ft2 * ceiling_height_ft * num_floors, 2)


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convert temperature between Celsius and Fahrenheit"""
    if from_unit == to_unit:
        return value
    if from_unit == "C" and to_unit == "F":
        return round((value * 9/5) + 32, 1)
    if from_unit == "F" and to_unit == "C":
        return round((value - 32) * 5/9, 1)
    return value


def convert_length(value: float, from_unit: str, to_unit: str) -> float:
    """Convert length between metric and imperial units"""
    conversions = {
        ("m", "ft"): CONVERSIONS["m_to_ft"],
        ("ft", "m"): CONVERSIONS["ft_to_m"],
        ("mm", "in"): CONVERSIONS["mm_to_in"],
        ("in", "mm"): CONVERSIONS["in_to_mm"],
        ("cm", "in"): CONVERSIONS["cm_to_in"],
        ("in", "cm"): CONVERSIONS["in_to_cm"],
    }
    if from_unit == to_unit:
        return value
    factor = conversions.get((from_unit, to_unit), 1)
    return round(value * factor, 4)


def convert_area(value: float, from_unit: str, to_unit: str) -> float:
    """Convert area between m² and ft²"""
    if from_unit == to_unit:
        return value
    if from_unit == "m2" and to_unit == "ft2":
        return round(value * CONVERSIONS["m2_to_ft2"], 2)
    if from_unit == "ft2" and to_unit == "m2":
        return round(value * CONVERSIONS["ft2_to_m2"], 2)
    return value


def convert_volume(value: float, from_unit: str, to_unit: str) -> float:
    """Convert volume between m³ and ft³"""
    if from_unit == to_unit:
        return value
    if from_unit == "m3" and to_unit == "ft3":
        return round(value * CONVERSIONS["m3_to_ft3"], 2)
    if from_unit == "ft3" and to_unit == "m3":
        return round(value * CONVERSIONS["ft3_to_m3"], 2)
    return value


def convert_u_value(value: float, from_unit: str, to_unit: str) -> float:
    """Convert U-value between W/m²K and BTU/hr·ft²·°F"""
    if from_unit == to_unit:
        return value
    if from_unit == "w_m2k" and to_unit == "btu":
        return round(value * CONVERSIONS["w_m2k_to_btu"], 4)
    if from_unit == "btu" and to_unit == "w_m2k":
        return round(value * CONVERSIONS["btu_to_w_m2k"], 4)
    return value


def get_regional_settings(country: str) -> Dict[str, Any]:
    """
    Get comprehensive regional settings for a country
    Includes currency, unit system, and display preferences
    """
    currency = get_currency_for_country(country)
    unit_system = get_unit_system(country)
    
    # Determine display units based on system
    if unit_system == "imperial":
        display_units = {
            "length": "ft",
            "length_small": "in",
            "area": "ft²",
            "volume": "ft³",
            "temperature": "°F",
            "u_value": "BTU/hr·ft²·°F",
            "energy": "BTU"
        }
    else:
        display_units = {
            "length": "m",
            "length_small": "mm",
            "area": "m²",
            "volume": "m³",
            "temperature": "°C",
            "u_value": "W/m²K",
            "energy": "kWh"
        }
    
    return {
        "country": country,
        "currency": currency,
        "unit_system": unit_system,
        "display_units": display_units,
        "is_metric": unit_system == "metric",
        "is_imperial": unit_system == "imperial",
        "is_mixed": unit_system == "mixed"
    }


def format_currency(amount: float, currency_info: Dict[str, str], decimals: int = 0) -> str:
    """Format a currency amount with the appropriate symbol"""
    symbol = currency_info.get("symbol", "€")
    if decimals == 0:
        return f"{symbol}{amount:,.0f}"
    return f"{symbol}{amount:,.{decimals}f}"


def get_all_currencies() -> list:
    """Get list of all unique currencies for dropdown selection"""
    seen = set()
    currencies = []
    for country, curr in COUNTRY_CURRENCY_MAP.items():
        code = curr["code"]
        if code not in seen:
            seen.add(code)
            currencies.append({
                "code": code,
                "symbol": curr["symbol"],
                "name": curr["name"]
            })
    return sorted(currencies, key=lambda x: x["code"])


# Building physics calculations that work globally
def calculate_heating_degree_days(avg_temp: float, base_temp: float = 15.5) -> float:
    """
    Calculate heating degree days
    Works with both Celsius and Fahrenheit (adjust base_temp accordingly)
    """
    if avg_temp < base_temp:
        return base_temp - avg_temp
    return 0


def calculate_cooling_degree_days(avg_temp: float, base_temp: float = 18.0) -> float:
    """
    Calculate cooling degree days
    """
    if avg_temp > base_temp:
        return avg_temp - base_temp
    return 0


def estimate_ach_from_blower_door(n50: float, building_type: str = "standard") -> float:
    """
    Estimate natural air changes per hour from blower door n50 result
    Uses Sherman-Grimsrud approximation
    
    n50: Air changes at 50 Pascal
    Returns: Estimated natural ACH
    """
    # Typical divisors based on building exposure
    divisors = {
        "exposed": 15,
        "standard": 20,
        "sheltered": 25,
        "airtight": 25
    }
    divisor = divisors.get(building_type, 20)
    return round(n50 / divisor, 2)


def calculate_ventilation_rate(volume_m3: float, ach: float) -> float:
    """
    Calculate ventilation rate in m³/h
    
    Args:
        volume_m3: Building volume in cubic meters
        ach: Air changes per hour
    
    Returns:
        Ventilation rate in m³/h
    """
    return round(volume_m3 * ach, 1)


def calculate_heat_loss_coefficient(
    wall_area: float, wall_u: float,
    roof_area: float, roof_u: float,
    floor_area: float, floor_u: float,
    window_area: float, window_u: float,
    door_area: float, door_u: float,
    volume: float, ach: float
) -> Dict[str, float]:
    """
    Calculate building heat loss coefficient (HLC)
    Returns breakdown by element and total
    
    All areas in m², U-values in W/m²K, volume in m³
    """
    # Fabric heat loss (transmission)
    wall_loss = wall_area * wall_u
    roof_loss = roof_area * roof_u
    floor_loss = floor_area * floor_u
    window_loss = window_area * window_u
    door_loss = door_area * door_u
    
    fabric_total = wall_loss + roof_loss + floor_loss + window_loss + door_loss
    
    # Ventilation heat loss
    # HLC_vent = 0.33 * n * V (where n=ACH, V=volume)
    ventilation_loss = 0.33 * ach * volume
    
    total_hlc = fabric_total + ventilation_loss
    
    return {
        "walls": round(wall_loss, 1),
        "roof": round(roof_loss, 1),
        "floor": round(floor_loss, 1),
        "windows": round(window_loss, 1),
        "doors": round(door_loss, 1),
        "fabric_total": round(fabric_total, 1),
        "ventilation": round(ventilation_loss, 1),
        "total_hlc": round(total_hlc, 1),
        "unit": "W/K"
    }

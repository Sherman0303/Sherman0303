import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';
import axios from 'axios';
import { API } from '@/App';

// Comprehensive country to currency mapping (client-side for instant responses)
const COUNTRY_CURRENCY_MAP = {
  // Europe - Eurozone
  "Austria": { code: "EUR", symbol: "€", name: "Euro" },
  "Belgium": { code: "EUR", symbol: "€", name: "Euro" },
  "Finland": { code: "EUR", symbol: "€", name: "Euro" },
  "France": { code: "EUR", symbol: "€", name: "Euro" },
  "Germany": { code: "EUR", symbol: "€", name: "Euro" },
  "Greece": { code: "EUR", symbol: "€", name: "Euro" },
  "Ireland": { code: "EUR", symbol: "€", name: "Euro" },
  "Italy": { code: "EUR", symbol: "€", name: "Euro" },
  "Netherlands": { code: "EUR", symbol: "€", name: "Euro" },
  "Portugal": { code: "EUR", symbol: "€", name: "Euro" },
  "Spain": { code: "EUR", symbol: "€", name: "Euro" },
  "Croatia": { code: "EUR", symbol: "€", name: "Euro" },
  
  // Europe - Non-Eurozone
  "United Kingdom": { code: "GBP", symbol: "£", name: "British Pound" },
  "UK": { code: "GBP", symbol: "£", name: "British Pound" },
  "Switzerland": { code: "CHF", symbol: "CHF", name: "Swiss Franc" },
  "Norway": { code: "NOK", symbol: "kr", name: "Norwegian Krone" },
  "Sweden": { code: "SEK", symbol: "kr", name: "Swedish Krona" },
  "Denmark": { code: "DKK", symbol: "kr", name: "Danish Krone" },
  "Poland": { code: "PLN", symbol: "zł", name: "Polish Zloty" },
  "Czech Republic": { code: "CZK", symbol: "Kč", name: "Czech Koruna" },
  "Czechia": { code: "CZK", symbol: "Kč", name: "Czech Koruna" },
  "Hungary": { code: "HUF", symbol: "Ft", name: "Hungarian Forint" },
  "Romania": { code: "RON", symbol: "lei", name: "Romanian Leu" },
  "Bulgaria": { code: "BGN", symbol: "лв", name: "Bulgarian Lev" },
  "Serbia": { code: "RSD", symbol: "din", name: "Serbian Dinar" },
  "Ukraine": { code: "UAH", symbol: "₴", name: "Ukrainian Hryvnia" },
  "Russia": { code: "RUB", symbol: "₽", name: "Russian Ruble" },
  "Turkey": { code: "TRY", symbol: "₺", name: "Turkish Lira" },
  
  // North America
  "United States": { code: "USD", symbol: "$", name: "US Dollar" },
  "USA": { code: "USD", symbol: "$", name: "US Dollar" },
  "Canada": { code: "CAD", symbol: "C$", name: "Canadian Dollar" },
  "Mexico": { code: "MXN", symbol: "$", name: "Mexican Peso" },
  
  // South America
  "Brazil": { code: "BRL", symbol: "R$", name: "Brazilian Real" },
  "Argentina": { code: "ARS", symbol: "$", name: "Argentine Peso" },
  "Chile": { code: "CLP", symbol: "$", name: "Chilean Peso" },
  "Colombia": { code: "COP", symbol: "$", name: "Colombian Peso" },
  
  // Asia Pacific
  "Japan": { code: "JPY", symbol: "¥", name: "Japanese Yen" },
  "China": { code: "CNY", symbol: "¥", name: "Chinese Yuan" },
  "South Korea": { code: "KRW", symbol: "₩", name: "South Korean Won" },
  "India": { code: "INR", symbol: "₹", name: "Indian Rupee" },
  "Indonesia": { code: "IDR", symbol: "Rp", name: "Indonesian Rupiah" },
  "Thailand": { code: "THB", symbol: "฿", name: "Thai Baht" },
  "Vietnam": { code: "VND", symbol: "₫", name: "Vietnamese Dong" },
  "Philippines": { code: "PHP", symbol: "₱", name: "Philippine Peso" },
  "Malaysia": { code: "MYR", symbol: "RM", name: "Malaysian Ringgit" },
  "Singapore": { code: "SGD", symbol: "S$", name: "Singapore Dollar" },
  
  // Middle East
  "Saudi Arabia": { code: "SAR", symbol: "ر.س", name: "Saudi Riyal" },
  "United Arab Emirates": { code: "AED", symbol: "د.إ", name: "UAE Dirham" },
  "UAE": { code: "AED", symbol: "د.إ", name: "UAE Dirham" },
  "Israel": { code: "ILS", symbol: "₪", name: "Israeli Shekel" },
  "Egypt": { code: "EGP", symbol: "£", name: "Egyptian Pound" },
  
  // Oceania
  "Australia": { code: "AUD", symbol: "A$", name: "Australian Dollar" },
  "New Zealand": { code: "NZD", symbol: "NZ$", name: "New Zealand Dollar" },
  
  // Africa
  "South Africa": { code: "ZAR", symbol: "R", name: "South African Rand" },
  "Nigeria": { code: "NGN", symbol: "₦", name: "Nigerian Naira" },
  "Kenya": { code: "KES", symbol: "KSh", name: "Kenyan Shilling" },
  "Morocco": { code: "MAD", symbol: "د.م.", name: "Moroccan Dirham" },
};

const DEFAULT_CURRENCY = { code: "GBP", symbol: "£", name: "British Pound" };

// Countries that use Imperial units
const IMPERIAL_COUNTRIES = new Set(["United States", "USA", "Liberia", "Myanmar"]);
const MIXED_UNIT_COUNTRIES = new Set(["United Kingdom", "UK", "Canada"]);

// Regional Settings Context
const RegionalSettingsContext = createContext(null);

export const useRegionalSettings = () => {
  const context = useContext(RegionalSettingsContext);
  if (!context) {
    throw new Error('useRegionalSettings must be used within RegionalSettingsProvider');
  }
  return context;
};

export const RegionalSettingsProvider = ({ children }) => {
  const [country, setCountry] = useState('United Kingdom');
  const [currency, setCurrency] = useState(DEFAULT_CURRENCY);
  const [unitSystem, setUnitSystem] = useState('mixed'); // 'metric', 'imperial', 'mixed' - UK uses mixed
  const [manualOverride, setManualOverride] = useState(false);

  // Update currency when country changes (unless manually overridden)
  useEffect(() => {
    if (!manualOverride && country) {
      const countryCurrency = COUNTRY_CURRENCY_MAP[country] || DEFAULT_CURRENCY;
      setCurrency(countryCurrency);
      
      // Also update unit system
      if (IMPERIAL_COUNTRIES.has(country)) {
        setUnitSystem('imperial');
      } else if (MIXED_UNIT_COUNTRIES.has(country)) {
        setUnitSystem('mixed');
      } else {
        setUnitSystem('metric');
      }
    }
  }, [country, manualOverride]);

  // Get currency for a specific country
  const getCurrencyForCountry = useCallback((countryName) => {
    return COUNTRY_CURRENCY_MAP[countryName] || DEFAULT_CURRENCY;
  }, []);

  // Get unit system for a specific country
  const getUnitSystemForCountry = useCallback((countryName) => {
    if (IMPERIAL_COUNTRIES.has(countryName)) return 'imperial';
    if (MIXED_UNIT_COUNTRIES.has(countryName)) return 'mixed';
    return 'metric';
  }, []);

  // Format currency amount
  const formatCurrency = useCallback((amount, decimals = 0, currencyOverride = null) => {
    const curr = currencyOverride || currency;
    if (decimals === 0) {
      return `${curr.symbol}${amount.toLocaleString()}`;
    }
    return `${curr.symbol}${amount.toLocaleString(undefined, { 
      minimumFractionDigits: decimals, 
      maximumFractionDigits: decimals 
    })}`;
  }, [currency]);

  // Calculate building volume
  const calculateVolume = useCallback((floorArea, ceilingHeight, numFloors = 1) => {
    const area = parseFloat(floorArea) || 0;
    const height = parseFloat(ceilingHeight) || 0;
    const floors = parseInt(numFloors) || 1;
    return (area * height * floors).toFixed(2);
  }, []);

  // Unit conversion functions
  const conversions = {
    // Length
    mToFt: (m) => (m * 3.28084).toFixed(2),
    ftToM: (ft) => (ft * 0.3048).toFixed(2),
    mmToIn: (mm) => (mm * 0.0393701).toFixed(2),
    inToMm: (inches) => (inches * 25.4).toFixed(2),
    
    // Area
    m2ToFt2: (m2) => (m2 * 10.7639).toFixed(2),
    ft2ToM2: (ft2) => (ft2 * 0.092903).toFixed(2),
    
    // Volume
    m3ToFt3: (m3) => (m3 * 35.3147).toFixed(2),
    ft3ToM3: (ft3) => (ft3 * 0.0283168).toFixed(2),
    
    // Temperature
    cToF: (c) => ((c * 9/5) + 32).toFixed(1),
    fToC: (f) => ((f - 32) * 5/9).toFixed(1),
    
    // U-value (W/m²K to BTU/hr·ft²·°F)
    wm2kToBtu: (w) => (w * 0.176110).toFixed(4),
    btuToWm2k: (btu) => (btu * 5.678263).toFixed(4),
  };

  // Get display units based on current unit system
  const getDisplayUnits = useCallback(() => {
    if (unitSystem === 'imperial') {
      return {
        length: 'ft',
        lengthSmall: 'in',
        area: 'ft²',
        volume: 'ft³',
        temperature: '°F',
        uValue: 'BTU/hr·ft²·°F',
        energy: 'BTU'
      };
    }
    return {
      length: 'm',
      lengthSmall: 'mm',
      area: 'm²',
      volume: 'm³',
      temperature: '°C',
      uValue: 'W/m²K',
      energy: 'kWh'
    };
  }, [unitSystem]);

  // Manual currency override
  const setCurrencyManually = useCallback((newCurrency) => {
    setCurrency(newCurrency);
    setManualOverride(true);
  }, []);

  // Reset to auto-detect
  const resetToAutoDetect = useCallback(() => {
    setManualOverride(false);
    if (country) {
      setCurrency(COUNTRY_CURRENCY_MAP[country] || DEFAULT_CURRENCY);
    }
  }, [country]);

  const value = {
    // State
    country,
    setCountry,
    currency,
    unitSystem,
    setUnitSystem,
    manualOverride,
    
    // Functions
    getCurrencyForCountry,
    getUnitSystemForCountry,
    formatCurrency,
    calculateVolume,
    setCurrencyManually,
    resetToAutoDetect,
    getDisplayUnits,
    conversions,
    
    // Constants
    isMetric: unitSystem === 'metric',
    isImperial: unitSystem === 'imperial',
    isMixed: unitSystem === 'mixed',
  };

  return (
    <RegionalSettingsContext.Provider value={value}>
      {children}
    </RegionalSettingsContext.Provider>
  );
};

// Hook for automatic volume calculation
export const useVolumeCalculation = (floorArea, ceilingHeight, numFloors = 1) => {
  const [volume, setVolume] = useState(0);
  const { unitSystem, conversions } = useRegionalSettings();

  useEffect(() => {
    const area = parseFloat(floorArea) || 0;
    const height = parseFloat(ceilingHeight) || 0;
    const floors = parseInt(numFloors) || 1;
    
    if (area > 0 && height > 0) {
      const calculatedVolume = area * height * floors;
      setVolume(calculatedVolume);
    } else {
      setVolume(0);
    }
  }, [floorArea, ceilingHeight, numFloors]);

  return {
    volumeM3: volume.toFixed(2),
    volumeFt3: conversions.m3ToFt3(volume),
    volume: unitSystem === 'imperial' ? conversions.m3ToFt3(volume) : volume.toFixed(2),
    unit: unitSystem === 'imperial' ? 'ft³' : 'm³'
  };
};

export default RegionalSettingsProvider;

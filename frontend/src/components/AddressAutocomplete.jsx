import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { MapPin, Loader2, Search, X } from 'lucide-react';

/**
 * AddressAutocomplete Component
 * Uses browser-based geocoding with Open-Meteo API (free, no API key needed)
 * Falls back to manual input if geocoding fails
 * 
 * Props:
 * - onAddressSelect: callback when address is selected
 * - placeholder: input placeholder text
 * - defaultValue: initial address value
 * - label: optional label text
 * - className: optional additional classes
 */
const AddressAutocomplete = ({ 
  onAddressSelect, 
  placeholder = "Start typing an address...",
  defaultValue = "",
  label = "Address",
  className = ""
}) => {
  const [inputValue, setInputValue] = useState(defaultValue);
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const inputRef = useRef(null);
  const debounceRef = useRef(null);

  // Debounced search function
  const searchLocations = useCallback(async (query) => {
    if (!query || query.length < 3) {
      setSuggestions([]);
      return;
    }

    setLoading(true);
    try {
      // Use Open-Meteo geocoding API (free, no key needed)
      const response = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(query)}&count=8&language=en&format=json`
      );
      
      if (response.ok) {
        const data = await response.json();
        const results = data.results || [];
        
        // Format results for display
        const formatted = results.map(result => ({
          id: `${result.latitude}-${result.longitude}`,
          name: result.name,
          fullAddress: [
            result.name,
            result.admin1, // State/Province
            result.country
          ].filter(Boolean).join(', '),
          city: result.name,
          admin1: result.admin1 || '',
          country: result.country,
          countryCode: result.country_code?.toUpperCase(),
          postcode: result.postcodes?.[0] || '',
          latitude: result.latitude,
          longitude: result.longitude,
          timezone: result.timezone
        }));
        
        setSuggestions(formatted);
      }
    } catch (error) {
      console.error('Geocoding error:', error);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  }, []);

  // Handle input change with debounce
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);
    setShowSuggestions(true);
    
    // Clear existing debounce
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }
    
    // Set new debounce
    debounceRef.current = setTimeout(() => {
      searchLocations(value);
    }, 300);
  };

  // Handle suggestion selection
  const handleSelect = (suggestion) => {
    setInputValue(suggestion.fullAddress);
    setShowSuggestions(false);
    setSuggestions([]);
    
    // Call the callback with structured address data
    if (onAddressSelect) {
      onAddressSelect({
        address: suggestion.fullAddress,
        city: suggestion.city,
        region: suggestion.admin1,
        country: suggestion.country,
        countryCode: suggestion.countryCode,
        postcode: suggestion.postcode,
        coordinates: {
          latitude: suggestion.latitude,
          longitude: suggestion.longitude
        },
        timezone: suggestion.timezone
      });
    }
  };

  // Handle clear button
  const handleClear = () => {
    setInputValue('');
    setSuggestions([]);
    setShowSuggestions(false);
    if (onAddressSelect) {
      onAddressSelect(null);
    }
    inputRef.current?.focus();
  };

  // Close suggestions when clicking outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (inputRef.current && !inputRef.current.parentElement.contains(e.target)) {
        setShowSuggestions(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Cleanup debounce on unmount
  useEffect(() => {
    return () => {
      if (debounceRef.current) {
        clearTimeout(debounceRef.current);
      }
    };
  }, []);

  return (
    <div className={`relative ${className}`}>
      {label && <Label className="mb-2 block">{label}</Label>}
      
      <div className="relative">
        <div className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Search className="w-4 h-4" />
          )}
        </div>
        
        <Input
          ref={inputRef}
          type="text"
          value={inputValue}
          onChange={handleInputChange}
          onFocus={() => inputValue.length >= 3 && setShowSuggestions(true)}
          placeholder={placeholder}
          className="pl-10 pr-10"
          data-testid="address-autocomplete-input"
        />
        
        {inputValue && (
          <button
            type="button"
            onClick={handleClear}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>
      
      {/* Suggestions dropdown */}
      {showSuggestions && suggestions.length > 0 && (
        <div className="absolute z-50 w-full mt-1 bg-popover border border-border rounded-md shadow-lg max-h-64 overflow-auto">
          {suggestions.map((suggestion) => (
            <button
              key={suggestion.id}
              type="button"
              onClick={() => handleSelect(suggestion)}
              className="w-full px-4 py-3 text-left hover:bg-accent flex items-start gap-3 border-b border-border last:border-b-0"
            >
              <MapPin className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
              <div>
                <div className="font-medium text-sm">{suggestion.name}</div>
                <div className="text-xs text-muted-foreground">
                  {[suggestion.admin1, suggestion.country].filter(Boolean).join(', ')}
                </div>
              </div>
            </button>
          ))}
        </div>
      )}
      
      {/* No results message */}
      {showSuggestions && !loading && inputValue.length >= 3 && suggestions.length === 0 && (
        <div className="absolute z-50 w-full mt-1 bg-popover border border-border rounded-md shadow-lg p-4 text-center text-sm text-muted-foreground">
          No locations found. Try a different search term.
        </div>
      )}
    </div>
  );
};

export default AddressAutocomplete;

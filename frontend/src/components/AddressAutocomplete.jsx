import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { MapPin, Loader2, Search, X, Navigation, CheckCircle2, AlertCircle } from 'lucide-react';

/**
 * Enhanced AddressAutocomplete Component with UK Postcode Support
 * 
 * Search hierarchy:
 * 1. Google Places API (if available)
 * 2. postcodes.io for UK postcodes
 * 3. Open-Meteo for city/place names
 * 4. Nominatim for general address search
 */
const AddressAutocomplete = ({ 
  onAddressSelect, 
  placeholder = "Enter UK address, postcode, or city...",
  defaultValue = "",
  label = "Building Address",
  className = "",
  googleApiKey = null,
  countryRestriction = "gb"
}) => {
  const [inputValue, setInputValue] = useState(defaultValue);
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedLocation, setSelectedLocation] = useState(null);
  const [apiStatus, setApiStatus] = useState('ready'); // 'ready', 'searching', 'error'
  const [searchMethod, setSearchMethod] = useState(''); // shows which API found results
  const inputRef = useRef(null);
  const debounceRef = useRef(null);
  const suggestionsRef = useRef(null);

  // Detect UK postcode pattern
  const isUKPostcode = (text) => {
    // UK postcode patterns: E15, E15 4DE, SW1A 1AA, etc.
    const postcodePattern = /^[A-Z]{1,2}[0-9][0-9A-Z]?\s*[0-9]?[A-Z]{0,2}$/i;
    return postcodePattern.test(text.trim());
  };

  // Extract postcode from text
  const extractPostcode = (text) => {
    const postcodePattern = /([A-Z]{1,2}[0-9][0-9A-Z]?\s*[0-9][A-Z]{2})/i;
    const match = text.match(postcodePattern);
    return match ? match[1].toUpperCase() : null;
  };

  // Search UK postcodes using postcodes.io (free, reliable)
  const searchUKPostcodes = async (query) => {
    try {
      // Clean the query - extract just the postcode part
      const cleanQuery = query.replace(/[^A-Za-z0-9\s]/g, '').trim();
      
      // Try autocomplete first
      const autocompleteResponse = await fetch(
        `https://api.postcodes.io/postcodes/${encodeURIComponent(cleanQuery)}/autocomplete`
      );
      
      if (autocompleteResponse.ok) {
        const data = await autocompleteResponse.json();
        if (data.result && data.result.length > 0) {
          // Fetch details for each postcode
          const results = await Promise.all(
            data.result.slice(0, 8).map(async (postcode) => {
              try {
                const detailsResponse = await fetch(
                  `https://api.postcodes.io/postcodes/${encodeURIComponent(postcode)}`
                );
                if (detailsResponse.ok) {
                  const details = await detailsResponse.json();
                  if (details.result) {
                    return {
                      id: postcode,
                      name: postcode,
                      fullAddress: `${postcode}, ${details.result.admin_ward || ''}, ${details.result.admin_district || ''}`.replace(/, ,/g, ','),
                      secondary: `${details.result.admin_district || ''}, ${details.result.region || ''}`,
                      city: details.result.admin_district || details.result.admin_ward || '',
                      region: details.result.region || '',
                      country: 'United Kingdom',
                      countryCode: 'GB',
                      postcode: postcode,
                      latitude: details.result.latitude,
                      longitude: details.result.longitude,
                      source: 'postcodes.io'
                    };
                  }
                }
              } catch (e) {
                console.warn('Error fetching postcode details:', e);
              }
              return null;
            })
          );
          return results.filter(Boolean);
        }
      }
      
      // Try direct lookup if autocomplete fails
      const directResponse = await fetch(
        `https://api.postcodes.io/postcodes/${encodeURIComponent(cleanQuery)}`
      );
      
      if (directResponse.ok) {
        const data = await directResponse.json();
        if (data.result) {
          return [{
            id: data.result.postcode,
            name: data.result.postcode,
            fullAddress: `${data.result.postcode}, ${data.result.admin_ward || ''}, ${data.result.admin_district || ''}`.replace(/, ,/g, ','),
            secondary: `${data.result.admin_district || ''}, ${data.result.region || ''}`,
            city: data.result.admin_district || data.result.admin_ward || '',
            region: data.result.region || '',
            country: 'United Kingdom',
            countryCode: 'GB',
            postcode: data.result.postcode,
            latitude: data.result.latitude,
            longitude: data.result.longitude,
            source: 'postcodes.io'
          }];
        }
      }
      
      return [];
    } catch (error) {
      console.warn('Postcode search error:', error);
      return [];
    }
  };

  // Search using Nominatim (OpenStreetMap) for addresses
  const searchWithNominatim = async (query) => {
    try {
      const response = await fetch(
        `https://nominatim.openstreetmap.org/search?` + 
        `q=${encodeURIComponent(query)}&` +
        `format=json&` +
        `addressdetails=1&` +
        `countrycodes=gb&` +
        `limit=8`,
        {
          headers: {
            'Accept': 'application/json',
            'User-Agent': 'RetrofitIQ Building Analysis'
          }
        }
      );
      
      if (response.ok) {
        const data = await response.json();
        return data.map(item => {
          const addr = item.address || {};
          const city = addr.city || addr.town || addr.village || addr.suburb || addr.county || '';
          const postcode = addr.postcode || '';
          
          return {
            id: item.place_id,
            name: item.display_name.split(',')[0],
            fullAddress: item.display_name,
            secondary: [city, postcode].filter(Boolean).join(', '),
            city: city,
            region: addr.county || addr.state || '',
            country: addr.country || 'United Kingdom',
            countryCode: addr.country_code?.toUpperCase() || 'GB',
            postcode: postcode,
            latitude: parseFloat(item.lat),
            longitude: parseFloat(item.lon),
            source: 'nominatim'
          };
        });
      }
      return [];
    } catch (error) {
      console.warn('Nominatim search error:', error);
      return [];
    }
  };

  // Search using Open-Meteo for cities/places
  const searchWithOpenMeteo = async (query) => {
    try {
      const searchQuery = query.includes('UK') || query.includes('United Kingdom') 
        ? query 
        : `${query} United Kingdom`;
      
      const response = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(searchQuery)}&count=10&language=en&format=json`
      );
      
      if (response.ok) {
        const data = await response.json();
        let results = data.results || [];
        
        // Filter and sort UK results first
        results = results
          .filter(r => r.country_code?.toUpperCase() === 'GB' || r.country === 'United Kingdom')
          .slice(0, 8);
        
        return results.map(result => ({
          id: `${result.latitude}-${result.longitude}`,
          name: result.name,
          fullAddress: [result.name, result.admin1, result.country].filter(Boolean).join(', '),
          secondary: [result.admin1, result.country].filter(Boolean).join(', '),
          city: result.name,
          region: result.admin1 || '',
          country: result.country || 'United Kingdom',
          countryCode: 'GB',
          postcode: result.postcodes?.[0] || '',
          latitude: result.latitude,
          longitude: result.longitude,
          source: 'openmeteo'
        }));
      }
      return [];
    } catch (error) {
      console.warn('Open-Meteo search error:', error);
      return [];
    }
  };

  // Combined search function with multiple fallbacks
  const searchLocations = useCallback(async (query) => {
    if (!query || query.length < 2) {
      setSuggestions([]);
      setShowSuggestions(false);
      return;
    }

    setLoading(true);
    setApiStatus('searching');
    setSearchMethod('');
    
    let results = [];
    
    try {
      // Check if query looks like a UK postcode
      const hasPostcode = isUKPostcode(query) || extractPostcode(query);
      
      if (hasPostcode) {
        // Priority 1: UK Postcode search via postcodes.io
        console.log('Searching UK postcodes for:', query);
        results = await searchUKPostcodes(query);
        if (results.length > 0) {
          setSearchMethod('postcodes.io');
        }
      }
      
      // Priority 2: Full address search via Nominatim
      if (results.length === 0 && query.length >= 3) {
        console.log('Searching Nominatim for:', query);
        results = await searchWithNominatim(query);
        if (results.length > 0) {
          setSearchMethod('nominatim');
        }
      }
      
      // Priority 3: City/place search via Open-Meteo
      if (results.length === 0 && query.length >= 3) {
        console.log('Searching Open-Meteo for:', query);
        results = await searchWithOpenMeteo(query);
        if (results.length > 0) {
          setSearchMethod('openmeteo');
        }
      }
      
      // If still no results, try postcode extraction from longer text
      if (results.length === 0) {
        const extractedPostcode = extractPostcode(query);
        if (extractedPostcode && extractedPostcode !== query) {
          console.log('Trying extracted postcode:', extractedPostcode);
          results = await searchUKPostcodes(extractedPostcode);
          if (results.length > 0) {
            setSearchMethod('postcodes.io (extracted)');
          }
        }
      }
      
      setSuggestions(results);
      setShowSuggestions(results.length > 0);
      setApiStatus(results.length > 0 ? 'ready' : 'error');
      
      if (results.length === 0) {
        console.log('No results found for:', query);
      }
      
    } catch (error) {
      console.error('Search error:', error);
      setApiStatus('error');
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  }, []);

  // Debounced search
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);
    setSelectedLocation(null);
    
    // Clear previous debounce
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }
    
    // Debounce the search
    debounceRef.current = setTimeout(() => {
      searchLocations(value);
    }, 300);
  };

  // Handle suggestion selection
  const handleSuggestionClick = (suggestion) => {
    setInputValue(suggestion.fullAddress || suggestion.name);
    setSelectedLocation(suggestion);
    setSuggestions([]);
    setShowSuggestions(false);
    
    // Call the callback with all address data
    if (onAddressSelect) {
      onAddressSelect({
        address: suggestion.fullAddress || suggestion.name,
        streetAddress: suggestion.name,
        city: suggestion.city,
        region: suggestion.region,
        country: suggestion.country,
        countryCode: suggestion.countryCode,
        postcode: suggestion.postcode,
        coordinates: {
          latitude: suggestion.latitude,
          longitude: suggestion.longitude
        }
      });
    }
  };

  // Clear selection
  const handleClear = () => {
    setInputValue('');
    setSelectedLocation(null);
    setSuggestions([]);
    setShowSuggestions(false);
    if (onAddressSelect) {
      onAddressSelect(null);
    }
    inputRef.current?.focus();
  };

  // Close suggestions on outside click
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (suggestionsRef.current && !suggestionsRef.current.contains(event.target) &&
          inputRef.current && !inputRef.current.contains(event.target)) {
        setShowSuggestions(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className={`relative ${className}`}>
      {label && (
        <Label className="mb-2 block">
          {label}
          {selectedLocation && (
            <span className="ml-2 text-xs text-green-600 font-medium">
              ✓ Location selected
            </span>
          )}
          {!selectedLocation && searchMethod && (
            <span className="ml-2 text-xs text-muted-foreground">
              (via {searchMethod})
            </span>
          )}
        </Label>
      )}
      
      <div className="relative">
        <div className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : selectedLocation ? (
            <CheckCircle2 className="w-4 h-4 text-green-500" />
          ) : (
            <Search className="w-4 h-4" />
          )}
        </div>
        
        <Input
          ref={inputRef}
          type="text"
          value={inputValue}
          onChange={handleInputChange}
          onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
          placeholder={placeholder}
          className={`pl-10 pr-10 ${selectedLocation ? 'border-green-500 bg-green-50/50' : ''}`}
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
      
      {/* Selected location display */}
      {selectedLocation && (
        <div className="mt-2 p-3 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-start gap-2">
            <MapPin className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm text-green-800 truncate">
                {selectedLocation.fullAddress || selectedLocation.name}
              </p>
              <div className="flex flex-wrap gap-x-4 gap-y-1 mt-1 text-xs text-green-700">
                {selectedLocation.postcode && (
                  <span>📮 {selectedLocation.postcode}</span>
                )}
                {selectedLocation.city && (
                  <span>🏙️ {selectedLocation.city}</span>
                )}
                {selectedLocation.latitude && selectedLocation.longitude && (
                  <span>📍 {selectedLocation.latitude.toFixed(4)}, {selectedLocation.longitude.toFixed(4)}</span>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
      
      {/* Suggestions dropdown */}
      {showSuggestions && suggestions.length > 0 && (
        <div 
          ref={suggestionsRef}
          className="absolute z-50 w-full mt-1 bg-card border border-border rounded-lg shadow-lg max-h-80 overflow-y-auto"
        >
          {suggestions.map((suggestion, index) => (
            <button
              key={suggestion.id || index}
              type="button"
              onClick={() => handleSuggestionClick(suggestion)}
              className="w-full px-4 py-3 text-left hover:bg-muted/50 flex items-start gap-3 border-b border-border last:border-0 transition-colors"
            >
              <MapPin className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
              <div className="flex-1 min-w-0">
                <p className="font-medium text-sm truncate">{suggestion.name}</p>
                <p className="text-xs text-muted-foreground truncate">{suggestion.secondary || suggestion.fullAddress}</p>
                {suggestion.postcode && suggestion.postcode !== suggestion.name && (
                  <span className="inline-block mt-1 text-[10px] px-1.5 py-0.5 bg-primary/10 text-primary rounded">
                    {suggestion.postcode}
                  </span>
                )}
              </div>
              {suggestion.latitude && suggestion.longitude && (
                <div className="text-[10px] text-muted-foreground text-right">
                  <Navigation className="w-3 h-3 inline-block mr-1" />
                  {suggestion.latitude.toFixed(2)}, {suggestion.longitude.toFixed(2)}
                </div>
              )}
            </button>
          ))}
        </div>
      )}
      
      {/* No results message */}
      {!loading && inputValue.length >= 3 && suggestions.length === 0 && showSuggestions === false && apiStatus === 'error' && (
        <div className="mt-2 p-3 bg-amber-50 border border-amber-200 rounded-lg">
          <div className="flex items-center gap-2 text-amber-700 text-sm">
            <AlertCircle className="w-4 h-4" />
            <span>No locations found. Try entering a UK postcode (e.g., SW1A 1AA) or city name.</span>
          </div>
        </div>
      )}
      
      {/* Help text */}
      {!selectedLocation && !loading && inputValue.length === 0 && (
        <p className="mt-1.5 text-xs text-muted-foreground">
          Enter a UK postcode (e.g., E15 4DE), street address, or city name
        </p>
      )}
    </div>
  );
};

export default AddressAutocomplete;

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { MapPin, Loader2, Search, X, Navigation, CheckCircle2, AlertCircle, Globe } from 'lucide-react';

/**
 * Global AddressAutocomplete Component
 * 
 * Search hierarchy:
 * 1. Nominatim (OpenStreetMap) for global addresses - PRIMARY
 * 2. Open-Meteo for global city/place names
 * 3. postcodes.io for UK postcodes (fast fallback)
 */
const AddressAutocomplete = ({ 
  onAddressSelect, 
  placeholder = "Enter address, city, or postcode...",
  defaultValue = "",
  label = "Building Address",
  className = "",
  googleApiKey = null,
  countryRestriction = null // null = global, "gb" = UK only
}) => {
  const [inputValue, setInputValue] = useState(defaultValue);
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedLocation, setSelectedLocation] = useState(null);
  const [apiStatus, setApiStatus] = useState('ready');
  const [searchMethod, setSearchMethod] = useState('');
  const inputRef = useRef(null);
  const debounceRef = useRef(null);
  const suggestionsRef = useRef(null);

  // Detect UK postcode pattern
  const isUKPostcode = (text) => {
    const postcodePattern = /^[A-Z]{1,2}[0-9][0-9A-Z]?\s*[0-9]?[A-Z]{0,2}$/i;
    return postcodePattern.test(text.trim());
  };

  // Extract UK postcode from text
  const extractUKPostcode = (text) => {
    const postcodePattern = /([A-Z]{1,2}[0-9][0-9A-Z]?\s*[0-9][A-Z]{2})/i;
    const match = text.match(postcodePattern);
    return match ? match[1].toUpperCase() : null;
  };

  // Search UK postcodes using postcodes.io (for UK-specific fast lookup)
  const searchUKPostcodes = async (query) => {
    try {
      const cleanQuery = query.replace(/[^A-Za-z0-9\s]/g, '').trim();
      
      // Try autocomplete first
      const autocompleteResponse = await fetch(
        `https://api.postcodes.io/postcodes/${encodeURIComponent(cleanQuery)}/autocomplete`
      );
      
      if (autocompleteResponse.ok) {
        const data = await autocompleteResponse.json();
        if (data.result && data.result.length > 0) {
          const results = await Promise.all(
            data.result.slice(0, 5).map(async (postcode) => {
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
                      secondary: `${details.result.admin_district || ''}, ${details.result.region || ''}, UK`,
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
      
      // Try direct lookup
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
            secondary: `${data.result.admin_district || ''}, ${data.result.region || ''}, UK`,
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

  // Search using Nominatim (OpenStreetMap) for GLOBAL addresses
  const searchWithNominatim = async (query, countryCode = null) => {
    try {
      let url = `https://nominatim.openstreetmap.org/search?` + 
        `q=${encodeURIComponent(query)}&` +
        `format=json&` +
        `addressdetails=1&` +
        `limit=10`;
      
      // Only add country restriction if explicitly set
      if (countryCode) {
        url += `&countrycodes=${countryCode}`;
      }
      
      const response = await fetch(url, {
        headers: {
          'Accept': 'application/json',
          'User-Agent': 'RetrofitIQ Building Analysis'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        return data.map(item => {
          const addr = item.address || {};
          const city = addr.city || addr.town || addr.village || addr.municipality || addr.suburb || addr.county || addr.state || '';
          const postcode = addr.postcode || '';
          const country = addr.country || '';
          const countryCode = addr.country_code?.toUpperCase() || '';
          
          return {
            id: item.place_id,
            name: item.display_name.split(',')[0],
            fullAddress: item.display_name,
            secondary: [city, country].filter(Boolean).join(', '),
            city: city,
            region: addr.county || addr.state || addr.region || '',
            country: country,
            countryCode: countryCode,
            postcode: postcode,
            latitude: parseFloat(item.lat),
            longitude: parseFloat(item.lon),
            source: 'nominatim',
            type: item.type || 'place'
          };
        });
      }
      return [];
    } catch (error) {
      console.warn('Nominatim search error:', error);
      return [];
    }
  };

  // Search using Open-Meteo for GLOBAL cities/places
  const searchWithOpenMeteo = async (query) => {
    try {
      const response = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(query)}&count=10&language=en&format=json`
      );
      
      if (response.ok) {
        const data = await response.json();
        let results = data.results || [];
        
        return results.map(result => ({
          id: `${result.latitude}-${result.longitude}`,
          name: result.name,
          fullAddress: [result.name, result.admin1, result.country].filter(Boolean).join(', '),
          secondary: [result.admin1, result.country].filter(Boolean).join(', '),
          city: result.name,
          region: result.admin1 || '',
          country: result.country || '',
          countryCode: result.country_code?.toUpperCase() || '',
          postcode: result.postcodes?.[0] || '',
          latitude: result.latitude,
          longitude: result.longitude,
          source: 'openmeteo',
          population: result.population || 0
        }));
      }
      return [];
    } catch (error) {
      console.warn('Open-Meteo search error:', error);
      return [];
    }
  };

  // Combined GLOBAL search function with multiple fallbacks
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
      // Check if query looks like a UK postcode (fast path)
      const hasUKPostcode = isUKPostcode(query) || extractUKPostcode(query);
      
      // Start parallel searches for speed
      const searchPromises = [];
      
      // Always search Nominatim (global addresses) - PRIMARY
      searchPromises.push(
        searchWithNominatim(query, countryRestriction).then(r => ({ source: 'nominatim', results: r }))
      );
      
      // Always search Open-Meteo (global cities)
      searchPromises.push(
        searchWithOpenMeteo(query).then(r => ({ source: 'openmeteo', results: r }))
      );
      
      // If looks like UK postcode, also search postcodes.io
      if (hasUKPostcode) {
        searchPromises.push(
          searchUKPostcodes(query).then(r => ({ source: 'postcodes.io', results: r }))
        );
      }
      
      // Wait for all searches
      const searchResults = await Promise.all(searchPromises);
      
      // Combine and deduplicate results
      const allResults = [];
      const seenLocations = new Set();
      
      // Priority order: postcodes.io (if UK postcode), then Nominatim, then Open-Meteo
      for (const { source, results: sourceResults } of searchResults) {
        for (const result of sourceResults) {
          // Create unique key based on coordinates (rounded to avoid duplicates)
          const locationKey = `${result.latitude?.toFixed(3)}_${result.longitude?.toFixed(3)}`;
          
          if (!seenLocations.has(locationKey)) {
            seenLocations.add(locationKey);
            allResults.push(result);
          }
        }
      }
      
      // Sort results: exact matches first, then by relevance
      allResults.sort((a, b) => {
        // Exact name match gets priority
        const aExact = a.name?.toLowerCase() === query.toLowerCase() ? 1 : 0;
        const bExact = b.name?.toLowerCase() === query.toLowerCase() ? 1 : 0;
        if (aExact !== bExact) return bExact - aExact;
        
        // Postcodes.io results get priority for postcode queries
        if (hasUKPostcode) {
          if (a.source === 'postcodes.io' && b.source !== 'postcodes.io') return -1;
          if (b.source === 'postcodes.io' && a.source !== 'postcodes.io') return 1;
        }
        
        // Then sort by population (for cities)
        return (b.population || 0) - (a.population || 0);
      });
      
      results = allResults.slice(0, 10);
      
      // Determine which source provided results
      if (results.length > 0) {
        const sources = [...new Set(results.map(r => r.source))];
        setSearchMethod(sources.join(', '));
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
  }, [countryRestriction]);

  // Debounced search
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);
    setSelectedLocation(null);
    
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }
    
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

  // Get country flag emoji
  const getCountryFlag = (countryCode) => {
    if (!countryCode || countryCode.length !== 2) return '🌍';
    const codePoints = countryCode
      .toUpperCase()
      .split('')
      .map(char => 127397 + char.charCodeAt(0));
    return String.fromCodePoint(...codePoints);
  };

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
            <Globe className="w-4 h-4" />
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
                {selectedLocation.country && (
                  <span>{getCountryFlag(selectedLocation.countryCode)} {selectedLocation.country}</span>
                )}
                {selectedLocation.city && (
                  <span>🏙️ {selectedLocation.city}</span>
                )}
                {selectedLocation.postcode && (
                  <span>📮 {selectedLocation.postcode}</span>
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
              <div className="flex-shrink-0 mt-0.5">
                <span className="text-lg">{getCountryFlag(suggestion.countryCode)}</span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-sm truncate">{suggestion.name}</p>
                <p className="text-xs text-muted-foreground truncate">{suggestion.secondary || suggestion.fullAddress}</p>
                <div className="flex items-center gap-2 mt-1">
                  {suggestion.postcode && suggestion.postcode !== suggestion.name && (
                    <span className="text-[10px] px-1.5 py-0.5 bg-primary/10 text-primary rounded">
                      {suggestion.postcode}
                    </span>
                  )}
                  <span className="text-[10px] text-muted-foreground">
                    via {suggestion.source}
                  </span>
                </div>
              </div>
              {suggestion.latitude && suggestion.longitude && (
                <div className="text-[10px] text-muted-foreground text-right flex-shrink-0">
                  <Navigation className="w-3 h-3 inline-block mr-1" />
                  {suggestion.latitude.toFixed(2)}, {suggestion.longitude.toFixed(2)}
                </div>
              )}
            </button>
          ))}
        </div>
      )}
      
      {/* No results message */}
      {!loading && inputValue.length >= 3 && suggestions.length === 0 && apiStatus === 'error' && (
        <div className="mt-2 p-3 bg-amber-50 border border-amber-200 rounded-lg">
          <div className="flex items-center gap-2 text-amber-700 text-sm">
            <AlertCircle className="w-4 h-4" />
            <span>No locations found. Try a different search term or city name.</span>
          </div>
        </div>
      )}
      
      {/* Help text */}
      {!selectedLocation && !loading && inputValue.length === 0 && (
        <p className="mt-1.5 text-xs text-muted-foreground">
          🌍 Search any city, address, or postcode worldwide
        </p>
      )}
    </div>
  );
};

export default AddressAutocomplete;

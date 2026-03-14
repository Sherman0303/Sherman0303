import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { MapPin, Loader2, Search, X, Navigation } from 'lucide-react';

/**
 * Enhanced AddressAutocomplete Component
 * Uses Google Places API for address prediction
 * Falls back to Open-Meteo geocoding if Google API unavailable
 * 
 * Props:
 * - onAddressSelect: callback when address is selected
 * - placeholder: input placeholder text
 * - defaultValue: initial address value
 * - label: optional label text
 * - className: optional additional classes
 * - googleApiKey: optional Google Places API key
 */
const AddressAutocomplete = ({ 
  onAddressSelect, 
  placeholder = "Start typing a UK address or postcode...",
  defaultValue = "",
  label = "Building Address",
  className = "",
  googleApiKey = null,
  countryRestriction = "gb" // Default to UK
}) => {
  const [inputValue, setInputValue] = useState(defaultValue);
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [useGoogleApi, setUseGoogleApi] = useState(false);
  const [googleLoaded, setGoogleLoaded] = useState(false);
  const [apiStatus, setApiStatus] = useState('initializing'); // 'initializing', 'google', 'fallback'
  const inputRef = useRef(null);
  const debounceRef = useRef(null);
  const autocompleteService = useRef(null);
  const placesService = useRef(null);
  const sessionToken = useRef(null);

  // Load Google Places API
  useEffect(() => {
    const initGooglePlaces = () => {
      try {
        autocompleteService.current = new window.google.maps.places.AutocompleteService();
        sessionToken.current = new window.google.maps.places.AutocompleteSessionToken();
        setGoogleLoaded(true);
        setUseGoogleApi(true);
        setApiStatus('google');
        console.log('Google Places API initialized successfully');
      } catch (err) {
        console.error('Google Places API initialization error:', err);
        setUseGoogleApi(false);
        setApiStatus('fallback');
      }
    };

    if (googleApiKey && !window.google?.maps?.places) {
      const script = document.createElement('script');
      script.src = `https://maps.googleapis.com/maps/api/js?key=${googleApiKey}&libraries=places`;
      script.async = true;
      script.defer = true;
      script.onload = () => {
        initGooglePlaces();
      };
      script.onerror = (err) => {
        console.log('Google Places API failed to load, using fallback');
        setUseGoogleApi(false);
        setApiStatus('fallback');
      };
      document.head.appendChild(script);
    } else if (window.google?.maps?.places) {
      initGooglePlaces();
    } else if (!googleApiKey) {
      console.log('No Google API key provided, using fallback');
      setApiStatus('fallback');
    }
  }, [googleApiKey]);

  // Search using Google Places API
  const searchWithGoogle = useCallback(async (query) => {
    if (!autocompleteService.current || !query || query.length < 2) {
      setSuggestions([]);
      return;
    }

    setLoading(true);
    
    try {
      // First try with UK restriction (optimized for UK addresses)
      autocompleteService.current.getPlacePredictions(
        {
          input: query,
          sessionToken: sessionToken.current,
          types: ['address', 'geocode'],
          componentRestrictions: { country: countryRestriction }
        },
        (predictions, status) => {
          setLoading(false);
          
          if (status === window.google.maps.places.PlacesServiceStatus.OK && predictions) {
            console.log(`Google Places returned ${predictions.length} results for: ${query}`);
            const formatted = predictions.map(prediction => ({
              id: prediction.place_id,
              placeId: prediction.place_id,
              name: prediction.structured_formatting?.main_text || prediction.description.split(',')[0],
              fullAddress: prediction.description,
              secondary: prediction.structured_formatting?.secondary_text || '',
              source: 'google'
            }));
            setSuggestions(formatted);
          } else if (status === window.google.maps.places.PlacesServiceStatus.ZERO_RESULTS) {
            console.log('No UK results, trying global search');
            // Try without country restriction
            autocompleteService.current.getPlacePredictions(
              {
                input: query,
                sessionToken: sessionToken.current,
                types: ['address', 'geocode']
              },
              (fallbackPredictions, fallbackStatus) => {
                if (fallbackStatus === window.google.maps.places.PlacesServiceStatus.OK && fallbackPredictions) {
                  const formatted = fallbackPredictions.map(prediction => ({
                    id: prediction.place_id,
                    placeId: prediction.place_id,
                    name: prediction.structured_formatting?.main_text || prediction.description.split(',')[0],
                    fullAddress: prediction.description,
                    secondary: prediction.structured_formatting?.secondary_text || '',
                    source: 'google'
                  }));
                  setSuggestions(formatted);
                } else {
                  // Fall back to Open-Meteo if Google returns no results
                  console.log('Google returned no results, falling back to Open-Meteo');
                  searchWithOpenMeteo(query);
                }
              }
            );
          } else if (status === window.google.maps.places.PlacesServiceStatus.REQUEST_DENIED) {
            console.error('Google Places API REQUEST_DENIED - check API key configuration');
            setApiStatus('fallback');
            setUseGoogleApi(false);
            searchWithOpenMeteo(query);
          } else {
            console.log('Google Places API status:', status);
            // Fall back to Open-Meteo
            searchWithOpenMeteo(query);
          }
        }
      );
    } catch (error) {
      console.error('Google Places error:', error);
      setLoading(false);
      // Fall back to Open-Meteo
      searchWithOpenMeteo(query);
    }
  }, [countryRestriction]);

  // Search using Open-Meteo (fallback)
  const searchWithOpenMeteo = useCallback(async (query) => {
    if (!query || query.length < 3) {
      setSuggestions([]);
      return;
    }

    setLoading(true);
    try {
      // Use UK-optimized search by appending "UK" to queries that look like postcodes
      const isUKPostcode = /^[A-Za-z]{1,2}[0-9][0-9A-Za-z]?\s*[0-9]?[A-Za-z]{0,2}$/i.test(query);
      const searchQuery = isUKPostcode ? `${query} United Kingdom` : query;
      
      const response = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(searchQuery)}&count=10&language=en&format=json`
      );
      
      if (response.ok) {
        const data = await response.json();
        let results = data.results || [];
        
        // Sort UK results first
        results = results.sort((a, b) => {
          const aIsUK = a.country_code?.toUpperCase() === 'GB';
          const bIsUK = b.country_code?.toUpperCase() === 'GB';
          if (aIsUK && !bIsUK) return -1;
          if (!aIsUK && bIsUK) return 1;
          return 0;
        });
        
        const formatted = results.map(result => ({
          id: `${result.latitude}-${result.longitude}`,
          name: result.name,
          fullAddress: [result.name, result.admin1, result.country].filter(Boolean).join(', '),
          secondary: [result.admin1, result.country].filter(Boolean).join(', '),
          city: result.name,
          admin1: result.admin1 || '',
          country: result.country,
          countryCode: result.country_code?.toUpperCase(),
          postcode: result.postcodes?.[0] || '',
          latitude: result.latitude,
          longitude: result.longitude,
          timezone: result.timezone,
          source: 'openmeteo'
        }));
        
        console.log(`Open-Meteo returned ${formatted.length} results for: ${query}`);
        setSuggestions(formatted);
      }
    } catch (error) {
      console.error('Geocoding error:', error);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  }, []);

  // Unified search function
  const searchLocations = useCallback((query) => {
    if (useGoogleApi && googleLoaded) {
      searchWithGoogle(query);
    } else {
      searchWithOpenMeteo(query);
    }
  }, [useGoogleApi, googleLoaded, searchWithGoogle, searchWithOpenMeteo]);

  // Handle input change with debounce
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);
    setShowSuggestions(true);
    
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }
    
    debounceRef.current = setTimeout(() => {
      searchLocations(value);
    }, 300);
  };

  // Get place details from Google (to extract full address components)
  const getGooglePlaceDetails = (placeId, callback) => {
    if (!window.google?.maps?.places) {
      callback(null);
      return;
    }

    // Create a temporary div for PlacesService
    if (!placesService.current) {
      const div = document.createElement('div');
      placesService.current = new window.google.maps.places.PlacesService(div);
    }

    placesService.current.getDetails(
      {
        placeId: placeId,
        fields: ['address_components', 'geometry', 'formatted_address', 'name'],
        sessionToken: sessionToken.current
      },
      (place, status) => {
        // Create new session token after a place selection
        sessionToken.current = new window.google.maps.places.AutocompleteSessionToken();
        
        if (status === window.google.maps.places.PlacesServiceStatus.OK && place) {
          // Extract address components
          const components = place.address_components || [];
          
          const findComponent = (types) => {
            const component = components.find(c => types.some(t => c.types.includes(t)));
            return component?.long_name || component?.short_name || '';
          };
          
          const findComponentShort = (types) => {
            const component = components.find(c => types.some(t => c.types.includes(t)));
            return component?.short_name || '';
          };

          // Extract all address components for UK addresses
          const streetNumber = findComponent(['street_number']);
          const route = findComponent(['route']);
          const locality = findComponent(['locality', 'postal_town']);
          const adminArea2 = findComponent(['administrative_area_level_2']); // County
          const adminArea1 = findComponent(['administrative_area_level_1']); // Region
          const country = findComponent(['country']);
          const countryCode = findComponentShort(['country']);
          const postcode = findComponent(['postal_code']);
          
          // Determine best city value (postal_town is most reliable for UK)
          const city = locality || adminArea2 || adminArea1 || '';
          
          // Build street address
          const streetAddress = [streetNumber, route].filter(Boolean).join(' ');

          const addressDetails = {
            address: place.formatted_address,
            streetNumber: streetNumber,
            street: route,
            streetAddress: streetAddress,
            city: city,
            region: adminArea1,
            county: adminArea2,
            country: country,
            countryCode: countryCode,
            postcode: postcode,
            coordinates: {
              latitude: place.geometry?.location?.lat(),
              longitude: place.geometry?.location?.lng()
            }
          };
          
          console.log('Google Place Details extracted:', addressDetails);
          callback(addressDetails);
        } else {
          console.error('Google Place Details failed:', status);
          callback(null);
        }
      }
    );
  };

  // Handle suggestion selection
  const handleSelect = async (suggestion) => {
    setInputValue(suggestion.fullAddress);
    setShowSuggestions(false);
    setSuggestions([]);
    
    if (suggestion.source === 'google' && suggestion.placeId) {
      // Get full details from Google
      getGooglePlaceDetails(suggestion.placeId, (details) => {
        if (details && onAddressSelect) {
          onAddressSelect(details);
        } else if (onAddressSelect) {
          // Fallback if details fetch fails
          onAddressSelect({
            address: suggestion.fullAddress,
            city: suggestion.name,
            coordinates: null
          });
        }
      });
    } else {
      // Open-Meteo result - already has all data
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
      {label && (
        <Label className="mb-2 block">
          {label}
          {apiStatus === 'google' && (
            <span className="ml-2 text-xs text-green-600 font-medium">(powered by Google)</span>
          )}
          {apiStatus === 'fallback' && (
            <span className="ml-2 text-xs text-amber-600">(using fallback search)</span>
          )}
        </Label>
      )}
      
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
          onFocus={() => inputValue.length >= 2 && setShowSuggestions(true)}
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
        <div className="absolute z-50 w-full mt-1 bg-popover border border-border rounded-md shadow-lg max-h-72 overflow-auto">
          {suggestions.map((suggestion) => (
            <button
              key={suggestion.id}
              type="button"
              onClick={() => handleSelect(suggestion)}
              className="w-full px-4 py-3 text-left hover:bg-accent flex items-start gap-3 border-b border-border last:border-b-0 transition-colors"
            >
              <MapPin className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
              <div className="flex-1 min-w-0">
                <div className="font-medium text-sm truncate">{suggestion.name}</div>
                <div className="text-xs text-muted-foreground truncate">
                  {suggestion.secondary || suggestion.fullAddress}
                </div>
              </div>
              {suggestion.source === 'google' && (
                <Navigation className="w-3 h-3 text-muted-foreground flex-shrink-0 mt-1" />
              )}
            </button>
          ))}
        </div>
      )}
      
      {/* No results message */}
      {showSuggestions && !loading && inputValue.length >= 2 && suggestions.length === 0 && (
        <div className="absolute z-50 w-full mt-1 bg-popover border border-border rounded-md shadow-lg p-4 text-center text-sm text-muted-foreground">
          No addresses found. Try entering a street name, city, or postcode.
        </div>
      )}
      
      {/* Hint text */}
      <p className="text-xs text-muted-foreground mt-1.5">
        Enter street address, city name, or postcode to search
      </p>
    </div>
  );
};

export default AddressAutocomplete;

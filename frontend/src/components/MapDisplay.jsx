import React, { useState, useEffect, useCallback } from 'react';
import { APIProvider, Map, AdvancedMarker, Pin } from '@vis.gl/react-google-maps';
import { MapPin, AlertCircle, ExternalLink } from 'lucide-react';
import { Button } from '@/components/ui/button';

/**
 * MapDisplay Component
 * Shows building location on Google Maps with a marker
 * Falls back to a static map image if no API key is configured
 * 
 * Props:
 * - latitude: number - Building latitude
 * - longitude: number - Building longitude
 * - address: string - Display address
 * - onLocationChange: function - Callback when user clicks on map to change location
 * - height: string - Map container height (default: "300px")
 * - interactive: boolean - Allow clicking to change location (default: false)
 */
const MapDisplay = ({ 
  latitude, 
  longitude, 
  address = "",
  onLocationChange,
  height = "300px",
  interactive = false
}) => {
  const apiKey = process.env.REACT_APP_GOOGLE_MAPS_API_KEY;
  const [mapError, setMapError] = useState(false);
  const [markerPosition, setMarkerPosition] = useState({ lat: latitude, lng: longitude });

  // Update marker position when props change
  useEffect(() => {
    if (latitude && longitude) {
      setMarkerPosition({ lat: latitude, lng: longitude });
    }
  }, [latitude, longitude]);

  // Handle map click for interactive mode
  const handleMapClick = useCallback((e) => {
    if (interactive && onLocationChange && e.detail?.latLng) {
      const { lat, lng } = e.detail.latLng;
      setMarkerPosition({ lat, lng });
      onLocationChange({ latitude: lat, longitude: lng });
    }
  }, [interactive, onLocationChange]);

  // If no coordinates provided, show placeholder
  if (!latitude || !longitude) {
    return (
      <div 
        className="rounded-lg border border-border bg-muted/50 flex items-center justify-center"
        style={{ height }}
      >
        <div className="text-center text-muted-foreground">
          <MapPin className="w-8 h-8 mx-auto mb-2 opacity-50" />
          <p className="text-sm">Select a location to display map</p>
        </div>
      </div>
    );
  }

  // If no API key or map error, show fallback with OpenStreetMap link
  if (!apiKey || apiKey === "YOUR_GOOGLE_MAPS_API_KEY" || mapError) {
    const osmUrl = `https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=16/${latitude}/${longitude}`;
    const staticMapUrl = `https://staticmap.openstreetmap.de/staticmap.php?center=${latitude},${longitude}&zoom=15&size=600x300&markers=${latitude},${longitude},red`;
    
    return (
      <div className="rounded-lg border border-border overflow-hidden" style={{ height }}>
        <div className="relative h-full">
          {/* Static map image from OpenStreetMap */}
          <img 
            src={staticMapUrl}
            alt={`Map showing ${address || 'building location'}`}
            className="w-full h-full object-cover"
            onError={() => setMapError(true)}
          />
          
          {/* Overlay with coordinates and link */}
          <div className="absolute bottom-0 left-0 right-0 bg-background/90 backdrop-blur-sm p-3 border-t border-border">
            <div className="flex items-center justify-between">
              <div className="text-sm">
                <span className="text-muted-foreground">Coordinates: </span>
                <span className="font-mono text-xs">{latitude.toFixed(5)}, {longitude.toFixed(5)}</span>
              </div>
              <a 
                href={osmUrl} 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-xs text-primary hover:underline flex items-center gap-1"
              >
                View on Map <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>
          
          {/* Info banner if no API key */}
          {(!apiKey || apiKey === "YOUR_GOOGLE_MAPS_API_KEY") && (
            <div className="absolute top-2 left-2 right-2">
              <div className="bg-amber-500/90 text-amber-950 text-xs px-3 py-2 rounded flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>Google Maps API key not configured. Using static map preview.</span>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }

  // Full Google Maps with marker
  return (
    <div className="rounded-lg border border-border overflow-hidden" style={{ height }}>
      <APIProvider apiKey={apiKey} onError={() => setMapError(true)}>
        <Map
          style={{ width: "100%", height: "100%" }}
          defaultCenter={markerPosition}
          center={markerPosition}
          defaultZoom={16}
          mapId="retrofitiq-map"
          gestureHandling="cooperative"
          disableDefaultUI={false}
          zoomControl={true}
          mapTypeControl={false}
          streetViewControl={false}
          fullscreenControl={true}
          onClick={handleMapClick}
        >
          <AdvancedMarker 
            position={markerPosition}
            title={address || "Building Location"}
          >
            <Pin
              background="#3B82F6"
              borderColor="#1E40AF"
              glyphColor="#FFFFFF"
              scale={1.2}
            />
          </AdvancedMarker>
        </Map>
      </APIProvider>
      
      {/* Coordinates display */}
      <div className="absolute bottom-0 left-0 right-0 bg-background/80 backdrop-blur-sm px-3 py-2 border-t border-border">
        <div className="flex items-center justify-between text-xs">
          <span className="text-muted-foreground">
            {address || `${markerPosition.lat.toFixed(5)}, ${markerPosition.lng.toFixed(5)}`}
          </span>
          {interactive && (
            <span className="text-primary">Click map to adjust location</span>
          )}
        </div>
      </div>
    </div>
  );
};

/**
 * MiniMapPreview - Smaller inline map preview
 * Uses OpenStreetMap static image (no API key needed)
 */
export const MiniMapPreview = ({ latitude, longitude, size = 150 }) => {
  if (!latitude || !longitude) return null;
  
  const staticMapUrl = `https://staticmap.openstreetmap.de/staticmap.php?center=${latitude},${longitude}&zoom=14&size=${size}x${size}&markers=${latitude},${longitude},red`;
  
  return (
    <div 
      className="rounded border border-border overflow-hidden"
      style={{ width: size, height: size }}
    >
      <img 
        src={staticMapUrl}
        alt="Location preview"
        className="w-full h-full object-cover"
      />
    </div>
  );
};

export default MapDisplay;

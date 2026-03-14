import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft, Globe, Thermometer, Euro, FileText, MapPin } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import AddressAutocomplete from '@/components/AddressAutocomplete';

const GlobalLocation = () => {
  const [loading, setLoading] = useState(false);
  const [selectedCountry, setSelectedCountry] = useState('');
  const [city, setCity] = useState('');
  const [coordinates, setCoordinates] = useState(null);
  const [result, setResult] = useState(null);

  const analyzeLocation = async () => {
    if (!selectedCountry || !city) {
      toast.error('Please select a location using the search');
      return;
    }
    
    setLoading(true);
    try {
      // If we have coordinates, use them for more accurate climate data
      if (coordinates) {
        const climateRes = await axios.get(`${API}/climate/by-coordinates`, {
          params: {
            latitude: coordinates.latitude,
            longitude: coordinates.longitude
          }
        });
        
        // Also get the global analysis
        const analysisRes = await axios.post(`${API}/global/analyze-location`, {
          country: selectedCountry,
          city: city,
          latitude: coordinates.latitude,
          longitude: coordinates.longitude
        });
        
        setResult({
          ...analysisRes.data,
          climate: climateRes.data,
          location: {
            city: city,
            country: selectedCountry,
            coordinates: coordinates
          }
        });
      } else {
        const res = await axios.post(`${API}/global/analyze-location`, {
          country: selectedCountry,
          city: city
        });
        setResult(res.data);
      }
      toast.success('Location analyzed');
    } catch (error) {
      toast.error('Analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddressSelect = (addressData) => {
    if (addressData) {
      setSelectedCountry(addressData.country || '');
      setCity(addressData.city || '');
      if (addressData.coordinates) {
        setCoordinates(addressData.coordinates);
      }
    } else {
      setSelectedCountry('');
      setCity('');
      setCoordinates(null);
    }
  };

  const getClimateColor = (type) => {
    switch (type) {
      case 'cold': return 'text-blue-500';
      case 'cool': return 'text-cyan-500';
      case 'moderate': return 'text-green-500';
      case 'mild': return 'text-amber-500';
      case 'warm': return 'text-orange-500';
      default: return 'text-muted-foreground';
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Globe className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                GLOBAL LOCATION
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            GLOBAL LOCATION ENGINE
          </h1>
          <p className="text-muted-foreground">
            Get climate data, cost factors, and building regulations for any location worldwide
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input */}
          <Card>
            <CardHeader>
              <CardTitle>Enter Location</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Global Address Autocomplete */}
              <AddressAutocomplete
                label="Search Location"
                placeholder="Enter city, address, or postcode (worldwide)..."
                onAddressSelect={handleAddressSelect}
              />
              
              {/* Show selected location details */}
              {selectedCountry && city && (
                <div className="p-3 bg-muted/50 rounded-lg text-sm">
                  <p><strong>Country:</strong> {selectedCountry}</p>
                  <p><strong>City:</strong> {city}</p>
                  {coordinates && (
                    <p><strong>Coordinates:</strong> {coordinates.latitude.toFixed(4)}, {coordinates.longitude.toFixed(4)}</p>
                  )}
                </div>
              )}

              <Button onClick={analyzeLocation} className="w-full" disabled={loading || !city} data-testid="analyze-btn">
                {loading ? 'Analyzing...' : 'Analyze Location'}
              </Button>

              <p className="text-xs text-muted-foreground">
                Uses Open-Meteo API for real-time climate data. Works for any city worldwide.
              </p>
            </CardContent>
          </Card>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && (
              <>
                {/* Location Info */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <MapPin className="w-5 h-5 text-primary" />
                      {result.location?.city}, {result.location?.country}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {result.location?.coordinates && (
                      <div className="text-sm text-muted-foreground mb-4">
                        Coordinates: {result.location.coordinates.latitude.toFixed(4)}°N, {result.location.coordinates.longitude.toFixed(4)}°E
                        {result.location.region && ` • ${result.location.region}`}
                      </div>
                    )}
                    
                    {result.status === 'estimated' && (
                      <div className="p-3 bg-amber-500/10 rounded text-sm mb-4">
                        Note: Using regional estimates as exact location data unavailable
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Climate Data */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Thermometer className="w-5 h-5 text-blue-500" />
                      Climate Data
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="p-3 bg-blue-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-blue-500">
                          {result.climate?.heating_degree_days || 'N/A'}
                        </div>
                        <div className="text-xs text-muted-foreground">Heating Degree Days</div>
                      </div>
                      <div className="p-3 bg-orange-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-orange-500">
                          {result.climate?.cooling_degree_days || 'N/A'}
                        </div>
                        <div className="text-xs text-muted-foreground">Cooling Degree Days</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.climate?.average_temperature || 'N/A'}°C
                        </div>
                        <div className="text-xs text-muted-foreground">Avg Temperature</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.climate?.design_temperature_winter || 'N/A'}°C
                        </div>
                        <div className="text-xs text-muted-foreground">Design Temp (Winter)</div>
                      </div>
                    </div>

                    {result.climate?.climate_zone && (
                      <div className="mt-4 p-3 bg-muted rounded">
                        <span className="text-sm text-muted-foreground">Climate Type: </span>
                        <span className={`font-bold ${getClimateColor(result.climate.climate_zone.type)}`}>
                          {result.climate.climate_zone.type?.toUpperCase()}
                        </span>
                        <span className="text-sm text-muted-foreground ml-4">
                          Heating demand: {result.climate.climate_zone.heating_demand}
                        </span>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Cost Factors */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Euro className="w-5 h-5 text-emerald-500" />
                      Cost Factors
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.cost_factors?.labor_factor?.toFixed(2) || 'N/A'}x
                        </div>
                        <div className="text-xs text-muted-foreground">Labor Factor</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          €{result.cost_factors?.base_labor_rate_eur || 'N/A'}/hr
                        </div>
                        <div className="text-xs text-muted-foreground">Base Labor Rate</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.cost_factors?.material_adjustment?.toFixed(2) || 'N/A'}x
                        </div>
                        <div className="text-xs text-muted-foreground">Material Factor</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-lg font-bold">
                          {result.cost_factors?.region?.replace(/_/g, ' ') || 'N/A'}
                        </div>
                        <div className="text-xs text-muted-foreground">Economic Region</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Energy Prices */}
                <Card>
                  <CardHeader>
                    <CardTitle>Energy Prices (EUR/kWh)</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="p-3 bg-yellow-500/10 rounded text-center">
                        <div className="text-xl font-bold">€{result.energy_prices?.electricity?.toFixed(2)}</div>
                        <div className="text-xs text-muted-foreground">Electricity</div>
                      </div>
                      <div className="p-3 bg-blue-500/10 rounded text-center">
                        <div className="text-xl font-bold">€{result.energy_prices?.gas?.toFixed(2)}</div>
                        <div className="text-xs text-muted-foreground">Gas</div>
                      </div>
                      <div className="p-3 bg-orange-500/10 rounded text-center">
                        <div className="text-xl font-bold">€{result.energy_prices?.oil?.toFixed(2)}</div>
                        <div className="text-xs text-muted-foreground">Oil</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Building Regulations */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="w-5 h-5 text-violet-500" />
                      Building Regulations
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {result.regulations?.requirements && (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                        <div className="p-3 bg-muted rounded text-center">
                          <div className="font-bold">{result.regulations.requirements.wall_u_max} W/m²K</div>
                          <div className="text-xs text-muted-foreground">Max Wall U</div>
                        </div>
                        <div className="p-3 bg-muted rounded text-center">
                          <div className="font-bold">{result.regulations.requirements.roof_u_max} W/m²K</div>
                          <div className="text-xs text-muted-foreground">Max Roof U</div>
                        </div>
                        <div className="p-3 bg-muted rounded text-center">
                          <div className="font-bold">{result.regulations.requirements.floor_u_max} W/m²K</div>
                          <div className="text-xs text-muted-foreground">Max Floor U</div>
                        </div>
                        <div className="p-3 bg-muted rounded text-center">
                          <div className="font-bold">{result.regulations.requirements.window_u_max} W/m²K</div>
                          <div className="text-xs text-muted-foreground">Max Window U</div>
                        </div>
                      </div>
                    )}
                    
                    <div className="flex gap-4 text-sm">
                      <div>
                        <span className="text-muted-foreground">EPC Required: </span>
                        <span className={result.regulations?.requirements?.epc_required ? 'text-emerald-500' : 'text-muted-foreground'}>
                          {result.regulations?.requirements?.epc_required ? 'Yes' : 'No'}
                        </span>
                      </div>
                      <div>
                        <span className="text-muted-foreground">Renewable Mandate: </span>
                        <span className={result.regulations?.requirements?.renewable_mandate ? 'text-emerald-500' : 'text-muted-foreground'}>
                          {result.regulations?.requirements?.renewable_mandate ? 'Yes' : 'No'}
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Performance Targets */}
                {result.performance_targets && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Climate-Adjusted Performance Targets</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                        <div className="p-3 bg-emerald-500/10 rounded text-center">
                          <div className="font-bold text-emerald-500">
                            {result.performance_targets.recommended_targets?.wall_u_target} W/m²K
                          </div>
                          <div className="text-xs text-muted-foreground">Target Wall U</div>
                        </div>
                        <div className="p-3 bg-emerald-500/10 rounded text-center">
                          <div className="font-bold text-emerald-500">
                            {result.performance_targets.recommended_targets?.window_u_target} W/m²K
                          </div>
                          <div className="text-xs text-muted-foreground">Target Window U</div>
                        </div>
                        <div className="p-3 bg-emerald-500/10 rounded text-center">
                          <div className="font-bold text-emerald-500">
                            {result.performance_targets.recommended_targets?.energy_target_kwh_m2} kWh/m²
                          </div>
                          <div className="text-xs text-muted-foreground">Target Energy</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Globe className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Enter a country and city to get location data</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default GlobalLocation;

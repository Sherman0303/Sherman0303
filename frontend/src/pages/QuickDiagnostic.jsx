import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Building2, ArrowLeft, Zap, Home, AlertTriangle, TrendingUp, ChevronRight, FileDown, MapPin } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import AddressAutocomplete from '@/components/AddressAutocomplete';

const WALL_TYPES = [
  { id: 'solid_brick', name: 'Solid Brick Wall', description: '225mm+ solid masonry' },
  { id: 'cavity_uninsulated', name: 'Cavity Wall (Uninsulated)', description: 'Empty cavity between leaves' },
  { id: 'cavity_insulated', name: 'Cavity Wall (Insulated)', description: 'Cavity with existing fill' },
  { id: 'timber_frame', name: 'Timber Frame', description: 'Stud frame with infill' },
  { id: 'concrete_panel', name: 'Concrete Panel', description: 'Precast or in-situ concrete' },
  { id: 'stone', name: 'Stone Wall', description: 'Traditional stone construction' }
];

const BUILDING_TYPES = [
  { id: 'detached_house', name: 'Detached House' },
  { id: 'semi_detached', name: 'Semi-Detached House' },
  { id: 'terraced', name: 'Terraced House' },
  { id: 'flat_low_rise', name: 'Flat (Low Rise)' },
  { id: 'flat_high_rise', name: 'Flat (High Rise)' },
  { id: 'bungalow', name: 'Bungalow' },
  { id: 'commercial', name: 'Commercial Building' }
];

const COUNTRIES = [
  { code: 'GB', name: 'United Kingdom' },
  { code: 'DE', name: 'Germany' },
  { code: 'FR', name: 'France' },
  { code: 'IE', name: 'Ireland' },
  { code: 'NL', name: 'Netherlands' }
];

// Google Places API key from environment
const googleApiKey = process.env.REACT_APP_GOOGLE_PLACES_API_KEY || null;

const QuickDiagnostic = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [coordinates, setCoordinates] = useState({ latitude: null, longitude: null });
  const [formData, setFormData] = useState({
    city: '',
    country: 'GB',
    postcode: '',
    latitude: null,
    longitude: null,
    building_type: '',
    year_built: '',
    floor_area_m2: '',
    wall_type: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const payload = {
        ...formData,
        year_built: parseInt(formData.year_built),
        floor_area_m2: parseFloat(formData.floor_area_m2)
      };
      
      const response = await axios.post(`${API}/quick-diagnostic`, payload);
      setResult(response.data);
      toast.success('Diagnostic complete!');
    } catch (error) {
      toast.error('Failed to run diagnostic');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getEPCColor = (rating) => {
    const colors = {
      'A+': 'bg-emerald-500', 'A': 'bg-green-500', 'B': 'bg-lime-500',
      'C': 'bg-yellow-500', 'D': 'bg-amber-500', 'E': 'bg-orange-500',
      'F': 'bg-red-500', 'G': 'bg-red-700'
    };
    return colors[rating] || 'bg-gray-500';
  };

  const downloadPDF = async () => {
    try {
      const payload = {
        ...formData,
        year_built: parseInt(formData.year_built),
        floor_area_m2: parseFloat(formData.floor_area_m2)
      };
      
      const response = await axios.post(`${API}/quick-diagnostic/pdf`, payload, {
        responseType: 'blob'
      });
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `quick_assessment_${formData.city.toLowerCase().replace(/\s+/g, '_')}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      toast.success('PDF report downloaded!');
    } catch (error) {
      toast.error('Failed to generate PDF');
      console.error(error);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Zap className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                QUICK DIAGNOSTIC
              </span>
            </div>
          </div>
          <Link to="/dashboard">
            <Button variant="outline" size="sm">Back to Dashboard</Button>
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            QUICK BUILDING DIAGNOSTIC
          </h1>
          <p className="text-muted-foreground">
            Get instant performance estimates based on minimal building information
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Home className="w-5 h-5" />
                Building Information
              </CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4">
                {/* Address Autocomplete */}
                <div className="space-y-2">
                  <AddressAutocomplete
                    label="Building Location"
                    placeholder="Start typing address, city or postcode..."
                    googleApiKey={googleApiKey}
                    onAddressSelect={(addressData) => {
                      if (addressData) {
                        // Map country name to country code
                        const countryCode = COUNTRIES.find(c => 
                          c.name.toLowerCase() === addressData.country?.toLowerCase() ||
                          c.code.toLowerCase() === addressData.countryCode?.toLowerCase()
                        )?.code || 'GB';
                        
                        setFormData(prev => ({
                          ...prev,
                          city: addressData.city || prev.city,
                          country: countryCode,
                          postcode: addressData.postcode || prev.postcode,
                          latitude: addressData.coordinates?.latitude || prev.latitude,
                          longitude: addressData.coordinates?.longitude || prev.longitude
                        }));
                        
                        if (addressData.coordinates) {
                          setCoordinates({
                            latitude: addressData.coordinates.latitude,
                            longitude: addressData.coordinates.longitude
                          });
                        }
                      }
                    }}
                  />
                </div>
                
                {/* Show captured location details */}
                {coordinates.latitude && coordinates.longitude && (
                  <div className="p-3 bg-green-500/10 rounded-lg border border-green-500/20 text-sm">
                    <div className="flex items-center gap-2 text-green-500 mb-1">
                      <MapPin className="w-4 h-4" />
                      <span className="font-medium">Location Captured</span>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-xs text-muted-foreground">
                      <span>City: {formData.city || '-'}</span>
                      <span>Country: {COUNTRIES.find(c => c.code === formData.country)?.name || formData.country}</span>
                      <span>Lat: {coordinates.latitude?.toFixed(4)}</span>
                      <span>Lng: {coordinates.longitude?.toFixed(4)}</span>
                    </div>
                  </div>
                )}

                {/* Manual override for city/country if needed */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>City</Label>
                    <Input
                      placeholder="e.g. London"
                      value={formData.city}
                      onChange={(e) => setFormData(prev => ({ ...prev, city: e.target.value }))}
                      required
                      data-testid="city-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Country</Label>
                    <Select
                      value={formData.country}
                      onValueChange={(v) => setFormData(prev => ({ ...prev, country: v }))}
                    >
                      <SelectTrigger data-testid="country-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {COUNTRIES.map(c => (
                          <SelectItem key={c.code} value={c.code}>{c.name}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="space-y-2">
                  <Label>Building Type</Label>
                  <Select
                    value={formData.building_type}
                    onValueChange={(v) => setFormData(prev => ({ ...prev, building_type: v }))}
                  >
                    <SelectTrigger data-testid="building-type-select">
                      <SelectValue placeholder="Select building type" />
                    </SelectTrigger>
                    <SelectContent>
                      {BUILDING_TYPES.map(t => (
                        <SelectItem key={t.id} value={t.id}>{t.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Year Built</Label>
                    <Input
                      type="number"
                      placeholder="e.g. 1960"
                      min="1800"
                      max="2025"
                      value={formData.year_built}
                      onChange={(e) => setFormData(prev => ({ ...prev, year_built: e.target.value }))}
                      required
                      data-testid="year-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      placeholder="e.g. 120"
                      min="10"
                      max="10000"
                      value={formData.floor_area_m2}
                      onChange={(e) => setFormData(prev => ({ ...prev, floor_area_m2: e.target.value }))}
                      required
                      data-testid="area-input"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label>Wall Construction Type</Label>
                  <Select
                    value={formData.wall_type}
                    onValueChange={(v) => setFormData(prev => ({ ...prev, wall_type: v }))}
                  >
                    <SelectTrigger data-testid="wall-type-select">
                      <SelectValue placeholder="Select wall type" />
                    </SelectTrigger>
                    <SelectContent>
                      {WALL_TYPES.map(t => (
                        <SelectItem key={t.id} value={t.id}>
                          <div>
                            <div className="font-medium">{t.name}</div>
                            <div className="text-xs text-muted-foreground">{t.description}</div>
                          </div>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <Button 
                  type="submit" 
                  className="w-full" 
                  disabled={loading || !formData.building_type || !formData.wall_type}
                  data-testid="run-diagnostic-btn"
                >
                  {loading ? 'Analyzing...' : 'Run Quick Diagnostic'}
                </Button>
              </form>
            </CardContent>
          </Card>

          {/* Results */}
          {result && (
            <div className="space-y-6">
              {/* Summary Card */}
              <Card className="border-primary/50">
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>Diagnostic Summary</span>
                    <span className={`px-3 py-1 rounded text-white text-sm ${getEPCColor(result.current_performance.epc_rating_estimate)}`}>
                      EPC {result.current_performance.epc_rating_estimate}
                    </span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4 mb-4">
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Energy Use</div>
                      <div className="text-xl font-bold">{result.current_performance.energy_intensity_kwh_m2} kWh/m²/yr</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Annual Cost</div>
                      <div className="text-xl font-bold">€{result.current_performance.estimated_annual_cost_eur.toLocaleString()}</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">CO₂ Emissions</div>
                      <div className="text-xl font-bold">{result.current_performance.co2_emissions_kg.toLocaleString()} kg/yr</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Quality</div>
                      <div className="text-xl font-bold capitalize">{result.diagnostic_summary.construction_quality}</div>
                    </div>
                  </div>
                  <Button 
                    onClick={downloadPDF} 
                    variant="outline" 
                    className="w-full gap-2"
                    data-testid="download-pdf-btn"
                  >
                    <FileDown className="w-4 h-4" />
                    Download PDF Report
                  </Button>
                </CardContent>
              </Card>

              {/* Issues */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="w-5 h-5 text-amber-500" />
                    Identified Issues
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {result.identified_issues.map((issue, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm">
                        <span className="text-amber-500 mt-1">•</span>
                        {issue}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>

              {/* Recommendations */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-emerald-500" />
                    Retrofit Recommendations
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {result.retrofit_recommendations.map((rec, i) => (
                      <div key={i} className="flex items-center justify-between p-3 bg-muted rounded">
                        <div>
                          <div className="font-medium">{rec.measure}</div>
                          <div className="text-sm text-muted-foreground">{rec.description}</div>
                        </div>
                        <div className="text-right">
                          <div className="text-emerald-500 font-bold">-{rec.estimated_saving_percent}%</div>
                          <div className={`text-xs px-2 py-0.5 rounded ${rec.priority === 'high' ? 'bg-red-500/20 text-red-400' : 'bg-amber-500/20 text-amber-400'}`}>
                            {rec.priority}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Potential After Retrofit */}
              <Card className="border-emerald-500/50 bg-emerald-500/5">
                <CardHeader>
                  <CardTitle>Potential After Retrofit</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Potential EPC</div>
                      <span className={`inline-block px-3 py-1 rounded text-white text-sm mt-1 ${getEPCColor(result.potential_after_retrofit.epc_rating_potential)}`}>
                        EPC {result.potential_after_retrofit.epc_rating_potential}
                      </span>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Energy Reduction</div>
                      <div className="text-xl font-bold text-emerald-500">{result.potential_after_retrofit.potential_savings_percent}%</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Annual Savings</div>
                      <div className="text-xl font-bold">€{result.potential_after_retrofit.annual_cost_savings_eur.toLocaleString()}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Est. Retrofit Cost</div>
                      <div className="text-xl font-bold">€{result.cost_estimate.low_eur.toLocaleString()} - €{result.cost_estimate.high_eur.toLocaleString()}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Next Steps */}
              <Card>
                <CardHeader>
                  <CardTitle>Next Steps</CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {result.next_steps.map((step, i) => (
                      <li key={i} className="flex items-center gap-2 text-sm">
                        <ChevronRight className="w-4 h-4 text-primary" />
                        {step}
                      </li>
                    ))}
                  </ul>
                  <div className="mt-4">
                    <Link to="/building/new">
                      <Button className="w-full" data-testid="full-assessment-btn">
                        Start Full Building Assessment
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {!result && (
            <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
              <div className="text-center text-muted-foreground">
                <Zap className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <p>Fill in the form to get instant diagnostic results</p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default QuickDiagnostic;

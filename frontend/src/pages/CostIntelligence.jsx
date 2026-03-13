import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft, Calculator, Euro, TrendingUp, Leaf, Clock, ChevronRight } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const PACKAGES = [
  { id: 'basic', name: 'Basic Retrofit', description: 'Essential improvements' },
  { id: 'standard', name: 'Standard Retrofit', description: 'Comprehensive fabric improvements' },
  { id: 'deep', name: 'Deep Retrofit', description: 'High-performance upgrade' },
  { id: 'passive', name: 'Passive House', description: 'Premium upgrade to Passive House level' }
];

const CostIntelligence = () => {
  const [loading, setLoading] = useState(false);
  const [countries, setCountries] = useState([]);
  const [cities, setCities] = useState([]);
  const [result, setResult] = useState(null);
  const [comparison, setComparison] = useState(null);
  
  const [formData, setFormData] = useState({
    country: 'UK',
    city: 'London',
    floor_area_m2: 100,
    wall_area_m2: '',
    window_area_m2: '',
    package: 'standard',
    current_energy_kwh: '',
    heating_fuel: 'gas'
  });

  useEffect(() => {
    loadCountries();
  }, []);

  useEffect(() => {
    if (formData.country) {
      loadCities(formData.country);
    }
  }, [formData.country]);

  const loadCountries = async () => {
    try {
      const res = await axios.get(`${API}/climate/locations`);
      setCountries(res.data);
    } catch (e) {
      console.error('Failed to load countries');
    }
  };

  const loadCities = async (country) => {
    try {
      const res = await axios.get(`${API}/climate/locations/${country}/cities`);
      setCities(res.data);
      if (res.data.length > 0 && !res.data.find(c => c.name === formData.city)) {
        setFormData(p => ({ ...p, city: res.data[0].name }));
      }
    } catch (e) {
      console.error('Failed to load cities');
    }
  };

  const estimateCosts = async () => {
    setLoading(true);
    try {
      const payload = {
        ...formData,
        floor_area_m2: parseFloat(formData.floor_area_m2),
        wall_area_m2: formData.wall_area_m2 ? parseFloat(formData.wall_area_m2) : null,
        window_area_m2: formData.window_area_m2 ? parseFloat(formData.window_area_m2) : null,
        current_energy_kwh: formData.current_energy_kwh ? parseFloat(formData.current_energy_kwh) : null
      };
      
      const [costRes, compareRes] = await Promise.all([
        axios.post(`${API}/cost/estimate`, payload),
        axios.post(`${API}/cost/compare-packages`, payload)
      ]);
      
      setResult(costRes.data);
      setComparison(compareRes.data);
      toast.success('Cost estimate complete');
    } catch (error) {
      toast.error('Estimation failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-EU', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(value);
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
              <Calculator className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                COST INTELLIGENCE
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT COST INTELLIGENCE
          </h1>
          <p className="text-muted-foreground">
            Estimate retrofit costs based on your location, building size, and retrofit scope
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Form */}
          <Card>
            <CardHeader>
              <CardTitle>Building Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Country</Label>
                  <Select
                    value={formData.country}
                    onValueChange={v => setFormData(p => ({ ...p, country: v }))}
                  >
                    <SelectTrigger data-testid="country-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {countries.map(c => (
                        <SelectItem key={c.code} value={c.code}>{c.code}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>City</Label>
                  <Select
                    value={formData.city}
                    onValueChange={v => setFormData(p => ({ ...p, city: v }))}
                  >
                    <SelectTrigger data-testid="city-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {cities.map(c => (
                        <SelectItem key={c.name} value={c.name}>{c.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="space-y-2">
                <Label>Floor Area (m²)</Label>
                <Input
                  type="number"
                  value={formData.floor_area_m2}
                  onChange={e => setFormData(p => ({ ...p, floor_area_m2: e.target.value }))}
                  data-testid="floor-area-input"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Wall Area (m², optional)</Label>
                  <Input
                    type="number"
                    placeholder="Auto estimate"
                    value={formData.wall_area_m2}
                    onChange={e => setFormData(p => ({ ...p, wall_area_m2: e.target.value }))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Window Area (m²)</Label>
                  <Input
                    type="number"
                    placeholder="Auto estimate"
                    value={formData.window_area_m2}
                    onChange={e => setFormData(p => ({ ...p, window_area_m2: e.target.value }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label>Retrofit Package</Label>
                <Select
                  value={formData.package}
                  onValueChange={v => setFormData(p => ({ ...p, package: v }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {PACKAGES.map(pkg => (
                      <SelectItem key={pkg.id} value={pkg.id}>
                        {pkg.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Heating Fuel</Label>
                <Select
                  value={formData.heating_fuel}
                  onValueChange={v => setFormData(p => ({ ...p, heating_fuel: v }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="gas">Gas</SelectItem>
                    <SelectItem value="oil">Oil</SelectItem>
                    <SelectItem value="electricity">Electricity</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Current Energy Use (kWh/year, optional)</Label>
                <Input
                  type="number"
                  placeholder="Auto estimate from area"
                  value={formData.current_energy_kwh}
                  onChange={e => setFormData(p => ({ ...p, current_energy_kwh: e.target.value }))}
                />
              </div>

              <Button onClick={estimateCosts} className="w-full" disabled={loading} data-testid="estimate-btn">
                {loading ? 'Calculating...' : 'Estimate Costs'}
              </Button>
            </CardContent>
          </Card>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && (
              <>
                {/* Summary Cards */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <Card className="bg-primary/5 border-primary/30">
                    <CardContent className="p-4 text-center">
                      <Euro className="w-6 h-6 mx-auto mb-2 text-primary" />
                      <div className="text-2xl font-bold">{formatCurrency(result.cost_breakdown.total_investment_eur)}</div>
                      <div className="text-xs text-muted-foreground">Total Investment</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-emerald-500/5 border-emerald-500/30">
                    <CardContent className="p-4 text-center">
                      <TrendingUp className="w-6 h-6 mx-auto mb-2 text-emerald-500" />
                      <div className="text-2xl font-bold text-emerald-500">{formatCurrency(result.energy_analysis.annual_cost_saving_eur)}</div>
                      <div className="text-xs text-muted-foreground">Annual Saving</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-amber-500/5 border-amber-500/30">
                    <CardContent className="p-4 text-center">
                      <Clock className="w-6 h-6 mx-auto mb-2 text-amber-500" />
                      <div className="text-2xl font-bold">{result.financial_analysis.simple_payback_years} yrs</div>
                      <div className="text-xs text-muted-foreground">Payback</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-green-500/5 border-green-500/30">
                    <CardContent className="p-4 text-center">
                      <Leaf className="w-6 h-6 mx-auto mb-2 text-green-500" />
                      <div className="text-2xl font-bold">{result.environmental_impact.co2_saving_kg_year} kg</div>
                      <div className="text-xs text-muted-foreground">CO₂/year saved</div>
                    </CardContent>
                  </Card>
                </div>

                {/* Cost Breakdown */}
                <Card>
                  <CardHeader>
                    <CardTitle>Cost Breakdown - {result.package.name}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {result.cost_breakdown.measures.map((m, i) => (
                        <div key={i} className="flex items-center justify-between p-3 bg-muted rounded">
                          <div>
                            <div className="font-medium">{m.material_id.replace(/_/g, ' ')}</div>
                            <div className="text-sm text-muted-foreground">
                              {m.quantity} {m.unit} • {m.labor_hours}h labor
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="font-bold">{formatCurrency(m.total_cost_eur)}</div>
                            <div className="text-xs text-muted-foreground">
                              Materials: {formatCurrency(m.material_cost_eur)}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                    
                    <div className="mt-4 pt-4 border-t border-border grid grid-cols-3 gap-4 text-center">
                      <div>
                        <div className="text-lg font-bold">{formatCurrency(result.cost_breakdown.total_material_cost_eur)}</div>
                        <div className="text-xs text-muted-foreground">Materials</div>
                      </div>
                      <div>
                        <div className="text-lg font-bold">{formatCurrency(result.cost_breakdown.total_labor_cost_eur)}</div>
                        <div className="text-xs text-muted-foreground">Labor ({result.cost_breakdown.total_labor_hours}h)</div>
                      </div>
                      <div>
                        <div className="text-lg font-bold">{formatCurrency(result.cost_breakdown.cost_per_m2_eur)}/m²</div>
                        <div className="text-xs text-muted-foreground">Cost per m²</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Financial Analysis */}
                <Card>
                  <CardHeader>
                    <CardTitle>Financial Analysis (25-year)</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="p-4 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">{formatCurrency(result.financial_analysis.npv_25yr_eur)}</div>
                        <div className="text-sm text-muted-foreground">Net Present Value</div>
                      </div>
                      <div className="p-4 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">{result.financial_analysis.return_on_investment_percent}%</div>
                        <div className="text-sm text-muted-foreground">Return on Investment</div>
                      </div>
                      <div className="p-4 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">{result.environmental_impact.co2_saving_tonnes_25yr}t</div>
                        <div className="text-sm text-muted-foreground">CO₂ saved (25yr)</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Package Comparison */}
                {comparison && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Compare All Packages</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {comparison.comparisons.map((pkg, i) => (
                          <div 
                            key={i} 
                            className={`p-4 rounded border ${
                              pkg.package.id === formData.package 
                                ? 'border-primary bg-primary/5' 
                                : 'border-border bg-muted'
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <div>
                                <div className="font-semibold">{pkg.package.name}</div>
                                <div className="text-sm text-muted-foreground">
                                  {pkg.package.energy_saving_percent}% energy saving
                                </div>
                              </div>
                              <div className="text-right">
                                <div className="font-bold">{formatCurrency(pkg.total_investment_eur)}</div>
                                <div className="text-sm text-emerald-500">
                                  +{formatCurrency(pkg.annual_saving_eur)}/yr
                                </div>
                              </div>
                              <div className="text-right">
                                <div className="text-sm">{pkg.payback_years} yr payback</div>
                                <div className="text-sm text-muted-foreground">
                                  NPV: {formatCurrency(pkg.npv_25yr_eur)}
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                      
                      {comparison.recommendation && (
                        <div className="mt-4 p-3 bg-emerald-500/10 rounded text-sm">
                          <strong>Recommendation:</strong> {comparison.recommendation.best_value} - {comparison.recommendation.reason}
                        </div>
                      )}
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Calculator className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Enter building details to estimate retrofit costs</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default CostIntelligence;

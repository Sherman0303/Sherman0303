import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { ArrowLeft, Landmark, CheckCircle, AlertCircle, ExternalLink, Euro, PoundSterling } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const MEASURES = [
  { id: 'cavity_wall_insulation', name: 'Cavity Wall Insulation' },
  { id: 'solid_wall_insulation', name: 'Solid Wall Insulation' },
  { id: 'loft_insulation', name: 'Loft Insulation' },
  { id: 'air_source_heat_pump', name: 'Air Source Heat Pump' },
  { id: 'ground_source_heat_pump', name: 'Ground Source Heat Pump' },
  { id: 'solar_pv', name: 'Solar PV' },
  { id: 'windows', name: 'Windows & Glazing' },
  { id: 'heating_controls', name: 'Heating Controls' }
];

const GrantChecker = () => {
  const [countries, setCountries] = useState([]);
  const [selectedCountry, setSelectedCountry] = useState('');
  const [countryData, setCountryData] = useState(null);
  const [eligibilityResult, setEligibilityResult] = useState(null);
  const [loading, setLoading] = useState(false);
  
  const [formData, setFormData] = useState({
    building_type: 'house',
    epc_rating: 'D',
    year_built: 1970,
    planned_measures: [],
    household_income: '',
    receives_benefits: false,
    on_gas_grid: true
  });

  useEffect(() => {
    loadCountries();
  }, []);

  const loadCountries = async () => {
    try {
      const response = await axios.get(`${API}/grants/countries`);
      setCountries(response.data);
    } catch (error) {
      toast.error('Failed to load countries');
    }
  };

  const loadCountryData = async (code) => {
    setSelectedCountry(code);
    try {
      const response = await axios.get(`${API}/grants/${code}`);
      setCountryData(response.data);
      setEligibilityResult(null);
    } catch (error) {
      toast.error('Failed to load grant data');
    }
  };

  const checkEligibility = async () => {
    if (formData.planned_measures.length === 0) {
      toast.error('Please select at least one planned measure');
      return;
    }
    
    setLoading(true);
    try {
      const response = await axios.post(`${API}/grants/check-eligibility`, {
        country_code: selectedCountry,
        ...formData,
        year_built: parseInt(formData.year_built),
        household_income: formData.household_income ? parseFloat(formData.household_income) : null
      });
      setEligibilityResult(response.data);
      toast.success('Eligibility check complete');
    } catch (error) {
      toast.error('Failed to check eligibility');
    } finally {
      setLoading(false);
    }
  };

  const toggleMeasure = (measureId) => {
    setFormData(prev => ({
      ...prev,
      planned_measures: prev.planned_measures.includes(measureId)
        ? prev.planned_measures.filter(m => m !== measureId)
        : [...prev.planned_measures, measureId]
    }));
  };

  const getCurrencyIcon = (currency) => {
    return currency === 'GBP' ? <PoundSterling className="w-4 h-4" /> : <Euro className="w-4 h-4" />;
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
              <Landmark className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                GRANT CHECKER
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT GRANT & REGULATION CHECKER
          </h1>
          <p className="text-muted-foreground">
            Find available grants and check regulation compliance for your retrofit project
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Country Selection & Form */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Select Country</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-2">
                  {countries.map(country => (
                    <button
                      key={country.code}
                      onClick={() => loadCountryData(country.code)}
                      className={`p-3 rounded border text-left transition-colors ${
                        selectedCountry === country.code
                          ? 'border-primary bg-primary/10'
                          : 'border-border hover:border-primary/50'
                      }`}
                    >
                      <div className="font-medium text-sm">{country.name}</div>
                      <div className="text-xs text-muted-foreground">{country.currency}</div>
                    </button>
                  ))}
                </div>
              </CardContent>
            </Card>

            {selectedCountry && (
              <Card>
                <CardHeader>
                  <CardTitle>Building Details</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>EPC Rating</Label>
                      <Select
                        value={formData.epc_rating}
                        onValueChange={v => setFormData(p => ({ ...p, epc_rating: v }))}
                      >
                        <SelectTrigger>
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {['A', 'B', 'C', 'D', 'E', 'F', 'G'].map(r => (
                            <SelectItem key={r} value={r}>EPC {r}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Year Built</Label>
                      <Input
                        type="number"
                        value={formData.year_built}
                        onChange={e => setFormData(p => ({ ...p, year_built: e.target.value }))}
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label>Household Income (optional)</Label>
                    <Input
                      type="number"
                      placeholder="Annual income"
                      value={formData.household_income}
                      onChange={e => setFormData(p => ({ ...p, household_income: e.target.value }))}
                    />
                  </div>

                  <div className="flex items-center gap-2">
                    <Checkbox
                      checked={formData.receives_benefits}
                      onCheckedChange={v => setFormData(p => ({ ...p, receives_benefits: v }))}
                    />
                    <Label>Receives qualifying benefits</Label>
                  </div>

                  <div className="flex items-center gap-2">
                    <Checkbox
                      checked={formData.on_gas_grid}
                      onCheckedChange={v => setFormData(p => ({ ...p, on_gas_grid: v }))}
                    />
                    <Label>Connected to gas grid</Label>
                  </div>

                  <div className="space-y-2">
                    <Label>Planned Measures</Label>
                    <div className="grid grid-cols-2 gap-2">
                      {MEASURES.map(m => (
                        <div key={m.id} className="flex items-center gap-2">
                          <Checkbox
                            checked={formData.planned_measures.includes(m.id)}
                            onCheckedChange={() => toggleMeasure(m.id)}
                          />
                          <span className="text-sm">{m.name}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <Button onClick={checkEligibility} className="w-full" disabled={loading}>
                    {loading ? 'Checking...' : 'Check Eligibility'}
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {countryData && (
              <>
                {/* Available Grants */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Available Grants in {countryData.country_name}</span>
                      <span className="text-sm text-muted-foreground">{countryData.currency}</span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {countryData.grants?.map((grant, i) => (
                        <div key={i} className="p-4 border border-border rounded">
                          <div className="flex items-start justify-between">
                            <div>
                              <h3 className="font-semibold">{grant.name}</h3>
                              <p className="text-sm text-muted-foreground">{grant.description}</p>
                            </div>
                            {grant.max_amount > 0 && (
                              <div className="text-right">
                                <div className="flex items-center gap-1 text-emerald-500 font-bold">
                                  {getCurrencyIcon(countryData.currency)}
                                  {grant.max_amount.toLocaleString()}
                                </div>
                                <div className="text-xs text-muted-foreground">max</div>
                              </div>
                            )}
                          </div>
                          <div className="mt-2 flex items-center gap-4">
                            <span className={`text-xs px-2 py-0.5 rounded ${
                              grant.status === 'active' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-gray-500/20'
                            }`}>
                              {grant.status}
                            </span>
                            <span className="text-xs text-muted-foreground">
                              Valid until: {grant.valid_until}
                            </span>
                            <a
                              href={grant.application_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-xs text-primary flex items-center gap-1 hover:underline"
                            >
                              Apply <ExternalLink className="w-3 h-3" />
                            </a>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                {/* Eligibility Results */}
                {eligibilityResult && (
                  <Card className="border-primary/50">
                    <CardHeader>
                      <CardTitle className="flex items-center justify-between">
                        <span>Your Eligibility Results</span>
                        {eligibilityResult.total_potential_funding > 0 && (
                          <span className="flex items-center gap-1 text-emerald-500">
                            {getCurrencyIcon(eligibilityResult.currency)}
                            {eligibilityResult.total_potential_funding.toLocaleString()} potential
                          </span>
                        )}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      {eligibilityResult.eligible_grants.length > 0 ? (
                        <div className="space-y-4">
                          {eligibilityResult.eligible_grants.map((grant, i) => (
                            <div key={i} className={`p-4 rounded border ${
                              grant.likelihood === 'high' ? 'border-emerald-500 bg-emerald-500/5' :
                              grant.likelihood === 'medium' ? 'border-amber-500 bg-amber-500/5' :
                              'border-border'
                            }`}>
                              <div className="flex items-start justify-between mb-2">
                                <div>
                                  <div className="flex items-center gap-2">
                                    {grant.likelihood === 'high' ? (
                                      <CheckCircle className="w-4 h-4 text-emerald-500" />
                                    ) : (
                                      <AlertCircle className="w-4 h-4 text-amber-500" />
                                    )}
                                    <h3 className="font-semibold">{grant.name}</h3>
                                  </div>
                                  <p className="text-sm text-muted-foreground">{grant.description}</p>
                                </div>
                                <span className={`text-xs px-2 py-1 rounded ${
                                  grant.likelihood === 'high' ? 'bg-emerald-500/20 text-emerald-400' :
                                  grant.likelihood === 'medium' ? 'bg-amber-500/20 text-amber-400' :
                                  'bg-gray-500/20'
                                }`}>
                                  {grant.likelihood.toUpperCase()}
                                </span>
                              </div>
                              
                              {grant.eligibility_notes.length > 0 && (
                                <div className="mt-2">
                                  <div className="text-xs text-muted-foreground mb-1">Matching criteria:</div>
                                  <ul className="text-sm space-y-1">
                                    {grant.eligibility_notes.map((note, j) => (
                                      <li key={j} className="flex items-center gap-1 text-emerald-500">
                                        <CheckCircle className="w-3 h-3" /> {note}
                                      </li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                              
                              {grant.barriers.length > 0 && (
                                <div className="mt-2">
                                  <div className="text-xs text-muted-foreground mb-1">Potential barriers:</div>
                                  <ul className="text-sm space-y-1">
                                    {grant.barriers.map((barrier, j) => (
                                      <li key={j} className="flex items-center gap-1 text-amber-500">
                                        <AlertCircle className="w-3 h-3" /> {barrier}
                                      </li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div className="text-center py-8 text-muted-foreground">
                          No matching grants found for your criteria
                        </div>
                      )}
                      
                      <p className="text-xs text-muted-foreground mt-4">
                        {eligibilityResult.disclaimer}
                      </p>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!countryData && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Landmark className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select a country to view available grants</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default GrantChecker;

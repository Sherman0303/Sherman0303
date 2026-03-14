import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Checkbox } from '@/components/ui/checkbox';
import { 
  ArrowLeft, Calculator, TrendingUp, DollarSign, Zap, 
  Clock, Award, Leaf, Shield, ChevronRight, Check
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { useRegionalSettings } from '@/context/RegionalSettingsContext';

const CostOptimisation = () => {
  const { currency, formatCurrency: formatRegionalCurrency } = useRegionalSettings();
  const [loading, setLoading] = useState(false);
  const [templates, setTemplates] = useState([]);
  const [measures, setMeasures] = useState([]);
  const [results, setResults] = useState(null);
  const [mode, setMode] = useState('compare'); // 'compare' or 'custom'
  
  const [buildingData, setBuildingData] = useState({
    floor_area_m2: 100,
    baseline_energy_kwh_m2: 200,
    year_built: 1970,
    energy_price_kwh: 0.15,
    currency: 'GBP'
  });
  
  // Update currency when regional settings change
  useEffect(() => {
    if (currency?.code) {
      setBuildingData(prev => ({ ...prev, currency: currency.code }));
    }
  }, [currency]);
  
  const [selectedScenarios, setSelectedScenarios] = useState(['quick_wins', 'standard_retrofit', 'deep_retrofit']);
  const [selectedMeasures, setSelectedMeasures] = useState([]);

  useEffect(() => {
    loadOptions();
  }, []);

  const loadOptions = async () => {
    try {
      const [templatesRes, measuresRes] = await Promise.all([
        axios.get(`${API}/cost-optimisation/templates`),
        axios.get(`${API}/cost-optimisation/measures`)
      ]);
      setTemplates(templatesRes.data.templates || []);
      setMeasures(measuresRes.data.measures || []);
    } catch (error) {
      console.error('Failed to load options:', error);
    }
  };

  const runComparison = async () => {
    if (selectedScenarios.length === 0) {
      toast.error('Select at least one scenario');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API}/cost-optimisation/compare`, {
        scenarios: selectedScenarios,
        ...buildingData
      });
      setResults(response.data);
      toast.success('Scenarios compared successfully');
    } catch (error) {
      toast.error('Comparison failed');
    } finally {
      setLoading(false);
    }
  };

  const runCustomSimulation = async () => {
    if (selectedMeasures.length === 0) {
      toast.error('Select at least one measure');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API}/cost-optimisation/simulate-custom`, {
        measures: selectedMeasures,
        scenario_name: 'Custom Package',
        ...buildingData
      });
      setResults({ scenarios: [response.data], recommended: response.data });
      toast.success('Custom scenario simulated');
    } catch (error) {
      toast.error('Simulation failed');
    } finally {
      setLoading(false);
    }
  };

  const toggleScenario = (id) => {
    setSelectedScenarios(prev => 
      prev.includes(id) ? prev.filter(s => s !== id) : [...prev, id]
    );
  };

  const toggleMeasure = (id) => {
    setSelectedMeasures(prev => 
      prev.includes(id) ? prev.filter(m => m !== id) : [...prev, id]
    );
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: buildingData.currency,
      maximumFractionDigits: 0
    }).format(value);
  };

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'low': return 'text-emerald-500 bg-emerald-500/10';
      case 'medium': return 'text-amber-500 bg-amber-500/10';
      case 'high': return 'text-red-500 bg-red-500/10';
      default: return 'text-muted-foreground bg-muted';
    }
  };

  const getEPCColor = (epc) => {
    const colors = {
      'A': 'bg-emerald-500', 'B': 'bg-green-500', 'C': 'bg-lime-500',
      'D': 'bg-yellow-500', 'E': 'bg-orange-500', 'F': 'bg-red-400', 'G': 'bg-red-600'
    };
    return colors[epc] || 'bg-muted';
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
                COST OPTIMISATION ENGINE
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT SIMULATION & COST OPTIMISATION
          </h1>
          <p className="text-muted-foreground">
            Compare scenarios, estimate costs, and find the optimal retrofit pathway
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Panel */}
          <div className="space-y-6">
            {/* Building Data */}
            <Card>
              <CardHeader>
                <CardTitle>Building Data</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      value={buildingData.floor_area_m2}
                      onChange={e => setBuildingData(p => ({...p, floor_area_m2: parseFloat(e.target.value) || 100}))}
                      data-testid="floor-area-input"
                    />
                  </div>
                  <div>
                    <Label>Year Built</Label>
                    <Input
                      type="number"
                      value={buildingData.year_built}
                      onChange={e => setBuildingData(p => ({...p, year_built: parseInt(e.target.value) || 1970}))}
                      data-testid="year-built-input"
                    />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label>Baseline kWh/m²</Label>
                    <Input
                      type="number"
                      value={buildingData.baseline_energy_kwh_m2}
                      onChange={e => setBuildingData(p => ({...p, baseline_energy_kwh_m2: parseFloat(e.target.value) || 200}))}
                      data-testid="baseline-energy-input"
                    />
                  </div>
                  <div>
                    <Label>Energy Price ({currency?.symbol || '£'}/kWh)</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={buildingData.energy_price_kwh}
                      onChange={e => setBuildingData(p => ({...p, energy_price_kwh: parseFloat(e.target.value) || 0.15}))}
                      data-testid="energy-price-input"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Mode Toggle */}
            <div className="flex gap-2">
              <Button 
                variant={mode === 'compare' ? 'default' : 'outline'} 
                className="flex-1"
                onClick={() => setMode('compare')}
              >
                Compare Scenarios
              </Button>
              <Button 
                variant={mode === 'custom' ? 'default' : 'outline'} 
                className="flex-1"
                onClick={() => setMode('custom')}
              >
                Custom Package
              </Button>
            </div>

            {/* Scenario Selection */}
            {mode === 'compare' ? (
              <Card>
                <CardHeader>
                  <CardTitle>Select Scenarios</CardTitle>
                  <CardDescription>Choose scenarios to compare</CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  {templates.map(t => (
                    <div key={t.id} className="flex items-start gap-3 p-2 rounded hover:bg-muted/50">
                      <Checkbox
                        id={t.id}
                        checked={selectedScenarios.includes(t.id)}
                        onCheckedChange={() => toggleScenario(t.id)}
                        data-testid={`scenario-${t.id}`}
                      />
                      <label htmlFor={t.id} className="flex-1 cursor-pointer">
                        <div className="font-medium text-sm">{t.name}</div>
                        <div className="text-xs text-muted-foreground">{t.description}</div>
                        <div className="text-xs text-primary mt-1">Target: {Math.round(t.target_saving * 100)}% saving</div>
                      </label>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ) : (
              <Card>
                <CardHeader>
                  <CardTitle>Select Measures</CardTitle>
                  <CardDescription>Build your own package</CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 max-h-[400px] overflow-y-auto">
                  {Object.entries(
                    measures.reduce((acc, m) => {
                      acc[m.category] = acc[m.category] || [];
                      acc[m.category].push(m);
                      return acc;
                    }, {})
                  ).map(([category, items]) => (
                    <div key={category} className="mb-3">
                      <div className="text-xs font-medium text-muted-foreground uppercase mb-2">{category}</div>
                      {items.map(m => (
                        <div key={m.id} className="flex items-center gap-2 py-1">
                          <Checkbox
                            id={m.id}
                            checked={selectedMeasures.includes(m.id)}
                            onCheckedChange={() => toggleMeasure(m.id)}
                          />
                          <label htmlFor={m.id} className="text-sm cursor-pointer flex-1">{m.name}</label>
                        </div>
                      ))}
                    </div>
                  ))}
                </CardContent>
              </Card>
            )}

            <Button 
              onClick={mode === 'compare' ? runComparison : runCustomSimulation}
              disabled={loading}
              className="w-full gap-2"
              data-testid="run-simulation-btn"
            >
              <Calculator className="w-4 h-4" />
              {loading ? 'Calculating...' : mode === 'compare' ? 'Compare Scenarios' : 'Simulate Package'}
            </Button>
          </div>

          {/* Results Panel */}
          <div className="lg:col-span-2 space-y-6">
            {results ? (
              <>
                {/* Recommended Scenario */}
                {results.recommended && (
                  <Card className="border-primary/50 bg-primary/5">
                    <CardHeader>
                      <div className="flex items-center gap-2">
                        <Award className="w-5 h-5 text-primary" />
                        <CardTitle>Recommended: {results.recommended.name}</CardTitle>
                      </div>
                      <CardDescription>{results.recommended.description}</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                        <div className="text-center p-3 bg-background rounded">
                          <DollarSign className="w-5 h-5 mx-auto mb-1 text-emerald-500" />
                          <div className="text-xl font-bold">{formatCurrency(results.recommended.total_investment)}</div>
                          <div className="text-xs text-muted-foreground">Investment</div>
                        </div>
                        <div className="text-center p-3 bg-background rounded">
                          <Clock className="w-5 h-5 mx-auto mb-1 text-blue-500" />
                          <div className="text-xl font-bold">{results.recommended.payback_years} yrs</div>
                          <div className="text-xs text-muted-foreground">Payback</div>
                        </div>
                        <div className="text-center p-3 bg-background rounded">
                          <Zap className="w-5 h-5 mx-auto mb-1 text-amber-500" />
                          <div className="text-xl font-bold">{results.recommended.energy_saving_percent}%</div>
                          <div className="text-xs text-muted-foreground">Energy Saving</div>
                        </div>
                        <div className="text-center p-3 bg-background rounded">
                          <Leaf className="w-5 h-5 mx-auto mb-1 text-green-500" />
                          <div className="text-xl font-bold">{results.recommended.carbon_reduction_percent}%</div>
                          <div className="text-xs text-muted-foreground">Carbon Cut</div>
                        </div>
                      </div>
                      <div className="flex items-center gap-4">
                        <div className="flex items-center gap-2">
                          <span className="text-sm">Post-retrofit EPC:</span>
                          <span className={`px-2 py-0.5 rounded text-white text-sm font-bold ${getEPCColor(results.recommended.post_retrofit_epc)}`}>
                            {results.recommended.post_retrofit_epc}
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-sm">Risk:</span>
                          <span className={`px-2 py-0.5 rounded text-xs font-medium capitalize ${getRiskColor(results.recommended.risk_level)}`}>
                            {results.recommended.risk_level}
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-sm">NPV (20yr):</span>
                          <span className={`font-bold ${results.recommended.npv_20_years >= 0 ? 'text-emerald-500' : 'text-red-500'}`}>
                            {formatCurrency(results.recommended.npv_20_years)}
                          </span>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* All Scenarios Comparison */}
                {results.scenarios && results.scenarios.length > 1 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Scenario Comparison</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                          <thead>
                            <tr className="border-b">
                              <th className="text-left py-2 px-2">Scenario</th>
                              <th className="text-right py-2 px-2">Investment</th>
                              <th className="text-right py-2 px-2">Saving/yr</th>
                              <th className="text-right py-2 px-2">Payback</th>
                              <th className="text-right py-2 px-2">NPV</th>
                              <th className="text-center py-2 px-2">EPC</th>
                              <th className="text-center py-2 px-2">Risk</th>
                            </tr>
                          </thead>
                          <tbody>
                            {results.scenarios.map((s, idx) => (
                              <tr key={idx} className="border-b last:border-0 hover:bg-muted/50">
                                <td className="py-3 px-2">
                                  <div className="font-medium">{s.name}</div>
                                  <div className="text-xs text-muted-foreground">{s.measures.length} measures</div>
                                </td>
                                <td className="text-right py-3 px-2 font-mono">{formatCurrency(s.total_investment)}</td>
                                <td className="text-right py-3 px-2 font-mono text-emerald-500">{formatCurrency(s.annual_cost_saving)}</td>
                                <td className="text-right py-3 px-2 font-mono">{s.payback_years} yrs</td>
                                <td className={`text-right py-3 px-2 font-mono ${s.npv_20_years >= 0 ? 'text-emerald-500' : 'text-red-500'}`}>
                                  {formatCurrency(s.npv_20_years)}
                                </td>
                                <td className="text-center py-3 px-2">
                                  <span className={`px-2 py-0.5 rounded text-white text-xs font-bold ${getEPCColor(s.post_retrofit_epc)}`}>
                                    {s.post_retrofit_epc}
                                  </span>
                                </td>
                                <td className="text-center py-3 px-2">
                                  <span className={`px-2 py-0.5 rounded text-xs capitalize ${getRiskColor(s.risk_level)}`}>
                                    {s.risk_level}
                                  </span>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Measure Details */}
                {results.recommended?.measure_details && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Included Measures</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        {results.recommended.measure_details.map((m, idx) => (
                          <div key={idx} className="flex items-center justify-between p-2 bg-muted/50 rounded">
                            <div className="flex items-center gap-2">
                              <Check className="w-4 h-4 text-primary" />
                              <span className="text-sm">{m.name}</span>
                            </div>
                            <div className="flex items-center gap-4 text-sm">
                              <span className="text-muted-foreground">{m.lifespan} yr lifespan</span>
                              <span className="font-mono">{formatCurrency(m.cost)}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </>
            ) : (
              <div className="flex items-center justify-center h-96 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Calculator className="w-16 h-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg mb-2">Configure your building and select scenarios</p>
                  <p className="text-sm">Compare investment costs, payback periods, and energy savings</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default CostOptimisation;

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft, Settings, Zap, Euro, Leaf, Target, CheckCircle } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const RetrofitOptimizer = () => {
  const [loading, setLoading] = useState(false);
  const [presets, setPresets] = useState([]);
  const [result, setResult] = useState(null);
  
  const [formData, setFormData] = useState({
    floor_area_m2: 100,
    u_wall: 1.5,
    u_roof: 2.0,
    u_floor: 0.7,
    u_window: 2.8,
    airtightness_ach50: 12,
    heating_efficiency: 0.85,
    energy_price_eur: 0.15,
    optimization_goal: 'balanced',
    max_budget: ''
  });

  useEffect(() => {
    loadPresets();
  }, []);

  const loadPresets = async () => {
    try {
      const res = await axios.get(`${API}/optimizer/presets`);
      setPresets(res.data);
    } catch (e) {
      console.error('Failed to load presets');
    }
  };

  const runOptimization = async () => {
    setLoading(true);
    try {
      const payload = {
        ...formData,
        floor_area_m2: parseFloat(formData.floor_area_m2),
        u_wall: parseFloat(formData.u_wall),
        u_roof: parseFloat(formData.u_roof),
        u_floor: parseFloat(formData.u_floor),
        u_window: parseFloat(formData.u_window),
        airtightness_ach50: parseFloat(formData.airtightness_ach50),
        heating_efficiency: parseFloat(formData.heating_efficiency),
        energy_price_eur: parseFloat(formData.energy_price_eur),
        max_budget: formData.max_budget ? parseFloat(formData.max_budget) : null
      };
      
      const res = await axios.post(`${API}/optimizer/optimize`, payload);
      setResult(res.data);
      toast.success('Optimization complete');
    } catch (error) {
      toast.error('Optimization failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-EU', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(value);
  };

  const getGoalIcon = (goal) => {
    switch (goal) {
      case 'cost': return Euro;
      case 'energy': return Zap;
      case 'carbon': return Leaf;
      default: return Target;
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
              <Settings className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT OPTIMIZER
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            DYNAMIC RETROFIT OPTIMIZATION
          </h1>
          <p className="text-muted-foreground">
            Find the optimal retrofit strategy based on your goals: cost, energy savings, or carbon reduction
          </p>
        </div>

        {/* Preset Selection */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {presets.map((preset) => {
            const Icon = getGoalIcon(preset.optimization_goal);
            const isSelected = formData.optimization_goal === preset.optimization_goal;
            return (
              <Card 
                key={preset.id}
                className={`cursor-pointer transition-all ${
                  isSelected ? 'border-primary bg-primary/5' : 'border-border hover:border-primary/50'
                }`}
                onClick={() => setFormData(p => ({ ...p, optimization_goal: preset.optimization_goal }))}
              >
                <CardContent className="p-4 text-center">
                  <Icon className={`w-8 h-8 mx-auto mb-2 ${isSelected ? 'text-primary' : 'text-muted-foreground'}`} />
                  <div className="font-semibold">{preset.name}</div>
                  <div className="text-xs text-muted-foreground mt-1">{preset.description}</div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Form */}
          <Card>
            <CardHeader>
              <CardTitle>Building Parameters</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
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
                  <Label>Wall U-value</Label>
                  <Input
                    type="number"
                    step="0.1"
                    value={formData.u_wall}
                    onChange={e => setFormData(p => ({ ...p, u_wall: e.target.value }))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Roof U-value</Label>
                  <Input
                    type="number"
                    step="0.1"
                    value={formData.u_roof}
                    onChange={e => setFormData(p => ({ ...p, u_roof: e.target.value }))}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Window U-value</Label>
                  <Input
                    type="number"
                    step="0.1"
                    value={formData.u_window}
                    onChange={e => setFormData(p => ({ ...p, u_window: e.target.value }))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Airtightness (ACH50)</Label>
                  <Input
                    type="number"
                    step="0.5"
                    value={formData.airtightness_ach50}
                    onChange={e => setFormData(p => ({ ...p, airtightness_ach50: e.target.value }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label>Energy Price (€/kWh)</Label>
                <Input
                  type="number"
                  step="0.01"
                  value={formData.energy_price_eur}
                  onChange={e => setFormData(p => ({ ...p, energy_price_eur: e.target.value }))}
                />
              </div>

              <div className="space-y-2">
                <Label>Max Budget (€, optional)</Label>
                <Input
                  type="number"
                  placeholder="No limit"
                  value={formData.max_budget}
                  onChange={e => setFormData(p => ({ ...p, max_budget: e.target.value }))}
                />
              </div>

              <Button onClick={runOptimization} className="w-full" disabled={loading} data-testid="optimize-btn">
                {loading ? 'Optimizing...' : 'Find Optimal Solution'}
              </Button>
            </CardContent>
          </Card>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && result.optimal_solution && (
              <>
                {/* Optimal Solution */}
                <Card className="border-2 border-primary">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-emerald-500" />
                      Optimal Solution ({result.optimization_goal})
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {/* Summary Stats */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                      <div className="p-3 bg-primary/10 rounded text-center">
                        <div className="text-2xl font-bold">{formatCurrency(result.optimal_solution.cost.total_eur)}</div>
                        <div className="text-xs text-muted-foreground">Investment</div>
                      </div>
                      <div className="p-3 bg-emerald-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-emerald-500">{result.optimal_solution.energy.saving_percent}%</div>
                        <div className="text-xs text-muted-foreground">Energy Saving</div>
                      </div>
                      <div className="p-3 bg-amber-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-amber-500">{result.optimal_solution.financial.payback_years} yr</div>
                        <div className="text-xs text-muted-foreground">Payback</div>
                      </div>
                      <div className="p-3 bg-green-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-green-500">{result.optimal_solution.carbon.carbon_payback_years} yr</div>
                        <div className="text-xs text-muted-foreground">Carbon Payback</div>
                      </div>
                    </div>

                    {/* Recommended Measures */}
                    <div className="space-y-2">
                      <div className="text-sm font-medium">Recommended Measures:</div>
                      <div className="flex flex-wrap gap-2">
                        {result.optimal_solution.measure_names?.map((measure, i) => (
                          <span key={i} className="px-3 py-1 bg-primary/20 text-primary rounded-full text-sm">
                            {measure}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Performance After */}
                    <div className="mt-4 pt-4 border-t border-border">
                      <div className="text-sm font-medium mb-2">Performance After Retrofit:</div>
                      <div className="grid grid-cols-4 gap-2 text-sm">
                        <div className="p-2 bg-muted rounded">
                          <div className="text-muted-foreground">Wall U</div>
                          <div className="font-medium">{result.optimal_solution.performance.u_wall} W/m²K</div>
                        </div>
                        <div className="p-2 bg-muted rounded">
                          <div className="text-muted-foreground">Roof U</div>
                          <div className="font-medium">{result.optimal_solution.performance.u_roof} W/m²K</div>
                        </div>
                        <div className="p-2 bg-muted rounded">
                          <div className="text-muted-foreground">Window U</div>
                          <div className="font-medium">{result.optimal_solution.performance.u_window} W/m²K</div>
                        </div>
                        <div className="p-2 bg-muted rounded">
                          <div className="text-muted-foreground">Airtightness</div>
                          <div className="font-medium">{result.optimal_solution.performance.airtightness_ach50} ACH50</div>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Alternatives */}
                {result.alternatives && result.alternatives.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Alternative Solutions</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {result.alternatives.map((alt, i) => (
                          <div key={i} className="p-4 bg-muted rounded-lg">
                            <div className="flex items-center justify-between mb-2">
                              <div className="flex flex-wrap gap-1">
                                {alt.measure_names?.slice(0, 3).map((m, j) => (
                                  <span key={j} className="text-xs px-2 py-0.5 bg-background rounded">
                                    {m}
                                  </span>
                                ))}
                                {alt.measure_names?.length > 3 && (
                                  <span className="text-xs px-2 py-0.5 bg-background rounded">
                                    +{alt.measure_names.length - 3} more
                                  </span>
                                )}
                              </div>
                            </div>
                            <div className="grid grid-cols-4 gap-2 text-sm">
                              <div>
                                <div className="text-muted-foreground">Investment</div>
                                <div className="font-medium">{formatCurrency(alt.cost.total_eur)}</div>
                              </div>
                              <div>
                                <div className="text-muted-foreground">Energy Saving</div>
                                <div className="font-medium text-emerald-500">{alt.energy.saving_percent}%</div>
                              </div>
                              <div>
                                <div className="text-muted-foreground">Payback</div>
                                <div className="font-medium">{alt.financial.payback_years} years</div>
                              </div>
                              <div>
                                <div className="text-muted-foreground">NPV (25yr)</div>
                                <div className="font-medium">{formatCurrency(alt.financial.npv_25yr)}</div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Meta */}
                <div className="text-sm text-muted-foreground text-center">
                  {result.candidates_evaluated} combinations evaluated
                </div>
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Settings className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Configure your building and optimization goal</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default RetrofitOptimizer;

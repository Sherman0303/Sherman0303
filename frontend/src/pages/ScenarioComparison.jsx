import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  ArrowLeft, GitCompare, TrendingDown, Banknote, Leaf, 
  ThermometerSun, Home, ChevronRight, CheckCircle, Star
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { useRegionalSettings } from '@/context/RegionalSettingsContext';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
  LineChart, Line, RadarChart, PolarGrid, PolarAngleAxis, Radar
} from 'recharts';

const EPC_COLORS = {
  'A': '#00A651', 'B': '#8CC63F', 'C': '#F7EC13', 
  'D': '#F7941D', 'E': '#F26522', 'F': '#ED1C24', 'G': '#B90018'
};

const ScenarioComparison = () => {
  const { buildingId } = useParams();
  const { formatCurrency, currency } = useRegionalSettings();
  const [loading, setLoading] = useState(false);
  const [comparing, setComparing] = useState(false);
  const [presets, setPresets] = useState([]);
  const [result, setResult] = useState(null);
  const [activeTab, setActiveTab] = useState('input');
  
  // Building parameters
  const [params, setParams] = useState({
    floor_area: 120,
    wall_area: 180,
    roof_area: 65,
    window_area: 24,
    volume: 300,
    wall_u_value: 1.8,
    roof_u_value: 0.6,
    floor_u_value: 0.8,
    window_u_value: 3.0,
    n50: 12,
    ventilation_type: 'natural',
    heating_degree_days: 2800,
    heating_efficiency: 0.85,
    energy_price: 0.12,
    co2_factor: 0.21,
    building_type: 'residential',
    year_built: 1975,
    location: 'Unknown'
  });

  useEffect(() => {
    loadPresets();
  }, []);

  const loadPresets = async () => {
    try {
      const res = await axios.get(`${API}/scenarios/presets`);
      setPresets(res.data);
    } catch (e) {
      console.error('Failed to load presets');
    }
  };

  const updateParam = (key, value) => {
    setParams(prev => ({ ...prev, [key]: value }));
  };

  const runComparison = async () => {
    setComparing(true);
    try {
      const res = await axios.post(`${API}/scenarios/compare`, params);
      setResult(res.data);
      setActiveTab('results');
      toast.success('Scenario comparison complete');
    } catch (e) {
      toast.error('Comparison failed');
    } finally {
      setComparing(false);
    }
  };

  const getEPCBadge = (rating) => (
    <Badge style={{ backgroundColor: EPC_COLORS[rating] || '#666' }} className="text-white font-bold">
      {rating}
    </Badge>
  );

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <GitCompare className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                SCENARIO COMPARISON
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/risk-assessment">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="w-4 h-4 mr-1" /> Risk Assessment
              </Button>
            </Link>
            <Link to="/retrofit-work-plan">
              <Button variant="outline" size="sm">
                Next: Work Plan <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT SCENARIO COMPARISON
          </h1>
          <p className="text-muted-foreground">
            Compare multiple retrofit strategies side-by-side to find the optimal solution
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="mb-6">
            <TabsTrigger value="input">Building Input</TabsTrigger>
            <TabsTrigger value="results" disabled={!result}>Comparison Results</TabsTrigger>
          </TabsList>

          {/* Input Tab */}
          <TabsContent value="input">
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Building Geometry</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="space-y-2">
                        <Label>Floor Area (m²)</Label>
                        <Input type="number" value={params.floor_area} onChange={e => updateParam('floor_area', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Wall Area (m²)</Label>
                        <Input type="number" value={params.wall_area} onChange={e => updateParam('wall_area', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Roof Area (m²)</Label>
                        <Input type="number" value={params.roof_area} onChange={e => updateParam('roof_area', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Window Area (m²)</Label>
                        <Input type="number" value={params.window_area} onChange={e => updateParam('window_area', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Volume (m³)</Label>
                        <Input type="number" value={params.volume} onChange={e => updateParam('volume', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Year Built</Label>
                        <Input type="number" value={params.year_built} onChange={e => updateParam('year_built', parseInt(e.target.value))} />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Current Performance</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="space-y-2">
                        <Label>Wall U-value (W/m²K)</Label>
                        <Input type="number" step="0.1" value={params.wall_u_value} onChange={e => updateParam('wall_u_value', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Roof U-value (W/m²K)</Label>
                        <Input type="number" step="0.1" value={params.roof_u_value} onChange={e => updateParam('roof_u_value', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Window U-value (W/m²K)</Label>
                        <Input type="number" step="0.1" value={params.window_u_value} onChange={e => updateParam('window_u_value', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Airtightness n50 (ACH)</Label>
                        <Input type="number" step="0.5" value={params.n50} onChange={e => updateParam('n50', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Heating Degree Days</Label>
                        <Input type="number" value={params.heating_degree_days} onChange={e => updateParam('heating_degree_days', parseFloat(e.target.value))} />
                      </div>
                      <div className="space-y-2">
                        <Label>Energy Price ({currency?.symbol || '£'}/kWh)</Label>
                        <Input type="number" step="0.01" value={params.energy_price} onChange={e => updateParam('energy_price', parseFloat(e.target.value))} />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Scenario Presets</CardTitle>
                    <CardDescription>Scenarios that will be compared</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    {presets.map((preset, index) => (
                      <div key={preset.id} className="p-3 bg-muted rounded flex items-start gap-3">
                        <Badge variant="outline">{index + 1}</Badge>
                        <div>
                          <p className="font-medium text-sm">{preset.name}</p>
                          <p className="text-xs text-muted-foreground">{preset.description}</p>
                        </div>
                      </div>
                    ))}
                  </CardContent>
                </Card>

                <Button 
                  className="w-full" 
                  size="lg"
                  onClick={runComparison}
                  disabled={comparing}
                  data-testid="compare-btn"
                >
                  {comparing ? 'Comparing...' : 'Compare Scenarios'}
                </Button>
              </div>
            </div>
          </TabsContent>

          {/* Results Tab */}
          <TabsContent value="results">
            {result && (
              <div className="space-y-6">
                {/* Optimal Recommendation */}
                {result.optimal_scenario && (
                  <Card className="border-primary">
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-4">
                        <div className="p-3 bg-primary/20 rounded-full">
                          <Star className="w-6 h-6 text-primary" />
                        </div>
                        <div>
                          <p className="text-sm text-muted-foreground">Recommended Scenario</p>
                          <p className="text-xl font-bold">{result.optimal_scenario.scenario}</p>
                          <p className="text-sm text-muted-foreground">{result.optimal_scenario.reason}</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Scenario Cards */}
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {result.scenarios.map((scenario, index) => (
                    <Card key={scenario.id} className={scenario.type === result.optimal_scenario?.type ? 'border-primary' : ''}>
                      <CardHeader className="pb-2">
                        <div className="flex items-center justify-between">
                          <CardTitle className="text-base">{scenario.name}</CardTitle>
                          {getEPCBadge(scenario.results.epc_rating)}
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <div className="flex justify-between text-sm">
                          <span className="text-muted-foreground">Energy:</span>
                          <span className="font-medium">{scenario.results.heating_demand_kwh_m2} kWh/m²</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-muted-foreground">Annual Cost:</span>
                          <span className="font-medium">{currency.symbol}{scenario.results.annual_heating_cost}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-muted-foreground">CO₂:</span>
                          <span className="font-medium">{scenario.results.annual_co2_kg} kg/yr</span>
                        </div>
                        <div className="border-t pt-3 mt-3">
                          <div className="flex justify-between text-sm">
                            <span className="text-muted-foreground">Retrofit Cost:</span>
                            <span className="font-bold text-primary">{currency.symbol}{scenario.costs.retrofit_cost.toLocaleString()}</span>
                          </div>
                          {scenario.costs.payback_years > 0 && scenario.costs.payback_years < 100 && (
                            <div className="flex justify-between text-sm mt-1">
                              <span className="text-muted-foreground">Payback:</span>
                              <span className="font-medium">{scenario.costs.payback_years} years</span>
                            </div>
                          )}
                        </div>
                        {scenario.improvements?.energy_reduction_percent > 0 && (
                          <Badge className="w-full justify-center bg-green-500/20 text-green-400">
                            {scenario.improvements.energy_reduction_percent}% energy reduction
                          </Badge>
                        )}
                      </CardContent>
                    </Card>
                  ))}
                </div>

                {/* Comparison Charts */}
                <div className="grid lg:grid-cols-2 gap-6">
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <TrendingDown className="w-5 h-5" />
                        Energy Demand Comparison
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={result.scenarios.map(s => ({
                            name: s.name.split(' ')[0],
                            energy: s.results.annual_heating_demand_kwh,
                            epc: s.results.epc_rating
                          }))}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                            <XAxis dataKey="name" stroke="#888" tick={{ fontSize: 11 }} />
                            <YAxis stroke="#888" />
                            <Tooltip contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }} />
                            <Bar dataKey="energy" fill="#3B82F6" radius={[4, 4, 0, 0]} name="kWh/year" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Banknote className="w-5 h-5" />
                        Cost vs Savings Analysis
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={result.scenarios.filter(s => s.costs.retrofit_cost > 0).map(s => ({
                            name: s.name.split(' ')[0],
                            cost: s.costs.retrofit_cost / 1000,
                            savings: (s.costs.annual_savings || 0)
                          }))}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                            <XAxis dataKey="name" stroke="#888" tick={{ fontSize: 11 }} />
                            <YAxis stroke="#888" />
                            <Tooltip contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }} />
                            <Legend />
                            <Bar dataKey="cost" fill="#EF4444" name={`Cost (k${currency?.symbol || '£'})`} radius={[4, 4, 0, 0]} />
                            <Bar dataKey="savings" fill="#22C55E" name={`Annual Savings (${currency?.symbol || '£'})`} radius={[4, 4, 0, 0]} />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* Detailed Comparison Table */}
                <Card>
                  <CardHeader>
                    <CardTitle>Detailed Comparison</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="border-b border-border">
                            <th className="text-left py-3 px-4">Metric</th>
                            {result.scenarios.map(s => (
                              <th key={s.id} className="text-center py-3 px-4">{s.name}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">EPC Rating</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">{getEPCBadge(s.results.epc_rating)}</td>
                            ))}
                          </tr>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">Energy (kWh/m²/yr)</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">{s.results.heating_demand_kwh_m2}</td>
                            ))}
                          </tr>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">Annual Cost ({currency.symbol})</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">{s.results.annual_heating_cost}</td>
                            ))}
                          </tr>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">CO₂ (kg/yr)</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">{s.results.annual_co2_kg}</td>
                            ))}
                          </tr>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">Retrofit Cost ({currency.symbol})</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4 font-bold">{s.costs.retrofit_cost.toLocaleString()}</td>
                            ))}
                          </tr>
                          <tr className="border-b border-border">
                            <td className="py-3 px-4 font-medium">Payback (years)</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">
                                {s.costs.payback_years > 0 && s.costs.payback_years < 100 ? s.costs.payback_years : '-'}
                              </td>
                            ))}
                          </tr>
                          <tr>
                            <td className="py-3 px-4 font-medium">Comfort Score</td>
                            {result.scenarios.map(s => (
                              <td key={s.id} className="text-center py-3 px-4">{s.results.comfort_score}/100</td>
                            ))}
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>
        </Tabs>
        
        {/* Bottom Navigation */}
        <div className="fixed bottom-0 left-0 right-0 bg-card/95 backdrop-blur-md border-t border-border py-4 px-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <Link to="/risk-assessment">
              <Button variant="outline" data-testid="nav-back-risk">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back: Risk Assessment
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Step 4 of 6</span>
              <div className="flex gap-1">
                {[1,2,3,4,5,6].map(step => (
                  <div 
                    key={step} 
                    className={`w-2 h-2 rounded-full ${step <= 4 ? 'bg-primary' : 'bg-muted'}`}
                  />
                ))}
              </div>
            </div>
            <Link to="/retrofit-work-plan">
              <Button data-testid="nav-next-workplan">
                Next: Work Plan <ChevronRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
        
        {/* Spacer for fixed bottom nav */}
        <div className="h-20"></div>
      </main>
    </div>
  );
};

export default ScenarioComparison;

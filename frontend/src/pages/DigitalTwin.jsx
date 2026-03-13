import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Slider } from '@/components/ui/slider';
import { ArrowLeft, Box, Zap, TrendingDown, BarChart3 } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const DigitalTwin = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  const [building, setBuilding] = useState({
    floor_area_m2: 100,
    num_floors: 2,
    floor_height_m: 2.7,
    u_wall: 1.5,
    u_roof: 2.0,
    u_floor: 0.7,
    u_window: 2.8,
    airtightness_ach50: 12,
    mvhr_efficiency: 0,
    heating_efficiency: 0.85,
    heating_degree_days: 2800
  });

  const runComparison = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/twin/standard-comparison`, building);
      setResult(res.data);
      toast.success('Comparison complete');
    } catch (error) {
      toast.error('Analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const formatEnergy = (value) => {
    return `${Math.round(value).toLocaleString()} kWh`;
  };

  const chartData = result ? [
    { name: 'Baseline', energy: result.baseline.energy_kwh, fill: '#f59e0b' },
    ...result.scenarios.map((s, i) => ({
      name: s.scenario_name.split(' ')[0],
      energy: s.energy_after_kwh,
      saving: s.energy_saving_percent,
      fill: ['#22c55e', '#3b82f6', '#8b5cf6', '#ec4899'][i] || '#6b7280'
    }))
  ] : [];

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Box className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                DIGITAL TWIN
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            BUILDING DIGITAL TWIN
          </h1>
          <p className="text-muted-foreground">
            Create a digital model of your building and simulate retrofit scenarios
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Building Parameters */}
          <Card>
            <CardHeader>
              <CardTitle>Building Parameters</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Floor Area (m²)</Label>
                <Input
                  type="number"
                  value={building.floor_area_m2}
                  onChange={e => setBuilding(p => ({ ...p, floor_area_m2: parseFloat(e.target.value) }))}
                  data-testid="floor-area-input"
                />
              </div>

              <div className="space-y-2">
                <Label>Wall U-value: {building.u_wall} W/m²K</Label>
                <Slider
                  value={[building.u_wall]}
                  onValueChange={([v]) => setBuilding(p => ({ ...p, u_wall: v }))}
                  min={0.1}
                  max={3.0}
                  step={0.1}
                />
              </div>

              <div className="space-y-2">
                <Label>Roof U-value: {building.u_roof} W/m²K</Label>
                <Slider
                  value={[building.u_roof]}
                  onValueChange={([v]) => setBuilding(p => ({ ...p, u_roof: v }))}
                  min={0.1}
                  max={3.0}
                  step={0.1}
                />
              </div>

              <div className="space-y-2">
                <Label>Window U-value: {building.u_window} W/m²K</Label>
                <Slider
                  value={[building.u_window]}
                  onValueChange={([v]) => setBuilding(p => ({ ...p, u_window: v }))}
                  min={0.5}
                  max={5.0}
                  step={0.1}
                />
              </div>

              <div className="space-y-2">
                <Label>Airtightness: {building.airtightness_ach50} ACH50</Label>
                <Slider
                  value={[building.airtightness_ach50]}
                  onValueChange={([v]) => setBuilding(p => ({ ...p, airtightness_ach50: v }))}
                  min={0.5}
                  max={20}
                  step={0.5}
                />
              </div>

              <div className="space-y-2">
                <Label>Heating Efficiency: {Math.round(building.heating_efficiency * 100)}%</Label>
                <Slider
                  value={[building.heating_efficiency]}
                  onValueChange={([v]) => setBuilding(p => ({ ...p, heating_efficiency: v }))}
                  min={0.5}
                  max={4.0}
                  step={0.1}
                />
                <p className="text-xs text-muted-foreground">
                  {building.heating_efficiency > 1 ? 'Heat pump COP' : 'Boiler efficiency'}
                </p>
              </div>

              <Button onClick={runComparison} className="w-full" disabled={loading} data-testid="simulate-btn">
                {loading ? 'Simulating...' : 'Run Scenario Comparison'}
              </Button>
            </CardContent>
          </Card>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && (
              <>
                {/* Energy Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <BarChart3 className="w-5 h-5 text-primary" />
                      Energy Comparison
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="h-64">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chartData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                          <XAxis dataKey="name" stroke="#888" />
                          <YAxis stroke="#888" />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }}
                            formatter={(value) => [formatEnergy(value), 'Energy']}
                          />
                          <Bar dataKey="energy" radius={[4, 4, 0, 0]}>
                            {chartData.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.fill} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                {/* Baseline vs Scenarios */}
                <div className="grid md:grid-cols-2 gap-4">
                  <Card className="border-amber-500/50">
                    <CardHeader>
                      <CardTitle className="text-amber-500">Current Baseline</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Annual Energy</span>
                          <span className="font-bold">{formatEnergy(result.baseline.energy_kwh)}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Energy Intensity</span>
                          <span className="font-bold">{result.baseline.energy_intensity_kwh_m2} kWh/m²</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Design Heat Loss</span>
                          <span className="font-bold">{result.baseline.design_heat_loss_w} W</span>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="border-emerald-500/50">
                    <CardHeader>
                      <CardTitle className="text-emerald-500">Best Scenario: {result.best_scenario}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        <div className="text-center py-4">
                          <div className="text-4xl font-bold text-emerald-500">{result.best_saving_percent}%</div>
                          <div className="text-sm text-muted-foreground">Energy Reduction</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* All Scenarios */}
                <Card>
                  <CardHeader>
                    <CardTitle>Scenario Details</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {result.scenarios.map((scenario, i) => (
                        <div key={i} className="p-4 bg-muted rounded-lg">
                          <div className="flex items-center justify-between mb-2">
                            <span className="font-semibold">{scenario.scenario_name}</span>
                            <span className="text-emerald-500 font-bold">
                              -{scenario.energy_saving_percent}%
                            </span>
                          </div>
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
                            <div>
                              <div className="text-muted-foreground">Energy After</div>
                              <div>{formatEnergy(scenario.energy_after_kwh)}</div>
                            </div>
                            <div>
                              <div className="text-muted-foreground">Intensity</div>
                              <div>{scenario.energy_intensity_kwh_m2} kWh/m²</div>
                            </div>
                            <div>
                              <div className="text-muted-foreground">Wall U</div>
                              <div>{scenario.u_values.wall} W/m²K</div>
                            </div>
                            <div>
                              <div className="text-muted-foreground">Window U</div>
                              <div>{scenario.u_values.window} W/m²K</div>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Box className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Configure your building and run simulation</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default DigitalTwin;

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft, Wind, Thermometer, AlertTriangle, CheckCircle, TrendingDown } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const VentilationAdvisor = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  const [formData, setFormData] = useState({
    ach50: 8,
    volume_m3: 270,
    indoor_temp: 20,
    outdoor_temp: 0,
    wind_speed: 'calm'
  });

  const analyzeBlowerDoor = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/ventilation/analyze-blower-door`, {
        ...formData,
        ach50: parseFloat(formData.ach50),
        volume_m3: parseFloat(formData.volume_m3),
        indoor_temp: parseFloat(formData.indoor_temp),
        outdoor_temp: parseFloat(formData.outdoor_temp)
      });
      setResult(res.data);
      toast.success('Analysis complete');
    } catch (error) {
      toast.error('Analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryColor = (category) => {
    switch (category) {
      case 'passive_house': return 'text-emerald-500 bg-emerald-500/10';
      case 'excellent': return 'text-green-500 bg-green-500/10';
      case 'good': return 'text-lime-500 bg-lime-500/10';
      case 'average': return 'text-amber-500 bg-amber-500/10';
      case 'leaky': return 'text-orange-500 bg-orange-500/10';
      case 'very_leaky': return 'text-red-500 bg-red-500/10';
      default: return 'text-muted-foreground bg-muted';
    }
  };

  const chartData = result?.scenario_comparison?.scenarios ? 
    Object.entries(result.scenario_comparison.scenarios).map(([key, val]) => ({
      name: key.replace(/_/g, ' ').split(' ').map(w => w[0].toUpperCase()).join(''),
      fullName: val.description,
      loss: val.annual_loss_kwh,
      fill: key === 'mvhr_93' ? '#22c55e' : key === 'mvhr_85' ? '#84cc16' : '#f59e0b'
    })) : [];

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Wind className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                VENTILATION ADVISOR
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            AIRTIGHTNESS & VENTILATION ADVISOR
          </h1>
          <p className="text-muted-foreground">
            Analyze blower door test results and get ventilation strategy recommendations
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Form */}
          <Card>
            <CardHeader>
              <CardTitle>Blower Door Test Results</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Air Changes at 50Pa (ACH50)</Label>
                <Input
                  type="number"
                  step="0.5"
                  value={formData.ach50}
                  onChange={e => setFormData(p => ({ ...p, ach50: e.target.value }))}
                  data-testid="ach50-input"
                />
                <p className="text-xs text-muted-foreground">
                  Standard blower door test result
                </p>
              </div>

              <div className="space-y-2">
                <Label>Building Volume (m³)</Label>
                <Input
                  type="number"
                  value={formData.volume_m3}
                  onChange={e => setFormData(p => ({ ...p, volume_m3: e.target.value }))}
                />
                <p className="text-xs text-muted-foreground">
                  Floor area × ceiling height
                </p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Indoor Temp (°C)</Label>
                  <Input
                    type="number"
                    value={formData.indoor_temp}
                    onChange={e => setFormData(p => ({ ...p, indoor_temp: e.target.value }))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Outdoor Temp (°C)</Label>
                  <Input
                    type="number"
                    value={formData.outdoor_temp}
                    onChange={e => setFormData(p => ({ ...p, outdoor_temp: e.target.value }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label>Wind Conditions</Label>
                <Select
                  value={formData.wind_speed}
                  onValueChange={v => setFormData(p => ({ ...p, wind_speed: v }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="calm">Calm</SelectItem>
                    <SelectItem value="light">Light</SelectItem>
                    <SelectItem value="moderate">Moderate</SelectItem>
                    <SelectItem value="strong">Strong</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <Button onClick={analyzeBlowerDoor} className="w-full" disabled={loading} data-testid="analyze-btn">
                {loading ? 'Analyzing...' : 'Analyze Results'}
              </Button>
            </CardContent>
          </Card>

          {/* Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && (
              <>
                {/* Airtightness Assessment */}
                <Card>
                  <CardHeader>
                    <CardTitle>Airtightness Assessment</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center gap-4 mb-6">
                      <div className="text-center">
                        <div className="text-4xl font-bold">{result.airtightness_assessment?.measured_ach50}</div>
                        <div className="text-sm text-muted-foreground">ACH50</div>
                      </div>
                      <div className={`px-4 py-2 rounded ${getCategoryColor(result.airtightness_assessment?.category)}`}>
                        <div className="font-bold">{result.airtightness_assessment?.category?.replace(/_/g, ' ').toUpperCase()}</div>
                        <div className="text-sm">{result.airtightness_assessment?.description}</div>
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-4">
                      <div className="p-3 bg-muted rounded text-center">
                        <div className={`font-bold ${result.airtightness_assessment?.meets_building_regs ? 'text-emerald-500' : 'text-red-500'}`}>
                          {result.airtightness_assessment?.meets_building_regs ? '✓' : '✗'}
                        </div>
                        <div className="text-xs text-muted-foreground">Building Regs (≤10)</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className={`font-bold ${result.airtightness_assessment?.meets_good_practice ? 'text-emerald-500' : 'text-amber-500'}`}>
                          {result.airtightness_assessment?.meets_good_practice ? '✓' : '✗'}
                        </div>
                        <div className="text-xs text-muted-foreground">Good Practice (≤5)</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className={`font-bold ${result.airtightness_assessment?.meets_passive_house ? 'text-emerald-500' : 'text-muted-foreground'}`}>
                          {result.airtightness_assessment?.meets_passive_house ? '✓' : '✗'}
                        </div>
                        <div className="text-xs text-muted-foreground">Passive House (≤0.6)</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Infiltration Heat Loss */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Thermometer className="w-5 h-5 text-red-500" />
                      Infiltration Heat Loss
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="p-3 bg-red-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-red-500">
                          {result.infiltration_analysis?.design_heat_loss_w?.toLocaleString()}W
                        </div>
                        <div className="text-xs text-muted-foreground">Design Heat Loss</div>
                      </div>
                      <div className="p-3 bg-amber-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-amber-500">
                          {result.infiltration_analysis?.annual_heat_loss_kwh?.toLocaleString()} kWh
                        </div>
                        <div className="text-xs text-muted-foreground">Annual Heat Loss</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.infiltration_analysis?.natural_infiltration_ach}
                        </div>
                        <div className="text-xs text-muted-foreground">Natural ACH</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          {result.infiltration_analysis?.volume_m3} m³
                        </div>
                        <div className="text-xs text-muted-foreground">Building Volume</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Ventilation Comparison Chart */}
                {chartData.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Ventilation Strategy Comparison</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={chartData} layout="vertical">
                            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                            <XAxis type="number" stroke="#888" />
                            <YAxis dataKey="name" type="category" stroke="#888" width={60} />
                            <Tooltip
                              contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }}
                              formatter={(value, name, props) => [
                                `${value.toLocaleString()} kWh/year`, 
                                props.payload.fullName
                              ]}
                            />
                            <Bar dataKey="loss" radius={[0, 4, 4, 0]}>
                              {chartData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.fill} />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                      <div className="mt-4 text-sm text-emerald-500">
                        Maximum saving: {result.scenario_comparison?.maximum_saving_kwh?.toLocaleString()} kWh/year with MVHR
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Ventilation Recommendation */}
                <Card className="border-primary">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-emerald-500" />
                      Recommended Strategy
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {result.ventilation_recommendation?.primary_recommendation && (
                      <div className="space-y-4">
                        <div>
                          <div className="text-xl font-bold text-primary">
                            {result.ventilation_recommendation.primary_recommendation.name}
                          </div>
                          <div className="text-muted-foreground">
                            {result.ventilation_recommendation.primary_recommendation.description}
                          </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                          <div>
                            <div className="text-sm font-medium text-emerald-500 mb-2">Advantages</div>
                            <ul className="text-sm space-y-1">
                              {result.ventilation_recommendation.primary_recommendation.advantages?.map((a, i) => (
                                <li key={i}>✓ {a}</li>
                              ))}
                            </ul>
                          </div>
                          <div>
                            <div className="text-sm font-medium text-amber-500 mb-2">Considerations</div>
                            <ul className="text-sm space-y-1">
                              {result.ventilation_recommendation.primary_recommendation.disadvantages?.map((d, i) => (
                                <li key={i}>• {d}</li>
                              ))}
                            </ul>
                          </div>
                        </div>

                        {result.ventilation_recommendation.primary_recommendation.cost_range && (
                          <div className="p-3 bg-muted rounded">
                            <span className="text-sm text-muted-foreground">Typical Cost: </span>
                            <span className="font-bold">
                              €{result.ventilation_recommendation.primary_recommendation.cost_range.min?.toLocaleString()} - 
                              €{result.ventilation_recommendation.primary_recommendation.cost_range.max?.toLocaleString()}
                            </span>
                          </div>
                        )}
                      </div>
                    )}

                    {result.ventilation_recommendation?.critical_note && (
                      <div className="mt-4 p-3 bg-red-500/10 rounded flex items-start gap-2">
                        <AlertTriangle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
                        <span className="text-sm">{result.ventilation_recommendation.critical_note}</span>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Improvement Potential */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <TrendingDown className="w-5 h-5 text-emerald-500" />
                      Improvement Potential
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="p-3 bg-emerald-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-emerald-500">
                          {result.improvement_potential?.achievable_ach50}
                        </div>
                        <div className="text-xs text-muted-foreground">Target ACH50</div>
                      </div>
                      <div className="p-3 bg-emerald-500/10 rounded text-center">
                        <div className="text-2xl font-bold text-emerald-500">
                          {result.improvement_potential?.annual_saving_kwh?.toLocaleString()} kWh
                        </div>
                        <div className="text-xs text-muted-foreground">Annual Saving</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-lg font-bold">
                          €{result.improvement_potential?.estimated_cost?.min?.toLocaleString()} - 
                          €{result.improvement_potential?.estimated_cost?.max?.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground">Estimated Cost</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Wind className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Enter blower door test results for analysis</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default VentilationAdvisor;

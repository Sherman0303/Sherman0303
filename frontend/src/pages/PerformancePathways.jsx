import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, TrendingUp, Zap, Target, Home, 
  Leaf, Award, Play, Info, ChevronRight, Check
} from 'lucide-react';
import { toast } from 'sonner';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, 
  Legend, ResponsiveContainer, Cell
} from 'recharts';

const PATHWAY_COLORS = {
  standard: '#22c55e',
  deep: '#3b82f6',
  high_performance: '#8b5cf6',
  enerphit: '#f59e0b'
};

const PATHWAY_ICONS = {
  standard: Zap,
  deep: TrendingUp,
  high_performance: Target,
  enerphit: Leaf
};

const PerformancePathways = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  const [buildingData, setBuildingData] = useState({
    total_floor_area_m2: 120,
    wall_area_m2: 180,
    roof_area_m2: 60,
    heated_volume_m3: 300,
    year_built: 1970,
    building_form: 'semi_detached',
    estimated_u_wall: 1.5,
    estimated_u_roof: 1.0,
    estimated_u_floor: 0.8,
    estimated_u_window: 2.8,
    estimated_ach50: 12,
    heating_degree_days: 2800
  });

  const generatePathways = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/performance-pathways/generate`, buildingData, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      setResult(response.data);
      toast.success('Performance pathways generated!');
    } catch (error) {
      toast.error('Failed to generate pathways: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
      maximumFractionDigits: 0
    }).format(value);
  };

  const getChartData = () => {
    if (!result?.pathways) return [];
    return [
      { name: 'Current', demand: result.current_performance.heating_demand_kwh_m2, fill: '#ef4444' },
      ...result.pathways.map(p => ({
        name: p.name.split(' ')[0],
        demand: p.expected_performance.heating_demand_kwh_m2,
        fill: PATHWAY_COLORS[p.level]
      }))
    ];
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Target className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                PERFORMANCE PATHWAYS
              </span>
            </div>
          </div>
          <Button onClick={generatePathways} disabled={loading} className="gap-2" data-testid="generate-pathways-btn">
            <Play className="w-4 h-4" />
            {loading ? 'Generating...' : 'Generate Pathways'}
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Info Banner */}
        <Card className="mb-6 bg-primary/5 border-primary/20">
          <CardContent className="py-4">
            <div className="flex items-start gap-3">
              <Info className="w-5 h-5 text-primary mt-0.5" />
              <div>
                <p className="font-medium text-sm">Retrofit Performance Pathways</p>
                <p className="text-xs text-muted-foreground mt-1">
                  Compare different levels of retrofit intervention: Standard improvements, Deep Retrofit, 
                  High Performance, and EnerPHit-inspired targets. Each pathway shows expected energy demand, 
                  investment range, and typical measures required.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Results */}
          <div className="lg:col-span-2 space-y-6">
            {result && (
              <>
                {/* Current vs Pathways Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle>Heating Demand Comparison</CardTitle>
                    <CardDescription>kWh/m²a - lower is better</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="h-64">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={getChartData()}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                          <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                          <YAxis label={{ value: 'kWh/m²a', angle: -90, position: 'insideLeft' }} />
                          <Tooltip contentStyle={{ backgroundColor: '#1a1a2e', border: '1px solid #333' }} />
                          <Bar dataKey="demand" radius={[4, 4, 0, 0]}>
                            {getChartData().map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.fill} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                    <div className="flex justify-center gap-4 mt-4 text-xs">
                      <span className="flex items-center gap-1"><span className="w-3 h-3 bg-red-500 rounded" /> Current</span>
                      <span className="flex items-center gap-1"><span className="w-3 h-3 bg-green-500 rounded" /> Standard</span>
                      <span className="flex items-center gap-1"><span className="w-3 h-3 bg-blue-500 rounded" /> Deep</span>
                      <span className="flex items-center gap-1"><span className="w-3 h-3 bg-purple-500 rounded" /> High Perf</span>
                      <span className="flex items-center gap-1"><span className="w-3 h-3 bg-amber-500 rounded" /> EnerPHit</span>
                    </div>
                  </CardContent>
                </Card>

                {/* Pathway Cards */}
                <div className="space-y-4">
                  {result.pathways.map((pathway) => {
                    const Icon = PATHWAY_ICONS[pathway.level] || Target;
                    const color = PATHWAY_COLORS[pathway.level];
                    
                    return (
                      <Card key={pathway.level} className="border-l-4" style={{ borderLeftColor: color }}>
                        <CardHeader className="pb-3">
                          <div className="flex items-start justify-between">
                            <div className="flex items-center gap-3">
                              <div className="p-2 rounded-lg" style={{ backgroundColor: `${color}20` }}>
                                <Icon className="w-5 h-5" style={{ color }} />
                              </div>
                              <div>
                                <CardTitle className="text-lg">{pathway.name}</CardTitle>
                                <CardDescription>{pathway.description}</CardDescription>
                              </div>
                            </div>
                            {pathway.expected_performance.meets_target && (
                              <Badge className="bg-green-500/20 text-green-500">Target Met</Badge>
                            )}
                          </div>
                        </CardHeader>
                        <CardContent>
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                            <div className="p-3 bg-secondary/30 rounded-lg">
                              <p className="text-xs text-muted-foreground">Heating Demand</p>
                              <p className="text-xl font-bold" style={{ color }}>
                                {pathway.expected_performance.heating_demand_kwh_m2}
                              </p>
                              <p className="text-xs text-muted-foreground">kWh/m²a</p>
                            </div>
                            <div className="p-3 bg-secondary/30 rounded-lg">
                              <p className="text-xs text-muted-foreground">Energy Savings</p>
                              <p className="text-xl font-bold text-green-500">
                                {pathway.energy_analysis.savings_percent}%
                              </p>
                              <p className="text-xs text-muted-foreground">{pathway.energy_analysis.savings_kwh} kWh/yr</p>
                            </div>
                            <div className="p-3 bg-secondary/30 rounded-lg">
                              <p className="text-xs text-muted-foreground">Investment</p>
                              <p className="text-lg font-bold">
                                {formatCurrency(pathway.financial_analysis.investment_low)}-{formatCurrency(pathway.financial_analysis.investment_high)}
                              </p>
                            </div>
                            <div className="p-3 bg-secondary/30 rounded-lg">
                              <p className="text-xs text-muted-foreground">Payback</p>
                              <p className="text-xl font-bold">
                                {pathway.financial_analysis.simple_payback_years} yrs
                              </p>
                            </div>
                          </div>

                          {/* Targets */}
                          <div className="grid grid-cols-5 gap-2 mb-4 text-center text-xs">
                            <div className="p-2 bg-muted/30 rounded">
                              <p className="text-muted-foreground">Wall U</p>
                              <p className="font-mono">{pathway.targets.u_values.wall}</p>
                            </div>
                            <div className="p-2 bg-muted/30 rounded">
                              <p className="text-muted-foreground">Roof U</p>
                              <p className="font-mono">{pathway.targets.u_values.roof}</p>
                            </div>
                            <div className="p-2 bg-muted/30 rounded">
                              <p className="text-muted-foreground">Floor U</p>
                              <p className="font-mono">{pathway.targets.u_values.floor}</p>
                            </div>
                            <div className="p-2 bg-muted/30 rounded">
                              <p className="text-muted-foreground">Window U</p>
                              <p className="font-mono">{pathway.targets.u_values.window}</p>
                            </div>
                            <div className="p-2 bg-muted/30 rounded">
                              <p className="text-muted-foreground">ACH50</p>
                              <p className="font-mono">{pathway.targets.ach50}</p>
                            </div>
                          </div>

                          {/* Measures */}
                          <div className="pt-3 border-t border-border">
                            <p className="text-xs font-medium text-muted-foreground mb-2">Typical Measures:</p>
                            <ul className="grid grid-cols-2 gap-1 text-xs">
                              {pathway.implementation.typical_measures.slice(0, 6).map((m, i) => (
                                <li key={i} className="flex items-start gap-1">
                                  <Check className="w-3 h-3 text-green-500 mt-0.5 shrink-0" />
                                  <span>{m}</span>
                                </li>
                              ))}
                            </ul>
                          </div>

                          {pathway.note && (
                            <p className="text-xs text-amber-500 mt-3 italic">{pathway.note}</p>
                          )}
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>

                {/* Disclaimer */}
                <Card className="bg-muted/30">
                  <CardContent className="py-4">
                    <p className="text-xs text-muted-foreground">{result.disclaimer}</p>
                  </CardContent>
                </Card>
              </>
            )}

            {!result && (
              <Card className="py-16 text-center">
                <CardContent>
                  <Target className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                  <p className="text-muted-foreground">Enter building data and click "Generate Pathways"</p>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Column - Input */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Building Data</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Floor Area (m²)</Label>
                  <Input type="number" value={buildingData.total_floor_area_m2}
                    onChange={(e) => setBuildingData({ ...buildingData, total_floor_area_m2: parseFloat(e.target.value) })} />
                </div>
                <div className="space-y-2">
                  <Label>Wall Area (m²)</Label>
                  <Input type="number" value={buildingData.wall_area_m2}
                    onChange={(e) => setBuildingData({ ...buildingData, wall_area_m2: parseFloat(e.target.value) })} />
                </div>
                <div className="space-y-2">
                  <Label>Year Built</Label>
                  <Input type="number" value={buildingData.year_built}
                    onChange={(e) => setBuildingData({ ...buildingData, year_built: parseInt(e.target.value) })} />
                </div>
                <div className="space-y-2">
                  <Label>Current Wall U-Value</Label>
                  <Input type="number" step="0.1" value={buildingData.estimated_u_wall}
                    onChange={(e) => setBuildingData({ ...buildingData, estimated_u_wall: parseFloat(e.target.value) })} />
                </div>
                <div className="space-y-2">
                  <Label>Current Window U-Value</Label>
                  <Input type="number" step="0.1" value={buildingData.estimated_u_window}
                    onChange={(e) => setBuildingData({ ...buildingData, estimated_u_window: parseFloat(e.target.value) })} />
                </div>
                <div className="space-y-2">
                  <Label>Current ACH50</Label>
                  <Input type="number" value={buildingData.estimated_ach50}
                    onChange={(e) => setBuildingData({ ...buildingData, estimated_ach50: parseFloat(e.target.value) })} />
                </div>
              </CardContent>
            </Card>

            {/* Pathway Summary */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Pathway Targets</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                <div className="flex justify-between">
                  <span className="flex items-center gap-2"><span className="w-2 h-2 bg-green-500 rounded-full" />Standard</span>
                  <span className="font-mono">≤100 kWh/m²a</span>
                </div>
                <div className="flex justify-between">
                  <span className="flex items-center gap-2"><span className="w-2 h-2 bg-blue-500 rounded-full" />Deep Retrofit</span>
                  <span className="font-mono">≤50 kWh/m²a</span>
                </div>
                <div className="flex justify-between">
                  <span className="flex items-center gap-2"><span className="w-2 h-2 bg-purple-500 rounded-full" />High Performance</span>
                  <span className="font-mono">≤30 kWh/m²a</span>
                </div>
                <div className="flex justify-between">
                  <span className="flex items-center gap-2"><span className="w-2 h-2 bg-amber-500 rounded-full" />EnerPHit</span>
                  <span className="font-mono">≤25 kWh/m²a</span>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● PERFORMANCE PATHWAYS</span>
        <span className="text-muted-foreground">|</span>
        <span>Floor: {buildingData.total_floor_area_m2}m²</span>
        <span className="text-muted-foreground">|</span>
        <span>Year: {buildingData.year_built}</span>
      </div>
    </div>
  );
};

export default PerformancePathways;

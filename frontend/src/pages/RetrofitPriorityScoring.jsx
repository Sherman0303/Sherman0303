import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Slider } from '@/components/ui/slider';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, TrendingUp, Award, Zap, Shield, 
  Coins, Clock, Play, Info, ChevronRight
} from 'lucide-react';
import { toast } from 'sonner';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, 
  Legend, ResponsiveContainer, Cell, RadarChart, Radar,
  PolarGrid, PolarAngleAxis, PolarRadiusAxis
} from 'recharts';

const RetrofitPriorityScoring = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  // Building data
  const [buildingData, setBuildingData] = useState({
    total_floor_area_m2: 120,
    wall_area_m2: 180,
    roof_area_m2: 60,
    annual_heat_demand_kwh: 15000,
    moisture_risk_score: 0.5
  });
  
  // Scoring weights
  const [weights, setWeights] = useState({
    energy_savings: 0.35,
    risk_reduction: 0.25,
    installation_cost: 0.25,
    payback_time: 0.15
  });
  
  // Energy price
  const [energyPrice, setEnergyPrice] = useState(0.28);

  const runPriorityScoring = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/retrofit-priority/rank-measures`, {
        building_data: buildingData,
        weights: weights
      }, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      
      setResult(response.data);
      toast.success('Priority scoring complete!');
    } catch (error) {
      toast.error('Failed to run scoring: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const getPriorityColor = (tier) => {
    switch (tier) {
      case 'high': return 'bg-green-500';
      case 'medium': return 'bg-amber-500';
      case 'low': return 'bg-slate-500';
      default: return 'bg-muted';
    }
  };

  const getPriorityBadge = (tier) => {
    switch (tier) {
      case 'high': return <Badge className="bg-green-500/20 text-green-500">HIGH PRIORITY</Badge>;
      case 'medium': return <Badge className="bg-amber-500/20 text-amber-500">MEDIUM</Badge>;
      case 'low': return <Badge className="bg-slate-500/20 text-slate-400">LOW</Badge>;
      default: return null;
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
      maximumFractionDigits: 0
    }).format(value);
  };

  // Prepare chart data
  const getBarChartData = () => {
    if (!result?.ranked_measures) return [];
    return result.ranked_measures.slice(0, 10).map(m => ({
      name: m.name.length > 20 ? m.name.substring(0, 18) + '...' : m.name,
      score: m.scores.total_weighted,
      energy: m.scores.energy_savings,
      risk: m.scores.risk_reduction,
      cost: m.scores.cost_effectiveness,
      payback: m.scores.payback_time,
      priority: m.priority_tier
    }));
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
              <Award className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT PRIORITY SCORING
              </span>
            </div>
          </div>
          <Button 
            onClick={runPriorityScoring} 
            disabled={loading}
            className="gap-2"
            data-testid="run-scoring-btn"
          >
            <Play className="w-4 h-4" />
            {loading ? 'Analyzing...' : 'Run Priority Analysis'}
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Results */}
          <div className="lg:col-span-2 space-y-6">
            {/* Info Banner */}
            <Card className="bg-primary/5 border-primary/20">
              <CardContent className="py-4">
                <div className="flex items-start gap-3">
                  <Info className="w-5 h-5 text-primary mt-0.5" />
                  <div>
                    <p className="font-medium text-sm">Cost-Benefit Priority Ranking</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      This tool ranks retrofit measures based on energy savings, moisture risk reduction, 
                      installation cost, and payback time. Adjust the weights to reflect your priorities.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Results */}
            {result && (
              <>
                {/* Summary Cards */}
                <div className="grid grid-cols-3 gap-4">
                  <Card className="bg-green-500/10">
                    <CardContent className="py-4 text-center">
                      <p className="text-3xl font-bold text-green-500">{result.summary.high_priority_count}</p>
                      <p className="text-xs text-muted-foreground">High Priority</p>
                    </CardContent>
                  </Card>
                  <Card className="bg-amber-500/10">
                    <CardContent className="py-4 text-center">
                      <p className="text-3xl font-bold text-amber-500">{result.summary.medium_priority_count}</p>
                      <p className="text-xs text-muted-foreground">Medium Priority</p>
                    </CardContent>
                  </Card>
                  <Card className="bg-slate-500/10">
                    <CardContent className="py-4 text-center">
                      <p className="text-3xl font-bold text-slate-400">{result.summary.low_priority_count}</p>
                      <p className="text-xs text-muted-foreground">Low Priority</p>
                    </CardContent>
                  </Card>
                </div>

                {/* Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <TrendingUp className="w-5 h-5 text-primary" />
                      Priority Score Comparison
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={getBarChartData()} layout="vertical" margin={{ left: 120 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                          <XAxis type="number" domain={[0, 100]} />
                          <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={115} />
                          <Tooltip 
                            contentStyle={{ backgroundColor: '#1a1a2e', border: '1px solid #333' }}
                            formatter={(value) => [`${value.toFixed(1)}`, 'Score']}
                          />
                          <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                            {getBarChartData().map((entry, index) => (
                              <Cell 
                                key={`cell-${index}`} 
                                fill={entry.priority === 'high' ? '#22c55e' : entry.priority === 'medium' ? '#f59e0b' : '#64748b'}
                              />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                {/* Recommendations */}
                {result.recommendations && result.recommendations.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Strategic Recommendations</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {result.recommendations.map((rec, i) => (
                        <div 
                          key={i} 
                          className={`p-3 rounded-lg border ${
                            rec.type === 'warning' ? 'bg-amber-500/10 border-amber-500/30' :
                            rec.type === 'quick_win' ? 'bg-green-500/10 border-green-500/30' :
                            'bg-blue-500/10 border-blue-500/30'
                          }`}
                        >
                          <p className="font-medium text-sm">{rec.title}</p>
                          <p className="text-xs text-muted-foreground mt-1">{rec.description}</p>
                        </div>
                      ))}
                    </CardContent>
                  </Card>
                )}

                {/* Detailed Rankings */}
                <Card>
                  <CardHeader>
                    <CardTitle>Detailed Rankings</CardTitle>
                    <CardDescription>All measures ranked by weighted priority score</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {result.ranked_measures.map((measure, index) => (
                        <div 
                          key={measure.measure_id} 
                          className="p-4 bg-secondary/30 rounded-lg border border-border"
                        >
                          <div className="flex items-start justify-between mb-2">
                            <div className="flex items-center gap-3">
                              <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold text-white ${getPriorityColor(measure.priority_tier)}`}>
                                {measure.rank}
                              </span>
                              <div>
                                <p className="font-medium">{measure.name}</p>
                                <p className="text-xs text-muted-foreground">{measure.category}</p>
                              </div>
                            </div>
                            {getPriorityBadge(measure.priority_tier)}
                          </div>
                          
                          {/* Score Breakdown */}
                          <div className="grid grid-cols-4 gap-2 mt-3 pt-3 border-t border-border">
                            <div className="text-center">
                              <div className="flex items-center justify-center gap-1">
                                <Zap className="w-3 h-3 text-yellow-500" />
                                <span className="text-sm font-medium">{measure.scores.energy_savings.toFixed(0)}</span>
                              </div>
                              <p className="text-xs text-muted-foreground">Energy</p>
                            </div>
                            <div className="text-center">
                              <div className="flex items-center justify-center gap-1">
                                <Shield className="w-3 h-3 text-blue-500" />
                                <span className="text-sm font-medium">{measure.scores.risk_reduction.toFixed(0)}</span>
                              </div>
                              <p className="text-xs text-muted-foreground">Risk</p>
                            </div>
                            <div className="text-center">
                              <div className="flex items-center justify-center gap-1">
                                <Coins className="w-3 h-3 text-green-500" />
                                <span className="text-sm font-medium">{measure.scores.cost_effectiveness.toFixed(0)}</span>
                              </div>
                              <p className="text-xs text-muted-foreground">Cost</p>
                            </div>
                            <div className="text-center">
                              <div className="flex items-center justify-center gap-1">
                                <Clock className="w-3 h-3 text-purple-500" />
                                <span className="text-sm font-medium">{measure.scores.payback_time.toFixed(0)}</span>
                              </div>
                              <p className="text-xs text-muted-foreground">Payback</p>
                            </div>
                          </div>
                          
                          {/* Financial Summary */}
                          <div className="flex items-center justify-between mt-3 pt-3 border-t border-border text-sm">
                            <span>Est. Cost: {formatCurrency(measure.financial_analysis.installation_cost)}</span>
                            <span>Savings: {formatCurrency(measure.financial_analysis.annual_cost_savings)}/yr</span>
                            <span>Payback: {measure.financial_analysis.simple_payback_years.toFixed(1)} yrs</span>
                          </div>
                          
                          {/* Warnings */}
                          {measure.warnings && measure.warnings.length > 0 && (
                            <div className="mt-2 text-xs text-amber-500">
                              ⚠ {measure.warnings[0]}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </>
            )}

            {!result && (
              <Card className="py-16 text-center">
                <CardContent>
                  <Award className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                  <p className="text-muted-foreground">
                    Enter building data and click "Run Priority Analysis" to rank retrofit measures
                  </p>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Column - Settings */}
          <div className="space-y-6">
            {/* Building Data */}
            <Card>
              <CardHeader>
                <CardTitle>Building Data</CardTitle>
                <CardDescription>Enter building characteristics</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Floor Area (m²)</Label>
                  <Input
                    type="number"
                    value={buildingData.total_floor_area_m2}
                    onChange={(e) => setBuildingData({ ...buildingData, total_floor_area_m2: parseFloat(e.target.value) })}
                    data-testid="floor-area-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Wall Area (m²)</Label>
                  <Input
                    type="number"
                    value={buildingData.wall_area_m2}
                    onChange={(e) => setBuildingData({ ...buildingData, wall_area_m2: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Annual Heat Demand (kWh)</Label>
                  <Input
                    type="number"
                    value={buildingData.annual_heat_demand_kwh}
                    onChange={(e) => setBuildingData({ ...buildingData, annual_heat_demand_kwh: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Moisture Risk (0-1)</Label>
                  <Input
                    type="number"
                    step="0.1"
                    min="0"
                    max="1"
                    value={buildingData.moisture_risk_score}
                    onChange={(e) => setBuildingData({ ...buildingData, moisture_risk_score: parseFloat(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Energy Price (£/kWh)</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={energyPrice}
                    onChange={(e) => setEnergyPrice(parseFloat(e.target.value))}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Scoring Weights */}
            <Card>
              <CardHeader>
                <CardTitle>Scoring Weights</CardTitle>
                <CardDescription>Adjust importance of each factor</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <Label className="flex items-center gap-2">
                      <Zap className="w-4 h-4 text-yellow-500" />
                      Energy Savings
                    </Label>
                    <span className="text-sm font-mono">{(weights.energy_savings * 100).toFixed(0)}%</span>
                  </div>
                  <Slider
                    value={[weights.energy_savings * 100]}
                    onValueChange={([v]) => setWeights({ ...weights, energy_savings: v / 100 })}
                    max={100}
                    step={5}
                  />
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <Label className="flex items-center gap-2">
                      <Shield className="w-4 h-4 text-blue-500" />
                      Risk Reduction
                    </Label>
                    <span className="text-sm font-mono">{(weights.risk_reduction * 100).toFixed(0)}%</span>
                  </div>
                  <Slider
                    value={[weights.risk_reduction * 100]}
                    onValueChange={([v]) => setWeights({ ...weights, risk_reduction: v / 100 })}
                    max={100}
                    step={5}
                  />
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <Label className="flex items-center gap-2">
                      <Coins className="w-4 h-4 text-green-500" />
                      Cost Effectiveness
                    </Label>
                    <span className="text-sm font-mono">{(weights.installation_cost * 100).toFixed(0)}%</span>
                  </div>
                  <Slider
                    value={[weights.installation_cost * 100]}
                    onValueChange={([v]) => setWeights({ ...weights, installation_cost: v / 100 })}
                    max={100}
                    step={5}
                  />
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <Label className="flex items-center gap-2">
                      <Clock className="w-4 h-4 text-purple-500" />
                      Payback Time
                    </Label>
                    <span className="text-sm font-mono">{(weights.payback_time * 100).toFixed(0)}%</span>
                  </div>
                  <Slider
                    value={[weights.payback_time * 100]}
                    onValueChange={([v]) => setWeights({ ...weights, payback_time: v / 100 })}
                    max={100}
                    step={5}
                  />
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● PRIORITY SCORING</span>
        <span className="text-muted-foreground">|</span>
        <span>Floor: {buildingData.total_floor_area_m2}m²</span>
        <span className="text-muted-foreground">|</span>
        <span>Heat Demand: {buildingData.annual_heat_demand_kwh} kWh</span>
      </div>
    </div>
  );
};

export default RetrofitPriorityScoring;

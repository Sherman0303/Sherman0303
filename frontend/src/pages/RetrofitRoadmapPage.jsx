import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { ArrowLeft, Map, TrendingUp, Zap, Home, Wrench, ChevronRight, Euro, Leaf } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const WALL_TYPES = [
  { id: 'solid_brick', name: 'Solid Brick', description: 'Traditional solid masonry' },
  { id: 'cavity_uninsulated', name: 'Cavity (Uninsulated)', description: 'Empty cavity' },
  { id: 'cavity_insulated', name: 'Cavity (Insulated)', description: 'Filled cavity' },
  { id: 'timber_frame', name: 'Timber Frame', description: 'Stud wall construction' },
  { id: 'concrete', name: 'Concrete', description: 'In-situ or precast' },
  { id: 'stone', name: 'Stone', description: 'Traditional stone wall' }
];

const RetrofitRoadmap = () => {
  const [loading, setLoading] = useState(false);
  const [roadmap, setRoadmap] = useState(null);
  
  const [formData, setFormData] = useState({
    floor_area_m2: 100,
    wall_type: 'cavity_uninsulated',
    glazing_type: 'double',
    building_type: 'house',
    has_loft: true,
    current_epc_rating: 'D',
    annual_energy_cost_eur: 2000
  });

  const generateRoadmap = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/roadmap/generate`, {
        ...formData,
        floor_area_m2: parseFloat(formData.floor_area_m2),
        annual_energy_cost_eur: parseFloat(formData.annual_energy_cost_eur)
      });
      setRoadmap(response.data);
      toast.success('Roadmap generated!');
    } catch (error) {
      toast.error('Failed to generate roadmap');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getStageIcon = (stage) => {
    switch (stage) {
      case 1: return <Zap className="w-5 h-5" />;
      case 2: return <Home className="w-5 h-5" />;
      case 3: return <Wrench className="w-5 h-5" />;
      default: return <Map className="w-5 h-5" />;
    }
  };

  const getStageColor = (stage) => {
    switch (stage) {
      case 1: return 'text-emerald-500 bg-emerald-500/10 border-emerald-500/30';
      case 2: return 'text-amber-500 bg-amber-500/10 border-amber-500/30';
      case 3: return 'text-purple-500 bg-purple-500/10 border-purple-500/30';
      default: return 'text-primary bg-primary/10 border-primary/30';
    }
  };

  const getEPCColor = (rating) => {
    const colors = {
      'A+': 'bg-emerald-600', 'A': 'bg-emerald-500', 'B': 'bg-lime-500',
      'C': 'bg-yellow-500', 'D': 'bg-amber-500', 'E': 'bg-orange-500',
      'F': 'bg-red-500', 'G': 'bg-red-700'
    };
    return colors[rating] || 'bg-gray-500';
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
              <Map className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT ROADMAP
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT ROADMAP GENERATOR
          </h1>
          <p className="text-muted-foreground">
            Generate a phased retrofit plan with costs, savings, and comfort improvements
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Form */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle>Building Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Floor Area (m²)</Label>
                <Input
                  type="number"
                  value={formData.floor_area_m2}
                  onChange={e => setFormData(p => ({ ...p, floor_area_m2: e.target.value }))}
                />
              </div>

              <div className="space-y-2">
                <Label>Wall Type</Label>
                <Select
                  value={formData.wall_type}
                  onValueChange={v => setFormData(p => ({ ...p, wall_type: v }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {WALL_TYPES.map(w => (
                      <SelectItem key={w.id} value={w.id}>{w.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Glazing Type</Label>
                <Select
                  value={formData.glazing_type}
                  onValueChange={v => setFormData(p => ({ ...p, glazing_type: v }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="single">Single Glazed</SelectItem>
                    <SelectItem value="double">Double Glazed</SelectItem>
                    <SelectItem value="triple">Triple Glazed</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Current EPC Rating</Label>
                <Select
                  value={formData.current_epc_rating}
                  onValueChange={v => setFormData(p => ({ ...p, current_epc_rating: v }))}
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
                <Label>Annual Energy Cost (€)</Label>
                <Input
                  type="number"
                  value={formData.annual_energy_cost_eur}
                  onChange={e => setFormData(p => ({ ...p, annual_energy_cost_eur: e.target.value }))}
                />
              </div>

              <div className="flex items-center gap-2">
                <Checkbox
                  checked={formData.has_loft}
                  onCheckedChange={v => setFormData(p => ({ ...p, has_loft: v }))}
                />
                <Label>Has accessible loft</Label>
              </div>

              <Button onClick={generateRoadmap} className="w-full" disabled={loading}>
                {loading ? 'Generating...' : 'Generate Roadmap'}
              </Button>
            </CardContent>
          </Card>

          {/* Roadmap Display */}
          <div className="lg:col-span-2 space-y-6">
            {roadmap && (
              <>
                {/* Summary Card */}
                <Card className="border-primary/50">
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Retrofit Summary</span>
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-1 rounded text-white text-sm ${getEPCColor(roadmap.building_summary.current_epc)}`}>
                          {roadmap.building_summary.current_epc}
                        </span>
                        <ChevronRight className="w-4 h-4 text-muted-foreground" />
                        <span className={`px-2 py-1 rounded text-white text-sm ${getEPCColor(roadmap.overall_summary.potential_epc_rating)}`}>
                          {roadmap.overall_summary.potential_epc_rating}
                        </span>
                      </div>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">{roadmap.overall_summary.total_measures}</div>
                        <div className="text-xs text-muted-foreground">Measures</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold text-emerald-500">{roadmap.overall_summary.total_energy_saving_percent}%</div>
                        <div className="text-xs text-muted-foreground">Energy Saving</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold">
                          €{roadmap.overall_summary.total_investment_range_eur.low.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground">Min Investment</div>
                      </div>
                      <div className="p-3 bg-muted rounded text-center">
                        <div className="text-2xl font-bold text-emerald-500">
                          €{roadmap.overall_summary.potential_annual_saving_eur.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground">Annual Saving</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Stages */}
                {roadmap.roadmap_stages.map((stage) => (
                  <Card key={stage.stage} className={`border ${getStageColor(stage.stage).split(' ')[2]}`}>
                    <CardHeader>
                      <CardTitle className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <div className={`p-2 rounded ${getStageColor(stage.stage)}`}>
                            {getStageIcon(stage.stage)}
                          </div>
                          <div>
                            <div>Stage {stage.stage}: {stage.name}</div>
                            <div className="text-sm font-normal text-muted-foreground">{stage.description}</div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-lg font-bold">
                            €{stage.summary.cost_range_eur.low.toLocaleString()} - €{stage.summary.cost_range_eur.high.toLocaleString()}
                          </div>
                          <div className="text-sm text-emerald-500">-{stage.summary.energy_saving_percent}% energy</div>
                        </div>
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {stage.measures.map((measure, i) => (
                          <div key={i} className="p-3 bg-muted rounded">
                            <div className="flex items-start justify-between">
                              <div className="flex-1">
                                <div className="font-medium">{measure.name}</div>
                                <div className="text-sm text-muted-foreground">{measure.description}</div>
                                <div className="flex items-center gap-3 mt-2 text-xs">
                                  <span className={`px-2 py-0.5 rounded ${
                                    measure.disruption === 'minimal' || measure.disruption === 'none' ? 'bg-emerald-500/20 text-emerald-400' :
                                    measure.disruption === 'low' ? 'bg-lime-500/20 text-lime-400' :
                                    measure.disruption === 'medium' ? 'bg-amber-500/20 text-amber-400' :
                                    'bg-red-500/20 text-red-400'
                                  }`}>
                                    {measure.disruption} disruption
                                  </span>
                                  {measure.diy_possible && (
                                    <span className="px-2 py-0.5 rounded bg-primary/20 text-primary">DIY possible</span>
                                  )}
                                  <span className="text-muted-foreground">
                                    Payback: {measure.payback_years} years
                                  </span>
                                </div>
                              </div>
                              <div className="text-right ml-4">
                                <div className="font-bold">
                                  €{measure.cost_range.low.toLocaleString()} - €{measure.cost_range.high.toLocaleString()}
                                </div>
                                <div className="text-sm text-emerald-500">
                                  -{measure.energy_saving_percent}% | €{measure.annual_saving_eur}/yr
                                </div>
                              </div>
                            </div>
                            <div className="mt-2 text-xs text-muted-foreground italic">
                              {measure.comfort_improvement}
                            </div>
                          </div>
                        ))}
                      </div>
                      
                      {/* Stage Summary */}
                      <div className="mt-4 pt-4 border-t border-border flex items-center justify-between text-sm">
                        <div>
                          After Stage {stage.stage}: <span className={`px-2 py-0.5 rounded text-white ${getEPCColor(stage.summary.estimated_epc_after)}`}>
                            EPC {stage.summary.estimated_epc_after}
                          </span>
                        </div>
                        <div className="text-emerald-500 font-medium">
                          Cumulative: -{stage.summary.cumulative_saving_percent}% energy
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}

                {/* Recommendations */}
                {roadmap.recommendations && roadmap.recommendations.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Leaf className="w-5 h-5 text-emerald-500" />
                        Recommendations
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {roadmap.recommendations.map((rec, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm">
                            <TrendingUp className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!roadmap && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Map className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Enter building details to generate your retrofit roadmap</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default RetrofitRoadmap;

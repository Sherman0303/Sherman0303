import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ArrowLeft, Leaf, TreeDeciduous, Factory, TrendingDown, Info } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const INSULATION_TYPES = [
  { id: 'mineral_wool', name: 'Mineral Wool' },
  { id: 'glass_wool', name: 'Glass Wool' },
  { id: 'eps', name: 'EPS (Polystyrene)' },
  { id: 'xps', name: 'XPS (Polystyrene)' },
  { id: 'pir', name: 'PIR/PUR Foam' },
  { id: 'phenolic', name: 'Phenolic Foam' },
  { id: 'wood_fibre', name: 'Wood Fibre' },
  { id: 'cellulose', name: 'Cellulose' },
  { id: 'hemp', name: 'Hemp' },
  { id: 'cork', name: 'Cork' }
];

const EmbodiedCarbon = () => {
  const [loading, setLoading] = useState(false);
  const [materials, setMaterials] = useState(null);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [retrofitResult, setRetrofitResult] = useState(null);
  
  const [compareForm, setCompareForm] = useState({
    types: ['mineral_wool', 'eps', 'wood_fibre'],
    thickness: 100,
    area: 80
  });

  const [retrofitForm, setRetrofitForm] = useState({
    wall_type: 'mineral_wool',
    wall_thickness: 100,
    wall_area: 80,
    roof_type: 'mineral_wool',
    roof_thickness: 200,
    roof_area: 50,
    window_type: 'triple_timber',
    window_area: 15,
    heating_type: 'ashp_monobloc',
    ventilation_type: 'mvhr_medium',
    solar_capacity: 4,
    energy_saving: 7500
  });

  useEffect(() => {
    loadMaterials();
  }, []);

  const loadMaterials = async () => {
    try {
      const res = await axios.get(`${API}/carbon/materials`);
      setMaterials(res.data);
    } catch (e) {
      console.error('Failed to load materials');
    }
  };

  const compareInsulation = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/carbon/compare-insulation`, {
        insulation_types: compareForm.types,
        thickness_mm: parseFloat(compareForm.thickness),
        area_m2: parseFloat(compareForm.area)
      });
      setComparisonResult(res.data);
      toast.success('Comparison complete');
    } catch (error) {
      toast.error('Comparison failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const calculateRetrofitCarbon = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/carbon/calculate`, {
        wall_insulation: {
          type: retrofitForm.wall_type,
          thickness_mm: parseFloat(retrofitForm.wall_thickness),
          area_m2: parseFloat(retrofitForm.wall_area)
        },
        roof_insulation: {
          type: retrofitForm.roof_type,
          thickness_mm: parseFloat(retrofitForm.roof_thickness),
          area_m2: parseFloat(retrofitForm.roof_area)
        },
        windows: {
          type: retrofitForm.window_type,
          area_m2: parseFloat(retrofitForm.window_area)
        },
        heating: {
          type: retrofitForm.heating_type,
          quantity: 1
        },
        ventilation: {
          type: retrofitForm.ventilation_type,
          quantity: 1
        },
        solar: {
          type: 'solar_mono',
          capacity_kwp: parseFloat(retrofitForm.solar_capacity)
        },
        energy_saving_kwh: parseFloat(retrofitForm.energy_saving)
      });
      setRetrofitResult(res.data);
      toast.success('Carbon calculation complete');
    } catch (error) {
      toast.error('Calculation failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const chartData = comparisonResult?.comparisons?.map(c => ({
    name: c.name.split(' ')[0],
    carbon: c.embodied_carbon_kg,
    fill: c.is_carbon_negative ? '#22c55e' : c.renewable ? '#84cc16' : '#f59e0b'
  })) || [];

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Leaf className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                EMBODIED CARBON
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            EMBODIED CARBON CALCULATOR
          </h1>
          <p className="text-muted-foreground">
            Calculate and compare the carbon footprint of retrofit materials
          </p>
        </div>

        <Tabs defaultValue="compare" className="space-y-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="compare" data-testid="compare-tab">Compare Materials</TabsTrigger>
            <TabsTrigger value="retrofit" data-testid="retrofit-tab">Full Retrofit</TabsTrigger>
          </TabsList>

          {/* Compare Insulation Tab */}
          <TabsContent value="compare" className="space-y-6">
            <div className="grid lg:grid-cols-2 gap-8">
              <Card>
                <CardHeader>
                  <CardTitle>Compare Insulation Materials</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Select Materials to Compare</Label>
                    <div className="grid grid-cols-2 gap-2">
                      {INSULATION_TYPES.map(type => (
                        <label key={type.id} className="flex items-center gap-2 p-2 bg-muted rounded cursor-pointer hover:bg-muted/80">
                          <input
                            type="checkbox"
                            checked={compareForm.types.includes(type.id)}
                            onChange={(e) => {
                              if (e.target.checked) {
                                setCompareForm(p => ({ ...p, types: [...p.types, type.id] }));
                              } else {
                                setCompareForm(p => ({ ...p, types: p.types.filter(t => t !== type.id) }));
                              }
                            }}
                            className="rounded"
                          />
                          <span className="text-sm">{type.name}</span>
                        </label>
                      ))}
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>Thickness (mm)</Label>
                      <Input
                        type="number"
                        value={compareForm.thickness}
                        onChange={e => setCompareForm(p => ({ ...p, thickness: e.target.value }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Area (m²)</Label>
                      <Input
                        type="number"
                        value={compareForm.area}
                        onChange={e => setCompareForm(p => ({ ...p, area: e.target.value }))}
                      />
                    </div>
                  </div>

                  <Button onClick={compareInsulation} className="w-full" disabled={loading} data-testid="compare-btn">
                    {loading ? 'Comparing...' : 'Compare Carbon Footprint'}
                  </Button>
                </CardContent>
              </Card>

              {comparisonResult && (
                <Card>
                  <CardHeader>
                    <CardTitle>Comparison Results</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="h-64 mb-4">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chartData} layout="vertical">
                          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                          <XAxis type="number" stroke="#888" />
                          <YAxis dataKey="name" type="category" stroke="#888" width={80} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }}
                            formatter={(value) => [`${Math.round(value)} kg CO₂e`, 'Carbon']}
                          />
                          <Bar dataKey="carbon" radius={[0, 4, 4, 0]}>
                            {chartData.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.fill} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>

                    <div className="p-3 bg-emerald-500/10 rounded text-sm">
                      <strong>Lowest Carbon:</strong> {comparisonResult.recommendation.lowest_carbon}
                      <br />
                      <span className="text-muted-foreground">
                        Saves {comparisonResult.recommendation.carbon_difference_kg} kg CO₂e compared to highest
                      </span>
                    </div>

                    <div className="mt-4 flex gap-4 text-xs">
                      <div className="flex items-center gap-1">
                        <div className="w-3 h-3 bg-emerald-500 rounded"></div>
                        <span>Carbon negative</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <div className="w-3 h-3 bg-lime-500 rounded"></div>
                        <span>Renewable</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <div className="w-3 h-3 bg-amber-500 rounded"></div>
                        <span>Conventional</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          </TabsContent>

          {/* Full Retrofit Tab */}
          <TabsContent value="retrofit" className="space-y-6">
            <div className="grid lg:grid-cols-3 gap-8">
              <Card>
                <CardHeader>
                  <CardTitle>Retrofit Specification</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Wall Insulation</Label>
                    <Select
                      value={retrofitForm.wall_type}
                      onValueChange={v => setRetrofitForm(p => ({ ...p, wall_type: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {INSULATION_TYPES.map(t => (
                          <SelectItem key={t.id} value={t.id}>{t.name}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <div className="grid grid-cols-2 gap-2">
                      <Input
                        type="number"
                        placeholder="Thickness mm"
                        value={retrofitForm.wall_thickness}
                        onChange={e => setRetrofitForm(p => ({ ...p, wall_thickness: e.target.value }))}
                      />
                      <Input
                        type="number"
                        placeholder="Area m²"
                        value={retrofitForm.wall_area}
                        onChange={e => setRetrofitForm(p => ({ ...p, wall_area: e.target.value }))}
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label>Window Type</Label>
                    <Select
                      value={retrofitForm.window_type}
                      onValueChange={v => setRetrofitForm(p => ({ ...p, window_type: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="double_pvc">Double Glazed PVC</SelectItem>
                        <SelectItem value="double_timber">Double Glazed Timber</SelectItem>
                        <SelectItem value="triple_pvc">Triple Glazed PVC</SelectItem>
                        <SelectItem value="triple_timber">Triple Glazed Timber</SelectItem>
                        <SelectItem value="triple_timber_alu">Triple Glazed Timber-Alu</SelectItem>
                      </SelectContent>
                    </Select>
                    <Input
                      type="number"
                      placeholder="Window area m²"
                      value={retrofitForm.window_area}
                      onChange={e => setRetrofitForm(p => ({ ...p, window_area: e.target.value }))}
                    />
                  </div>

                  <div className="space-y-2">
                    <Label>Expected Energy Saving (kWh/yr)</Label>
                    <Input
                      type="number"
                      value={retrofitForm.energy_saving}
                      onChange={e => setRetrofitForm(p => ({ ...p, energy_saving: e.target.value }))}
                    />
                  </div>

                  <Button onClick={calculateRetrofitCarbon} className="w-full" disabled={loading} data-testid="calculate-btn">
                    {loading ? 'Calculating...' : 'Calculate Carbon Impact'}
                  </Button>
                </CardContent>
              </Card>

              {retrofitResult && (
                <div className="lg:col-span-2 space-y-6">
                  {/* Summary Cards */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <Card className={retrofitResult.summary.net_embodied_carbon_kg < 0 ? 'bg-emerald-500/5 border-emerald-500/30' : ''}>
                      <CardContent className="p-4 text-center">
                        <Factory className="w-6 h-6 mx-auto mb-2 text-amber-500" />
                        <div className="text-2xl font-bold">
                          {Math.abs(retrofitResult.summary.total_embodied_carbon_kg).toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground">kg CO₂e embodied</div>
                      </CardContent>
                    </Card>
                    <Card className="bg-emerald-500/5 border-emerald-500/30">
                      <CardContent className="p-4 text-center">
                        <TrendingDown className="w-6 h-6 mx-auto mb-2 text-emerald-500" />
                        <div className="text-2xl font-bold text-emerald-500">
                          {retrofitResult.summary.annual_operational_saving_kg.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground">kg CO₂e saved/year</div>
                      </CardContent>
                    </Card>
                    <Card>
                      <CardContent className="p-4 text-center">
                        <Leaf className="w-6 h-6 mx-auto mb-2 text-green-500" />
                        <div className="text-2xl font-bold">
                          {retrofitResult.summary.carbon_payback_years}
                        </div>
                        <div className="text-xs text-muted-foreground">years carbon payback</div>
                      </CardContent>
                    </Card>
                    <Card className={retrofitResult.summary.is_net_carbon_benefit ? 'bg-green-500/5 border-green-500/30' : ''}>
                      <CardContent className="p-4 text-center">
                        <TreeDeciduous className="w-6 h-6 mx-auto mb-2 text-green-500" />
                        <div className="text-2xl font-bold text-green-500">
                          {retrofitResult.context.tonnes_co2_saved_30yr}t
                        </div>
                        <div className="text-xs text-muted-foreground">CO₂ saved over 30yr</div>
                      </CardContent>
                    </Card>
                  </div>

                  {/* Breakdown */}
                  <Card>
                    <CardHeader>
                      <CardTitle>Carbon Breakdown by Element</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {retrofitResult.breakdown.map((item, i) => (
                          <div key={i} className="flex items-center justify-between p-3 bg-muted rounded">
                            <div>
                              <div className="font-medium">{item.element}</div>
                              <div className="text-sm text-muted-foreground">
                                {item.material_name} • {item.quantity} {item.unit}
                              </div>
                            </div>
                            <div className={`font-bold ${item.is_carbon_negative ? 'text-emerald-500' : ''}`}>
                              {item.is_carbon_negative ? '-' : ''}{Math.abs(item.embodied_carbon_kg).toLocaleString()} kg
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>

                  {/* Context */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Info className="w-5 h-5" />
                        Environmental Context
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 gap-4 text-center">
                        <div className="p-4 bg-muted rounded">
                          <TreeDeciduous className="w-8 h-8 mx-auto mb-2 text-green-500" />
                          <div className="text-2xl font-bold">{retrofitResult.context.equivalent_trees_year}</div>
                          <div className="text-sm text-muted-foreground">trees planted (annual equivalent)</div>
                        </div>
                        <div className="p-4 bg-muted rounded">
                          <Factory className="w-8 h-8 mx-auto mb-2 text-amber-500" />
                          <div className="text-2xl font-bold">{(retrofitResult.context.equivalent_car_km / 1000).toFixed(0)}k</div>
                          <div className="text-sm text-muted-foreground">km of driving avoided (annual)</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              )}
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
};

export default EmbodiedCarbon;

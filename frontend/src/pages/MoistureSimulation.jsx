import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { ArrowLeft, Droplets, AlertTriangle, CheckCircle, Thermometer } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const PRESET_WALLS = {
  solid_brick: {
    name: 'Solid Brick Wall (225mm)',
    layers: [
      { name: 'Plaster', thickness_mm: 13, lambda: 0.5, mu: 10 },
      { name: 'Brick', thickness_mm: 215, lambda: 0.77, mu: 10 },
      { name: 'Render', thickness_mm: 20, lambda: 1.0, mu: 20 }
    ]
  },
  cavity_wall: {
    name: 'Cavity Wall (unfilled)',
    layers: [
      { name: 'Plaster', thickness_mm: 13, lambda: 0.5, mu: 10 },
      { name: 'Block inner leaf', thickness_mm: 100, lambda: 0.38, mu: 10 },
      { name: 'Air gap', thickness_mm: 50, lambda: 0.18, mu: 1 },
      { name: 'Brick outer leaf', thickness_mm: 102, lambda: 0.77, mu: 10 }
    ]
  },
  timber_frame: {
    name: 'Timber Frame (insulated)',
    layers: [
      { name: 'Plasterboard', thickness_mm: 12.5, lambda: 0.21, mu: 8 },
      { name: 'Mineral wool', thickness_mm: 140, lambda: 0.035, mu: 1 },
      { name: 'OSB sheathing', thickness_mm: 9, lambda: 0.13, mu: 50 },
      { name: 'Air gap', thickness_mm: 25, lambda: 0.18, mu: 1 },
      { name: 'Cladding', thickness_mm: 20, lambda: 0.25, mu: 50 }
    ]
  }
};

const INSULATION_TYPES = [
  { id: 'mineral_wool', name: 'Mineral Wool', lambda: 0.035 },
  { id: 'eps', name: 'EPS', lambda: 0.038 },
  { id: 'xps', name: 'XPS', lambda: 0.034 },
  { id: 'pir', name: 'PIR Board', lambda: 0.022 },
  { id: 'wood_fibre', name: 'Wood Fibre', lambda: 0.038 },
  { id: 'phenolic', name: 'Phenolic Foam', lambda: 0.020 }
];

const MoistureSimulation = () => {
  const [loading, setLoading] = useState(false);
  const [selectedPreset, setSelectedPreset] = useState('');
  const [layers, setLayers] = useState([]);
  const [result, setResult] = useState(null);
  
  const [conditions, setConditions] = useState({
    internal_temp: 20,
    internal_rh: 50,
    external_temp: 0,
    external_rh: 90
  });

  const [retrofitData, setRetrofitData] = useState({
    retrofit_type: 'ewi',
    insulation_material: 'mineral_wool',
    insulation_thickness_mm: 100,
    include_vcl: true
  });

  const [retrofitResult, setRetrofitResult] = useState(null);

  const loadPreset = (presetId) => {
    setSelectedPreset(presetId);
    setLayers(PRESET_WALLS[presetId].layers);
    setResult(null);
    setRetrofitResult(null);
  };

  const runAnalysis = async () => {
    if (layers.length === 0) {
      toast.error('Please select a wall type or add layers');
      return;
    }
    
    setLoading(true);
    try {
      const response = await axios.post(`${API}/moisture/glaser-analysis`, {
        layers,
        internal_temp: parseFloat(conditions.internal_temp),
        internal_rh: parseFloat(conditions.internal_rh),
        external_temp: parseFloat(conditions.external_temp),
        external_rh: parseFloat(conditions.external_rh)
      });
      setResult(response.data);
      toast.success('Analysis complete');
    } catch (error) {
      toast.error('Analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const runRetrofitAnalysis = async () => {
    if (layers.length === 0) {
      toast.error('Please select a wall type first');
      return;
    }
    
    setLoading(true);
    try {
      const response = await axios.post(`${API}/moisture/retrofit-impact`, {
        existing_layers: layers,
        retrofit_type: retrofitData.retrofit_type,
        insulation_material: retrofitData.insulation_material,
        insulation_thickness_mm: parseFloat(retrofitData.insulation_thickness_mm),
        include_vcl: retrofitData.include_vcl,
        internal_temp: parseFloat(conditions.internal_temp),
        internal_rh: parseFloat(conditions.internal_rh),
        external_temp_winter: parseFloat(conditions.external_temp),
        external_rh_winter: parseFloat(conditions.external_rh)
      });
      setRetrofitResult(response.data);
      toast.success('Retrofit analysis complete');
    } catch (error) {
      toast.error('Retrofit analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'high': return 'text-red-500 bg-red-500/10';
      case 'moderate': return 'text-amber-500 bg-amber-500/10';
      default: return 'text-emerald-500 bg-emerald-500/10';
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
              <Droplets className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                MOISTURE SIMULATION
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            CONDENSATION & MOISTURE SIMULATION
          </h1>
          <p className="text-muted-foreground">
            Glaser method analysis for condensation risk assessment (ISO 13788)
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Section */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Wall Type</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {Object.entries(PRESET_WALLS).map(([key, wall]) => (
                  <button
                    key={key}
                    onClick={() => loadPreset(key)}
                    className={`w-full text-left p-3 rounded border transition-colors ${
                      selectedPreset === key
                        ? 'border-primary bg-primary/10'
                        : 'border-border hover:border-primary/50'
                    }`}
                  >
                    <div className="font-medium text-sm">{wall.name}</div>
                    <div className="text-xs text-muted-foreground">{wall.layers.length} layers</div>
                  </button>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Boundary Conditions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Internal Temp (°C)</Label>
                    <Input
                      type="number"
                      value={conditions.internal_temp}
                      onChange={e => setConditions(p => ({ ...p, internal_temp: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Internal RH (%)</Label>
                    <Input
                      type="number"
                      value={conditions.internal_rh}
                      onChange={e => setConditions(p => ({ ...p, internal_rh: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>External Temp (°C)</Label>
                    <Input
                      type="number"
                      value={conditions.external_temp}
                      onChange={e => setConditions(p => ({ ...p, external_temp: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>External RH (%)</Label>
                    <Input
                      type="number"
                      value={conditions.external_rh}
                      onChange={e => setConditions(p => ({ ...p, external_rh: e.target.value }))}
                    />
                  </div>
                </div>
                <Button onClick={runAnalysis} className="w-full" disabled={loading || layers.length === 0}>
                  {loading ? 'Analyzing...' : 'Run Glaser Analysis'}
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Retrofit Scenario</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Retrofit Type</Label>
                  <Select
                    value={retrofitData.retrofit_type}
                    onValueChange={v => setRetrofitData(p => ({ ...p, retrofit_type: v }))}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="ewi">External Wall Insulation (EWI)</SelectItem>
                      <SelectItem value="iwi">Internal Wall Insulation (IWI)</SelectItem>
                      <SelectItem value="cavity">Cavity Fill</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Insulation Material</Label>
                  <Select
                    value={retrofitData.insulation_material}
                    onValueChange={v => setRetrofitData(p => ({ ...p, insulation_material: v }))}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {INSULATION_TYPES.map(ins => (
                        <SelectItem key={ins.id} value={ins.id}>
                          {ins.name} (λ={ins.lambda})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Thickness (mm)</Label>
                  <Input
                    type="number"
                    value={retrofitData.insulation_thickness_mm}
                    onChange={e => setRetrofitData(p => ({ ...p, insulation_thickness_mm: e.target.value }))}
                  />
                </div>
                <div className="flex items-center gap-2">
                  <Checkbox
                    checked={retrofitData.include_vcl}
                    onCheckedChange={v => setRetrofitData(p => ({ ...p, include_vcl: v }))}
                  />
                  <Label>Include Vapour Control Layer (VCL)</Label>
                </div>
                <Button onClick={runRetrofitAnalysis} className="w-full" disabled={loading || layers.length === 0}>
                  Analyze Retrofit Impact
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Results Section */}
          <div className="lg:col-span-2 space-y-6">
            {/* Current Wall Layers */}
            {layers.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>Wall Construction</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex items-stretch h-20 rounded overflow-hidden border border-border mb-4">
                    <div className="w-12 bg-amber-600 flex items-center justify-center text-xs text-white font-bold">IN</div>
                    {layers.map((layer, i) => {
                      const width = Math.max(30, layer.thickness_mm / 3);
                      let bgColor = 'bg-gray-400';
                      if (layer.name.toLowerCase().includes('insulation') || layer.name.toLowerCase().includes('wool')) bgColor = 'bg-yellow-400';
                      else if (layer.name.toLowerCase().includes('brick')) bgColor = 'bg-red-400';
                      else if (layer.name.toLowerCase().includes('block') || layer.name.toLowerCase().includes('concrete')) bgColor = 'bg-gray-500';
                      else if (layer.name.toLowerCase().includes('air')) bgColor = 'bg-sky-200';
                      else if (layer.name.toLowerCase().includes('osb') || layer.name.toLowerCase().includes('board')) bgColor = 'bg-amber-700';
                      
                      return (
                        <div
                          key={i}
                          className={`${bgColor} flex items-center justify-center text-xs border-r border-white/30`}
                          style={{ width: `${width}px` }}
                          title={`${layer.name}: ${layer.thickness_mm}mm`}
                        >
                          <span className="rotate-90 whitespace-nowrap text-black/70 font-medium">
                            {layer.thickness_mm}
                          </span>
                        </div>
                      );
                    })}
                    <div className="w-12 bg-blue-600 flex items-center justify-center text-xs text-white font-bold">OUT</div>
                  </div>
                  
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left py-1">Layer</th>
                        <th className="text-right py-1">d (mm)</th>
                        <th className="text-right py-1">λ</th>
                        <th className="text-right py-1">μ</th>
                      </tr>
                    </thead>
                    <tbody>
                      {layers.map((layer, i) => (
                        <tr key={i} className="border-b border-border/50">
                          <td className="py-1">{layer.name}</td>
                          <td className="text-right font-mono">{layer.thickness_mm}</td>
                          <td className="text-right font-mono">{layer.lambda}</td>
                          <td className="text-right font-mono">{layer.mu}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </CardContent>
              </Card>
            )}

            {/* Glaser Analysis Result */}
            {result && (
              <Card className={`border-2 ${getRiskColor(result.overall_risk).replace('text-', 'border-').replace('/10', '/50')}`}>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>Condensation Analysis Result</span>
                    <span className={`px-3 py-1 rounded ${getRiskColor(result.overall_risk)}`}>
                      {result.overall_risk.toUpperCase()} RISK
                    </span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-2 gap-4 mb-4">
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Total R-value</div>
                      <div className="text-xl font-bold">{result.thermal_resistance_total} m²K/W</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Vapour Resistance (Sd)</div>
                      <div className="text-xl font-bold">{result.vapour_resistance_sd_total} m</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Internal Dewpoint</div>
                      <div className="text-xl font-bold">{result.dewpoint_internal}°C</div>
                    </div>
                    <div className="p-3 bg-muted rounded">
                      <div className="text-sm text-muted-foreground">Interstitial Risk</div>
                      <div className={`text-xl font-bold ${result.interstitial_condensation_risk ? 'text-red-500' : 'text-emerald-500'}`}>
                        {result.interstitial_condensation_risk ? 'YES' : 'NO'}
                      </div>
                    </div>
                  </div>

                  {result.condensation_zones.length > 0 && (
                    <div className="mt-4">
                      <h4 className="font-semibold mb-2 flex items-center gap-2">
                        <AlertTriangle className="w-4 h-4 text-amber-500" />
                        Condensation Zones
                      </h4>
                      <div className="space-y-2">
                        {result.condensation_zones.map((zone, i) => (
                          <div key={i} className="p-3 bg-red-500/10 border border-red-500/30 rounded">
                            <div className="font-medium">{zone.position}</div>
                            <div className="text-sm text-muted-foreground">
                              At {zone.distance_mm}mm, {zone.temperature}°C
                            </div>
                            <div className="text-sm text-red-500">
                              Excess vapour pressure: {zone.excess_vapour_pressure} Pa
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {result.condensation_zones.length === 0 && (
                    <div className="mt-4 p-4 bg-emerald-500/10 rounded flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-emerald-500" />
                      <span>No condensation zones identified in this construction</span>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}

            {/* Retrofit Impact Result */}
            {retrofitResult && (
              <Card className="border-primary/50">
                <CardHeader>
                  <CardTitle>Retrofit Moisture Impact</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-3 gap-4 mb-4">
                    <div className={`p-3 rounded ${getRiskColor(retrofitResult.existing_assembly_risk)}`}>
                      <div className="text-sm opacity-75">Before</div>
                      <div className="text-xl font-bold uppercase">{retrofitResult.existing_assembly_risk}</div>
                    </div>
                    <div className="flex items-center justify-center text-2xl text-muted-foreground">→</div>
                    <div className={`p-3 rounded ${getRiskColor(retrofitResult.retrofit_assembly_risk)}`}>
                      <div className="text-sm opacity-75">After</div>
                      <div className="text-xl font-bold uppercase">{retrofitResult.retrofit_assembly_risk}</div>
                    </div>
                  </div>

                  <div className="p-3 bg-muted rounded mb-4">
                    <div className="text-sm font-medium">Retrofit Configuration</div>
                    <div className="text-sm text-muted-foreground">
                      {retrofitResult.insulation.material} • {retrofitResult.insulation.thickness_mm}mm • 
                      {retrofitResult.retrofit_type.toUpperCase()} • 
                      VCL: {retrofitResult.insulation.vcl_included ? 'Yes' : 'No'}
                    </div>
                  </div>

                  {retrofitResult.warnings.length > 0 && (
                    <div className="space-y-2 mb-4">
                      {retrofitResult.warnings.map((warning, i) => (
                        <div key={i} className="p-3 bg-red-500/10 border border-red-500/30 rounded flex items-start gap-2">
                          <AlertTriangle className="w-4 h-4 text-red-500 mt-0.5" />
                          <span className="text-sm">{warning}</span>
                        </div>
                      ))}
                    </div>
                  )}

                  {retrofitResult.recommendations.length > 0 && (
                    <div>
                      <h4 className="font-semibold mb-2">Recommendations</h4>
                      <ul className="space-y-1">
                        {retrofitResult.recommendations.map((rec, i) => (
                          <li key={i} className="text-sm flex items-start gap-2">
                            <span className="text-primary">•</span>
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}

            {!result && !retrofitResult && layers.length === 0 && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Droplets className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select a wall type to begin moisture analysis</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default MoistureSimulation;

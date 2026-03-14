import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, Droplets, Thermometer, Layers, AlertTriangle, 
  Plus, Trash2, Play, Download, Info, CheckCircle, XCircle
} from 'lucide-react';
import { toast } from 'sonner';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, 
  Legend, ResponsiveContainer, ReferenceLine, Area, ComposedChart
} from 'recharts';

// Common building materials with thermal and vapour properties
const MATERIALS_DATABASE = [
  { id: 'brick', name: 'Brick', lambda: 0.77, mu: 10 },
  { id: 'concrete_dense', name: 'Dense Concrete', lambda: 1.4, mu: 100 },
  { id: 'concrete_light', name: 'Lightweight Concrete', lambda: 0.5, mu: 10 },
  { id: 'aac_block', name: 'AAC Block', lambda: 0.16, mu: 5 },
  { id: 'stone', name: 'Stone', lambda: 1.5, mu: 50 },
  { id: 'mineral_wool', name: 'Mineral Wool', lambda: 0.035, mu: 1 },
  { id: 'eps', name: 'EPS Insulation', lambda: 0.038, mu: 30 },
  { id: 'xps', name: 'XPS Insulation', lambda: 0.034, mu: 150 },
  { id: 'pir', name: 'PIR/PUR Insulation', lambda: 0.022, mu: 50 },
  { id: 'wood_fibre', name: 'Wood Fibre Board', lambda: 0.038, mu: 5 },
  { id: 'phenolic', name: 'Phenolic Foam', lambda: 0.020, mu: 50 },
  { id: 'plasterboard', name: 'Plasterboard', lambda: 0.25, mu: 8 },
  { id: 'osb', name: 'OSB Board', lambda: 0.13, mu: 50 },
  { id: 'plywood', name: 'Plywood', lambda: 0.13, mu: 150 },
  { id: 'plaster', name: 'Plaster', lambda: 0.5, mu: 10 },
  { id: 'render_cement', name: 'Cement Render', lambda: 1.0, mu: 20 },
  { id: 'render_lime', name: 'Lime Render', lambda: 0.8, mu: 10 },
  { id: 'air_gap', name: 'Air Gap', lambda: 0.18, mu: 1 },
  { id: 'vapour_barrier', name: 'Vapour Barrier (PE)', lambda: 0.4, mu: 50000 },
  { id: 'vapour_check', name: 'Vapour Check Layer', lambda: 0.4, mu: 5000 },
  { id: 'breather_membrane', name: 'Breather Membrane', lambda: 0.4, mu: 0.1 }
];

const GlaserAnalysis = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  // Wall layers (outside to inside)
  const [layers, setLayers] = useState([
    { material: 'render_cement', thickness_mm: 20 },
    { material: 'brick', thickness_mm: 100 },
    { material: 'air_gap', thickness_mm: 50 },
    { material: 'brick', thickness_mm: 100 },
    { material: 'plaster', thickness_mm: 15 }
  ]);
  
  // Boundary conditions
  const [conditions, setConditions] = useState({
    internal_temp: 20,
    internal_rh: 50,
    external_temp: 5,
    external_rh: 85
  });

  const getMaterialData = (materialId) => {
    return MATERIALS_DATABASE.find(m => m.id === materialId) || MATERIALS_DATABASE[0];
  };

  const addLayer = () => {
    setLayers([...layers, { material: 'mineral_wool', thickness_mm: 100 }]);
  };

  const removeLayer = (index) => {
    if (layers.length > 1) {
      setLayers(layers.filter((_, i) => i !== index));
    }
  };

  const updateLayer = (index, field, value) => {
    const updated = [...layers];
    updated[index] = { ...updated[index], [field]: value };
    setLayers(updated);
  };

  const runAnalysis = async () => {
    setLoading(true);
    try {
      // Convert layers to API format
      const apiLayers = layers.map(layer => {
        const material = getMaterialData(layer.material);
        return {
          name: material.name,
          thickness_mm: layer.thickness_mm,
          thermal_conductivity: material.lambda,
          mu_value: material.mu
        };
      });

      const response = await axios.post(`${API}/moisture/glaser-analysis`, {
        layers: apiLayers,
        internal_temp: conditions.internal_temp,
        internal_rh: conditions.internal_rh,
        external_temp: conditions.external_temp,
        external_rh: conditions.external_rh
      }, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });

      setResult(response.data);
      toast.success('Glaser analysis complete!');
    } catch (error) {
      toast.error('Failed to run analysis: ' + (error.response?.data?.detail || error.message));
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  // Prepare chart data from result
  const getChartData = () => {
    if (!result?.interfaces) return [];
    
    return result.interfaces.map((iface, index) => ({
      position: iface.distance_mm,
      label: iface.position,
      temperature: iface.temperature,
      saturation_pressure: iface.saturation_pressure,
      actual_pressure: iface.actual_pressure,
      dewpoint: iface.dewpoint,
      condensation: iface.actual_pressure > iface.saturation_pressure
    }));
  };

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'high': return 'text-red-500 bg-red-500/10';
      case 'moderate': return 'text-amber-500 bg-amber-500/10';
      case 'low': return 'text-green-500 bg-green-500/10';
      default: return 'text-muted-foreground bg-muted';
    }
  };

  const getRiskIcon = (risk) => {
    switch (risk) {
      case 'high': return <XCircle className="w-5 h-5 text-red-500" />;
      case 'moderate': return <AlertTriangle className="w-5 h-5 text-amber-500" />;
      case 'low': return <CheckCircle className="w-5 h-5 text-green-500" />;
      default: return <Info className="w-5 h-5" />;
    }
  };

  // Calculate total wall thickness
  const totalThickness = layers.reduce((sum, l) => sum + l.thickness_mm, 0);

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
              <Droplets className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                GLASER CONDENSATION ANALYSIS
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button 
              onClick={runAnalysis} 
              disabled={loading}
              className="gap-2"
              data-testid="run-analysis-btn"
            >
              <Play className="w-4 h-4" />
              {loading ? 'Analyzing...' : 'Run Analysis'}
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Info Banner */}
        <Card className="mb-6 bg-primary/5 border-primary/20">
          <CardContent className="py-4">
            <div className="flex items-start gap-3">
              <Info className="w-5 h-5 text-primary mt-0.5" />
              <div>
                <p className="font-medium text-sm">Glaser Method (ISO 13788)</p>
                <p className="text-xs text-muted-foreground mt-1">
                  This analysis calculates temperature and vapour pressure profiles through wall layers 
                  to identify potential condensation zones. It helps assess moisture risks in wall assemblies, 
                  especially when adding internal insulation.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Wall Layers */}
          <div className="lg:col-span-2 space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Layers className="w-5 h-5 text-primary" />
                      Wall Assembly
                    </CardTitle>
                    <CardDescription>
                      Define layers from OUTSIDE to INSIDE (left to right)
                    </CardDescription>
                  </div>
                  <Button variant="outline" size="sm" onClick={addLayer} className="gap-2">
                    <Plus className="w-4 h-4" />
                    Add Layer
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {layers.map((layer, index) => {
                    const material = getMaterialData(layer.material);
                    return (
                      <div 
                        key={index}
                        className="flex items-center gap-3 p-3 bg-secondary/30 rounded-lg border border-border"
                      >
                        <span className="text-xs text-muted-foreground font-mono w-6">
                          {index === 0 ? 'EXT' : index === layers.length - 1 ? 'INT' : index}
                        </span>
                        
                        <Select
                          value={layer.material}
                          onValueChange={(v) => updateLayer(index, 'material', v)}
                        >
                          <SelectTrigger className="flex-1" data-testid={`layer-material-${index}`}>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {MATERIALS_DATABASE.map(m => (
                              <SelectItem key={m.id} value={m.id}>
                                {m.name} (λ={m.lambda}, μ={m.mu})
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                        
                        <div className="flex items-center gap-2">
                          <Input
                            type="number"
                            value={layer.thickness_mm}
                            onChange={(e) => updateLayer(index, 'thickness_mm', parseInt(e.target.value) || 0)}
                            className="w-20"
                            data-testid={`layer-thickness-${index}`}
                          />
                          <span className="text-xs text-muted-foreground">mm</span>
                        </div>
                        
                        <div className="text-xs text-muted-foreground w-24">
                          R={((layer.thickness_mm / 1000) / material.lambda).toFixed(3)}
                        </div>
                        
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => removeLayer(index)}
                          disabled={layers.length <= 1}
                        >
                          <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                        </Button>
                      </div>
                    );
                  })}
                </div>
                
                <div className="mt-4 p-3 bg-muted/50 rounded-lg flex items-center justify-between text-sm">
                  <span>Total Wall Thickness:</span>
                  <span className="font-mono font-medium">{totalThickness} mm</span>
                </div>
              </CardContent>
            </Card>

            {/* Results Section */}
            {result && (
              <>
                {/* Risk Summary */}
                <Card className={result.overall_risk === 'high' ? 'border-red-500/50' : result.overall_risk === 'moderate' ? 'border-amber-500/50' : 'border-green-500/50'}>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      {getRiskIcon(result.overall_risk)}
                      Analysis Results
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                      <div className="p-3 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Overall Risk</p>
                        <Badge className={getRiskColor(result.overall_risk)}>
                          {result.overall_risk?.toUpperCase()}
                        </Badge>
                      </div>
                      <div className="p-3 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Total R-Value</p>
                        <p className="font-mono text-lg">{result.thermal_resistance_total} m²K/W</p>
                      </div>
                      <div className="p-3 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Total Sd-Value</p>
                        <p className="font-mono text-lg">{result.vapour_resistance_sd_total} m</p>
                      </div>
                      <div className="p-3 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Interstitial Risk</p>
                        <Badge variant={result.interstitial_condensation_risk ? "destructive" : "secondary"}>
                          {result.interstitial_condensation_risk ? 'YES' : 'NO'}
                        </Badge>
                      </div>
                    </div>

                    {/* Condensation Zones */}
                    {result.condensation_zones?.length > 0 && (
                      <div className="mt-4 p-4 bg-red-500/10 border border-red-500/30 rounded-lg">
                        <p className="font-medium text-red-400 mb-2 flex items-center gap-2">
                          <AlertTriangle className="w-4 h-4" />
                          Condensation Risk Zones
                        </p>
                        <div className="space-y-2">
                          {result.condensation_zones.map((zone, i) => (
                            <div key={i} className="text-sm flex items-center justify-between">
                              <span>{zone.position} ({zone.distance_mm}mm)</span>
                              <span className="text-xs">
                                Excess: {zone.excess_vapour_pressure} Pa | 
                                <Badge variant="outline" className="ml-2">
                                  {zone.severity}
                                </Badge>
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Temperature & Pressure Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Thermometer className="w-5 h-5 text-primary" />
                      Temperature & Vapour Pressure Profile
                    </CardTitle>
                    <CardDescription>
                      Condensation occurs where actual pressure exceeds saturation pressure
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <ComposedChart data={getChartData()} margin={{ top: 20, right: 30, left: 0, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                          <XAxis 
                            dataKey="position" 
                            label={{ value: 'Distance from External Surface (mm)', position: 'bottom', offset: 0 }}
                            tick={{ fontSize: 10 }}
                          />
                          <YAxis 
                            yAxisId="temp"
                            orientation="left"
                            label={{ value: 'Temperature (°C)', angle: -90, position: 'insideLeft' }}
                            tick={{ fontSize: 10 }}
                          />
                          <YAxis 
                            yAxisId="pressure"
                            orientation="right"
                            label={{ value: 'Pressure (Pa)', angle: 90, position: 'insideRight' }}
                            tick={{ fontSize: 10 }}
                          />
                          <Tooltip 
                            contentStyle={{ backgroundColor: '#1a1a2e', border: '1px solid #333' }}
                            labelFormatter={(value) => `Position: ${value}mm`}
                          />
                          <Legend />
                          <Line 
                            yAxisId="temp"
                            type="monotone" 
                            dataKey="temperature" 
                            stroke="#ef4444" 
                            strokeWidth={2}
                            name="Temperature (°C)"
                            dot={{ fill: '#ef4444' }}
                          />
                          <Line 
                            yAxisId="pressure"
                            type="monotone" 
                            dataKey="saturation_pressure" 
                            stroke="#22c55e" 
                            strokeWidth={2}
                            name="Saturation Pressure (Pa)"
                            dot={{ fill: '#22c55e' }}
                          />
                          <Line 
                            yAxisId="pressure"
                            type="monotone" 
                            dataKey="actual_pressure" 
                            stroke="#3b82f6" 
                            strokeWidth={2}
                            strokeDasharray="5 5"
                            name="Actual Pressure (Pa)"
                            dot={{ fill: '#3b82f6' }}
                          />
                        </ComposedChart>
                      </ResponsiveContainer>
                    </div>
                    <p className="text-xs text-muted-foreground mt-2 text-center">
                      Green line = maximum possible vapour pressure at each temperature. 
                      Blue dashed = actual vapour pressure. Condensation risk where blue exceeds green.
                    </p>
                  </CardContent>
                </Card>

                {/* Interface Data Table */}
                <Card>
                  <CardHeader>
                    <CardTitle>Layer Interface Data</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="border-b border-border">
                            <th className="text-left py-2 px-3">Position</th>
                            <th className="text-right py-2 px-3">Distance (mm)</th>
                            <th className="text-right py-2 px-3">Temp (°C)</th>
                            <th className="text-right py-2 px-3">Sat. Pressure (Pa)</th>
                            <th className="text-right py-2 px-3">Actual Pressure (Pa)</th>
                            <th className="text-right py-2 px-3">Dewpoint (°C)</th>
                            <th className="text-center py-2 px-3">Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          {result.interfaces?.map((iface, i) => {
                            const hasCondensation = iface.actual_pressure > iface.saturation_pressure;
                            return (
                              <tr 
                                key={i} 
                                className={`border-b border-border/50 ${hasCondensation ? 'bg-red-500/10' : ''}`}
                              >
                                <td className="py-2 px-3">{iface.position}</td>
                                <td className="text-right py-2 px-3 font-mono">{iface.distance_mm}</td>
                                <td className="text-right py-2 px-3 font-mono">{iface.temperature}</td>
                                <td className="text-right py-2 px-3 font-mono">{iface.saturation_pressure}</td>
                                <td className="text-right py-2 px-3 font-mono">{iface.actual_pressure}</td>
                                <td className="text-right py-2 px-3 font-mono">{iface.dewpoint}</td>
                                <td className="text-center py-2 px-3">
                                  {hasCondensation ? (
                                    <Badge variant="destructive">RISK</Badge>
                                  ) : (
                                    <Badge variant="secondary">OK</Badge>
                                  )}
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>
              </>
            )}
          </div>

          {/* Right Column - Boundary Conditions */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Thermometer className="w-5 h-5 text-primary" />
                  Boundary Conditions
                </CardTitle>
                <CardDescription>
                  Set internal and external climate conditions
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Internal Conditions */}
                <div className="p-4 bg-orange-500/10 rounded-lg border border-orange-500/20">
                  <p className="text-sm font-medium text-orange-400 mb-3">Internal (Heated Space)</p>
                  <div className="space-y-3">
                    <div className="space-y-1">
                      <Label className="text-xs">Temperature (°C)</Label>
                      <Input
                        type="number"
                        value={conditions.internal_temp}
                        onChange={(e) => setConditions(prev => ({ 
                          ...prev, 
                          internal_temp: parseFloat(e.target.value) || 20 
                        }))}
                        data-testid="internal-temp"
                      />
                    </div>
                    <div className="space-y-1">
                      <Label className="text-xs">Relative Humidity (%)</Label>
                      <Input
                        type="number"
                        value={conditions.internal_rh}
                        onChange={(e) => setConditions(prev => ({ 
                          ...prev, 
                          internal_rh: parseFloat(e.target.value) || 50 
                        }))}
                        data-testid="internal-rh"
                      />
                    </div>
                  </div>
                </div>

                {/* External Conditions */}
                <div className="p-4 bg-blue-500/10 rounded-lg border border-blue-500/20">
                  <p className="text-sm font-medium text-blue-400 mb-3">External (Outside)</p>
                  <div className="space-y-3">
                    <div className="space-y-1">
                      <Label className="text-xs">Temperature (°C)</Label>
                      <Input
                        type="number"
                        value={conditions.external_temp}
                        onChange={(e) => setConditions(prev => ({ 
                          ...prev, 
                          external_temp: parseFloat(e.target.value) || 5 
                        }))}
                        data-testid="external-temp"
                      />
                    </div>
                    <div className="space-y-1">
                      <Label className="text-xs">Relative Humidity (%)</Label>
                      <Input
                        type="number"
                        value={conditions.external_rh}
                        onChange={(e) => setConditions(prev => ({ 
                          ...prev, 
                          external_rh: parseFloat(e.target.value) || 85 
                        }))}
                        data-testid="external-rh"
                      />
                    </div>
                  </div>
                </div>

                {/* Presets */}
                <div>
                  <Label className="text-xs text-muted-foreground mb-2 block">Quick Presets</Label>
                  <div className="grid grid-cols-2 gap-2">
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => setConditions({
                        internal_temp: 20, internal_rh: 50,
                        external_temp: 0, external_rh: 90
                      })}
                    >
                      Cold Winter
                    </Button>
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => setConditions({
                        internal_temp: 20, internal_rh: 50,
                        external_temp: 10, external_rh: 80
                      })}
                    >
                      Mild Winter
                    </Button>
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => setConditions({
                        internal_temp: 21, internal_rh: 65,
                        external_temp: 5, external_rh: 85
                      })}
                    >
                      High Humidity
                    </Button>
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => setConditions({
                        internal_temp: 18, internal_rh: 45,
                        external_temp: 5, external_rh: 80
                      })}
                    >
                      Low Heating
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Tips Card */}
            <Card className="bg-muted/30">
              <CardHeader>
                <CardTitle className="text-sm flex items-center gap-2">
                  <Info className="w-4 h-4" />
                  Analysis Tips
                </CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-muted-foreground space-y-2">
                <p>• Place vapour barriers on the WARM side (internal) of insulation</p>
                <p>• Use vapour-permeable materials on the cold side</p>
                <p>• Internal insulation increases condensation risk</p>
                <p>• Check winter conditions (coldest month) for worst case</p>
                <p>• High internal RH (bathrooms, kitchens) increases risk</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● GLASER ANALYSIS</span>
        <span className="text-muted-foreground">|</span>
        <span>Layers: {layers.length}</span>
        <span className="text-muted-foreground">|</span>
        <span>Thickness: {totalThickness}mm</span>
        <span className="text-muted-foreground">|</span>
        <span>Int: {conditions.internal_temp}°C / {conditions.internal_rh}%RH</span>
        <span className="text-muted-foreground">|</span>
        <span>Ext: {conditions.external_temp}°C / {conditions.external_rh}%RH</span>
      </div>
    </div>
  );
};

export default GlaserAnalysis;

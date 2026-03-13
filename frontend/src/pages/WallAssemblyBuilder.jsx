import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Building2, ArrowLeft, Layers, Plus, Trash2, Calculator, Target, Check, X } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const WallAssemblyBuilder = () => {
  const [templates, setTemplates] = useState({});
  const [materials, setMaterials] = useState({});
  const [selectedTemplate, setSelectedTemplate] = useState('');
  const [assembly, setAssembly] = useState(null);
  const [calculation, setCalculation] = useState(null);
  const [loading, setLoading] = useState(false);
  
  // Retrofit calculator state
  const [retrofitData, setRetrofitData] = useState({
    insulation_type: 'mineral_wool',
    thickness: 100,
    location: 'external'
  });
  const [retrofitResult, setRetrofitResult] = useState(null);

  useEffect(() => {
    loadTemplatesAndMaterials();
  }, []);

  const loadTemplatesAndMaterials = async () => {
    try {
      const [templatesRes, materialsRes] = await Promise.all([
        axios.get(`${API}/wall-assembly/templates`),
        axios.get(`${API}/wall-assembly/materials`)
      ]);
      setTemplates(templatesRes.data);
      setMaterials(materialsRes.data);
    } catch (error) {
      toast.error('Failed to load data');
    }
  };

  const loadTemplate = async (wallType) => {
    setSelectedTemplate(wallType);
    setLoading(true);
    try {
      const response = await axios.post(`${API}/wall-assembly/create-from-template`, {
        wall_type: wallType
      });
      setAssembly(response.data);
      calculateUValue(response.data);
    } catch (error) {
      toast.error('Failed to load template');
    } finally {
      setLoading(false);
    }
  };

  const calculateUValue = async (assemblyData) => {
    try {
      const response = await axios.post(`${API}/wall-assembly/calculate`, {
        name: assemblyData.name,
        wall_type: assemblyData.wall_type,
        layers: assemblyData.layers,
        cavity_config: assemblyData.cavity_config
      });
      setCalculation(response.data);
    } catch (error) {
      toast.error('Failed to calculate U-value');
    }
  };

  const updateLayerThickness = (index, thickness) => {
    const updated = { ...assembly };
    updated.layers[index].thickness_mm = parseFloat(thickness);
    setAssembly(updated);
  };

  const addLayer = () => {
    const newLayer = {
      material_id: 'mineral_wool',
      thickness_mm: 50,
      position: 'insulation',
      is_cavity: false,
      has_bridging: false,
      bridge_fraction: 0
    };
    setAssembly(prev => ({
      ...prev,
      layers: [...prev.layers, newLayer]
    }));
  };

  const removeLayer = (index) => {
    setAssembly(prev => ({
      ...prev,
      layers: prev.layers.filter((_, i) => i !== index)
    }));
  };

  const recalculate = () => {
    if (assembly) {
      calculateUValue(assembly);
      toast.success('U-value recalculated');
    }
  };

  const calculateRetrofit = async () => {
    if (!selectedTemplate) return;
    
    try {
      const response = await axios.post(`${API}/wall-assembly/retrofit-u-value`, {
        wall_type: selectedTemplate,
        insulation_type: retrofitData.insulation_type,
        insulation_thickness_mm: retrofitData.thickness,
        location: retrofitData.location
      });
      setRetrofitResult(response.data);
      toast.success('Retrofit calculation complete');
    } catch (error) {
      toast.error('Failed to calculate retrofit');
    }
  };

  const getMaterialName = (id) => {
    for (const category of Object.values(materials)) {
      if (category[id]) return category[id].name;
    }
    return id;
  };

  const getAllMaterialsList = () => {
    const list = [];
    for (const [cat, items] of Object.entries(materials)) {
      for (const [id, mat] of Object.entries(items)) {
        list.push({ id, name: mat.name, category: cat, lambda: mat.lambda });
      }
    }
    return list;
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Layers className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                WALL ASSEMBLY BUILDER
              </span>
            </div>
          </div>
          <Link to="/materials">
            <Button variant="outline" size="sm">Materials Database</Button>
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            WALL ASSEMBLY BUILDER
          </h1>
          <p className="text-muted-foreground">
            Define wall construction layer-by-layer and calculate thermal performance
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Template Selection */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Wall Type Templates</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {Object.entries(templates).map(([key, template]) => (
                  <button
                    key={key}
                    onClick={() => loadTemplate(key)}
                    className={`w-full text-left p-3 rounded border transition-colors ${
                      selectedTemplate === key 
                        ? 'border-primary bg-primary/10' 
                        : 'border-border hover:border-primary/50'
                    }`}
                    data-testid={`template-${key}`}
                  >
                    <div className="font-medium">{template.name}</div>
                    <div className="text-xs text-muted-foreground">{template.description}</div>
                    <div className="text-xs mt-1">
                      {template.has_cavity && <span className="text-primary">Has Cavity</span>}
                    </div>
                  </button>
                ))}
              </CardContent>
            </Card>

            {/* Retrofit Calculator */}
            {selectedTemplate && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Target className="w-5 h-5" />
                    Retrofit Calculator
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Insulation Type</Label>
                    <Select
                      value={retrofitData.insulation_type}
                      onValueChange={(v) => setRetrofitData(p => ({ ...p, insulation_type: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {materials.insulation && Object.entries(materials.insulation).map(([id, mat]) => (
                          <SelectItem key={id} value={id}>
                            {mat.name} (λ={mat.lambda})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Thickness (mm)</Label>
                    <Input
                      type="number"
                      value={retrofitData.thickness}
                      onChange={(e) => setRetrofitData(p => ({ ...p, thickness: parseInt(e.target.value) }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Location</Label>
                    <Select
                      value={retrofitData.location}
                      onValueChange={(v) => setRetrofitData(p => ({ ...p, location: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="external">External (EWI)</SelectItem>
                        <SelectItem value="internal">Internal (IWI)</SelectItem>
                        <SelectItem value="cavity">Cavity Fill</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <Button onClick={calculateRetrofit} className="w-full">
                    Calculate Retrofit U-Value
                  </Button>

                  {retrofitResult && (
                    <div className="mt-4 p-4 bg-muted rounded space-y-2">
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Original U-value:</span>
                        <span className="font-mono">{retrofitResult.original_u_value} W/m²K</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Retrofit U-value:</span>
                        <span className="font-mono text-emerald-500">{retrofitResult.retrofit_u_value} W/m²K</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Improvement:</span>
                        <span className="font-mono text-emerald-500">{retrofitResult.improvement_percent}%</span>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}
          </div>

          {/* Layer Builder */}
          <div className="lg:col-span-2 space-y-6">
            {assembly && (
              <>
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>{assembly.name} - Layer Definition</span>
                      <div className="flex gap-2">
                        <Button size="sm" variant="outline" onClick={addLayer}>
                          <Plus className="w-4 h-4 mr-1" /> Add Layer
                        </Button>
                        <Button size="sm" onClick={recalculate}>
                          <Calculator className="w-4 h-4 mr-1" /> Recalculate
                        </Button>
                      </div>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {/* Visual representation */}
                      <div className="flex items-stretch h-32 rounded overflow-hidden border border-border">
                        <div className="w-8 bg-amber-600 flex items-center justify-center text-xs text-white rotate-180 writing-mode-vertical">
                          Internal
                        </div>
                        {assembly.layers.map((layer, index) => {
                          const width = Math.max(20, layer.thickness_mm / 3);
                          let bgColor = 'bg-gray-400';
                          if (layer.is_cavity) bgColor = 'bg-sky-300';
                          else if (layer.material_id.includes('insulation') || layer.material_id.includes('wool') || layer.material_id.includes('eps') || layer.material_id.includes('pir')) bgColor = 'bg-yellow-400';
                          else if (layer.material_id.includes('brick') || layer.material_id.includes('stone')) bgColor = 'bg-red-400';
                          else if (layer.material_id.includes('concrete')) bgColor = 'bg-gray-500';
                          else if (layer.material_id.includes('timber') || layer.material_id.includes('osb')) bgColor = 'bg-amber-700';
                          else if (layer.material_id.includes('plaster') || layer.material_id.includes('render')) bgColor = 'bg-gray-300';
                          
                          return (
                            <div 
                              key={index}
                              className={`${bgColor} flex items-center justify-center text-xs font-medium border-r border-white/30`}
                              style={{ width: `${width}px` }}
                              title={`${getMaterialName(layer.material_id)} - ${layer.thickness_mm}mm`}
                            >
                              <span className="rotate-90 whitespace-nowrap text-black/70">
                                {layer.thickness_mm}
                              </span>
                            </div>
                          );
                        })}
                        <div className="w-8 bg-blue-600 flex items-center justify-center text-xs text-white rotate-180 writing-mode-vertical">
                          External
                        </div>
                      </div>

                      {/* Layer list */}
                      <div className="space-y-2 mt-4">
                        {assembly.layers.map((layer, index) => (
                          <div key={index} className="flex items-center gap-3 p-3 bg-muted rounded">
                            <span className="w-8 h-8 rounded bg-primary/20 flex items-center justify-center text-sm font-mono">
                              {index + 1}
                            </span>
                            <div className="flex-1">
                              <Select
                                value={layer.material_id}
                                onValueChange={(v) => {
                                  const updated = { ...assembly };
                                  updated.layers[index].material_id = v;
                                  setAssembly(updated);
                                }}
                              >
                                <SelectTrigger className="w-full">
                                  <SelectValue>{getMaterialName(layer.material_id)}</SelectValue>
                                </SelectTrigger>
                                <SelectContent>
                                  {getAllMaterialsList().map(mat => (
                                    <SelectItem key={mat.id} value={mat.id}>
                                      {mat.name} (λ={mat.lambda})
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                            </div>
                            <div className="w-24">
                              <Input
                                type="number"
                                value={layer.thickness_mm}
                                onChange={(e) => updateLayerThickness(index, e.target.value)}
                                className="text-right"
                              />
                            </div>
                            <span className="text-sm text-muted-foreground">mm</span>
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() => removeLayer(index)}
                              className="text-destructive hover:text-destructive"
                            >
                              <Trash2 className="w-4 h-4" />
                            </Button>
                          </div>
                        ))}
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Calculation Results */}
                {calculation && (
                  <Card className="border-primary/50">
                    <CardHeader>
                      <CardTitle>Thermal Analysis Results</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid md:grid-cols-2 gap-6">
                        <div>
                          <div className="text-4xl font-bold text-primary font-mono">
                            {calculation.thermal_analysis.u_value} W/m²K
                          </div>
                          <div className="text-muted-foreground">Calculated U-Value</div>
                          
                          <div className="mt-4 space-y-2">
                            <div className="flex justify-between text-sm">
                              <span>Total R-value:</span>
                              <span className="font-mono">{calculation.thermal_analysis.r_total} m²K/W</span>
                            </div>
                            <div className="flex justify-between text-sm">
                              <span>Total thickness:</span>
                              <span className="font-mono">{calculation.thermal_analysis.total_thickness_mm} mm</span>
                            </div>
                          </div>
                        </div>

                        <div>
                          <div className="text-sm font-medium mb-2">Regulation Compliance</div>
                          <div className="space-y-2">
                            {Object.entries(calculation.thermal_analysis.meets_regulations).map(([reg, meets]) => (
                              <div key={reg} className="flex items-center justify-between text-sm">
                                <span className="capitalize">{reg.replace(/_/g, ' ')}</span>
                                {meets ? (
                                  <span className="flex items-center gap-1 text-emerald-500">
                                    <Check className="w-4 h-4" /> Pass
                                  </span>
                                ) : (
                                  <span className="flex items-center gap-1 text-red-500">
                                    <X className="w-4 h-4" /> Fail
                                  </span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>

                      {/* Layer Breakdown */}
                      <div className="mt-6">
                        <div className="text-sm font-medium mb-2">Layer Breakdown</div>
                        <div className="overflow-x-auto">
                          <table className="w-full text-sm">
                            <thead>
                              <tr className="border-b border-border">
                                <th className="text-left py-2">Material</th>
                                <th className="text-right py-2">Thickness</th>
                                <th className="text-right py-2">λ</th>
                                <th className="text-right py-2">R-value</th>
                              </tr>
                            </thead>
                            <tbody>
                              {calculation.thermal_analysis.layer_breakdown.map((layer, i) => (
                                <tr key={i} className="border-b border-border/50">
                                  <td className="py-2">{layer.material}</td>
                                  <td className="text-right font-mono">{layer.thickness_mm} mm</td>
                                  <td className="text-right font-mono">{layer.lambda}</td>
                                  <td className="text-right font-mono">{layer.r_value}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!assembly && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Layers className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select a wall type template to start building</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>

      <style jsx>{`
        .writing-mode-vertical {
          writing-mode: vertical-rl;
        }
      `}</style>
    </div>
  );
};

export default WallAssemblyBuilder;

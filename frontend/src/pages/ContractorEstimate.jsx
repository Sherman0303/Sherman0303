import React, { useState, useEffect, useMemo } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, Package, Hammer, Plus, Trash2, Calculator, 
  PoundSterling, Ruler, Building2, AlertTriangle, Search, ExternalLink, Filter
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const ContractorEstimate = () => {
  const [loading, setLoading] = useState(false);
  const [systems, setSystems] = useState([]);
  const [materials, setMaterials] = useState([]);
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState('midlands');
  const [contingency, setContingency] = useState(10);
  const [estimate, setEstimate] = useState(null);
  const [activeTab, setActiveTab] = useState('systems');
  
  // Materials search and filter state
  const [materialsSearch, setMaterialsSearch] = useState('');
  const [materialsCategory, setMaterialsCategory] = useState('all');
  
  const [selectedSystems, setSelectedSystems] = useState([
    { system_id: '', area_m2: 0 }
  ]);

  // Material categories for filtering
  const MATERIAL_CATEGORIES = {
    'all': 'All Materials',
    'pir_phenolic': 'PIR/Phenolic Insulation',
    'mineral_wool': 'Mineral Wool',
    'eps_xps': 'EPS/XPS Boards',
    'natural_insulation': 'Natural Insulation',
    'airtightness': 'Airtightness Products',
    'vapour_control': 'Vapour Control',
    'plasterboard': 'Plasterboard',
    'mvhr': 'MVHR Systems',
    'windows_doors': 'Windows & Doors',
    'adhesives_render': 'Adhesives & Render'
  };
  
  // Filtered materials based on search and category
  const filteredMaterials = useMemo(() => {
    return materials.filter(mat => {
      const matchesSearch = !materialsSearch || 
        mat.product_name?.toLowerCase().includes(materialsSearch.toLowerCase()) ||
        mat.manufacturer?.toLowerCase().includes(materialsSearch.toLowerCase());
      const matchesCategory = materialsCategory === 'all' || mat.category === materialsCategory;
      return matchesSearch && matchesCategory;
    });
  }, [materials, materialsSearch, materialsCategory]);
  
  // Generate supplier search URL
  const getSupplierUrl = (productName, supplier) => {
    const baseUrls = {
      jewson: 'https://www.jewson.co.uk/search?q=',
      travis_perkins: 'https://www.travisperkins.co.uk/search?text=',
      screwfix: 'https://www.screwfix.com/search?search=',
      insulation_superstore: 'https://www.insulationsuperstore.co.uk/search/?query='
    };
    const searchTerm = encodeURIComponent(productName.replace(/\s+/g, '+'));
    return baseUrls[supplier] + searchTerm;
  };

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [systemsRes, regionsRes, materialsRes] = await Promise.all([
        axios.get(`${API}/contractor/systems`),
        axios.get(`${API}/contractor/regions`),
        axios.get(`${API}/contractor/materials`)
      ]);
      setSystems(systemsRes.data.systems || []);
      setRegions(regionsRes.data.regions || []);
      setMaterials(materialsRes.data.materials || []);
    } catch (error) {
      console.error('Failed to load data:', error);
      toast.error('Failed to load contractor data');
    }
  };

  const addSystem = () => {
    setSelectedSystems([...selectedSystems, { system_id: '', area_m2: 0 }]);
  };

  const removeSystem = (index) => {
    setSelectedSystems(selectedSystems.filter((_, i) => i !== index));
  };

  const updateSystem = (index, field, value) => {
    const updated = [...selectedSystems];
    updated[index][field] = field === 'area_m2' ? parseFloat(value) || 0 : value;
    setSelectedSystems(updated);
  };

  const calculateEstimate = async () => {
    const validSystems = selectedSystems.filter(s => s.system_id && s.area_m2 > 0);
    if (validSystems.length === 0) {
      toast.error('Add at least one system with area');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/contractor/estimate`, {
        systems: validSystems,
        region: selectedRegion,
        contingency_percent: contingency
      });
      setEstimate(response.data);
      toast.success('Estimate calculated');
    } catch (error) {
      toast.error('Calculation failed');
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

  const getSystemLabel = (systemId) => {
    const sys = systems.find(s => s.id === systemId);
    return sys ? sys.name : systemId;
  };

  const groupedSystems = systems.reduce((acc, sys) => {
    acc[sys.category] = acc[sys.category] || [];
    acc[sys.category].push(sys);
    return acc;
  }, {});

  const categoryLabels = {
    iwi: 'Internal Wall Insulation',
    ewi: 'External Wall Insulation',
    loft: 'Loft Insulation',
    floor: 'Floor Insulation',
    airtightness: 'Airtightness',
    mvhr: 'MVHR Systems',
    windows: 'Windows & Doors'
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
              <Package className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                CONTRACTOR ESTIMATE
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <span className="px-2 py-1 bg-emerald-500/10 text-emerald-500 rounded">
              {materials.length} Materials
            </span>
            <span className="px-2 py-1 bg-blue-500/10 text-blue-500 rounded">
              {systems.length} Systems
            </span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            CONTRACTOR MATERIALS & COST DATABASE
          </h1>
          <p className="text-muted-foreground">
            Real UK retrofit materials and systems for contractor-level cost estimation
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full max-w-md grid-cols-3">
            <TabsTrigger value="systems">System Estimate</TabsTrigger>
            <TabsTrigger value="materials">Materials DB</TabsTrigger>
            <TabsTrigger value="labour">Labour Rates</TabsTrigger>
          </TabsList>

          {/* System Estimate Tab */}
          <TabsContent value="systems" className="space-y-6">
            <div className="grid lg:grid-cols-2 gap-8">
              {/* Input Panel */}
              <div className="space-y-6">
                {/* Region & Contingency */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Building2 className="w-5 h-5" />
                      Project Settings
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <Label>Region</Label>
                        <Select value={selectedRegion} onValueChange={setSelectedRegion}>
                          <SelectTrigger data-testid="region-select">
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {regions.map(r => (
                              <SelectItem key={r} value={r} className="capitalize">
                                {r.replace(/_/g, ' ')}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      <div>
                        <Label>Contingency %</Label>
                        <Input
                          type="number"
                          value={contingency}
                          onChange={e => setContingency(parseFloat(e.target.value) || 10)}
                          data-testid="contingency-input"
                        />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* System Selection */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span className="flex items-center gap-2">
                        <Hammer className="w-5 h-5" />
                        Retrofit Systems
                      </span>
                      <Button variant="outline" size="sm" onClick={addSystem}>
                        <Plus className="w-4 h-4 mr-1" /> Add
                      </Button>
                    </CardTitle>
                    <CardDescription>Select systems and specify areas</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {selectedSystems.map((sys, idx) => (
                      <div key={idx} className="flex gap-3 items-end">
                        <div className="flex-1">
                          <Label className="text-xs">System</Label>
                          <Select
                            value={sys.system_id}
                            onValueChange={v => updateSystem(idx, 'system_id', v)}
                          >
                            <SelectTrigger data-testid={`system-select-${idx}`}>
                              <SelectValue placeholder="Select system..." />
                            </SelectTrigger>
                            <SelectContent>
                              {Object.entries(groupedSystems).map(([cat, sysList]) => (
                                <div key={cat}>
                                  <div className="px-2 py-1 text-xs font-medium text-muted-foreground bg-muted">
                                    {categoryLabels[cat] || cat}
                                  </div>
                                  {sysList.map(s => (
                                    <SelectItem key={s.id} value={s.id}>
                                      {s.name}
                                    </SelectItem>
                                  ))}
                                </div>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="w-24">
                          <Label className="text-xs">Area m²</Label>
                          <Input
                            type="number"
                            value={sys.area_m2 || ''}
                            onChange={e => updateSystem(idx, 'area_m2', e.target.value)}
                            placeholder="m²"
                            data-testid={`area-input-${idx}`}
                          />
                        </div>
                        {selectedSystems.length > 1 && (
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => removeSystem(idx)}
                            className="text-destructive"
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        )}
                      </div>
                    ))}
                  </CardContent>
                </Card>

                <Button 
                  onClick={calculateEstimate} 
                  className="w-full gap-2"
                  disabled={loading}
                  data-testid="calculate-estimate-btn"
                >
                  <Calculator className="w-4 h-4" />
                  {loading ? 'Calculating...' : 'Calculate Estimate'}
                </Button>
              </div>

              {/* Results Panel */}
              <div className="space-y-6">
                {estimate ? (
                  <>
                    {/* Grand Total Card */}
                    <Card className="border-primary/50 bg-primary/5">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <PoundSterling className="w-5 h-5 text-primary" />
                          Estimated Total
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-center mb-4">
                          <div className="text-4xl font-bold text-primary">
                            {formatCurrency(estimate.grand_total.mid)}
                          </div>
                          <div className="text-sm text-muted-foreground">
                            Range: {formatCurrency(estimate.grand_total.min)} - {formatCurrency(estimate.grand_total.max)}
                          </div>
                        </div>
                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div className="p-3 bg-background rounded">
                            <div className="text-muted-foreground">Subtotal</div>
                            <div className="font-medium">{formatCurrency(estimate.subtotal.min)} - {formatCurrency(estimate.subtotal.max)}</div>
                          </div>
                          <div className="p-3 bg-background rounded">
                            <div className="text-muted-foreground">Contingency ({estimate.contingency.percent}%)</div>
                            <div className="font-medium">{formatCurrency(estimate.contingency.min)} - {formatCurrency(estimate.contingency.max)}</div>
                          </div>
                        </div>
                      </CardContent>
                    </Card>

                    {/* System Breakdowns */}
                    {estimate.systems.map((sys, idx) => (
                      <Card key={idx}>
                        <CardHeader className="pb-2">
                          <CardTitle className="text-base">{sys.system_name}</CardTitle>
                          <CardDescription>
                            {sys.area_m2} m² • U-value: {sys.u_value_achieved > 0 ? `${sys.u_value_achieved} W/m²K` : 'N/A'}
                          </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          {/* Cost Summary */}
                          <div className="grid grid-cols-3 gap-3 text-center">
                            <div className="p-2 bg-muted rounded">
                              <div className="text-xs text-muted-foreground">Materials</div>
                              <div className="font-medium text-sm">{formatCurrency(sys.materials.total_min)}-{formatCurrency(sys.materials.total_max)}</div>
                            </div>
                            <div className="p-2 bg-muted rounded">
                              <div className="text-xs text-muted-foreground">Labour</div>
                              <div className="font-medium text-sm">{formatCurrency(sys.labour.total_min)}-{formatCurrency(sys.labour.total_max)}</div>
                            </div>
                            <div className="p-2 bg-primary/10 rounded">
                              <div className="text-xs text-muted-foreground">Total</div>
                              <div className="font-medium text-sm text-primary">{formatCurrency(sys.total.cost_min)}-{formatCurrency(sys.total.cost_max)}</div>
                            </div>
                          </div>

                          {/* Material Breakdown */}
                          <div>
                            <div className="text-xs font-medium text-muted-foreground mb-2">Material Breakdown:</div>
                            <div className="space-y-1 max-h-40 overflow-y-auto">
                              {sys.materials.breakdown.map((mat, mIdx) => (
                                <div key={mIdx} className="flex justify-between text-xs p-1.5 bg-muted/50 rounded">
                                  <span className="truncate flex-1 mr-2">{mat.product_name}</span>
                                  <span className="text-muted-foreground">{mat.quantity} {mat.unit}</span>
                                  <span className="font-mono ml-2">{formatCurrency(mat.cost_min)}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}

                    {/* Disclaimer */}
                    <Card className="bg-amber-500/5 border-amber-500/30">
                      <CardContent className="p-4">
                        <div className="flex items-start gap-2 text-xs text-amber-600">
                          <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0" />
                          <span>{estimate.disclaimer}</span>
                        </div>
                      </CardContent>
                    </Card>
                  </>
                ) : (
                  <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                    <div className="text-center text-muted-foreground">
                      <Package className="w-12 h-12 mx-auto mb-4 opacity-50" />
                      <p>Select retrofit systems</p>
                      <p className="text-xs">and calculate detailed estimate</p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </TabsContent>

          {/* Materials Database Tab */}
          <TabsContent value="materials">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Package className="w-5 h-5" />
                  UK Retrofit Materials Database
                </CardTitle>
                <CardDescription>{filteredMaterials.length} of {materials.length} products from major UK suppliers</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Search and Filter Controls */}
                <div className="flex flex-col md:flex-row gap-4">
                  <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      placeholder="Search materials, manufacturers..."
                      value={materialsSearch}
                      onChange={(e) => setMaterialsSearch(e.target.value)}
                      className="pl-10"
                      data-testid="materials-search"
                    />
                  </div>
                  <Select value={materialsCategory} onValueChange={setMaterialsCategory}>
                    <SelectTrigger className="w-[200px]" data-testid="materials-category-filter">
                      <Filter className="w-4 h-4 mr-2" />
                      <SelectValue placeholder="Filter by category" />
                    </SelectTrigger>
                    <SelectContent>
                      {Object.entries(MATERIAL_CATEGORIES).map(([key, label]) => (
                        <SelectItem key={key} value={key}>{label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                
                {/* Materials Table */}
                <div className="overflow-x-auto max-h-[500px] overflow-y-auto border rounded-lg">
                  <table className="w-full text-xs">
                    <thead className="sticky top-0 bg-muted">
                      <tr className="border-b">
                        <th className="text-left p-3 font-semibold">Product</th>
                        <th className="text-left p-3 font-semibold">Manufacturer</th>
                        <th className="text-center p-3 font-semibold">Category</th>
                        <th className="text-right p-3 font-semibold">Thickness</th>
                        <th className="text-right p-3 font-semibold">λ (W/mK)</th>
                        <th className="text-right p-3 font-semibold">Unit</th>
                        <th className="text-right p-3 font-semibold">Price Range</th>
                        <th className="text-center p-3 font-semibold">Suppliers</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredMaterials.slice(0, 100).map((mat, idx) => (
                        <tr key={idx} className="border-b hover:bg-muted/50 transition-colors">
                          <td className="p-3">
                            <span className="font-medium">{mat.product_name}</span>
                          </td>
                          <td className="p-3 text-muted-foreground">{mat.manufacturer}</td>
                          <td className="p-3 text-center">
                            <Badge variant="outline" className="text-xs capitalize">
                              {mat.category?.replace(/_/g, ' ') || 'General'}
                            </Badge>
                          </td>
                          <td className="p-3 text-right font-mono">{mat.thickness_mm ? `${mat.thickness_mm}mm` : '-'}</td>
                          <td className="p-3 text-right font-mono text-blue-600">{mat.lambda_value || '-'}</td>
                          <td className="p-3 text-right text-muted-foreground">{mat.unit}</td>
                          <td className="p-3 text-right font-mono font-semibold text-green-600">£{mat.price_min}-£{mat.price_max}</td>
                          <td className="p-3 text-center">
                            <div className="flex gap-1 justify-center">
                              <a 
                                href={getSupplierUrl(mat.product_name, 'jewson')} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded hover:bg-orange-200 transition-colors"
                                title="Search on Jewson"
                              >
                                Jewson
                              </a>
                              <a 
                                href={getSupplierUrl(mat.product_name, 'travis_perkins')} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition-colors"
                                title="Search on Travis Perkins"
                              >
                                TP
                              </a>
                              <a 
                                href={getSupplierUrl(mat.product_name, 'insulation_superstore')} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded hover:bg-green-200 transition-colors"
                                title="Search on Insulation Superstore"
                              >
                                IS
                              </a>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                
                {filteredMaterials.length > 100 && (
                  <p className="text-xs text-muted-foreground text-center">
                    Showing first 100 of {filteredMaterials.length} results. Use search to find specific materials.
                  </p>
                )}
                
                {filteredMaterials.length === 0 && (
                  <div className="text-center py-8 text-muted-foreground">
                    <Package className="w-12 h-12 mx-auto mb-3 opacity-50" />
                    <p>No materials match your search criteria</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Labour Rates Tab */}
          <TabsContent value="labour">
            <Card>
              <CardHeader>
                <CardTitle>UK Regional Labour Rates</CardTitle>
                <CardDescription>Day rates and per-m² rates by region</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-3 gap-4">
                  {regions.slice(0, 6).map(region => (
                    <div key={region} className="p-4 bg-muted rounded-lg">
                      <h4 className="font-medium capitalize mb-3">{region.replace(/_/g, ' ')}</h4>
                      <div className="space-y-2 text-xs">
                        <div className="flex justify-between">
                          <span>IWI Installation</span>
                          <span className="font-mono">£35-55/m²</span>
                        </div>
                        <div className="flex justify-between">
                          <span>EWI Installation</span>
                          <span className="font-mono">£40-65/m²</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Window Install</span>
                          <span className="font-mono">£120-200/unit</span>
                        </div>
                        <div className="flex justify-between">
                          <span>MVHR Install</span>
                          <span className="font-mono">£250-400/day</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
};

export default ContractorEstimate;

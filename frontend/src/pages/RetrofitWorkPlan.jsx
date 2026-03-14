import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion';
import { 
  ArrowLeft, ClipboardList, Wrench, Package, Calculator, Clock,
  CheckCircle, AlertTriangle, ChevronRight, Download, Printer,
  Home, Layers, Wind, ThermometerSnowflake, FileText
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { useRegionalSettings } from '@/context/RegionalSettingsContext';

const CATEGORY_ICONS = {
  wall_insulation: Layers,
  roof_insulation: Home,
  floor_insulation: Home,
  windows: Home,
  doors: Home,
  airtightness: Wind,
  ventilation: Wind,
  heating: ThermometerSnowflake,
  thermal_bridge: Layers,
  renewable: ThermometerSnowflake
};

const RetrofitWorkPlan = () => {
  const { buildingId } = useParams();
  const { formatCurrency, currency } = useRegionalSettings();
  const [loading, setLoading] = useState(false);
  const [categories, setCategories] = useState([]);
  const [allMeasures, setAllMeasures] = useState([]);
  const [recommendations, setRecommendations] = useState(null);
  const [selectedMeasures, setSelectedMeasures] = useState([]);
  const [activeTab, setActiveTab] = useState('library');
  
  // Building parameters for recommendations
  const [buildingParams, setBuildingParams] = useState({
    wall_u_value: 1.5,
    roof_u_value: 0.5,
    window_u_value: 2.8,
    n50: 10,
    wall_type: 'cavity',
    loft_type: 'accessible',
    ventilation_type: 'natural',
    is_listed: false,
    floor_area: 100,
    current_energy_demand_kwh: 15000,
    energy_price_kwh: 0.12
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [categoriesRes, measuresRes] = await Promise.all([
        axios.get(`${API}/measures/categories`),
        axios.get(`${API}/measures/all`)
      ]);
      setCategories(categoriesRes.data);
      setAllMeasures(measuresRes.data.measures);
    } catch (e) {
      toast.error('Failed to load measures library');
    } finally {
      setLoading(false);
    }
  };

  const getRecommendations = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/measures/recommend`, buildingParams);
      setRecommendations(res.data);
      setActiveTab('recommendations');
      toast.success('Recommendations generated');
    } catch (e) {
      toast.error('Failed to get recommendations');
    } finally {
      setLoading(false);
    }
  };

  const toggleMeasure = (measureId) => {
    setSelectedMeasures(prev => 
      prev.includes(measureId) 
        ? prev.filter(id => id !== measureId)
        : [...prev, measureId]
    );
  };

  const getSelectedMeasuresData = () => {
    return allMeasures.filter(m => selectedMeasures.includes(m.id));
  };

  const calculateTotals = () => {
    const selected = getSelectedMeasuresData();
    const totalCost = selected.reduce((sum, m) => {
      const cost = m.cost_per_m2?.mid || m.cost_per_unit?.mid || 0;
      return sum + (cost * (buildingParams.floor_area || 1));
    }, 0);
    
    return {
      totalMeasures: selected.length,
      totalCost: Math.round(totalCost),
      categories: [...new Set(selected.map(m => m.category))]
    };
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'critical': return 'bg-red-500';
      case 'high': return 'bg-orange-500';
      case 'medium': return 'bg-yellow-500';
      default: return 'bg-green-500';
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
              <ClipboardList className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT WORK PLAN
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/scenario-comparison">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="w-4 h-4 mr-1" /> Scenarios
              </Button>
            </Link>
            <Link to="/client-report">
              <Button variant="outline" size="sm">
                Generate Report <FileText className="w-4 h-4 ml-1" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT WORK PLAN
          </h1>
          <p className="text-muted-foreground">
            Build a detailed retrofit implementation plan with measures, costs, and specifications
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="mb-6">
            <TabsTrigger value="library">Measures Library</TabsTrigger>
            <TabsTrigger value="recommendations">Smart Recommendations</TabsTrigger>
            <TabsTrigger value="workplan" disabled={selectedMeasures.length === 0}>Work Plan ({selectedMeasures.length})</TabsTrigger>
          </TabsList>

          {/* Measures Library Tab */}
          <TabsContent value="library">
            <div className="grid lg:grid-cols-4 gap-6">
              <div className="lg:col-span-3 space-y-4">
                {categories.map(category => {
                  const Icon = CATEGORY_ICONS[category.id] || Wrench;
                  const categoryMeasures = allMeasures.filter(m => m.category === category.id);
                  
                  return (
                    <Card key={category.id}>
                      <CardHeader className="pb-2">
                        <CardTitle className="flex items-center gap-2 text-base">
                          <Icon className="w-5 h-5 text-primary" />
                          {category.name}
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="grid md:grid-cols-2 gap-3">
                          {categoryMeasures.map(measure => (
                            <div
                              key={measure.id}
                              className={`p-3 rounded-lg border cursor-pointer transition-all ${
                                selectedMeasures.includes(measure.id)
                                  ? 'border-primary bg-primary/10'
                                  : 'border-border hover:border-primary/50'
                              }`}
                              onClick={() => toggleMeasure(measure.id)}
                            >
                              <div className="flex items-start justify-between">
                                <div className="flex-1">
                                  <p className="font-medium text-sm">{measure.name}</p>
                                  <p className="text-xs text-muted-foreground mt-1 line-clamp-2">
                                    {measure.description}
                                  </p>
                                </div>
                                {selectedMeasures.includes(measure.id) && (
                                  <CheckCircle className="w-5 h-5 text-primary flex-shrink-0" />
                                )}
                              </div>
                              <div className="flex items-center gap-4 mt-2 text-xs">
                                {measure.cost_per_m2 && (
                                  <span className="text-muted-foreground">
                                    {currency.symbol}{measure.cost_per_m2.mid}/m²
                                  </span>
                                )}
                                {measure.u_value_achievable && (
                                  <span className="text-green-400">
                                    U={measure.u_value_achievable}
                                  </span>
                                )}
                                {measure.lifespan_years && (
                                  <span className="text-muted-foreground">
                                    {measure.lifespan_years}yr life
                                  </span>
                                )}
                              </div>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>

              {/* Selection Summary */}
              <div className="space-y-4">
                <Card className="sticky top-20">
                  <CardHeader>
                    <CardTitle>Selected Measures</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {selectedMeasures.length === 0 ? (
                      <p className="text-sm text-muted-foreground text-center py-4">
                        Click on measures to add them to your work plan
                      </p>
                    ) : (
                      <>
                        <div className="space-y-2">
                          {getSelectedMeasuresData().map(m => (
                            <div key={m.id} className="flex items-center justify-between text-sm">
                              <span className="truncate">{m.name}</span>
                              <button onClick={() => toggleMeasure(m.id)} className="text-red-400 hover:text-red-300">×</button>
                            </div>
                          ))}
                        </div>
                        <div className="border-t pt-4">
                          <div className="flex justify-between text-sm mb-2">
                            <span>Total Measures:</span>
                            <span className="font-bold">{calculateTotals().totalMeasures}</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Est. Cost:</span>
                            <span className="font-bold text-primary">
                              {currency.symbol}{calculateTotals().totalCost.toLocaleString()}
                            </span>
                          </div>
                        </div>
                        <Button 
                          className="w-full" 
                          onClick={() => setActiveTab('workplan')}
                        >
                          View Work Plan
                        </Button>
                      </>
                    )}
                  </CardContent>
                </Card>
              </div>
            </div>
          </TabsContent>

          {/* Smart Recommendations Tab */}
          <TabsContent value="recommendations">
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle>Building Parameters</CardTitle>
                    <CardDescription>Enter current building performance</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <Label>Wall U-value (W/m²K)</Label>
                      <Input 
                        type="number" 
                        step="0.1"
                        value={buildingParams.wall_u_value}
                        onChange={e => setBuildingParams(p => ({ ...p, wall_u_value: parseFloat(e.target.value) }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Roof U-value (W/m²K)</Label>
                      <Input 
                        type="number" 
                        step="0.1"
                        value={buildingParams.roof_u_value}
                        onChange={e => setBuildingParams(p => ({ ...p, roof_u_value: parseFloat(e.target.value) }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Window U-value (W/m²K)</Label>
                      <Input 
                        type="number" 
                        step="0.1"
                        value={buildingParams.window_u_value}
                        onChange={e => setBuildingParams(p => ({ ...p, window_u_value: parseFloat(e.target.value) }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Airtightness n50</Label>
                      <Input 
                        type="number"
                        value={buildingParams.n50}
                        onChange={e => setBuildingParams(p => ({ ...p, n50: parseFloat(e.target.value) }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Wall Type</Label>
                      <Select value={buildingParams.wall_type} onValueChange={v => setBuildingParams(p => ({ ...p, wall_type: v }))}>
                        <SelectTrigger><SelectValue /></SelectTrigger>
                        <SelectContent>
                          <SelectItem value="cavity">Cavity Wall</SelectItem>
                          <SelectItem value="solid">Solid Wall</SelectItem>
                          <SelectItem value="timber_frame">Timber Frame</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>Floor Area (m²)</Label>
                      <Input 
                        type="number"
                        value={buildingParams.floor_area}
                        onChange={e => setBuildingParams(p => ({ ...p, floor_area: parseFloat(e.target.value) }))}
                      />
                    </div>
                    <Button className="w-full" onClick={getRecommendations} disabled={loading}>
                      {loading ? 'Analyzing...' : 'Get Recommendations'}
                    </Button>
                  </CardContent>
                </Card>
              </div>

              <div className="lg:col-span-2 space-y-4">
                {!recommendations ? (
                  <Card className="h-96 flex items-center justify-center">
                    <div className="text-center">
                      <Wrench className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                      <p className="text-muted-foreground">Enter building parameters and click "Get Recommendations"</p>
                    </div>
                  </Card>
                ) : (
                  <>
                    {/* Summary */}
                    <div className="grid grid-cols-3 gap-4">
                      <Card>
                        <CardContent className="pt-6 text-center">
                          <p className="text-3xl font-bold text-primary">{recommendations.summary.total_measures}</p>
                          <p className="text-sm text-muted-foreground">Recommended Measures</p>
                        </CardContent>
                      </Card>
                      <Card>
                        <CardContent className="pt-6 text-center">
                          <p className="text-3xl font-bold">{currency.symbol}{recommendations.summary.total_estimated_cost.toLocaleString()}</p>
                          <p className="text-sm text-muted-foreground">Estimated Cost</p>
                        </CardContent>
                      </Card>
                      <Card>
                        <CardContent className="pt-6 text-center">
                          <p className="text-3xl font-bold text-green-400">{recommendations.summary.total_annual_savings_kwh.toLocaleString()}</p>
                          <p className="text-sm text-muted-foreground">kWh/year Savings</p>
                        </CardContent>
                      </Card>
                    </div>

                    {/* Recommendations List */}
                    <Card>
                      <CardHeader>
                        <CardTitle>Recommended Measures</CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        {recommendations.recommendations.map((rec, index) => (
                          <div 
                            key={rec.id} 
                            className={`p-4 rounded-lg border cursor-pointer transition-all ${
                              selectedMeasures.includes(rec.id)
                                ? 'border-primary bg-primary/10'
                                : 'border-border hover:border-primary/50'
                            }`}
                            onClick={() => toggleMeasure(rec.id)}
                          >
                            <div className="flex items-start justify-between">
                              <div className="flex items-start gap-3">
                                <Badge className={getPriorityColor(rec.recommendation?.priority)}>
                                  {rec.recommendation?.priority || 'medium'}
                                </Badge>
                                <div>
                                  <p className="font-semibold">{rec.name}</p>
                                  <p className="text-sm text-muted-foreground mt-1">{rec.recommendation?.reason}</p>
                                </div>
                              </div>
                              {selectedMeasures.includes(rec.id) && (
                                <CheckCircle className="w-5 h-5 text-primary" />
                              )}
                            </div>
                            <div className="flex items-center gap-6 mt-3 text-sm">
                              <span>
                                <span className="text-muted-foreground">Cost: </span>
                                <span className="font-medium">{currency.symbol}{rec.impact?.estimated_cost?.toLocaleString() || 'N/A'}</span>
                              </span>
                              <span>
                                <span className="text-muted-foreground">Savings: </span>
                                <span className="font-medium text-green-400">{rec.impact?.annual_energy_savings_kwh?.toLocaleString() || 'N/A'} kWh/yr</span>
                              </span>
                              <span>
                                <span className="text-muted-foreground">Payback: </span>
                                <span className="font-medium">{rec.impact?.payback_years || 'N/A'} years</span>
                              </span>
                            </div>
                          </div>
                        ))}
                      </CardContent>
                    </Card>
                  </>
                )}
              </div>
            </div>
          </TabsContent>

          {/* Work Plan Tab */}
          <TabsContent value="workplan">
            <div className="space-y-6">
              {/* Work Plan Header */}
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle>Retrofit Work Plan</CardTitle>
                      <CardDescription>Detailed implementation plan for selected measures</CardDescription>
                    </div>
                    <div className="flex gap-2">
                      <Button variant="outline" size="sm">
                        <Printer className="w-4 h-4 mr-2" />
                        Print
                      </Button>
                      <Button variant="outline" size="sm">
                        <Download className="w-4 h-4 mr-2" />
                        Export PDF
                      </Button>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-4 gap-4 text-center">
                    <div>
                      <p className="text-2xl font-bold">{calculateTotals().totalMeasures}</p>
                      <p className="text-sm text-muted-foreground">Measures</p>
                    </div>
                    <div>
                      <p className="text-2xl font-bold text-primary">{currency.symbol}{calculateTotals().totalCost.toLocaleString()}</p>
                      <p className="text-sm text-muted-foreground">Total Cost</p>
                    </div>
                    <div>
                      <p className="text-2xl font-bold">{calculateTotals().categories.length}</p>
                      <p className="text-sm text-muted-foreground">Categories</p>
                    </div>
                    <div>
                      <p className="text-2xl font-bold text-green-400">25-40%</p>
                      <p className="text-sm text-muted-foreground">Est. Energy Reduction</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Detailed Measures */}
              <Accordion type="multiple" className="space-y-4">
                {getSelectedMeasuresData().map((measure, index) => {
                  const Icon = CATEGORY_ICONS[measure.category] || Wrench;
                  return (
                    <AccordionItem key={measure.id} value={measure.id} className="border rounded-lg">
                      <AccordionTrigger className="px-4 hover:no-underline">
                        <div className="flex items-center gap-4">
                          <Badge variant="outline">{index + 1}</Badge>
                          <Icon className="w-5 h-5 text-primary" />
                          <div className="text-left">
                            <p className="font-semibold">{measure.name}</p>
                            <p className="text-sm text-muted-foreground">{measure.category.replace('_', ' ')}</p>
                          </div>
                        </div>
                      </AccordionTrigger>
                      <AccordionContent className="px-4 pb-4">
                        <div className="space-y-4">
                          <p className="text-sm">{measure.description}</p>
                          
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {measure.u_value_achievable && (
                              <div className="p-3 bg-muted rounded">
                                <p className="text-xs text-muted-foreground">Target U-value</p>
                                <p className="font-semibold">{measure.u_value_achievable} W/m²K</p>
                              </div>
                            )}
                            {measure.typical_thickness_mm && (
                              <div className="p-3 bg-muted rounded">
                                <p className="text-xs text-muted-foreground">Thickness</p>
                                <p className="font-semibold">{measure.typical_thickness_mm} mm</p>
                              </div>
                            )}
                            <div className="p-3 bg-muted rounded">
                              <p className="text-xs text-muted-foreground">Lifespan</p>
                              <p className="font-semibold">{measure.lifespan_years || 25} years</p>
                            </div>
                            <div className="p-3 bg-muted rounded">
                              <p className="text-xs text-muted-foreground">Disruption</p>
                              <p className="font-semibold capitalize">{measure.disruption_level || 'medium'}</p>
                            </div>
                          </div>

                          {measure.pros && (
                            <div>
                              <p className="text-sm font-medium mb-2">Advantages:</p>
                              <ul className="text-sm text-muted-foreground space-y-1">
                                {measure.pros.map((pro, i) => (
                                  <li key={i} className="flex items-center gap-2">
                                    <CheckCircle className="w-3 h-3 text-green-400" />
                                    {pro}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {measure.cons && (
                            <div>
                              <p className="text-sm font-medium mb-2">Considerations:</p>
                              <ul className="text-sm text-muted-foreground space-y-1">
                                {measure.cons.map((con, i) => (
                                  <li key={i} className="flex items-center gap-2">
                                    <AlertTriangle className="w-3 h-3 text-yellow-400" />
                                    {con}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          <div className="flex items-center justify-between pt-4 border-t">
                            <div className="text-sm">
                              <span className="text-muted-foreground">Estimated Cost: </span>
                              <span className="font-bold text-primary">
                                {measure.cost_per_m2 
                                  ? `${currency.symbol}${measure.cost_per_m2.low}-${measure.cost_per_m2.high}/m²`
                                  : measure.cost_per_unit 
                                    ? `${currency.symbol}${measure.cost_per_unit.low}-${measure.cost_per_unit.high}`
                                    : 'Contact supplier'}
                              </span>
                            </div>
                            <Button variant="ghost" size="sm" onClick={() => toggleMeasure(measure.id)}>
                              Remove from Plan
                            </Button>
                          </div>
                        </div>
                      </AccordionContent>
                    </AccordionItem>
                  );
                })}
              </Accordion>
            </div>
          </TabsContent>
        </Tabs>
        
        {/* Bottom Navigation */}
        <div className="fixed bottom-0 left-0 right-0 bg-card/95 backdrop-blur-md border-t border-border py-4 px-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <Link to="/scenario-comparison">
              <Button variant="outline" data-testid="nav-back-scenarios">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back: Scenarios
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Step 5 of 6</span>
              <div className="flex gap-1">
                {[1,2,3,4,5,6].map(step => (
                  <div 
                    key={step} 
                    className={`w-2 h-2 rounded-full ${step <= 5 ? 'bg-primary' : 'bg-muted'}`}
                  />
                ))}
              </div>
            </div>
            <Link to="/client-report">
              <Button data-testid="nav-next-report">
                Next: Client Report <ChevronRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
        
        {/* Spacer for fixed bottom nav */}
        <div className="h-20"></div>
      </main>
    </div>
  );
};

export default RetrofitWorkPlan;

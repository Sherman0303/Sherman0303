import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  ArrowLeft, Layers, Plus, Trash2, AlertTriangle, 
  ThermometerSnowflake, Droplets, Calculator, Info, ChevronRight
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from 'recharts';

const SEVERITY_COLORS = {
  low: '#22C55E',
  medium: '#F59E0B',
  high: '#EF4444',
  critical: '#DC2626'
};

const ThermalBridgeAnalysis = () => {
  const { buildingId } = useParams();
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [junctionTypes, setJunctionTypes] = useState([]);
  const [psiPresets, setPsiPresets] = useState({});
  const [junctions, setJunctions] = useState([]);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [activeTab, setActiveTab] = useState('input');

  useEffect(() => {
    loadJunctionTypes();
  }, []);

  const loadJunctionTypes = async () => {
    try {
      const [typesRes, presetsRes] = await Promise.all([
        axios.get(`${API}/thermal-bridge/junction-types`),
        axios.get(`${API}/thermal-bridge/psi-presets`)
      ]);
      setJunctionTypes(typesRes.data);
      setPsiPresets(presetsRes.data);
    } catch (e) {
      toast.error('Failed to load junction types');
    }
  };

  const addJunction = () => {
    setJunctions(prev => [...prev, {
      id: Date.now(),
      type: 'wall_window',
      insulation_level: 'uninsulated',
      detail_type: '',
      length_m: 1,
      wall_u_value: 1.5
    }]);
  };

  const updateJunction = (id, field, value) => {
    setJunctions(prev => prev.map(j => 
      j.id === id ? { ...j, [field]: value } : j
    ));
  };

  const removeJunction = (id) => {
    setJunctions(prev => prev.filter(j => j.id !== id));
  };

  const analyzeJunctions = async () => {
    if (junctions.length === 0) {
      toast.error('Add at least one junction to analyze');
      return;
    }

    setAnalyzing(true);
    try {
      const res = await axios.post(`${API}/thermal-bridge/analyze-building`, {
        junctions: junctions.map(j => ({
          type: j.type,
          insulation_level: j.insulation_level,
          detail_type: j.detail_type || null,
          length_m: parseFloat(j.length_m) || 1,
          wall_u_value: parseFloat(j.wall_u_value) || 1.5
        }))
      });
      setAnalysisResult(res.data);
      setActiveTab('results');
      toast.success('Analysis complete');
    } catch (e) {
      toast.error('Analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const getInsulationLevels = () => [
    { id: 'uninsulated', name: 'Uninsulated / No treatment' },
    { id: 'partial', name: 'Partial insulation' },
    { id: 'continuous', name: 'Continuous insulation' },
    { id: 'accredited', name: 'Accredited detail (best practice)' }
  ];

  const getSeverityBadge = (severity) => {
    const colors = {
      low: 'bg-green-500/20 text-green-400',
      medium: 'bg-yellow-500/20 text-yellow-400',
      high: 'bg-orange-500/20 text-orange-400',
      critical: 'bg-red-500/20 text-red-400'
    };
    return (
      <Badge className={colors[severity] || colors.medium}>
        {severity?.toUpperCase()}
      </Badge>
    );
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
              <Layers className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                THERMAL BRIDGE ANALYSIS
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Link to={buildingId ? `/building/${buildingId}` : "/building/new"}>
              <Button variant="outline" size="sm">
                <ArrowLeft className="w-4 h-4 mr-1" /> Back: Building Input
              </Button>
            </Link>
            <Link to={buildingId ? `/building/${buildingId}/risk-assessment` : "/risk-assessment"}>
              <Button variant="default" size="sm" data-testid="next-risk-assessment">
                Next: Risk Assessment <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            PSI-VALUE JUNCTION ANALYSIS
          </h1>
          <p className="text-muted-foreground">
            Analyze thermal bridges at building junctions to identify heat loss and condensation risks
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="mb-6">
            <TabsTrigger value="input">Junction Input</TabsTrigger>
            <TabsTrigger value="results" disabled={!analysisResult}>Analysis Results</TabsTrigger>
          </TabsList>

          {/* Input Tab */}
          <TabsContent value="input">
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-4">
                {/* Junction List */}
                {junctions.length === 0 ? (
                  <Card className="border-dashed">
                    <CardContent className="py-12 text-center">
                      <Layers className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                      <h3 className="font-semibold mb-2">No Junctions Added</h3>
                      <p className="text-sm text-muted-foreground mb-4">
                        Add building junctions to analyze thermal bridges
                      </p>
                      <Button onClick={addJunction} data-testid="add-junction-btn">
                        <Plus className="w-4 h-4 mr-2" />
                        Add Junction
                      </Button>
                    </CardContent>
                  </Card>
                ) : (
                  <>
                    {junctions.map((junction, index) => (
                      <Card key={junction.id} className="relative">
                        <CardHeader className="pb-2">
                          <div className="flex items-center justify-between">
                            <CardTitle className="text-base">
                              Junction {index + 1}
                            </CardTitle>
                            <Button 
                              variant="ghost" 
                              size="sm"
                              onClick={() => removeJunction(junction.id)}
                            >
                              <Trash2 className="w-4 h-4 text-red-500" />
                            </Button>
                          </div>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label>Junction Type</Label>
                              <Select 
                                value={junction.type}
                                onValueChange={v => updateJunction(junction.id, 'type', v)}
                              >
                                <SelectTrigger>
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  {junctionTypes.map(jt => (
                                    <SelectItem key={jt.id} value={jt.id}>
                                      {jt.name}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                            </div>
                            <div className="space-y-2">
                              <Label>Insulation Level</Label>
                              <Select 
                                value={junction.insulation_level}
                                onValueChange={v => updateJunction(junction.id, 'insulation_level', v)}
                              >
                                <SelectTrigger>
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  {getInsulationLevels().map(level => (
                                    <SelectItem key={level.id} value={level.id}>
                                      {level.name}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                            </div>
                          </div>
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label>Length (m)</Label>
                              <Input 
                                type="number"
                                step="0.1"
                                value={junction.length_m}
                                onChange={e => updateJunction(junction.id, 'length_m', e.target.value)}
                              />
                            </div>
                            <div className="space-y-2">
                              <Label>Adjacent Wall U-value (W/m²K)</Label>
                              <Input 
                                type="number"
                                step="0.1"
                                value={junction.wall_u_value}
                                onChange={e => updateJunction(junction.id, 'wall_u_value', e.target.value)}
                              />
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}

                    <Button variant="outline" onClick={addJunction} className="w-full">
                      <Plus className="w-4 h-4 mr-2" />
                      Add Another Junction
                    </Button>
                  </>
                )}
              </div>

              {/* Action Panel */}
              <div className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle>Analysis Summary</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex justify-between text-sm">
                      <span className="text-muted-foreground">Total Junctions:</span>
                      <span className="font-medium">{junctions.length}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-muted-foreground">Total Length:</span>
                      <span className="font-medium">
                        {junctions.reduce((sum, j) => sum + (parseFloat(j.length_m) || 0), 0).toFixed(1)} m
                      </span>
                    </div>
                    <Button 
                      className="w-full" 
                      onClick={analyzeJunctions}
                      disabled={junctions.length === 0 || analyzing}
                      data-testid="analyze-btn"
                    >
                      {analyzing ? 'Analyzing...' : 'Analyze Thermal Bridges'}
                    </Button>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle className="text-sm flex items-center gap-2">
                      <Info className="w-4 h-4" />
                      Common Junctions
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="text-xs text-muted-foreground space-y-2">
                    <p>• <strong>Wall-Roof:</strong> Eaves, verge, party wall</p>
                    <p>• <strong>Wall-Floor:</strong> Ground floor, intermediate</p>
                    <p>• <strong>Wall-Window:</strong> Lintel, sill, jamb, reveal</p>
                    <p>• <strong>Corners:</strong> External and internal</p>
                    <p>• <strong>Balcony:</strong> Critical thermal bridge</p>
                  </CardContent>
                </Card>
              </div>
            </div>
          </TabsContent>

          {/* Results Tab */}
          <TabsContent value="results">
            {analysisResult && (
              <div className="space-y-6">
                {/* Summary Cards */}
                <div className="grid md:grid-cols-4 gap-4">
                  <Card>
                    <CardContent className="pt-6">
                      <div className="text-2xl font-bold text-primary">
                        {analysisResult.summary.total_heat_loss_w} W/K
                      </div>
                      <p className="text-sm text-muted-foreground">Total Heat Loss</p>
                    </CardContent>
                  </Card>
                  <Card>
                    <CardContent className="pt-6">
                      <div className="text-2xl font-bold">
                        {analysisResult.summary.total_annual_loss_kwh} kWh
                      </div>
                      <p className="text-sm text-muted-foreground">Annual Energy Loss</p>
                    </CardContent>
                  </Card>
                  <Card>
                    <CardContent className="pt-6">
                      <div className="text-2xl font-bold">
                        {analysisResult.summary.average_temperature_factor}
                      </div>
                      <p className="text-sm text-muted-foreground">Avg Temperature Factor</p>
                    </CardContent>
                  </Card>
                  <Card>
                    <CardContent className="pt-6">
                      <div className="text-2xl font-bold text-red-500">
                        {analysisResult.summary.critical_junctions_count}
                      </div>
                      <p className="text-sm text-muted-foreground">Critical Junctions</p>
                    </CardContent>
                  </Card>
                </div>

                {/* Charts */}
                <div className="grid lg:grid-cols-2 gap-6">
                  <Card>
                    <CardHeader>
                      <CardTitle>Heat Loss by Junction</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={analysisResult.junctions.map((j, i) => ({
                            name: `J${i + 1}`,
                            type: j.junction_type.replace('_', ' '),
                            loss: j.heat_loss.annual_loss_kwh
                          }))}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                            <XAxis dataKey="name" stroke="#888" />
                            <YAxis stroke="#888" />
                            <Tooltip 
                              contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #333' }}
                              formatter={(value) => [`${value} kWh/year`, 'Annual Loss']}
                            />
                            <Bar dataKey="loss" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle>Severity Distribution</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={Object.entries(
                                analysisResult.junctions.reduce((acc, j) => {
                                  acc[j.severity] = (acc[j.severity] || 0) + 1;
                                  return acc;
                                }, {})
                              ).map(([name, value]) => ({ name, value }))}
                              cx="50%"
                              cy="50%"
                              innerRadius={60}
                              outerRadius={80}
                              dataKey="value"
                              label={({ name, value }) => `${name}: ${value}`}
                            >
                              {Object.keys(SEVERITY_COLORS).map((key, index) => (
                                <Cell key={key} fill={SEVERITY_COLORS[key]} />
                              ))}
                            </Pie>
                            <Tooltip />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* Junction Details */}
                <Card>
                  <CardHeader>
                    <CardTitle>Junction Analysis Details</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {analysisResult.junctions.map((junction, index) => (
                        <div key={index} className="p-4 bg-muted rounded-lg">
                          <div className="flex items-center justify-between mb-3">
                            <div className="flex items-center gap-3">
                              <span className="font-semibold">
                                {junction.junction_type.replace(/_/g, ' ').toUpperCase()}
                              </span>
                              {getSeverityBadge(junction.severity)}
                            </div>
                            <span className="text-sm text-muted-foreground">
                              ψ = {junction.psi_value} W/mK
                            </span>
                          </div>
                          <div className="grid grid-cols-4 gap-4 text-sm">
                            <div>
                              <span className="text-muted-foreground">Length:</span>
                              <span className="ml-2">{junction.length_m} m</span>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Heat Loss:</span>
                              <span className="ml-2">{junction.heat_loss.annual_loss_kwh} kWh/yr</span>
                            </div>
                            <div>
                              <span className="text-muted-foreground">f_Rsi:</span>
                              <span className="ml-2">{junction.temperature_factor}</span>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Mould Risk:</span>
                              <span className={`ml-2 ${
                                junction.risk_assessment.mould_risk === 'high' ? 'text-red-400' :
                                junction.risk_assessment.mould_risk === 'medium' ? 'text-yellow-400' : 'text-green-400'
                              }`}>
                                {junction.risk_assessment.mould_risk}
                              </span>
                            </div>
                          </div>
                          {junction.risk_assessment.recommendation && (
                            <div className="mt-2 text-xs text-muted-foreground border-t border-border pt-2">
                              {junction.risk_assessment.recommendation}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                {/* Recommendations */}
                {analysisResult.recommendations?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <AlertTriangle className="w-5 h-5 text-yellow-500" />
                        Improvement Recommendations
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {analysisResult.recommendations.map((rec, index) => (
                          <div key={index} className="flex items-start gap-3 p-3 bg-yellow-500/10 rounded">
                            <Badge variant={rec.priority === 'high' ? 'destructive' : 'secondary'}>
                              {rec.priority}
                            </Badge>
                            <div className="flex-1">
                              <p className="font-medium text-sm">
                                {rec.junction_type.replace(/_/g, ' ').toUpperCase()}
                              </p>
                              <p className="text-sm text-muted-foreground">{rec.action}</p>
                              <p className="text-xs text-green-400 mt-1">
                                Potential savings: {rec.estimated_savings_kwh} kWh/year
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            )}
          </TabsContent>
        </Tabs>
        
        {/* Bottom Navigation */}
        <div className="fixed bottom-0 left-0 right-0 bg-card/95 backdrop-blur-md border-t border-border py-4 px-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <Link to={buildingId ? `/building/${buildingId}` : "/building/new"}>
              <Button variant="outline" data-testid="nav-back-building">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back: Building Input
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Step 2 of 6</span>
              <div className="flex gap-1">
                {[1,2,3,4,5,6].map(step => (
                  <div 
                    key={step} 
                    className={`w-2 h-2 rounded-full ${step <= 2 ? 'bg-primary' : 'bg-muted'}`}
                  />
                ))}
              </div>
            </div>
            <Link to={buildingId ? `/building/${buildingId}/risk-assessment` : "/risk-assessment"}>
              <Button data-testid="nav-next-risk">
                Next: Risk Assessment <ChevronRight className="w-4 h-4 ml-2" />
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

export default ThermalBridgeAnalysis;

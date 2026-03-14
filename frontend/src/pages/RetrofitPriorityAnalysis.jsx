import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  ArrowLeft, Target, TrendingUp, Zap, AlertTriangle, 
  CheckCircle2, Clock, PoundSterling, ThermometerSun, Wind,
  Layers, Home, Lightbulb, Download, RefreshCw
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { useRegionalSettings } from '@/context/RegionalSettingsContext';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Legend } from 'recharts';

const RetrofitPriorityAnalysis = () => {
  const { currency } = useRegionalSettings();
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [heatLossBreakdown, setHeatLossBreakdown] = useState(null);
  const [diagnosisSummary, setDiagnosisSummary] = useState(null);
  
  // Building input data
  const [buildingData, setBuildingData] = useState({
    year_built: 1970,
    building_form: 'semi_detached',
    wall_type: 'cavity_uninsulated',
    total_floor_area_m2: 100,
    wall_area_m2: 150,
    window_area_m2: 20,
    roof_area_m2: 60,
    heated_volume_m3: 250,
    u_wall: 1.5,
    u_window: 2.8,
    u_roof: 0.6,
    u_floor: 0.8,
    ach50: 10
  });
  
  // Measured data (optional)
  const [measuredData, setMeasuredData] = useState({
    ach50: null,
    heat_flux_u_value: null,
    coheating_htc: null,
    has_thermal_imaging: false
  });
  
  const PRIORITY_COLORS = {
    critical: '#EF4444',
    high: '#F97316',
    medium: '#EAB308',
    low: '#22C55E'
  };
  
  const HEAT_LOSS_COLORS = ['#EF4444', '#F97316', '#EAB308', '#22C55E', '#3B82F6', '#8B5CF6'];
  
  // Run analysis
  const runAnalysis = async () => {
    setLoading(true);
    try {
      // Get retrofit priorities
      const priorityRes = await axios.post(`${API}/analysis/retrofit-priority`, {
        building_data: buildingData,
        measured_data: measuredData.ach50 ? measuredData : null,
        thermal_defects: []
      });
      setResults(priorityRes.data.recommendations);
      
      // Get heat loss breakdown
      const heatLossRes = await axios.post(`${API}/analysis/heat-loss-breakdown`, {
        building_data: buildingData,
        measured_data: measuredData.ach50 ? measuredData : null
      });
      setHeatLossBreakdown(heatLossRes.data.breakdown);
      
      // Get AI diagnosis summary
      const diagnosisRes = await axios.post(`${API}/analysis/diagnosis-summary`, {
        building_data: buildingData,
        measured_data: measuredData.ach50 ? measuredData : null
      });
      setDiagnosisSummary(diagnosisRes.data.summary);
      
      toast.success('Analysis complete');
    } catch (error) {
      toast.error('Failed to run analysis');
      console.error(error);
    }
    setLoading(false);
  };
  
  // Prepare heat loss chart data
  const heatLossChartData = heatLossBreakdown ? [
    { name: 'Walls', value: heatLossBreakdown.walls_percent, color: HEAT_LOSS_COLORS[0] },
    { name: 'Windows', value: heatLossBreakdown.windows_percent, color: HEAT_LOSS_COLORS[1] },
    { name: 'Roof', value: heatLossBreakdown.roof_percent, color: HEAT_LOSS_COLORS[2] },
    { name: 'Floor', value: heatLossBreakdown.floor_percent, color: HEAT_LOSS_COLORS[3] },
    { name: 'Infiltration', value: heatLossBreakdown.infiltration_percent, color: HEAT_LOSS_COLORS[4] },
    { name: 'Thermal Bridges', value: heatLossBreakdown.thermal_bridges_percent, color: HEAT_LOSS_COLORS[5] }
  ] : [];

  return (
    <div className="container mx-auto px-4 py-8 max-w-7xl">
      {/* Header */}
      <div className="flex items-center gap-4 mb-8">
        <Link to="/dashboard">
          <Button variant="ghost" size="sm">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Dashboard
          </Button>
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT PRIORITY ANALYSIS
          </h1>
          <p className="text-sm text-muted-foreground">AI-powered retrofit recommendations ranked by impact and cost-effectiveness</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel - Input */}
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Home className="w-4 h-4" />
                Building Data
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <Label className="text-xs">Year Built</Label>
                  <Input 
                    type="number" 
                    value={buildingData.year_built}
                    onChange={(e) => setBuildingData({...buildingData, year_built: parseInt(e.target.value)})}
                  />
                </div>
                <div>
                  <Label className="text-xs">Floor Area (m²)</Label>
                  <Input 
                    type="number" 
                    value={buildingData.total_floor_area_m2}
                    onChange={(e) => setBuildingData({...buildingData, total_floor_area_m2: parseFloat(e.target.value)})}
                  />
                </div>
              </div>
              
              <div>
                <Label className="text-xs">Wall Type</Label>
                <Select 
                  value={buildingData.wall_type} 
                  onValueChange={(v) => setBuildingData({...buildingData, wall_type: v})}
                >
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="solid_brick">Solid Brick</SelectItem>
                    <SelectItem value="cavity_uninsulated">Cavity (Uninsulated)</SelectItem>
                    <SelectItem value="cavity_insulated">Cavity (Insulated)</SelectItem>
                    <SelectItem value="timber_frame">Timber Frame</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <Label className="text-xs">Wall U-value</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={buildingData.u_wall}
                    onChange={(e) => setBuildingData({...buildingData, u_wall: parseFloat(e.target.value)})}
                  />
                </div>
                <div>
                  <Label className="text-xs">Window U-value</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={buildingData.u_window}
                    onChange={(e) => setBuildingData({...buildingData, u_window: parseFloat(e.target.value)})}
                  />
                </div>
              </div>
              
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <Label className="text-xs">Roof U-value</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={buildingData.u_roof}
                    onChange={(e) => setBuildingData({...buildingData, u_roof: parseFloat(e.target.value)})}
                  />
                </div>
                <div>
                  <Label className="text-xs">Est. ACH50</Label>
                  <Input 
                    type="number" 
                    step="0.5"
                    value={buildingData.ach50}
                    onChange={(e) => setBuildingData({...buildingData, ach50: parseFloat(e.target.value)})}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Target className="w-4 h-4" />
                Measured Data (Optional)
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label className="text-xs">Blower Door ACH50 (Measured)</Label>
                <Input 
                  type="number" 
                  step="0.1"
                  min="0"
                  placeholder="Enter if available"
                  value={measuredData.ach50 || ''}
                  onChange={(e) => setMeasuredData({...measuredData, ach50: e.target.value ? parseFloat(e.target.value) : null})}
                />
              </div>
              <div>
                <Label className="text-xs">Heat Flux U-value (W/m²K)</Label>
                <Input 
                  type="number" 
                  step="0.01"
                  placeholder="Enter if available"
                  value={measuredData.heat_flux_u_value || ''}
                  onChange={(e) => setMeasuredData({...measuredData, heat_flux_u_value: e.target.value ? parseFloat(e.target.value) : null})}
                />
              </div>
              
              <Button onClick={runAnalysis} className="w-full" disabled={loading}>
                {loading ? (
                  <><RefreshCw className="w-4 h-4 mr-2 animate-spin" /> Analyzing...</>
                ) : (
                  <><Target className="w-4 h-4 mr-2" /> Run Priority Analysis</>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>
        
        {/* Right Panel - Results */}
        <div className="lg:col-span-2 space-y-4">
          {/* Heat Loss Breakdown */}
          {heatLossBreakdown && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ThermometerSun className="w-5 h-5 text-red-500" />
                  Heat Loss Breakdown
                </CardTitle>
                <CardDescription>
                  Total heat loss: {heatLossBreakdown.total_heat_loss_w.toLocaleString()} W
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={heatLossChartData}
                          cx="50%"
                          cy="50%"
                          outerRadius={80}
                          dataKey="value"
                          label={({ name, value }) => `${name}: ${value}%`}
                        >
                          {heatLossChartData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Pie>
                        <Tooltip formatter={(value) => `${value}%`} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="space-y-3">
                    {heatLossChartData.map((item, idx) => (
                      <div key={idx} className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <div className="w-3 h-3 rounded" style={{ backgroundColor: item.color }}></div>
                          <span className="text-sm">{item.name}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Progress value={item.value} className="w-24 h-2" />
                          <span className="text-sm font-mono w-12 text-right">{item.value}%</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
          
          {/* AI Diagnosis Summary */}
          {diagnosisSummary && (
            <Card className="bg-gradient-to-br from-blue-500/5 to-purple-500/10 border-blue-500/30">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Lightbulb className="w-5 h-5 text-blue-500" />
                  AI Building Diagnostic Summary
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h4 className="text-sm font-semibold mb-2">Main Heat Loss Causes</h4>
                    <ul className="space-y-1">
                      {diagnosisSummary.main_heat_loss_causes?.map((cause, idx) => (
                        <li key={idx} className="text-sm flex items-center gap-2">
                          <AlertTriangle className="w-3 h-3 text-orange-500" />
                          {cause}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold mb-2">Key Building Weaknesses</h4>
                    <ul className="space-y-1">
                      {diagnosisSummary.key_building_weaknesses?.map((weakness, idx) => (
                        <li key={idx} className="text-sm flex items-center gap-2">
                          <Target className="w-3 h-3 text-red-500" />
                          {weakness}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
                
                <div className="p-3 bg-background/50 rounded-lg">
                  <h4 className="text-sm font-semibold mb-2">Combined Interpretation</h4>
                  <p className="text-sm text-muted-foreground">{diagnosisSummary.combined_interpretation}</p>
                </div>
                
                <div className="p-3 bg-green-500/10 rounded-lg border border-green-500/30">
                  <h4 className="text-sm font-semibold mb-2 text-green-700">Recommended Retrofit Strategy</h4>
                  <p className="text-sm">{diagnosisSummary.recommended_strategy}</p>
                </div>
                
                <div className="flex items-center justify-between text-xs text-muted-foreground">
                  <span>Confidence: {diagnosisSummary.confidence_statement}</span>
                  <span>Data Quality: {diagnosisSummary.data_quality}</span>
                </div>
              </CardContent>
            </Card>
          )}
          
          {/* Priority Recommendations */}
          {results && results.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-green-500" />
                  Retrofit Priority Plan
                </CardTitle>
                <CardDescription>{results.length} recommendations ranked by impact</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {results.map((rec, idx) => (
                    <div 
                      key={idx} 
                      className="p-4 rounded-lg border"
                      style={{ borderLeftWidth: '4px', borderLeftColor: PRIORITY_COLORS[rec.level] }}
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <Badge 
                              style={{ backgroundColor: PRIORITY_COLORS[rec.level] + '20', color: PRIORITY_COLORS[rec.level] }}
                            >
                              #{rec.priority} - {rec.level.toUpperCase()}
                            </Badge>
                            <h4 className="font-semibold">{rec.measure}</h4>
                          </div>
                          <p className="text-sm text-muted-foreground mb-3">{rec.description}</p>
                          
                          <div className="grid grid-cols-3 gap-4 text-xs">
                            <div className="flex items-center gap-1">
                              <Zap className="w-3 h-3 text-green-500" />
                              <span className="text-muted-foreground">Impact:</span>
                              <span className="font-medium">{rec.expected_energy_impact}</span>
                            </div>
                            <div className="flex items-center gap-1">
                              <PoundSterling className="w-3 h-3 text-blue-500" />
                              <span className="text-muted-foreground">Cost:</span>
                              <span className="font-medium">{rec.estimated_cost_range}</span>
                            </div>
                            <div className="flex items-center gap-1">
                              <Clock className="w-3 h-3 text-orange-500" />
                              <span className="text-muted-foreground">Payback:</span>
                              <span className="font-medium">{rec.payback_years}</span>
                            </div>
                          </div>
                        </div>
                      </div>
                      
                      <div className="mt-3 p-2 bg-muted/50 rounded text-xs text-muted-foreground">
                        <strong>Why:</strong> {rec.explanation}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
          
          {!results && !loading && (
            <Card className="bg-muted/30">
              <CardContent className="py-12 text-center">
                <Target className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                <h3 className="font-semibold mb-2">Ready to Analyze</h3>
                <p className="text-sm text-muted-foreground">
                  Enter building data and click "Run Priority Analysis" to generate recommendations
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default RetrofitPriorityAnalysis;

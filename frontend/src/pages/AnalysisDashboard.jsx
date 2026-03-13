import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { 
  Building2, ArrowLeft, Edit, BarChart3, Thermometer, 
  Wind, Droplets, AlertTriangle, CheckCircle, XCircle,
  Zap, FileText, Wrench, Sparkles, Leaf, Route, Shield, Download
} from 'lucide-react';
import { toast } from 'sonner';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, RadialBarChart, RadialBar, Legend
} from 'recharts';

const AnalysisDashboard = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const navigate = useNavigate();
  const [building, setBuilding] = useState(null);
  const [loading, setLoading] = useState(true);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiRecommendations, setAiRecommendations] = useState(null);

  useEffect(() => {
    fetchBuilding();
  }, [buildingId]);

  const fetchBuilding = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuilding(response.data);
    } catch (error) {
      toast.error('Building not found');
      navigate('/dashboard');
    }
    setLoading(false);
  };

  const getAiRecommendations = async () => {
    setAiLoading(true);
    try {
      const response = await axios.post(`${API}/buildings/${buildingId}/ai-recommendations`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAiRecommendations(response.data.recommendations);
      toast.success('AI recommendations generated');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to get AI recommendations');
    }
    setAiLoading(false);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!building) return null;

  const { input_data, analysis_results, climate_data } = building;
  const health = analysis_results?.building_health_score || {};
  const heatLoss = analysis_results?.heat_losses || {};
  const energy = analysis_results?.energy || {};
  const condensation = analysis_results?.condensation || {};
  const uValues = analysis_results?.u_values || {};

  // Chart data
  const heatLossData = [
    { name: 'Walls', value: heatLoss.wall_loss_w || 0, color: '#3B82F6' },
    { name: 'Roof', value: heatLoss.roof_loss_w || 0, color: '#10B981' },
    { name: 'Floor', value: heatLoss.floor_loss_w || 0, color: '#F59E0B' },
    { name: 'Windows', value: heatLoss.window_loss_w || 0, color: '#8B5CF6' },
    { name: 'Ventilation', value: heatLoss.ventilation_loss_w || 0, color: '#06B6D4' },
    { name: 'Infiltration', value: heatLoss.infiltration_loss_w || 0, color: '#EF4444' }
  ];

  const healthData = [
    { name: 'Thermal', value: health.thermal_performance || 0, fill: '#3B82F6' },
    { name: 'Airtight', value: health.airtightness || 0, fill: '#10B981' },
    { name: 'Humidity', value: health.humidity || 0, fill: '#06B6D4' },
    { name: 'Ventilation', value: health.ventilation || 0, fill: '#8B5CF6' },
    { name: 'Condensation', value: health.condensation_risk || 0, fill: '#F59E0B' }
  ];

  const getScoreColor = (score) => {
    if (score >= 70) return 'text-green-500';
    if (score >= 50) return 'text-primary';
    if (score >= 30) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getRiskIcon = (risk) => {
    if (risk === 'low') return <CheckCircle className="w-4 h-4 text-green-500" />;
    if (risk === 'medium') return <AlertTriangle className="w-4 h-4 text-yellow-500" />;
    return <XCircle className="w-4 h-4 text-red-500" />;
  };

  const getEpcColor = (rating) => {
    const colors = {
      'A+': 'bg-green-600', 'A': 'bg-green-500', 'B': 'bg-lime-500',
      'C': 'bg-yellow-500', 'D': 'bg-orange-400', 'E': 'bg-orange-500',
      'F': 'bg-red-400', 'G': 'bg-red-500'
    };
    return colors[rating] || 'bg-gray-500';
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard">
              <Button variant="ghost" size="icon">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <Building2 className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight truncate max-w-[200px]"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                {input_data?.name || 'Analysis'}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <Link to={`/building/${buildingId}`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="edit-building-btn">
                <Edit className="w-4 h-4" />
                Edit
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/retrofit`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="retrofit-btn">
                <BarChart3 className="w-4 h-4" />
                Retrofit
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/roadmap`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="roadmap-btn">
                <Route className="w-4 h-4" />
                Roadmap
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/risks`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="risks-btn">
                <Shield className="w-4 h-4" />
                Risks
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/carbon`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="carbon-btn">
                <Leaf className="w-4 h-4" />
                Carbon
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/contractor`}>
              <Button variant="outline" size="sm" className="gap-2" data-testid="contractor-btn">
                <Wrench className="w-4 h-4" />
                Contractor
              </Button>
            </Link>
            <Link to={`/building/${buildingId}/reports`}>
              <Button size="sm" className="gap-2" data-testid="reports-btn">
                <FileText className="w-4 h-4" />
                Reports
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Health Score</p>
                  <p className={`text-3xl font-bold font-mono-data ${getScoreColor(health.overall)}`}>
                    {Math.round(health.overall || 0)}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-muted-foreground uppercase">EPC Rating</p>
                  <div className={`text-2xl font-bold font-mono-data px-3 py-1 rounded-sm ${getEpcColor(analysis_results?.epc_rating)}`}>
                    {analysis_results?.epc_rating || '-'}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <p className="text-xs text-muted-foreground uppercase mb-1">Annual Energy</p>
              <p className="text-2xl font-bold font-mono-data">
                {Math.round(energy.annual_demand_kwh || 0).toLocaleString()}
              </p>
              <p className="text-xs text-muted-foreground">kWh/year</p>
            </CardContent>
          </Card>

          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <p className="text-xs text-muted-foreground uppercase mb-1">Energy Intensity</p>
              <p className="text-2xl font-bold font-mono-data">
                {Math.round(energy.energy_intensity_kwh_m2 || 0)}
              </p>
              <p className="text-xs text-muted-foreground">kWh/m²/year</p>
            </CardContent>
          </Card>

          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <p className="text-xs text-muted-foreground uppercase mb-1">CO₂ Emissions</p>
              <p className="text-2xl font-bold font-mono-data">
                {Math.round(energy.co2_emissions_kg || 0).toLocaleString()}
              </p>
              <p className="text-xs text-muted-foreground">kg CO₂/year</p>
            </CardContent>
          </Card>
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Heat Loss Breakdown */}
          <Card className="bg-card border-border lg:col-span-2">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                <Thermometer className="w-5 h-5 text-red-400" />
                Heat Loss Breakdown
              </CardTitle>
              <CardDescription>Distribution of heat losses by component (W)</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={heatLossData} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                    <XAxis type="number" stroke="#71717A" fontSize={12} />
                    <YAxis dataKey="name" type="category" stroke="#71717A" fontSize={12} width={80} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                      labelStyle={{ color: '#FAFAFA' }}
                    />
                    <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                      {heatLossData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-4 p-3 bg-secondary/30 rounded-sm border border-border">
                <div className="flex justify-between items-center">
                  <span className="text-sm">Total Heat Loss</span>
                  <span className="font-mono-data text-lg font-bold">{Math.round(heatLoss.total_loss_w || 0)} W</span>
                </div>
                <div className="flex justify-between items-center text-sm text-muted-foreground">
                  <span>Solar Gains</span>
                  <span className="font-mono-data text-green-500">-{Math.round(heatLoss.solar_gains_w || 0)} W</span>
                </div>
                <div className="border-t border-border mt-2 pt-2 flex justify-between items-center">
                  <span className="text-sm font-semibold">Net Heat Loss</span>
                  <span className="font-mono-data text-lg font-bold text-red-400">{Math.round(heatLoss.net_heat_loss_w || 0)} W</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Building Health Score */}
          <Card className="bg-card border-border">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                Building Health
              </CardTitle>
              <CardDescription>Performance metrics breakdown</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {healthData.map((item, index) => (
                  <div key={index}>
                    <div className="flex justify-between text-sm mb-1">
                      <span>{item.name}</span>
                      <span className={`font-mono-data ${getScoreColor(item.value)}`}>{Math.round(item.value)}</span>
                    </div>
                    <Progress value={item.value} className="h-2" />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* U-Values and Risk Assessment */}
        <div className="grid lg:grid-cols-2 gap-6 mt-6">
          <Card className="bg-card border-border">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                Thermal Properties
              </CardTitle>
              <CardDescription>U-values and calibration method</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between items-center p-3 bg-secondary/30 rounded-sm">
                  <span>Wall U-value</span>
                  <div className="text-right">
                    <span className="font-mono-data text-lg">{uValues.wall?.toFixed(3)}</span>
                    <span className="text-xs text-muted-foreground ml-1">W/(m²·K)</span>
                  </div>
                </div>
                <div className="flex justify-between items-center p-3 bg-secondary/30 rounded-sm">
                  <span>Roof U-value</span>
                  <div className="text-right">
                    <span className="font-mono-data text-lg">{uValues.roof?.toFixed(3)}</span>
                    <span className="text-xs text-muted-foreground ml-1">W/(m²·K)</span>
                  </div>
                </div>
                <div className="flex justify-between items-center p-3 bg-secondary/30 rounded-sm">
                  <span>Floor U-value</span>
                  <div className="text-right">
                    <span className="font-mono-data text-lg">{uValues.floor?.toFixed(3)}</span>
                    <span className="text-xs text-muted-foreground ml-1">W/(m²·K)</span>
                  </div>
                </div>
                <div className="flex justify-between items-center p-3 bg-secondary/30 rounded-sm">
                  <span>Window U-value (avg)</span>
                  <div className="text-right">
                    <span className="font-mono-data text-lg">{uValues.window_avg?.toFixed(3)}</span>
                    <span className="text-xs text-muted-foreground ml-1">W/(m²·K)</span>
                  </div>
                </div>
                <div className="mt-2 p-2 bg-primary/10 rounded-sm text-xs">
                  <span className="text-primary">Calibration: </span>
                  <span className="text-muted-foreground">
                    {uValues.calibration_method === 'heat_flux_sensor' 
                      ? 'Heat flux sensor measurement' 
                      : 'Layer calculation'}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-card border-border">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                <Droplets className="w-5 h-5 text-blue-400" />
                Risk Assessment
              </CardTitle>
              <CardDescription>Condensation and mould risk analysis</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="p-4 bg-secondary/30 rounded-sm border border-border">
                  <div className="flex justify-between items-center mb-3">
                    <span className="text-sm">Dew Point Analysis</span>
                    {getRiskIcon(condensation.condensation_risk)}
                  </div>
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div>
                      <p className="text-xs text-muted-foreground">Surface Temp</p>
                      <p className="font-mono-data text-lg">{condensation.surface_temperature}°C</p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Dew Point</p>
                      <p className="font-mono-data text-lg">{condensation.dew_point}°C</p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Margin</p>
                      <p className={`font-mono-data text-lg ${condensation.margin_degrees < 5 ? 'text-yellow-500' : 'text-green-500'}`}>
                        {condensation.margin_degrees}°C
                      </p>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="p-4 bg-secondary/30 rounded-sm border border-border">
                    <div className="flex items-center gap-2 mb-2">
                      {getRiskIcon(condensation.condensation_risk)}
                      <span className="text-sm">Condensation Risk</span>
                    </div>
                    <p className={`text-lg font-semibold capitalize ${
                      condensation.condensation_risk === 'low' ? 'text-green-500' :
                      condensation.condensation_risk === 'medium' ? 'text-yellow-500' : 'text-red-500'
                    }`}>
                      {condensation.condensation_risk}
                    </p>
                  </div>
                  <div className="p-4 bg-secondary/30 rounded-sm border border-border">
                    <div className="flex items-center gap-2 mb-2">
                      {getRiskIcon(condensation.mould_risk)}
                      <span className="text-sm">Mould Risk</span>
                    </div>
                    <p className={`text-lg font-semibold capitalize ${
                      condensation.mould_risk === 'low' ? 'text-green-500' :
                      condensation.mould_risk === 'medium' ? 'text-yellow-500' : 'text-red-500'
                    }`}>
                      {condensation.mould_risk}
                    </p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* AI Recommendations */}
        <Card className="bg-card border-border mt-6">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-primary" />
                  AI Retrofit Advisor
                </CardTitle>
                <CardDescription>Get intelligent recommendations based on building analysis</CardDescription>
              </div>
              <Button 
                onClick={getAiRecommendations} 
                disabled={aiLoading}
                className="gap-2"
                data-testid="ai-recommendations-btn"
              >
                <Sparkles className="w-4 h-4" />
                {aiLoading ? 'Generating...' : 'Get AI Recommendations'}
              </Button>
            </div>
          </CardHeader>
          {aiRecommendations && (
            <CardContent>
              <div className="p-4 bg-secondary/30 rounded-sm border border-border whitespace-pre-wrap text-sm">
                {aiRecommendations}
              </div>
            </CardContent>
          )}
        </Card>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-green-500">● ANALYSIS COMPLETE</span>
        <span className="text-muted-foreground">|</span>
        <span>Location: {climate_data?.city}, {climate_data?.country}</span>
        <span className="text-muted-foreground">|</span>
        <span>HDD: {climate_data?.heating_degree_days}</span>
        <span className="text-muted-foreground">|</span>
        <span>EPC: {analysis_results?.epc_rating}</span>
      </div>
    </div>
  );
};

export default AnalysisDashboard;

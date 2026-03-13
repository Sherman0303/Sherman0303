import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Building2, ArrowLeft, BarChart3, TrendingDown, 
  Leaf, DollarSign, Clock, CheckCircle, Target, Zap
} from 'lucide-react';
import { toast } from 'sonner';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  Legend, LineChart, Line
} from 'recharts';

const RetrofitComparison = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const navigate = useNavigate();
  const [building, setBuilding] = useState(null);
  const [retrofitData, setRetrofitData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [feasibility, setFeasibility] = useState(null);

  useEffect(() => {
    fetchBuilding();
  }, [buildingId]);

  const fetchBuilding = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuilding(response.data);
      if (response.data.retrofit_analysis) {
        setRetrofitData(response.data.retrofit_analysis);
      }
    } catch (error) {
      toast.error('Building not found');
      navigate('/dashboard');
    }
    setLoading(false);
  };

  const runRetrofitAnalysis = async () => {
    setAnalyzing(true);
    try {
      const response = await axios.post(`${API}/buildings/${buildingId}/retrofit-analysis`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setRetrofitData(response.data);
      toast.success('Retrofit analysis complete');
    } catch (error) {
      toast.error('Failed to run retrofit analysis');
    }
    setAnalyzing(false);
  };

  const checkPassiveHouseFeasibility = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}/passive-house-feasibility`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setFeasibility(response.data);
      toast.success('Feasibility assessment complete');
    } catch (error) {
      toast.error('Failed to check feasibility');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!building) return null;

  // Chart data
  const energyComparisonData = retrofitData.map(item => ({
    name: item.option.name.replace('Option ', '').replace(' -', '\n'),
    before: item.analysis.energy_demand_before,
    after: item.analysis.energy_demand_after,
    savings: item.analysis.energy_savings_kwh
  }));

  const co2ComparisonData = retrofitData.map(item => ({
    name: item.option.name.replace('Option ', 'Opt ').split(' - ')[0],
    co2_before: item.analysis.co2_before_kg,
    co2_after: item.analysis.co2_after_kg,
    reduction: item.analysis.co2_reduction_kg
  }));

  const paybackData = retrofitData.map(item => ({
    name: item.option.name.replace('Option ', 'Opt ').split(' - ')[0],
    cost: item.analysis.investment_cost,
    payback: Math.min(item.analysis.payback_years, 30),
    savings: item.analysis.cost_savings_annual
  }));

  const getOptionColor = (index) => {
    const colors = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6'];
    return colors[index % colors.length];
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to={`/building/${buildingId}/analysis`}>
              <Button variant="ghost" size="icon">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                RETROFIT COMPARISON
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button 
              variant="outline" 
              size="sm"
              onClick={checkPassiveHouseFeasibility}
              className="gap-2"
              data-testid="passive-feasibility-btn"
            >
              <Target className="w-4 h-4" />
              Passive House Check
            </Button>
            <Button 
              onClick={runRetrofitAnalysis} 
              disabled={analyzing}
              className="gap-2"
              data-testid="run-retrofit-btn"
            >
              <Zap className="w-4 h-4" />
              {analyzing ? 'Analyzing...' : retrofitData.length > 0 ? 'Recalculate' : 'Run Analysis'}
            </Button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {retrofitData.length === 0 ? (
          <Card className="bg-card border-border border-dashed">
            <CardContent className="py-12 text-center">
              <BarChart3 className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 
                className="text-lg font-semibold mb-2 uppercase"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                No Retrofit Analysis Yet
              </h3>
              <p className="text-muted-foreground mb-4">
                Click "Run Analysis" to compare retrofit scenarios
              </p>
              <Button onClick={runRetrofitAnalysis} className="gap-2" data-testid="empty-run-retrofit-btn">
                <Zap className="w-4 h-4" />
                Run Retrofit Analysis
              </Button>
            </CardContent>
          </Card>
        ) : (
          <>
            {/* Passive House Feasibility */}
            {feasibility && (
              <Card className="bg-card border-border mb-6">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <Target className="w-5 h-5 text-primary" />
                    Passive House Retrofit Feasibility
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-3 gap-6">
                    <div className="text-center p-4 bg-secondary/30 rounded-sm border border-border">
                      <p className="text-xs text-muted-foreground uppercase mb-2">Feasibility Score</p>
                      <p className={`text-4xl font-bold font-mono-data ${
                        feasibility.feasibility_score >= 70 ? 'text-green-500' :
                        feasibility.feasibility_score >= 40 ? 'text-yellow-500' : 'text-red-500'
                      }`}>
                        {feasibility.feasibility_score}
                      </p>
                      <Badge variant={
                        feasibility.feasibility_rating === 'High' ? 'default' :
                        feasibility.feasibility_rating === 'Medium' ? 'secondary' : 'destructive'
                      } className="mt-2">
                        {feasibility.feasibility_rating} Feasibility
                      </Badge>
                    </div>
                    <div className="col-span-2 p-4 bg-secondary/30 rounded-sm border border-border">
                      <p className="text-xs text-muted-foreground uppercase mb-3">Improvements Required</p>
                      <ul className="space-y-2">
                        {feasibility.improvements_required.map((item, index) => (
                          <li key={index} className="flex items-start gap-2 text-sm">
                            <CheckCircle className="w-4 h-4 text-yellow-500 mt-0.5 shrink-0" />
                            <span>{item}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Retrofit Options Cards */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
              {retrofitData.map((item, index) => (
                <Card 
                  key={index} 
                  className="bg-card border-border card-hover"
                  style={{ borderTopColor: getOptionColor(index), borderTopWidth: '3px' }}
                  data-testid={`retrofit-option-${index}`}
                >
                  <CardHeader className="pb-2">
                    <CardTitle className="text-base" style={{ fontFamily: 'Barlow Condensed' }}>
                      {item.option.name}
                    </CardTitle>
                    <CardDescription className="text-xs">{item.option.description}</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="flex justify-between items-center">
                      <span className="text-xs text-muted-foreground">Energy Savings</span>
                      <span className="font-mono-data text-green-500 font-semibold">
                        {item.analysis.energy_savings_percent}%
                      </span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-xs text-muted-foreground">CO₂ Reduction</span>
                      <span className="font-mono-data">{Math.round(item.analysis.co2_reduction_kg).toLocaleString()} kg</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-xs text-muted-foreground">Investment</span>
                      <span className="font-mono-data">€{item.analysis.investment_cost.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-xs text-muted-foreground">Annual Savings</span>
                      <span className="font-mono-data text-primary">€{item.analysis.cost_savings_annual.toLocaleString()}</span>
                    </div>
                    <div className="pt-2 border-t border-border">
                      <div className="flex justify-between items-center">
                        <span className="text-xs text-muted-foreground flex items-center gap-1">
                          <Clock className="w-3 h-3" /> Payback
                        </span>
                        <span className="font-mono-data text-lg font-bold">
                          {item.analysis.payback_years > 50 ? '50+' : item.analysis.payback_years} years
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Charts */}
            <div className="grid lg:grid-cols-2 gap-6">
              {/* Energy Comparison */}
              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <TrendingDown className="w-5 h-5 text-primary" />
                    Energy Demand Comparison
                  </CardTitle>
                  <CardDescription>Before vs After retrofit (kWh/year)</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={energyComparisonData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                        <XAxis dataKey="name" stroke="#71717A" fontSize={10} />
                        <YAxis stroke="#71717A" fontSize={12} />
                        <Tooltip 
                          contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                          labelStyle={{ color: '#FAFAFA' }}
                        />
                        <Legend />
                        <Bar dataKey="before" name="Before" fill="#EF4444" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="after" name="After" fill="#10B981" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>

              {/* CO2 Reduction */}
              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <Leaf className="w-5 h-5 text-green-500" />
                    CO₂ Emissions Reduction
                  </CardTitle>
                  <CardDescription>Carbon reduction by scenario (kg/year)</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={co2ComparisonData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                        <XAxis dataKey="name" stroke="#71717A" fontSize={12} />
                        <YAxis stroke="#71717A" fontSize={12} />
                        <Tooltip 
                          contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                          labelStyle={{ color: '#FAFAFA' }}
                        />
                        <Legend />
                        <Bar dataKey="co2_before" name="Before" fill="#71717A" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="co2_after" name="After" fill="#10B981" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>

              {/* Investment vs Payback */}
              <Card className="bg-card border-border lg:col-span-2">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <DollarSign className="w-5 h-5 text-primary" />
                    Investment & Payback Analysis
                  </CardTitle>
                  <CardDescription>Cost comparison and return on investment</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-4 gap-4">
                    {retrofitData.map((item, index) => (
                      <div 
                        key={index}
                        className="p-4 bg-secondary/30 rounded-sm border border-border"
                      >
                        <p className="text-xs text-muted-foreground uppercase mb-2">
                          {item.option.name.split(' - ')[0]}
                        </p>
                        <p className="font-mono-data text-2xl font-bold">
                          €{(item.analysis.investment_cost / 1000).toFixed(0)}k
                        </p>
                        <div className="mt-2 pt-2 border-t border-border">
                          <div className="flex justify-between text-xs">
                            <span className="text-muted-foreground">Annual Savings</span>
                            <span className="text-green-500 font-mono-data">€{item.analysis.cost_savings_annual.toLocaleString()}</span>
                          </div>
                          <div className="flex justify-between text-xs mt-1">
                            <span className="text-muted-foreground">Payback</span>
                            <span className="font-mono-data">{item.analysis.payback_years} years</span>
                          </div>
                        </div>
                        <Progress 
                          value={Math.min(100, (item.analysis.cost_savings_annual / item.analysis.investment_cost) * 100 * 10)} 
                          className="h-1 mt-3"
                        />
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </>
        )}
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● RETROFIT ANALYSIS</span>
        <span className="text-muted-foreground">|</span>
        <span>Building: {building.input_data?.name}</span>
        <span className="text-muted-foreground">|</span>
        <span>Scenarios: {retrofitData.length}</span>
      </div>
    </div>
  );
};

export default RetrofitComparison;

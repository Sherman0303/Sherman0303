import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { 
  ArrowLeft, Leaf, Factory, TrendingDown, Calculator,
  BarChart3, Scale, Clock
} from 'lucide-react';
import { toast } from 'sonner';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts';

const EmbodiedCarbon = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const [carbonData, setcarbonData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCarbonData();
  }, [buildingId]);

  const fetchCarbonData = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}/embodied-carbon`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setcarbonData(response.data);
    } catch (error) {
      toast.error('Failed to load embodied carbon data');
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const scenarios = carbonData?.retrofit_scenarios || [];
  
  const chartData = scenarios.map(s => ({
    name: s.name.replace(' Retrofit', '').replace(' (Low Carbon Materials)', ''),
    embodied: s.embodied_carbon_kg,
    savings: s.annual_operational_savings_kg,
    payback: s.carbon_payback_years
  }));

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B'];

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
              <Leaf className="w-6 h-6 text-green-500" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                EMBODIED CARBON ANALYSIS
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Summary Cards */}
        <div className="grid md:grid-cols-3 gap-4 mb-8">
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-red-500/10 rounded-sm">
                  <Factory className="w-5 h-5 text-red-500" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Current Annual CO₂</p>
                  <p className="text-2xl font-bold font-mono-data">
                    {carbonData?.current_annual_co2_kg?.toLocaleString()} kg
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-green-500/10 rounded-sm">
                  <TrendingDown className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Best Savings Potential</p>
                  <p className="text-2xl font-bold font-mono-data text-green-500">
                    {Math.max(...scenarios.map(s => s.annual_operational_savings_kg)).toLocaleString()} kg/yr
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary/10 rounded-sm">
                  <Clock className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Analysis Period</p>
                  <p className="text-2xl font-bold font-mono-data">
                    {carbonData?.lifetime_analysis_years} years
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Scenario Comparison */}
        <Card className="bg-card border-border mb-6">
          <CardHeader>
            <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
              <Scale className="w-5 h-5 text-primary" />
              Embodied vs Operational Carbon
            </CardTitle>
            <CardDescription>
              Compare upfront carbon cost of materials against long-term operational savings
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                  <XAxis dataKey="name" stroke="#71717A" fontSize={12} />
                  <YAxis stroke="#71717A" fontSize={12} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                    labelStyle={{ color: '#FAFAFA' }}
                  />
                  <Legend />
                  <Bar dataKey="embodied" name="Embodied Carbon (kg)" fill="#EF4444" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="savings" name="Annual Savings (kg)" fill="#10B981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Scenario Details */}
        <div className="grid lg:grid-cols-3 gap-4">
          {scenarios.map((scenario, index) => (
            <Card key={index} className="bg-card border-border" style={{ borderTopColor: COLORS[index], borderTopWidth: '3px' }}>
              <CardHeader>
                <CardTitle className="text-base" style={{ fontFamily: 'Barlow Condensed' }}>
                  {scenario.name}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-muted-foreground">Embodied Carbon</span>
                    <span className="font-mono-data text-red-400">{scenario.embodied_carbon_kg.toLocaleString()} kg</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-muted-foreground">Annual Savings</span>
                    <span className="font-mono-data text-green-500">{scenario.annual_operational_savings_kg.toLocaleString()} kg</span>
                  </div>
                  <div className="flex justify-between text-sm pt-2 border-t border-border">
                    <span className="text-muted-foreground">Carbon Payback</span>
                    <span className="font-mono-data text-lg font-bold">{scenario.carbon_payback_years} years</span>
                  </div>
                </div>
                
                <div className="p-3 bg-secondary/30 rounded-sm">
                  <p className="text-xs text-muted-foreground mb-2">30-Year Net Carbon Impact</p>
                  <p className={`text-xl font-bold font-mono-data ${
                    scenario.annual_operational_savings_kg * 30 - scenario.embodied_carbon_kg > 0 
                      ? 'text-green-500' 
                      : 'text-red-400'
                  }`}>
                    {(scenario.annual_operational_savings_kg * 30 - scenario.embodied_carbon_kg).toLocaleString()} kg
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {scenario.annual_operational_savings_kg * 30 - scenario.embodied_carbon_kg > 0 
                      ? 'Net carbon reduction' 
                      : 'Net carbon increase'}
                  </p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Info Box */}
        <Card className="bg-primary/5 border-primary/20 mt-6">
          <CardContent className="p-4">
            <h3 className="font-semibold mb-2 flex items-center gap-2">
              <Calculator className="w-4 h-4 text-primary" />
              Understanding Carbon Payback
            </h3>
            <p className="text-sm text-muted-foreground">
              Carbon payback is the time it takes for operational carbon savings to offset the embodied 
              carbon of retrofit materials. Lower payback periods mean faster environmental benefit. 
              Using low-carbon materials like wood fibre, cellulose, or sheep wool can significantly 
              reduce embodied carbon while achieving similar thermal performance.
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-green-500">● CARBON ANALYSIS</span>
        <span className="text-muted-foreground">|</span>
        <span>Current: {carbonData?.current_annual_co2_kg?.toLocaleString()} kg CO₂/year</span>
        <span className="text-muted-foreground">|</span>
        <span>Scenarios: {scenarios.length}</span>
      </div>
    </div>
  );
};

export default EmbodiedCarbon;

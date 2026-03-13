import React, { useState, useEffect } from 'react';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, GitCompare, Building2, TrendingUp, 
  TrendingDown, Award, AlertTriangle
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'sonner';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Legend
} from 'recharts';

const ProjectComparison = () => {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [buildings, setBuildings] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [comparisonData, setComparisonData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);

  useEffect(() => {
    fetchBuildings();
  }, []);

  const fetchBuildings = async () => {
    try {
      const response = await axios.get(`${API}/buildings`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuildings(response.data);
    } catch (error) {
      toast.error('Failed to load buildings');
    }
    setLoading(false);
  };

  const toggleSelection = (id) => {
    if (selectedIds.includes(id)) {
      setSelectedIds(selectedIds.filter(i => i !== id));
    } else if (selectedIds.length < 5) {
      setSelectedIds([...selectedIds, id]);
    } else {
      toast.error('Maximum 5 buildings can be compared');
    }
  };

  const runComparison = async () => {
    if (selectedIds.length < 2) {
      toast.error('Select at least 2 buildings to compare');
      return;
    }
    
    setComparing(true);
    try {
      const response = await axios.post(`${API}/buildings/compare`, selectedIds, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setComparisonData(response.data);
    } catch (error) {
      toast.error('Failed to compare buildings');
    }
    setComparing(false);
  };

  const getScoreColor = (score) => {
    if (score >= 70) return 'text-green-500';
    if (score >= 50) return 'text-primary';
    if (score >= 30) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getEpcColor = (rating) => {
    const colors = {
      'A+': 'bg-green-600', 'A': 'bg-green-500', 'B': 'bg-lime-500',
      'C': 'bg-yellow-500', 'D': 'bg-orange-400', 'E': 'bg-orange-500',
      'F': 'bg-red-400', 'G': 'bg-red-500'
    };
    return colors[rating] || 'bg-gray-500';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  // Chart data
  const energyChartData = comparisonData?.buildings?.map(b => ({
    name: b.name.slice(0, 15),
    energy: b.energy_intensity_kwh_m2,
    co2: b.co2_emissions_kg / 100
  })) || [];

  const radarData = comparisonData?.buildings?.map(b => ({
    name: b.name.slice(0, 10),
    health: b.health_score,
    energy: 100 - Math.min(100, b.energy_intensity_kwh_m2 / 2)
  })) || [];

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444'];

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
              <GitCompare className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                PROJECT COMPARISON
              </span>
            </div>
          </div>
          <Button 
            onClick={runComparison} 
            disabled={selectedIds.length < 2 || comparing}
            className="gap-2"
          >
            <GitCompare className="w-4 h-4" />
            {comparing ? 'Comparing...' : `Compare (${selectedIds.length})`}
          </Button>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Building Selection */}
        <Card className="bg-card border-border mb-8">
          <CardHeader>
            <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
              Select Buildings to Compare
            </CardTitle>
            <CardDescription>Choose 2-5 buildings for side-by-side comparison</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {buildings.map((building) => (
                <div
                  key={building.building_id}
                  onClick={() => toggleSelection(building.building_id)}
                  className={`p-3 rounded-sm border cursor-pointer transition-all ${
                    selectedIds.includes(building.building_id)
                      ? 'border-primary bg-primary/10'
                      : 'border-border hover:border-muted-foreground'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <div className={`w-4 h-4 rounded-full border-2 ${
                      selectedIds.includes(building.building_id)
                        ? 'bg-primary border-primary'
                        : 'border-muted-foreground'
                    }`} />
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold truncate">{building.input_data?.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {building.input_data?.city} • {building.input_data?.total_floor_area_m2} m²
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Comparison Results */}
        {comparisonData && (
          <>
            {/* Summary */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
              <Card className="bg-card border-border">
                <CardContent className="p-4 text-center">
                  <p className="text-xs text-muted-foreground uppercase mb-2">Buildings Compared</p>
                  <p className="text-3xl font-bold font-mono-data">{comparisonData.buildings.length}</p>
                </CardContent>
              </Card>
              <Card className="bg-card border-border">
                <CardContent className="p-4 text-center">
                  <p className="text-xs text-muted-foreground uppercase mb-2">Avg Health Score</p>
                  <p className={`text-3xl font-bold font-mono-data ${getScoreColor(comparisonData.summary.average_health_score)}`}>
                    {comparisonData.summary.average_health_score}
                  </p>
                </CardContent>
              </Card>
              <Card className="bg-green-500/10 border-green-500/30">
                <CardContent className="p-4 text-center">
                  <p className="text-xs text-muted-foreground uppercase mb-2">Best Performer</p>
                  <p className="text-lg font-semibold text-green-500 truncate">
                    {comparisonData.summary.best_performer}
                  </p>
                </CardContent>
              </Card>
              <Card className="bg-red-500/10 border-red-500/30">
                <CardContent className="p-4 text-center">
                  <p className="text-xs text-muted-foreground uppercase mb-2">Needs Attention</p>
                  <p className="text-lg font-semibold text-red-500 truncate">
                    {comparisonData.summary.worst_performer}
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Charts */}
            <div className="grid lg:grid-cols-2 gap-6 mb-8">
              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                    Energy Intensity Comparison
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={energyChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                        <XAxis dataKey="name" stroke="#71717A" fontSize={10} />
                        <YAxis stroke="#71717A" fontSize={12} />
                        <Tooltip 
                          contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                        />
                        <Bar dataKey="energy" name="kWh/m²/year" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                    CO₂ Emissions Comparison
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={energyChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                        <XAxis dataKey="name" stroke="#71717A" fontSize={10} />
                        <YAxis stroke="#71717A" fontSize={12} />
                        <Tooltip 
                          contentStyle={{ backgroundColor: '#121214', border: '1px solid #27272A' }}
                          formatter={(value) => [`${value * 100} kg/year`, 'CO₂']}
                        />
                        <Bar dataKey="co2" name="CO₂ (x100 kg)" fill="#EF4444" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Detailed Comparison Table */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                  Detailed Comparison
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-border">
                        <th className="text-left p-3 text-xs uppercase text-muted-foreground">Building</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">Health</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">EPC</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">Energy (kWh/m²)</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">CO₂ (kg/yr)</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">Wall U</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">ACH50</th>
                        <th className="text-center p-3 text-xs uppercase text-muted-foreground">Rank</th>
                      </tr>
                    </thead>
                    <tbody>
                      {comparisonData.buildings.map((b, index) => (
                        <tr key={b.building_id} className="border-b border-border/50 hover:bg-secondary/20">
                          <td className="p-3">
                            <div className="flex items-center gap-2">
                              <div 
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: COLORS[index % COLORS.length] }}
                              />
                              <div>
                                <p className="font-semibold text-sm">{b.name}</p>
                                <p className="text-xs text-muted-foreground">{b.location}</p>
                              </div>
                            </div>
                          </td>
                          <td className="text-center p-3">
                            <span className={`font-mono-data font-bold ${getScoreColor(b.health_score)}`}>
                              {b.health_score}
                            </span>
                          </td>
                          <td className="text-center p-3">
                            <span className={`px-2 py-1 rounded-sm font-mono-data font-bold ${getEpcColor(b.epc_rating)}`}>
                              {b.epc_rating}
                            </span>
                          </td>
                          <td className="text-center p-3 font-mono-data">{b.energy_intensity_kwh_m2}</td>
                          <td className="text-center p-3 font-mono-data">{b.co2_emissions_kg.toLocaleString()}</td>
                          <td className="text-center p-3 font-mono-data">{b.wall_u_value}</td>
                          <td className="text-center p-3 font-mono-data">{b.airtightness_ach50}</td>
                          <td className="text-center p-3">
                            {b.health_rank === 1 ? (
                              <Badge className="bg-green-500"><Award className="w-3 h-3 mr-1" />1st</Badge>
                            ) : (
                              <span className="font-mono-data">{b.health_rank}</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </>
        )}

        {/* Empty State */}
        {!comparisonData && selectedIds.length === 0 && (
          <Card className="bg-card border-border border-dashed">
            <CardContent className="py-12 text-center">
              <GitCompare className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 
                className="text-lg font-semibold mb-2 uppercase"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                Select Buildings to Compare
              </h3>
              <p className="text-muted-foreground">
                Click on the buildings above to select them for comparison
              </p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● PROJECT COMPARISON</span>
        <span className="text-muted-foreground">|</span>
        <span>Selected: {selectedIds.length}/5</span>
        <span className="text-muted-foreground">|</span>
        <span>Total Buildings: {buildings.length}</span>
      </div>
    </div>
  );
};

export default ProjectComparison;

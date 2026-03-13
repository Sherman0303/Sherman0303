import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  ArrowLeft, Route, CheckCircle, Clock, Zap, 
  TrendingDown, DollarSign, Leaf
} from 'lucide-react';
import { toast } from 'sonner';

const RetrofitRoadmap = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const [roadmapData, setRoadmapData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRoadmap();
  }, [buildingId]);

  const fetchRoadmap = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}/retrofit-roadmap`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setRoadmapData(response.data);
    } catch (error) {
      toast.error('Failed to load retrofit roadmap');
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

  const phases = roadmapData?.roadmap || [];
  const summary = roadmapData?.summary || {};

  const getPhaseColor = (phase) => {
    const colors = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444'];
    return colors[(phase - 1) % colors.length];
  };

  const getPriorityBadge = (priority) => {
    switch(priority) {
      case 'immediate': return <Badge variant="destructive">Immediate</Badge>;
      case 'high': return <Badge>High Priority</Badge>;
      case 'medium': return <Badge variant="secondary">Medium</Badge>;
      default: return <Badge variant="outline">Future</Badge>;
    }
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
              <Route className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                RETROFIT ROADMAP
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Summary Cards */}
        <div className="grid md:grid-cols-4 gap-4 mb-8">
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary/10 rounded-sm">
                  <DollarSign className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Total Investment</p>
                  <p className="text-xl font-bold font-mono-data">
                    €{summary.total_investment?.toLocaleString()}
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
                  <p className="text-xs text-muted-foreground uppercase">Energy Reduction</p>
                  <p className="text-xl font-bold font-mono-data text-green-500">
                    {summary.total_energy_reduction_percent}%
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-yellow-500/10 rounded-sm">
                  <Zap className="w-5 h-5 text-yellow-500" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Final Energy</p>
                  <p className="text-xl font-bold font-mono-data">
                    {summary.estimated_final_energy_kwh?.toLocaleString()} kWh
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary/10 rounded-sm">
                  <CheckCircle className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-xs text-muted-foreground uppercase">Start With</p>
                  <p className="text-lg font-semibold">{summary.recommended_start}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Phase Timeline */}
        <div className="space-y-6">
          {phases.map((phase, index) => (
            <Card 
              key={index} 
              className="bg-card border-border overflow-hidden"
              style={{ borderLeftColor: getPhaseColor(phase.phase), borderLeftWidth: '4px' }}
            >
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div 
                      className="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold"
                      style={{ backgroundColor: getPhaseColor(phase.phase) }}
                    >
                      {phase.phase}
                    </div>
                    <div>
                      <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                        {phase.name}
                      </CardTitle>
                      <CardDescription className="flex items-center gap-2">
                        <Clock className="w-3 h-3" />
                        {phase.duration}
                      </CardDescription>
                    </div>
                  </div>
                  {getPriorityBadge(phase.priority)}
                </div>
              </CardHeader>
              <CardContent className="pt-4">
                <div className="grid md:grid-cols-2 gap-6">
                  {/* Measures */}
                  <div>
                    <h4 className="text-sm font-semibold uppercase text-muted-foreground mb-3">Measures</h4>
                    <div className="space-y-2">
                      {phase.measures.map((measure, i) => (
                        <div key={i} className="flex items-center justify-between p-2 bg-secondary/30 rounded-sm">
                          <span className="text-sm">{measure.name}</span>
                          <span className="font-mono-data text-sm">€{measure.cost.toLocaleString()}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Results */}
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-secondary/30 rounded-sm text-center">
                        <p className="text-xs text-muted-foreground uppercase">Phase Cost</p>
                        <p className="font-mono-data text-lg font-bold">€{phase.total_cost.toLocaleString()}</p>
                      </div>
                      <div className="p-3 bg-green-500/10 rounded-sm text-center">
                        <p className="text-xs text-muted-foreground uppercase">Energy Saving</p>
                        <p className="font-mono-data text-lg font-bold text-green-500">{phase.energy_saving_percent}%</p>
                      </div>
                    </div>
                    
                    <div className="p-3 bg-secondary/30 rounded-sm">
                      <div className="flex justify-between items-center mb-2">
                        <span className="text-xs text-muted-foreground uppercase">Cumulative Progress</span>
                        <span className="font-mono-data text-sm">{phase.cumulative_savings_percent}%</span>
                      </div>
                      <Progress value={Math.min(100, phase.cumulative_savings_percent)} className="h-2" />
                    </div>
                    
                    <div className="flex items-center gap-2 text-sm">
                      <Leaf className="w-4 h-4 text-green-500" />
                      <span>CO₂ Reduction: </span>
                      <span className="font-mono-data text-green-500">{phase.co2_reduction_kg.toLocaleString()} kg/year</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Budget Guidance */}
        {roadmapData?.budget_guidance && (
          <Card className="bg-primary/5 border-primary/20 mt-6">
            <CardContent className="p-4">
              <p className="text-sm">{roadmapData.budget_guidance}</p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● ROADMAP PLANNER</span>
        <span className="text-muted-foreground">|</span>
        <span>Phases: {phases.length}</span>
        <span className="text-muted-foreground">|</span>
        <span>Total: €{summary.total_investment?.toLocaleString()}</span>
      </div>
    </div>
  );
};

export default RetrofitRoadmap;

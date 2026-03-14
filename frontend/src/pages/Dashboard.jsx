import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { 
  Building2, Plus, BarChart3, Thermometer, FileText, 
  LogOut, Settings, ChevronRight, Trash2, Activity, GitCompare, Database,
  Camera, Target, Map, Calculator, ShoppingBag, Box, Leaf, Globe, Wind,
  ClipboardList, FileOutput, Layers, Shield, Wrench
} from 'lucide-react';
import { toast } from 'sonner';

const Dashboard = () => {
  const { user, token, logout } = useAuth();
  const navigate = useNavigate();
  const [buildings, setBuildings] = useState([]);
  const [loading, setLoading] = useState(true);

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
      console.error('Error fetching buildings:', error);
    }
    setLoading(false);
  };

  const handleDelete = async (buildingId, e) => {
    e.preventDefault();
    e.stopPropagation();
    if (!window.confirm('Delete this building project?')) return;
    
    try {
      await axios.delete(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success('Building deleted');
      fetchBuildings();
    } catch (error) {
      toast.error('Failed to delete building');
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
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

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-2">
            <Building2 className="w-6 h-6 text-primary" />
            <span 
              className="font-semibold text-lg tracking-tight"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              RETROFITIQ
            </span>
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground hidden sm:block">
              {user?.name || user?.email}
            </span>
            <Button variant="ghost" size="sm" onClick={handleLogout} data-testid="logout-btn">
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
          <div>
            <h1 
              className="text-3xl font-bold uppercase tracking-wide"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              Dashboard
            </h1>
            <p className="text-muted-foreground">Manage your building analysis projects</p>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/compare">
              <Button variant="outline" size="sm" className="gap-2" data-testid="compare-btn">
                <GitCompare className="w-4 h-4" />
                Compare
              </Button>
            </Link>
            <Link to="/materials">
              <Button variant="outline" size="sm" className="gap-2" data-testid="materials-btn">
                <Database className="w-4 h-4" />
                Materials
              </Button>
            </Link>
            <Link to="/building/new">
              <Button className="gap-2" data-testid="new-building-btn">
                <Plus className="w-4 h-4" />
                New Building
              </Button>
            </Link>
          </div>
        </div>

        {/* Stats Overview */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary/10 rounded-sm">
                  <Building2 className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-2xl font-bold font-mono-data">{buildings.length}</p>
                  <p className="text-xs text-muted-foreground uppercase">Buildings</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-green-500/10 rounded-sm">
                  <Activity className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <p className="text-2xl font-bold font-mono-data">
                    {buildings.filter(b => b.analysis_results).length}
                  </p>
                  <p className="text-xs text-muted-foreground uppercase">Analyzed</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-yellow-500/10 rounded-sm">
                  <Thermometer className="w-5 h-5 text-yellow-500" />
                </div>
                <div>
                  <p className="text-2xl font-bold font-mono-data">
                    {buildings.filter(b => b.retrofit_analysis?.length > 0).length}
                  </p>
                  <p className="text-xs text-muted-foreground uppercase">Retrofit Ready</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-blue-500/10 rounded-sm">
                  <FileText className="w-5 h-5 text-blue-500" />
                </div>
                <div>
                  <p className="text-2xl font-bold font-mono-data">
                    {buildings.reduce((acc, b) => acc + (b.analysis_results ? 1 : 0), 0)}
                  </p>
                  <p className="text-xs text-muted-foreground uppercase">Reports</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Quick Tools Section - All tools in a single auto-filling grid */}
        <div className="mb-8">
          <h2 className="text-lg font-semibold mb-4" style={{ fontFamily: 'Barlow Condensed' }}>ANALYSIS TOOLS</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {/* Core Analysis Tools */}
            <Link to="/quick-diagnostic" data-testid="quick-diagnostic-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-amber-500/10 rounded-sm">
                        <Activity className="w-5 h-5 text-amber-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Quick Diagnostic</p>
                        <p className="text-xs text-muted-foreground">Instant building assessment</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/wall-assembly" data-testid="wall-assembly-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-blue-500/10 rounded-sm">
                        <Building2 className="w-5 h-5 text-blue-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Wall Assembly Builder</p>
                        <p className="text-xs text-muted-foreground">Layer-by-layer U-value calc</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/thermal-bridge-analysis" data-testid="thermal-bridge-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-red-500/10 rounded-sm">
                        <Layers className="w-5 h-5 text-red-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Thermal Bridge Analysis</p>
                        <p className="text-xs text-muted-foreground">Psi-value junction analysis</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/risk-assessment" data-testid="risk-assessment-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-orange-500/10 rounded-sm">
                        <Shield className="w-5 h-5 text-orange-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Risk Assessment</p>
                        <p className="text-xs text-muted-foreground">Building failure prediction</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/scenario-comparison" data-testid="scenario-comparison-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-purple-500/10 rounded-sm">
                        <GitCompare className="w-5 h-5 text-purple-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Scenario Comparison</p>
                        <p className="text-xs text-muted-foreground">Compare retrofit strategies</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/retrofit-work-plan" data-testid="work-plan-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-teal-500/10 rounded-sm">
                        <Wrench className="w-5 h-5 text-teal-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Retrofit Work Plan</p>
                        <p className="text-xs text-muted-foreground">Contractor implementation guide</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/construction-details" data-testid="construction-details-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-emerald-500/10 rounded-sm">
                        <Settings className="w-5 h-5 text-emerald-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Construction Details</p>
                        <p className="text-xs text-muted-foreground">Thermal bridge solutions</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/on-site-survey" data-testid="on-site-survey-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-orange-500/10 rounded-sm">
                        <ClipboardList className="w-5 h-5 text-orange-500" />
                      </div>
                      <div>
                        <p className="font-semibold">On-Site Survey</p>
                        <p className="text-xs text-muted-foreground">Mobile inspection tool</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/client-report" data-testid="client-report-link">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-indigo-500/10 rounded-sm">
                        <FileOutput className="w-5 h-5 text-indigo-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Client Report</p>
                        <p className="text-xs text-muted-foreground">Professional PDF reports</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/grants">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-purple-500/10 rounded-sm">
                        <FileText className="w-5 h-5 text-purple-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Grant Checker</p>
                        <p className="text-xs text-muted-foreground">Find available funding</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/comfort">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-rose-500/10 rounded-sm">
                        <Activity className="w-5 h-5 text-rose-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Comfort Simulator</p>
                        <p className="text-xs text-muted-foreground">Health & comfort impact</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/moisture">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-cyan-500/10 rounded-sm">
                        <Settings className="w-5 h-5 text-cyan-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Moisture Simulation</p>
                        <p className="text-xs text-muted-foreground">Condensation analysis</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/thermal-analysis">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-red-500/10 rounded-sm">
                        <Camera className="w-5 h-5 text-red-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Thermal Analysis</p>
                        <p className="text-xs text-muted-foreground">Thermal image defect detection</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/calibration">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-indigo-500/10 rounded-sm">
                        <Target className="w-5 h-5 text-indigo-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Calibration Engine</p>
                        <p className="text-xs text-muted-foreground">Real measurement calibration</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/retrofit-roadmap">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-teal-500/10 rounded-sm">
                        <Map className="w-5 h-5 text-teal-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Retrofit Roadmap</p>
                        <p className="text-xs text-muted-foreground">Phased upgrade planning</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/cost-intelligence">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-emerald-500/10 rounded-sm">
                        <Calculator className="w-5 h-5 text-emerald-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Cost Intelligence</p>
                        <p className="text-xs text-muted-foreground">Retrofit cost estimates</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/solutions">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-violet-500/10 rounded-sm">
                        <ShoppingBag className="w-5 h-5 text-violet-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Solutions Marketplace</p>
                        <p className="text-xs text-muted-foreground">Professional products</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/digital-twin">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-blue-500/10 rounded-sm">
                        <Box className="w-5 h-5 text-blue-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Digital Twin</p>
                        <p className="text-xs text-muted-foreground">Building simulation</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/optimizer">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-orange-500/10 rounded-sm">
                        <Settings className="w-5 h-5 text-orange-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Retrofit Optimizer</p>
                        <p className="text-xs text-muted-foreground">Find optimal strategy</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/embodied-carbon">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-green-500/10 rounded-sm">
                        <Leaf className="w-5 h-5 text-green-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Embodied Carbon</p>
                        <p className="text-xs text-muted-foreground">Material carbon analysis</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/global-location">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-sky-500/10 rounded-sm">
                        <Globe className="w-5 h-5 text-sky-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Global Location</p>
                        <p className="text-xs text-muted-foreground">Worldwide climate data</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
            <Link to="/ventilation">
              <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group h-full">
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-cyan-500/10 rounded-sm">
                        <Wind className="w-5 h-5 text-cyan-500" />
                      </div>
                      <div>
                        <p className="font-semibold">Ventilation Advisor</p>
                        <p className="text-xs text-muted-foreground">Airtightness & MVHR</p>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                </CardContent>
              </Card>
            </Link>
          </div>
        </div>

        {/* Buildings List */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          </div>
        ) : buildings.length === 0 ? (
          <Card className="bg-card border-border border-dashed">
            <CardContent className="py-12 text-center">
              <Building2 className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 
                className="text-lg font-semibold mb-2 uppercase"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                No Buildings Yet
              </h3>
              <p className="text-muted-foreground mb-4">
                Create your first building analysis project
              </p>
              <Link to="/building/new">
                <Button className="gap-2" data-testid="empty-new-building-btn">
                  <Plus className="w-4 h-4" />
                  Add Building
                </Button>
              </Link>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4">
            {buildings.map((building) => (
              <Link 
                key={building.building_id} 
                to={`/building/${building.building_id}/analysis`}
                data-testid={`building-card-${building.building_id}`}
              >
                <Card className="bg-card border-border card-hover cursor-pointer">
                  <CardContent className="p-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4 flex-1">
                        <div className="p-3 bg-primary/10 rounded-sm">
                          <Building2 className="w-6 h-6 text-primary" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 
                            className="font-semibold text-lg truncate"
                            style={{ fontFamily: 'Barlow Condensed' }}
                          >
                            {building.input_data?.name || 'Unnamed Building'}
                          </h3>
                          <p className="text-sm text-muted-foreground">
                            {building.input_data?.city}, {building.input_data?.country} • 
                            <span className="font-mono-data ml-1">
                              {building.input_data?.total_floor_area_m2} m²
                            </span>
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-6">
                        {building.analysis_results && (
                          <>
                            <div className="text-center hidden md:block">
                              <p className={`text-2xl font-bold font-mono-data ${getScoreColor(building.analysis_results.building_health_score?.overall)}`}>
                                {Math.round(building.analysis_results.building_health_score?.overall || 0)}
                              </p>
                              <p className="text-xs text-muted-foreground uppercase">Health Score</p>
                            </div>
                            <div className="text-center hidden md:block">
                              <div className={`text-xl font-bold font-mono-data px-2 py-1 rounded-sm ${getEpcColor(building.analysis_results.epc_rating)}`}>
                                {building.analysis_results.epc_rating}
                              </div>
                              <p className="text-xs text-muted-foreground uppercase mt-1">EPC</p>
                            </div>
                            <div className="text-center hidden lg:block">
                              <p className="text-lg font-mono-data">
                                {Math.round(building.analysis_results.energy?.annual_demand_kwh || 0)}
                              </p>
                              <p className="text-xs text-muted-foreground uppercase">kWh/year</p>
                            </div>
                          </>
                        )}
                        
                        <Button 
                          variant="ghost" 
                          size="icon"
                          onClick={(e) => handleDelete(building.building_id, e)}
                          data-testid={`delete-building-${building.building_id}`}
                        >
                          <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                        </Button>
                        <ChevronRight className="w-5 h-5 text-muted-foreground" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-green-500">● CONNECTED</span>
        <span className="text-muted-foreground">|</span>
        <span>User: {user?.email}</span>
        <span className="text-muted-foreground">|</span>
        <span>Projects: {buildings.length}</span>
      </div>
    </div>
  );
};

export default Dashboard;

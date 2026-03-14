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
  ClipboardList, FileOutput, Layers, Shield, Wrench, Play, Check, Lock,
  ChevronDown, MoreHorizontal, Droplets, Heart, Zap, ArrowRight
} from 'lucide-react';
import { toast } from 'sonner';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

// Workflow Step Component
const WorkflowStep = ({ step, index, isActive, isCompleted, totalSteps }) => {
  const getStepIcon = () => {
    if (isCompleted) return <Check className="w-4 h-4" />;
    if (isActive) return <span className="text-sm font-bold">{index + 1}</span>;
    return <Lock className="w-3 h-3" />;
  };

  return (
    <div className="flex items-center">
      <div className="flex flex-col items-center">
        <div 
          className={`w-8 h-8 rounded-full flex items-center justify-center transition-all ${
            isCompleted 
              ? 'bg-green-500 text-white' 
              : isActive 
                ? 'bg-primary text-primary-foreground ring-2 ring-primary/30' 
                : 'bg-muted text-muted-foreground'
          }`}
        >
          {getStepIcon()}
        </div>
        <span className={`text-xs mt-1 text-center max-w-[80px] ${
          isActive ? 'text-primary font-medium' : 'text-muted-foreground'
        }`}>
          {step.label}
        </span>
      </div>
      {index < totalSteps - 1 && (
        <div className={`w-12 lg:w-20 h-0.5 mx-1 ${
          isCompleted ? 'bg-green-500' : 'bg-muted'
        }`} />
      )}
    </div>
  );
};

// Workflow Progress Bar
const WorkflowProgressBar = ({ currentStep = 0, buildingId }) => {
  const steps = [
    { id: 'building', label: 'Building Input', path: '/building/new' },
    { id: 'thermal-bridge', label: 'Thermal Bridges', path: `/thermal-bridge-analysis${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'risk', label: 'Risk Assessment', path: `/risk-assessment${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'scenarios', label: 'Scenarios', path: `/scenario-comparison${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'work-plan', label: 'Work Plan', path: `/retrofit-work-plan${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'report', label: 'Client Report', path: `/client-report${buildingId ? `?buildingId=${buildingId}` : ''}` },
  ];

  return (
    <div className="bg-card border border-border rounded-lg p-4 mb-6">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
          Retrofit Workflow
        </h3>
        <span className="text-xs text-muted-foreground">
          Step {currentStep + 1} of {steps.length}
        </span>
      </div>
      <div className="flex items-start justify-between overflow-x-auto pb-2">
        {steps.map((step, index) => (
          <WorkflowStep
            key={step.id}
            step={step}
            index={index}
            isActive={index === currentStep}
            isCompleted={index < currentStep}
            totalSteps={steps.length}
          />
        ))}
      </div>
    </div>
  );
};

// Tool Card Component
const ToolCard = ({ to, icon: Icon, iconColor, title, description, testId }) => (
  <Link to={to} data-testid={testId}>
    <Card className="bg-card border-border hover:border-primary/50 transition-all cursor-pointer group h-full hover:shadow-md">
      <CardContent className="p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className={`p-2 ${iconColor} rounded-lg`}>
              <Icon className="w-5 h-5" />
            </div>
            <div>
              <p className="font-semibold">{title}</p>
              <p className="text-xs text-muted-foreground">{description}</p>
            </div>
          </div>
          <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
        </div>
      </CardContent>
    </Card>
  </Link>
);

const Dashboard = () => {
  const { user, token, logout } = useAuth();
  const navigate = useNavigate();
  const [buildings, setBuildings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [workflowStep, setWorkflowStep] = useState(0);
  const [activeBuilding, setActiveBuilding] = useState(null);

  useEffect(() => {
    fetchBuildings();
  }, []);

  const fetchBuildings = async () => {
    try {
      const response = await axios.get(`${API}/buildings`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuildings(response.data);
      
      // Determine workflow step based on most recent building
      if (response.data.length > 0) {
        const latest = response.data[0];
        setActiveBuilding(latest);
        if (latest.client_report) setWorkflowStep(6);
        else if (latest.work_plan) setWorkflowStep(5);
        else if (latest.scenarios_compared) setWorkflowStep(4);
        else if (latest.risk_assessment) setWorkflowStep(3);
        else if (latest.thermal_bridge_analysis) setWorkflowStep(2);
        else if (latest.analysis_results) setWorkflowStep(1);
        else setWorkflowStep(0);
      }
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

  const startNewAnalysis = () => {
    navigate('/building/new');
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
            {/* Secondary Tools Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="sm" className="gap-2">
                  <MoreHorizontal className="w-4 h-4" />
                  <span className="hidden sm:inline">More Tools</span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuItem asChild>
                  <Link to="/digital-twin" className="flex items-center gap-2 cursor-pointer">
                    <Box className="w-4 h-4 text-blue-500" />
                    Digital Twin
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/embodied-carbon" className="flex items-center gap-2 cursor-pointer">
                    <Leaf className="w-4 h-4 text-green-500" />
                    Embodied Carbon
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/global-location" className="flex items-center gap-2 cursor-pointer">
                    <Globe className="w-4 h-4 text-sky-500" />
                    Global Location
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/optimizer" className="flex items-center gap-2 cursor-pointer">
                    <Zap className="w-4 h-4 text-orange-500" />
                    Retrofit Optimizer
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/retrofit-roadmap" className="flex items-center gap-2 cursor-pointer">
                    <Map className="w-4 h-4 text-teal-500" />
                    Retrofit Roadmap
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/ventilation" className="flex items-center gap-2 cursor-pointer">
                    <Wind className="w-4 h-4 text-cyan-500" />
                    Ventilation Advisor
                  </Link>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
            
            <Link to="/compare">
              <Button variant="ghost" size="sm" className="gap-2" data-testid="compare-btn">
                <GitCompare className="w-4 h-4" />
                <span className="hidden sm:inline">Compare</span>
              </Button>
            </Link>
            <Link to="/materials">
              <Button variant="ghost" size="sm" className="gap-2" data-testid="materials-btn">
                <Database className="w-4 h-4" />
                <span className="hidden sm:inline">Materials</span>
              </Button>
            </Link>
            <span className="text-sm text-muted-foreground hidden lg:block border-l pl-4 ml-2">
              {user?.name || user?.email}
            </span>
            <Button variant="ghost" size="sm" onClick={handleLogout} data-testid="logout-btn">
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header with Start Analysis CTA */}
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-6">
          <div>
            <h1 
              className="text-3xl font-bold uppercase tracking-wide"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              Retrofit Intelligence Dashboard
            </h1>
            <p className="text-muted-foreground">Complete building retrofit workflow system</p>
          </div>
          <Button 
            onClick={startNewAnalysis}
            size="lg" 
            className="gap-3 px-6 bg-primary hover:bg-primary/90 shadow-lg"
            data-testid="start-analysis-btn"
          >
            <Play className="w-5 h-5" />
            Start New Retrofit Analysis
            <ArrowRight className="w-4 h-4" />
          </Button>
        </div>

        {/* Workflow Progress Bar */}
        <WorkflowProgressBar 
          currentStep={workflowStep} 
          buildingId={activeBuilding?.id}
        />

        {/* Stats Overview */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary/10 rounded-lg">
                  <Building2 className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-2xl font-bold font-mono-data">{buildings.length}</p>
                  <p className="text-xs text-muted-foreground uppercase">Projects</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-green-500/10 rounded-lg">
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
                <div className="p-2 bg-yellow-500/10 rounded-lg">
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
                <div className="p-2 bg-blue-500/10 rounded-lg">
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

        {/* SECTION 1: Core Retrofit Workflow */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-primary rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Core Retrofit Workflow
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Follow these steps for a complete retrofit analysis: Building Data → Thermal Bridges → Risks → Scenarios → Work Plan → Report
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <ToolCard
              to="/quick-diagnostic"
              icon={Activity}
              iconColor="bg-amber-500/10 text-amber-500"
              title="Quick Diagnostic"
              description="Instant building assessment"
              testId="quick-diagnostic-link"
            />
            <ToolCard
              to="/thermal-bridge-analysis"
              icon={Layers}
              iconColor="bg-red-500/10 text-red-500"
              title="Thermal Bridge Analysis"
              description="Junction psi-value analysis"
              testId="thermal-bridge-link"
            />
            <ToolCard
              to="/risk-assessment"
              icon={Shield}
              iconColor="bg-orange-500/10 text-orange-500"
              title="Risk Assessment"
              description="Building failure prediction"
              testId="risk-assessment-link"
            />
            <ToolCard
              to="/scenario-comparison"
              icon={GitCompare}
              iconColor="bg-purple-500/10 text-purple-500"
              title="Scenario Comparison"
              description="Compare retrofit strategies"
              testId="scenario-comparison-link"
            />
            <ToolCard
              to="/retrofit-work-plan"
              icon={Wrench}
              iconColor="bg-teal-500/10 text-teal-500"
              title="Retrofit Work Plan"
              description="Contractor implementation guide"
              testId="work-plan-link"
            />
            <ToolCard
              to="/client-report"
              icon={FileOutput}
              iconColor="bg-indigo-500/10 text-indigo-500"
              title="Client Report"
              description="Professional PDF reports"
              testId="client-report-link"
            />
          </div>
        </div>

        {/* SECTION 2: Advanced Analysis */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-blue-500 rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Advanced Analysis
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Detailed technical analysis tools for in-depth building assessments
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <ToolCard
              to="/wall-assembly"
              icon={Building2}
              iconColor="bg-blue-500/10 text-blue-500"
              title="Wall Assembly"
              description="Layer-by-layer U-value"
              testId="wall-assembly-link"
            />
            <ToolCard
              to="/moisture"
              icon={Droplets}
              iconColor="bg-cyan-500/10 text-cyan-500"
              title="Moisture Simulation"
              description="Condensation analysis"
              testId="moisture-link"
            />
            <ToolCard
              to="/comfort"
              icon={Heart}
              iconColor="bg-rose-500/10 text-rose-500"
              title="Comfort Simulator"
              description="Health & comfort impact"
              testId="comfort-link"
            />
            <ToolCard
              to="/cost-intelligence"
              icon={Calculator}
              iconColor="bg-emerald-500/10 text-emerald-500"
              title="Cost Intelligence"
              description="Retrofit cost estimates"
              testId="cost-intelligence-link"
            />
            <ToolCard
              to="/construction-details"
              icon={Settings}
              iconColor="bg-slate-500/10 text-slate-500"
              title="Construction Details"
              description="Thermal bridge solutions"
              testId="construction-details-link"
            />
          </div>
        </div>

        {/* SECTION 3: Field Inspection Tools */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-orange-500 rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Field Inspection Tools
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            On-site diagnostic and survey tools for building inspections
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <ToolCard
              to="/on-site-survey"
              icon={ClipboardList}
              iconColor="bg-orange-500/10 text-orange-500"
              title="On-Site Survey"
              description="Mobile inspection tool"
              testId="on-site-survey-link"
            />
            <ToolCard
              to="/thermal-analysis"
              icon={Camera}
              iconColor="bg-red-500/10 text-red-500"
              title="Thermal Analysis"
              description="FLIR image analysis"
              testId="thermal-analysis-link"
            />
            <ToolCard
              to="/calibration"
              icon={Target}
              iconColor="bg-indigo-500/10 text-indigo-500"
              title="Calibration Engine"
              description="Real measurement calibration"
              testId="calibration-link"
            />
          </div>
        </div>

        {/* SECTION 4: Funding & Marketplace */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-green-500 rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Funding & Marketplace
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Find funding opportunities and professional retrofit products
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-2xl">
            <ToolCard
              to="/grants"
              icon={FileText}
              iconColor="bg-green-500/10 text-green-500"
              title="Grant Checker"
              description="Find available funding"
              testId="grants-link"
            />
            <ToolCard
              to="/solutions"
              icon={ShoppingBag}
              iconColor="bg-violet-500/10 text-violet-500"
              title="Solutions Marketplace"
              description="Professional products"
              testId="solutions-link"
            />
          </div>
        </div>

        {/* Buildings List */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="w-1 h-6 bg-muted-foreground rounded-full"></div>
              <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
                Recent Projects
              </h2>
            </div>
            <Link to="/building/new">
              <Button variant="outline" size="sm" className="gap-2">
                <Plus className="w-4 h-4" />
                New Building
              </Button>
            </Link>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {[1, 2, 3].map((i) => (
                <Card key={i} className="bg-card border-border animate-pulse">
                  <CardContent className="p-5">
                    <div className="h-4 bg-muted rounded w-3/4 mb-3"></div>
                    <div className="h-3 bg-muted rounded w-1/2 mb-2"></div>
                    <div className="h-3 bg-muted rounded w-2/3"></div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : buildings.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {buildings.slice(0, 6).map((building) => (
                <Link key={building.id} to={`/building/${building.id}`} data-testid={`building-card-${building.id}`}>
                  <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group">
                    <CardContent className="p-5">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <h3 className="font-semibold group-hover:text-primary transition-colors truncate">
                              {building.name || 'Unnamed Building'}
                            </h3>
                            {building.analysis_results?.epc_rating && (
                              <span className={`text-xs px-1.5 py-0.5 rounded text-white ${getEpcColor(building.analysis_results.epc_rating)}`}>
                                {building.analysis_results.epc_rating}
                              </span>
                            )}
                          </div>
                          <p className="text-sm text-muted-foreground truncate">
                            {building.address || building.building_type || 'No address'}
                          </p>
                          {building.analysis_results && (
                            <div className="mt-3 flex items-center gap-4 text-xs">
                              <span className="text-muted-foreground">
                                Score: <span className={`font-medium ${getScoreColor(building.analysis_results.overall_score)}`}>
                                  {building.analysis_results.overall_score}
                                </span>
                              </span>
                              <span className="text-muted-foreground">
                                U-value: <span className="font-mono-data">{building.analysis_results.average_u_value?.toFixed(2)}</span>
                              </span>
                            </div>
                          )}
                        </div>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="opacity-0 group-hover:opacity-100 transition-opacity"
                          onClick={(e) => handleDelete(building.id, e)}
                        >
                          <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                </Link>
              ))}
            </div>
          ) : (
            <Card className="bg-card border-border border-dashed">
              <CardContent className="p-8 text-center">
                <Building2 className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                <h3 className="font-semibold mb-2">No Buildings Yet</h3>
                <p className="text-sm text-muted-foreground mb-4">
                  Start your first retrofit analysis by adding a building
                </p>
                <Button onClick={startNewAnalysis} className="gap-2">
                  <Plus className="w-4 h-4" />
                  Add Your First Building
                </Button>
              </CardContent>
            </Card>
          )}

          {buildings.length > 6 && (
            <div className="text-center mt-4">
              <Link to="/projects">
                <Button variant="outline" className="gap-2">
                  View All Projects
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </Link>
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <Card className="bg-gradient-to-r from-primary/5 to-primary/10 border-primary/20">
          <CardContent className="p-6">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div>
                <h3 className="font-semibold text-lg mb-1">Ready to start a new retrofit project?</h3>
                <p className="text-sm text-muted-foreground">
                  Our guided workflow will help you analyze, plan, and generate professional reports
                </p>
              </div>
              <Button onClick={startNewAnalysis} size="lg" className="gap-2 whitespace-nowrap">
                <Play className="w-4 h-4" />
                Start Analysis
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;

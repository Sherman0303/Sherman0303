import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { 
  Building2, Plus, BarChart3, Thermometer, FileText, 
  LogOut, Settings, ChevronRight, Trash2, Activity, GitCompare, Database,
  Camera, Target, Map, Calculator, ShoppingBag, Box, Leaf, Globe, Wind,
  ClipboardList, FileOutput, Layers, Shield, Wrench, Play, Check, Lock,
  MoreHorizontal, Droplets, Heart, Zap, ArrowRight, TrendingUp, AlertTriangle,
  Clock, DollarSign, Sparkles, Package, Award, ListOrdered
} from 'lucide-react';
import { toast } from 'sonner';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

// Workflow Step Component - Now clickable when unlocked
const WorkflowStep = ({ step, index, isActive, isCompleted, isUnlocked, totalSteps, onClick }) => {
  const getStepIcon = () => {
    if (isCompleted) return <Check className="w-4 h-4" />;
    if (isActive || isUnlocked) return <span className="text-sm font-bold">{index + 1}</span>;
    return <Lock className="w-3 h-3" />;
  };

  const canClick = isCompleted || isActive || isUnlocked;

  return (
    <div className="flex items-center">
      <div 
        className={`flex flex-col items-center ${canClick ? 'cursor-pointer' : 'cursor-not-allowed'}`}
        onClick={() => canClick && onClick && onClick(step.path)}
      >
        <div 
          className={`w-8 h-8 rounded-full flex items-center justify-center transition-all ${
            isCompleted 
              ? 'bg-green-500 text-white' 
              : isActive 
                ? 'bg-primary text-primary-foreground ring-2 ring-primary/30' 
                : isUnlocked
                  ? 'bg-primary/20 text-primary border-2 border-primary/50'
                  : 'bg-muted text-muted-foreground'
          } ${canClick ? 'hover:scale-110' : ''}`}
        >
          {getStepIcon()}
        </div>
        <span className={`text-xs mt-1 text-center max-w-[80px] ${
          isActive ? 'text-primary font-medium' : isCompleted ? 'text-green-600' : isUnlocked ? 'text-primary/80' : 'text-muted-foreground'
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

// Enhanced Workflow Progress Bar
const WorkflowProgressBar = ({ currentStep = 0, completedSteps = 0, buildingId, onNavigate }) => {
  const steps = [
    { id: 'building', label: 'Building Input', path: buildingId ? `/building/${buildingId}` : '/building/new' },
    { id: 'thermal-bridge', label: 'Thermal Bridges', path: `/thermal-bridge-analysis${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'risk', label: 'Risk Assessment', path: `/risk-assessment${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'scenarios', label: 'Scenarios', path: `/scenario-comparison${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'work-plan', label: 'Work Plan', path: `/retrofit-work-plan${buildingId ? `?buildingId=${buildingId}` : ''}` },
    { id: 'report', label: 'Client Report', path: `/client-report${buildingId ? `?buildingId=${buildingId}` : ''}` },
  ];

  const progressPercent = Math.round((completedSteps / steps.length) * 100);

  return (
    <div className="bg-card border border-border rounded-lg p-4 mb-6">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-3">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
            Retrofit Workflow
          </h3>
          <div className="flex items-center gap-2 bg-primary/10 px-3 py-1 rounded-full">
            <TrendingUp className="w-3 h-3 text-primary" />
            <span className="text-xs font-medium text-primary">
              {completedSteps} / {steps.length} steps completed
            </span>
          </div>
        </div>
        <span className="text-xs text-muted-foreground">
          {progressPercent}% complete
        </span>
      </div>
      
      {/* Progress Bar */}
      <div className="mb-4">
        <Progress value={progressPercent} className="h-2" />
      </div>
      
      <div className="flex items-start justify-between overflow-x-auto pb-2">
        {steps.map((step, index) => (
          <WorkflowStep
            key={step.id}
            step={step}
            index={index}
            isActive={index === currentStep}
            isCompleted={index < completedSteps}
            isUnlocked={index <= completedSteps}
            totalSteps={steps.length}
            onClick={onNavigate}
          />
        ))}
      </div>
    </div>
  );
};

// Building Performance Score Component
const BuildingPerformanceScore = ({ score, trend }) => {
  const getScoreColor = (s) => {
    if (s >= 70) return 'text-green-500';
    if (s >= 50) return 'text-yellow-500';
    if (s >= 30) return 'text-orange-500';
    return 'text-red-500';
  };

  const getScoreBg = (s) => {
    if (s >= 70) return 'from-green-500/20 to-green-500/5';
    if (s >= 50) return 'from-yellow-500/20 to-yellow-500/5';
    if (s >= 30) return 'from-orange-500/20 to-orange-500/5';
    return 'from-red-500/20 to-red-500/5';
  };

  return (
    <Card className={`bg-gradient-to-br ${getScoreBg(score)} border-none`}>
      <CardContent className="p-4">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-muted-foreground uppercase tracking-wide mb-1">Building Performance</p>
            <div className="flex items-baseline gap-2">
              <span className={`text-4xl font-bold ${getScoreColor(score)}`}>{score}</span>
              <span className="text-lg text-muted-foreground">/ 100</span>
            </div>
            {trend && (
              <p className="text-xs text-muted-foreground mt-1 flex items-center gap-1">
                <TrendingUp className="w-3 h-3 text-green-500" />
                +{trend} since last analysis
              </p>
            )}
          </div>
          <div className="relative w-16 h-16">
            <svg className="w-full h-full -rotate-90">
              <circle cx="32" cy="32" r="28" fill="none" stroke="currentColor" strokeWidth="6" className="text-muted/20" />
              <circle 
                cx="32" cy="32" r="28" fill="none" stroke="currentColor" strokeWidth="6" 
                className={getScoreColor(score)}
                strokeDasharray={`${score * 1.76} 176`}
                strokeLinecap="round"
              />
            </svg>
            <Activity className={`w-6 h-6 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 ${getScoreColor(score)}`} />
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Report Insight Preview Component
const ReportInsightPreview = ({ building }) => {
  const insights = building?.analysis_results ? {
    energyReduction: building.analysis_results.potential_savings || 35,
    mainRisk: building.analysis_results.main_risk || 'Thermal bridges at window junctions',
    recommendedStrategy: building.analysis_results.recommended_strategy || 'External wall insulation + MVHR',
    paybackPeriod: building.analysis_results.payback_years || 8
  } : null;

  if (!insights) {
    return (
      <Card className="bg-card border-border border-dashed">
        <CardContent className="p-4 text-center">
          <Sparkles className="w-8 h-8 text-muted-foreground mx-auto mb-2" />
          <p className="text-sm text-muted-foreground">Complete a building analysis to see insights</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="bg-gradient-to-br from-primary/5 to-primary/10 border-primary/20">
      <CardContent className="p-4">
        <div className="flex items-center gap-2 mb-3">
          <Sparkles className="w-4 h-4 text-primary" />
          <h4 className="text-sm font-semibold">Report Insight Preview</h4>
        </div>
        <div className="space-y-3">
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-green-500/10 rounded">
              <TrendingUp className="w-3.5 h-3.5 text-green-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Energy Reduction</p>
              <p className="text-sm font-semibold text-green-600">{insights.energyReduction}% potential savings</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-orange-500/10 rounded">
              <AlertTriangle className="w-3.5 h-3.5 text-orange-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Main Risk</p>
              <p className="text-sm font-medium">{insights.mainRisk}</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-primary/10 rounded">
              <Wrench className="w-3.5 h-3.5 text-primary" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Recommended Strategy</p>
              <p className="text-sm font-medium">{insights.recommendedStrategy}</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-blue-500/10 rounded">
              <Clock className="w-3.5 h-3.5 text-blue-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Payback Period</p>
              <p className="text-sm font-semibold">{insights.paybackPeriod} years</p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Tool Card Component
const ToolCard = ({ to, icon: Icon, iconColor, title, description, testId, emphasized }) => (
  <Link to={to} data-testid={testId}>
    <Card className={`border-border hover:border-primary/50 transition-all cursor-pointer group h-full hover:shadow-md ${
      emphasized ? 'bg-gradient-to-br from-card to-primary/5 border-primary/30' : 'bg-card'
    }`}>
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
  const [completedSteps, setCompletedSteps] = useState(0);
  const [activeBuilding, setActiveBuilding] = useState(null);
  const [performanceScore, setPerformanceScore] = useState(0);

  useEffect(() => {
    fetchBuildings();
  }, []);

  const fetchBuildings = async () => {
    try {
      const response = await axios.get(`${API}/buildings`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuildings(response.data);
      
      if (response.data.length > 0) {
        const latest = response.data[0];
        setActiveBuilding(latest);
        
        // Calculate workflow progress
        let completed = 0;
        let current = 0;
        
        if (latest.analysis_results) { completed = 1; current = 1; }
        if (latest.thermal_bridge_analysis) { completed = 2; current = 2; }
        if (latest.risk_assessment) { completed = 3; current = 3; }
        if (latest.scenarios_compared) { completed = 4; current = 4; }
        if (latest.work_plan) { completed = 5; current = 5; }
        if (latest.client_report) { completed = 6; current = 6; }
        
        setCompletedSteps(completed);
        setWorkflowStep(current);
        setPerformanceScore(latest.analysis_results?.overall_score || 0);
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

  const handleWorkflowNavigate = (path) => {
    navigate(path);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-2">
            <Building2 className="w-6 h-6 text-primary" />
            <span className="font-semibold text-lg tracking-tight" style={{ fontFamily: 'Barlow Condensed' }}>
              RETROFITIQ
            </span>
          </Link>
          <div className="flex items-center gap-4">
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
                    <Box className="w-4 h-4 text-blue-500" /> Digital Twin
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/embodied-carbon" className="flex items-center gap-2 cursor-pointer">
                    <Leaf className="w-4 h-4 text-green-500" /> Embodied Carbon
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/global-location" className="flex items-center gap-2 cursor-pointer">
                    <Globe className="w-4 h-4 text-sky-500" /> Global Location
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/optimizer" className="flex items-center gap-2 cursor-pointer">
                    <Zap className="w-4 h-4 text-orange-500" /> Retrofit Optimizer
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/retrofit-roadmap" className="flex items-center gap-2 cursor-pointer">
                    <Map className="w-4 h-4 text-teal-500" /> Retrofit Roadmap
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild>
                  <Link to="/ventilation" className="flex items-center gap-2 cursor-pointer">
                    <Wind className="w-4 h-4 text-cyan-500" /> Ventilation Advisor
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
            <h1 className="text-3xl font-bold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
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
          completedSteps={completedSteps}
          buildingId={activeBuilding?.id}
          onNavigate={handleWorkflowNavigate}
        />

        {/* Performance Score + Insights Row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-8">
          <BuildingPerformanceScore score={performanceScore} trend={activeBuilding?.score_improvement} />
          <div className="lg:col-span-2">
            <ReportInsightPreview building={activeBuilding} />
          </div>
        </div>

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

        {/* SECTION 1: Core Retrofit Workflow - EMPHASIZED */}
        <div className="mb-8 p-6 bg-gradient-to-r from-primary/5 via-primary/10 to-primary/5 rounded-xl border border-primary/20">
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-6 bg-primary rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Core Retrofit Workflow
            </h2>
            <span className="ml-2 px-2 py-0.5 bg-primary/20 text-primary text-xs font-medium rounded">
              START HERE
            </span>
          </div>
          <p className="text-sm text-muted-foreground mb-4 ml-4">
            Follow these steps for a complete retrofit analysis: Building Data → Thermal Bridges → Risks → Scenarios → Work Plan → Report
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <ToolCard to="/quick-diagnostic" icon={Activity} iconColor="bg-amber-500/10 text-amber-500" 
              title="Quick Diagnostic" description="Instant building assessment" testId="quick-diagnostic-link" emphasized />
            <ToolCard to="/thermal-bridge-analysis" icon={Layers} iconColor="bg-red-500/10 text-red-500" 
              title="Thermal Bridge Analysis" description="Junction psi-value analysis" testId="thermal-bridge-link" emphasized />
            <ToolCard to="/risk-assessment" icon={Shield} iconColor="bg-orange-500/10 text-orange-500" 
              title="Risk Assessment" description="Building failure prediction" testId="risk-assessment-link" emphasized />
            <ToolCard to="/performance-pathways" icon={TrendingUp} iconColor="bg-green-500/10 text-green-500" 
              title="Performance Pathways" description="Standard to EnerPHit targets" testId="performance-pathways-link" emphasized />
            <ToolCard to="/cost-optimisation" icon={Calculator} iconColor="bg-emerald-500/10 text-emerald-500" 
              title="Cost Optimisation" description="Investment & payback analysis" testId="cost-optimisation-link" emphasized />
            <ToolCard to="/scenario-comparison" icon={GitCompare} iconColor="bg-purple-500/10 text-purple-500" 
              title="Scenario Comparison" description="Compare retrofit strategies" testId="scenario-comparison-link" emphasized />
            <ToolCard to="/retrofit-work-plan" icon={Wrench} iconColor="bg-teal-500/10 text-teal-500" 
              title="Retrofit Work Plan" description="Contractor implementation guide" testId="work-plan-link" emphasized />
            <ToolCard to="/client-report" icon={FileOutput} iconColor="bg-indigo-500/10 text-indigo-500" 
              title="Client Report" description="Professional PDF reports" testId="client-report-link" emphasized />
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
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-4">
            <ToolCard to="/wall-assembly" icon={Building2} iconColor="bg-blue-500/10 text-blue-500" 
              title="Wall Assembly" description="Layer-by-layer U-value" testId="wall-assembly-link" />
            <ToolCard to="/glaser-analysis" icon={Droplets} iconColor="bg-cyan-500/10 text-cyan-500" 
              title="Glaser Analysis" description="Condensation risk" testId="glaser-analysis-link" />
            <ToolCard to="/moisture" icon={Droplets} iconColor="bg-teal-500/10 text-teal-500" 
              title="Moisture Simulation" description="Dynamic hygrothermal" testId="moisture-link" />
            <ToolCard to="/comfort" icon={Heart} iconColor="bg-rose-500/10 text-rose-500" 
              title="Comfort Simulator" description="Health & comfort impact" testId="comfort-link" />
            <ToolCard to="/cost-intelligence" icon={Calculator} iconColor="bg-emerald-500/10 text-emerald-500" 
              title="Cost Intelligence" description="Retrofit cost estimates" testId="cost-intelligence-link" />
            <ToolCard to="/construction-details" icon={Settings} iconColor="bg-slate-500/10 text-slate-500" 
              title="Construction Details" description="Thermal bridge solutions" testId="construction-details-link" />
          </div>
        </div>

        {/* SECTION 3: Field Inspection Tools - REORDERED */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-orange-500 rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Field Inspection Tools
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            On-site diagnostic and survey tools: Survey → Analysis → Calibration
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
            <ToolCard to="/on-site-survey" icon={ClipboardList} iconColor="bg-orange-500/10 text-orange-500" 
              title="On-Site Survey" description="Mobile inspection tool" testId="on-site-survey-link" />
            <ToolCard to="/thermal-defect-mapping" icon={Camera} iconColor="bg-red-500/10 text-red-500" 
              title="Thermal Defect Mapping" description="Thermal image analysis" testId="thermal-defect-mapping-link" />
            <ToolCard to="/thermal-analysis" icon={Thermometer} iconColor="bg-pink-500/10 text-pink-500" 
              title="Thermal Analysis" description="FLIR image analysis" testId="thermal-analysis-link" />
            <ToolCard to="/calibration" icon={Target} iconColor="bg-indigo-500/10 text-indigo-500" 
              title="Calibration Engine" description="Real measurement calibration" testId="calibration-link" />
          </div>
        </div>

        {/* SECTION 4: Contractor & Priority Tools */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-1 h-6 bg-purple-500 rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Contractor & Priority Tools
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Generate work packages and prioritize retrofit measures
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-2xl">
            <ToolCard to="/work-package-generator" icon={Package} iconColor="bg-purple-500/10 text-purple-500" 
              title="Work Package Generator" description="Contractor-ready outputs" testId="work-package-link" />
            <ToolCard to="/retrofit-priority" icon={Award} iconColor="bg-yellow-500/10 text-yellow-500" 
              title="Priority Scoring" description="Cost-benefit ranking" testId="priority-scoring-link" />
            <ToolCard to="/retrofit-sequencing" icon={ListOrdered} iconColor="bg-indigo-500/10 text-indigo-500" 
              title="Sequencing Engine" description="Safe work order planning" testId="sequencing-link" />
            <ToolCard to="/retrofit-intelligence" icon={Database} iconColor="bg-cyan-500/10 text-cyan-500" 
              title="Intelligence Database" description="Pattern-based insights" testId="intelligence-link" />
            <ToolCard to="/contractor-estimate" icon={Package} iconColor="bg-orange-500/10 text-orange-500" 
              title="Contractor Estimate" description="Real UK materials & costs" testId="contractor-estimate-link" />
          </div>
        </div>

        {/* SECTION 5: Funding & Marketplace */}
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
            <ToolCard to="/grants" icon={DollarSign} iconColor="bg-green-500/10 text-green-500" 
              title="Grant Checker" description="Find available funding" testId="grants-link" />
            <ToolCard to="/solutions" icon={ShoppingBag} iconColor="bg-violet-500/10 text-violet-500" 
              title="Solutions Marketplace" description="Professional products" testId="solutions-link" />
          </div>
        </div>

        {/* Digital Twin Summary */}
        {buildings.length > 0 && (
          <div className="mb-8">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-1 h-6 bg-indigo-500 rounded-full"></div>
              <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
                Digital Twin Status
              </h2>
            </div>
            <p className="text-sm text-muted-foreground mb-4">
              Calibration quality of your building models
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {buildings.slice(0, 8).map((building) => {
                const inputData = building.input_data || {};
                const calibration = building.calibration || {};
                const hasBlowerDoor = inputData.airtightness_ach50 > 0 || inputData.blower_door_measured;
                const hasThermalImaging = inputData.has_thermal_imaging;
                const hasHeatFlux = inputData.heat_flux_u_value > 0;
                const hasSiteInspection = inputData.has_site_inspection;
                const analysisMode = inputData.analysis_mode || 'estimated';
                
                // Calculate confidence level based on available data
                let confidence = 45;
                let measurementCount = 0;
                if (hasBlowerDoor) { confidence += 20; measurementCount++; }
                if (hasThermalImaging) { confidence += 10; measurementCount++; }
                if (hasHeatFlux) { confidence += 15; measurementCount++; }
                if (hasSiteInspection) { confidence += 5; measurementCount++; }
                confidence = Math.min(confidence, 95);
                
                const isCalibrated = analysisMode === 'measurement_based' || measurementCount > 0;
                const confidenceColor = confidence >= 75 ? 'text-emerald-500' : confidence >= 55 ? 'text-amber-500' : 'text-red-500';
                const statusColor = isCalibrated ? 'bg-emerald-500' : 'bg-amber-500';
                
                return (
                  <Card key={building.building_id} className="bg-card border-border hover:border-primary/30 transition-colors">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex-1 min-w-0">
                          <h4 className="font-medium text-sm truncate">{building.input_data?.name || 'Unnamed'}</h4>
                          <div className="flex items-center gap-2 mt-1">
                            <span className={`w-2 h-2 rounded-full ${statusColor}`}></span>
                            <span className="text-xs text-muted-foreground">
                              {isCalibrated ? 'Calibrated' : 'Estimated'}
                            </span>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className={`text-lg font-bold ${confidenceColor}`}>{confidence}%</div>
                          <div className="text-[10px] text-muted-foreground">confidence</div>
                        </div>
                      </div>
                      
                      {/* Measurement indicators */}
                      <div className="flex items-center gap-1 flex-wrap">
                        <div className={`px-1.5 py-0.5 rounded text-[10px] ${hasBlowerDoor ? 'bg-emerald-500/20 text-emerald-500' : 'bg-muted text-muted-foreground'}`}>
                          Blower Door
                        </div>
                        <div className={`px-1.5 py-0.5 rounded text-[10px] ${hasThermalImaging ? 'bg-emerald-500/20 text-emerald-500' : 'bg-muted text-muted-foreground'}`}>
                          Thermal
                        </div>
                        <div className={`px-1.5 py-0.5 rounded text-[10px] ${hasHeatFlux ? 'bg-emerald-500/20 text-emerald-500' : 'bg-muted text-muted-foreground'}`}>
                          Heat Flux
                        </div>
                        <div className={`px-1.5 py-0.5 rounded text-[10px] ${hasSiteInspection ? 'bg-emerald-500/20 text-emerald-500' : 'bg-muted text-muted-foreground'}`}>
                          Inspected
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </div>
        )}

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
                <Plus className="w-4 h-4" /> New Building
              </Button>
            </Link>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {[1, 2, 3].map((i) => (
                <Card key={i} className="bg-card border-border animate-pulse">
                  <CardContent className="p-5">
                    <div className="h-4 bg-muted rounded w-3/4 mb-3"></div>
                    <div className="h-3 bg-muted rounded w-1/2"></div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : buildings.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {buildings.slice(0, 6).map((building) => (
                <Link key={building.building_id} to={`/building/${building.building_id}`} data-testid={`building-card-${building.building_id}`}>
                  <Card className="bg-card border-border hover:border-primary/50 transition-colors cursor-pointer group">
                    <CardContent className="p-5">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <h3 className="font-semibold group-hover:text-primary transition-colors truncate">
                              {building.input_data?.name || 'Unnamed Building'}
                            </h3>
                            {building.analysis_results?.epc_rating && (
                              <span className={`text-xs px-1.5 py-0.5 rounded text-white ${getEpcColor(building.analysis_results.epc_rating)}`}>
                                {building.analysis_results.epc_rating}
                              </span>
                            )}
                          </div>
                          <p className="text-sm text-muted-foreground truncate">
                            {building.input_data?.address || building.input_data?.building_type || 'No address'}
                          </p>
                          {building.analysis_results && (
                            <div className="mt-3 flex items-center gap-4 text-xs">
                              <span className="text-muted-foreground">
                                Score: <span className={`font-medium ${getScoreColor(building.analysis_results.building_health_score?.overall)}`}>
                                  {building.analysis_results.building_health_score?.overall?.toFixed(0)}
                                </span>
                              </span>
                              <span className="text-muted-foreground">
                                U-value: <span className="font-mono-data">{building.analysis_results.u_values?.wall?.toFixed(2)}</span>
                              </span>
                            </div>
                          )}
                        </div>
                        <Button variant="ghost" size="icon" className="opacity-0 group-hover:opacity-100 transition-opacity"
                          onClick={(e) => handleDelete(building.building_id, e)}>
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
                  <Plus className="w-4 h-4" /> Add Your First Building
                </Button>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

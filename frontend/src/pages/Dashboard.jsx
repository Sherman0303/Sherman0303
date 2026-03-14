import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Input } from '@/components/ui/input';
import { 
  Building2, Plus, BarChart3, Thermometer, FileText, 
  LogOut, ChevronRight, Trash2, Activity, GitCompare,
  Layers, Shield, Wrench, Play, Check, Lock,
  MoreVertical, TrendingUp, AlertTriangle,
  Clock, ArrowRight, FileOutput, Pencil, X
} from 'lucide-react';
import { toast } from 'sonner';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
} from "@/components/ui/dropdown-menu";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog";

// Workflow Step Component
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
const BuildingPerformanceScore = ({ building }) => {
  // Calculate score dynamically from building data
  const score = building?.analysis_results?.building_health_score?.overall || 0;
  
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
              <span className={`text-4xl font-bold ${getScoreColor(score)}`}>{Math.round(score)}</span>
              <span className="text-lg text-muted-foreground">/ 100</span>
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {score >= 70 ? 'Good condition' : score >= 50 ? 'Needs improvement' : score >= 30 ? 'Poor condition' : 'Critical - urgent action needed'}
            </p>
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

// DYNAMIC Report Insight Preview Component - Values calculated from real building data
const ReportInsightPreview = ({ building }) => {
  if (!building?.analysis_results) {
    return (
      <Card className="bg-card border-border border-dashed">
        <CardContent className="p-4 text-center">
          <BarChart3 className="w-8 h-8 text-muted-foreground mx-auto mb-2" />
          <p className="text-sm text-muted-foreground">Complete a building analysis to see insights</p>
        </CardContent>
      </Card>
    );
  }

  const analysis = building.analysis_results;
  const inputData = building.input_data || {};
  
  // Calculate energy reduction potential dynamically
  const currentEnergyIntensity = analysis.energy?.energy_intensity_kwh_m2 || 200;
  const targetEnergyIntensity = 50; // EnerPHit target
  const energyReductionPercent = Math.round(((currentEnergyIntensity - targetEnergyIntensity) / currentEnergyIntensity) * 100);
  
  // Determine main risk from condensation analysis
  let mainRisk = 'Unknown risk';
  if (analysis.condensation) {
    const condensationRisk = analysis.condensation.condensation_risk;
    const mouldRisk = analysis.condensation.mould_risk;
    if (condensationRisk === 'high' || mouldRisk === 'high') {
      mainRisk = `High ${mouldRisk === 'high' ? 'mould' : 'condensation'} risk (margin: ${analysis.condensation.margin_degrees?.toFixed(1)}°C)`;
    } else if (condensationRisk === 'medium' || mouldRisk === 'medium') {
      mainRisk = 'Moderate moisture risk at thermal bridges';
    } else {
      mainRisk = 'Low moisture risk';
    }
  }
  
  // Calculate recommended strategy based on U-values
  let recommendedStrategy = 'Fabric-first approach';
  const wallUValue = analysis.u_values?.wall || 1.5;
  const windowUValue = analysis.u_values?.window_avg || 2.8;
  const ach50 = inputData.airtightness_ach50 || 10;
  
  if (wallUValue > 1.0) {
    recommendedStrategy = 'External wall insulation + ';
  } else if (wallUValue > 0.5) {
    recommendedStrategy = 'Cavity fill insulation + ';
  } else {
    recommendedStrategy = 'Minor fabric upgrades + ';
  }
  
  if (windowUValue > 2.0) {
    recommendedStrategy += 'window replacement';
  } else {
    recommendedStrategy += 'draught-proofing';
  }
  
  if (ach50 > 8) {
    recommendedStrategy += ' + MVHR';
  }
  
  // Calculate payback period dynamically
  // Estimated based on energy savings and typical retrofit costs
  const annualEnergyCost = currentEnergyIntensity * (inputData.total_floor_area_m2 || 100) * 0.10; // £0.10/kWh average
  const estimatedSavings = annualEnergyCost * (energyReductionPercent / 100);
  const estimatedCost = (inputData.total_floor_area_m2 || 100) * 300; // ~£300/m² for comprehensive retrofit
  const paybackYears = estimatedSavings > 0 ? Math.round(estimatedCost / estimatedSavings) : 15;

  return (
    <Card className="bg-gradient-to-br from-primary/5 to-primary/10 border-primary/20">
      <CardContent className="p-4">
        <div className="flex items-center gap-2 mb-3">
          <BarChart3 className="w-4 h-4 text-primary" />
          <h4 className="text-sm font-semibold">Analysis Insights</h4>
          <span className="text-[10px] px-2 py-0.5 bg-primary/20 text-primary rounded">LIVE</span>
        </div>
        <div className="space-y-3">
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-green-500/10 rounded">
              <TrendingUp className="w-3.5 h-3.5 text-green-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Energy Reduction Potential</p>
              <p className="text-sm font-semibold text-green-600">{energyReductionPercent}% savings achievable</p>
              <p className="text-[10px] text-muted-foreground">Current: {currentEnergyIntensity} kWh/m²/year</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-orange-500/10 rounded">
              <AlertTriangle className="w-3.5 h-3.5 text-orange-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Main Risk Identified</p>
              <p className="text-sm font-medium">{mainRisk}</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-primary/10 rounded">
              <Wrench className="w-3.5 h-3.5 text-primary" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Recommended Strategy</p>
              <p className="text-sm font-medium">{recommendedStrategy}</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="p-1.5 bg-blue-500/10 rounded">
              <Clock className="w-3.5 h-3.5 text-blue-500" />
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Estimated Payback</p>
              <p className="text-sm font-semibold">{paybackYears} years</p>
              <p className="text-[10px] text-muted-foreground">Est. annual savings: £{Math.round(estimatedSavings).toLocaleString()}</p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Tool Card Component
const ToolCard = ({ to, icon: Icon, iconColor, title, description, testId }) => (
  <Link to={to} data-testid={testId}>
    <Card className="border-border hover:border-primary/50 transition-all cursor-pointer group h-full hover:shadow-md bg-card">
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

// Project Card with management options
const ProjectCard = ({ building, onDelete, onRename, onOpen }) => {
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
    <Card className="bg-card border-border hover:border-primary/50 transition-colors group">
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <div className="flex-1 cursor-pointer" onClick={() => onOpen(building.building_id)}>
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
              {building.input_data?.city || building.input_data?.address || building.input_data?.building_type || 'No location'}
            </p>
            {building.analysis_results && (
              <div className="mt-3 flex items-center gap-4 text-xs">
                <span className="text-muted-foreground">
                  Score: <span className={`font-medium ${getScoreColor(building.analysis_results.building_health_score?.overall)}`}>
                    {building.analysis_results.building_health_score?.overall?.toFixed(0) || '-'}
                  </span>
                </span>
                <span className="text-muted-foreground">
                  U-value: <span className="font-mono">{building.analysis_results.u_values?.wall?.toFixed(2) || '-'}</span>
                </span>
              </div>
            )}
          </div>
          
          {/* Project Actions Dropdown */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon" className="h-8 w-8">
                <MoreVertical className="w-4 h-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={() => onOpen(building.building_id)}>
                <Building2 className="w-4 h-4 mr-2" />
                Open Project
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => onRename(building)}>
                <Pencil className="w-4 h-4 mr-2" />
                Rename
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem 
                className="text-destructive focus:text-destructive"
                onClick={() => onDelete(building.building_id)}
              >
                <Trash2 className="w-4 h-4 mr-2" />
                Delete Project
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </CardContent>
    </Card>
  );
};

const Dashboard = () => {
  const { user, token, logout } = useAuth();
  const navigate = useNavigate();
  const [buildings, setBuildings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [workflowStep, setWorkflowStep] = useState(0);
  const [completedSteps, setCompletedSteps] = useState(0);
  const [activeBuilding, setActiveBuilding] = useState(null);
  
  // Rename dialog state
  const [renameDialog, setRenameDialog] = useState(false);
  const [renameBuilding, setRenameBuilding] = useState(null);
  const [newName, setNewName] = useState('');
  const [renaming, setRenaming] = useState(false);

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
      }
    } catch (error) {
      console.error('Error fetching buildings:', error);
    }
    setLoading(false);
  };

  const handleDelete = async (buildingId) => {
    if (!window.confirm('Are you sure you want to delete this project? This action cannot be undone.')) return;
    
    try {
      await axios.delete(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success('Project deleted successfully');
      fetchBuildings();
    } catch (error) {
      toast.error('Failed to delete project');
    }
  };

  const handleOpenRename = (building) => {
    setRenameBuilding(building);
    setNewName(building.input_data?.name || '');
    setRenameDialog(true);
  };

  const handleRename = async () => {
    if (!newName.trim()) {
      toast.error('Please enter a project name');
      return;
    }
    
    setRenaming(true);
    try {
      await axios.patch(`${API}/buildings/${renameBuilding.building_id}`, {
        input_data: {
          ...renameBuilding.input_data,
          name: newName.trim()
        }
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success('Project renamed successfully');
      setRenameDialog(false);
      fetchBuildings();
    } catch (error) {
      toast.error('Failed to rename project');
    }
    setRenaming(false);
  };

  const handleOpenProject = (buildingId) => {
    navigate(`/building/${buildingId}`);
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  const startNewAnalysis = () => {
    navigate('/building/new');
  };

  const handleWorkflowNavigate = (path) => {
    navigate(path);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation - Simplified */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-2">
            <Building2 className="w-6 h-6 text-primary" />
            <span className="font-semibold text-lg tracking-tight" style={{ fontFamily: 'Barlow Condensed' }}>
              RETROFITIQ
            </span>
            <span className="text-[10px] px-1.5 py-0.5 bg-primary/20 text-primary rounded ml-1">MVP</span>
          </Link>
          <div className="flex items-center gap-4">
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
              Retrofit Analysis Dashboard
            </h1>
            <p className="text-muted-foreground">Complete building retrofit workflow</p>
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
          buildingId={activeBuilding?.building_id}
          onNavigate={handleWorkflowNavigate}
        />

        {/* Performance Score + Insights Row - DYNAMIC VALUES */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-8">
          <BuildingPerformanceScore building={activeBuilding} />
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
                  <p className="text-2xl font-bold font-mono">{buildings.length}</p>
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
                  <p className="text-2xl font-bold font-mono">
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
                  <p className="text-2xl font-bold font-mono">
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
                  <p className="text-2xl font-bold font-mono">
                    {buildings.reduce((acc, b) => acc + (b.analysis_results ? 1 : 0), 0)}
                  </p>
                  <p className="text-xs text-muted-foreground uppercase">Reports</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* CORE RETROFIT WORKFLOW - Only 6 main modules */}
        <div className="mb-8 p-6 bg-gradient-to-r from-primary/5 via-primary/10 to-primary/5 rounded-xl border border-primary/20">
          <div className="flex items-center gap-2 mb-2">
            <div className="w-1.5 h-6 bg-primary rounded-full"></div>
            <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
              Retrofit Workflow
            </h2>
          </div>
          <p className="text-sm text-muted-foreground mb-4 ml-4">
            Complete these steps for a professional retrofit analysis
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <ToolCard 
              to="/building/new" 
              icon={Building2} 
              iconColor="bg-blue-500/10 text-blue-500" 
              title="1. Building Input" 
              description="Enter building data & thermal images" 
              testId="building-input-link" 
            />
            <ToolCard 
              to="/thermal-bridge-analysis" 
              icon={Layers} 
              iconColor="bg-red-500/10 text-red-500" 
              title="2. Thermal Bridge Analysis" 
              description="Junction psi-value analysis" 
              testId="thermal-bridge-link" 
            />
            <ToolCard 
              to="/risk-assessment" 
              icon={Shield} 
              iconColor="bg-orange-500/10 text-orange-500" 
              title="3. Risk Assessment" 
              description="Condensation & mould risk" 
              testId="risk-assessment-link" 
            />
            <ToolCard 
              to="/scenario-comparison" 
              icon={GitCompare} 
              iconColor="bg-purple-500/10 text-purple-500" 
              title="4. Retrofit Scenarios" 
              description="Compare retrofit strategies" 
              testId="scenario-comparison-link" 
            />
            <ToolCard 
              to="/retrofit-work-plan" 
              icon={Wrench} 
              iconColor="bg-teal-500/10 text-teal-500" 
              title="5. Work Plan" 
              description="Sequenced implementation guide" 
              testId="work-plan-link" 
            />
            <ToolCard 
              to="/client-report" 
              icon={FileOutput} 
              iconColor="bg-indigo-500/10 text-indigo-500" 
              title="6. Client Report" 
              description="Generate professional PDF" 
              testId="client-report-link" 
            />
          </div>
        </div>

        {/* Recent Projects with management */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="w-1 h-6 bg-muted-foreground rounded-full"></div>
              <h2 className="text-lg font-semibold uppercase tracking-wide" style={{ fontFamily: 'Barlow Condensed' }}>
                Recent Projects
              </h2>
            </div>
            <Button variant="outline" size="sm" className="gap-2" onClick={startNewAnalysis}>
              <Plus className="w-4 h-4" /> New Project
            </Button>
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
              {buildings.map((building) => (
                <ProjectCard
                  key={building.building_id}
                  building={building}
                  onDelete={handleDelete}
                  onRename={handleOpenRename}
                  onOpen={handleOpenProject}
                />
              ))}
            </div>
          ) : (
            <Card className="bg-card border-border border-dashed">
              <CardContent className="p-8 text-center">
                <Building2 className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                <h3 className="font-semibold mb-2">No Projects Yet</h3>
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

      {/* Rename Dialog */}
      <Dialog open={renameDialog} onOpenChange={setRenameDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Rename Project</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <Input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Enter project name..."
              autoFocus
              onKeyDown={(e) => e.key === 'Enter' && handleRename()}
            />
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setRenameDialog(false)}>
              Cancel
            </Button>
            <Button onClick={handleRename} disabled={renaming}>
              {renaming ? 'Saving...' : 'Save'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default Dashboard;

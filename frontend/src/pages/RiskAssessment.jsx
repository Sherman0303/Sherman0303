import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { 
  ArrowLeft, Shield, AlertTriangle, CheckCircle, XCircle,
  Droplets, ThermometerSnowflake, Wind, Sun, Layers, Home,
  ChevronRight, RefreshCw
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer } from 'recharts';

const RISK_ICONS = {
  condensation: Droplets,
  mould: ThermometerSnowflake,
  thermal_bridge: Layers,
  airtightness: Wind,
  overheating: Sun,
  moisture: Droplets,
  structural: Home,
  ventilation: Wind
};

const RISK_COLORS = {
  low: { bg: 'bg-green-500/20', text: 'text-green-400', border: 'border-green-500/50' },
  medium: { bg: 'bg-yellow-500/20', text: 'text-yellow-400', border: 'border-yellow-500/50' },
  high: { bg: 'bg-orange-500/20', text: 'text-orange-400', border: 'border-orange-500/50' },
  critical: { bg: 'bg-red-500/20', text: 'text-red-400', border: 'border-red-500/50' }
};

const RiskAssessment = () => {
  const { buildingId } = useParams();
  const [loading, setLoading] = useState(false);
  const [assessing, setAssessing] = useState(false);
  const [result, setResult] = useState(null);
  
  // Building parameters
  const [params, setParams] = useState({
    wall_u_value: 1.5,
    roof_u_value: 0.5,
    window_u_value: 2.8,
    n50: 10,
    internal_temp: 20,
    external_design_temp: 0,
    internal_rh: 50,
    ventilation_type: 'natural',
    ventilation_rate: 0.5,
    insulation_position: 'external',
    wall_construction: 'cavity',
    insulation_type: 'mineral_wool',
    has_vapour_barrier: false,
    has_mvhr: false,
    year_built: 1970,
    window_percentage: 20,
    main_orientation: 'mixed',
    has_shading: false,
    has_retrofit_insulation: false
  });

  const updateParam = (key, value) => {
    setParams(prev => ({ ...prev, [key]: value }));
  };

  const runAssessment = async () => {
    setAssessing(true);
    try {
      const res = await axios.post(`${API}/risk/comprehensive-assessment`, params);
      setResult(res.data);
      toast.success('Risk assessment complete');
    } catch (e) {
      toast.error('Assessment failed');
    } finally {
      setAssessing(false);
    }
  };

  const getRiskLevelColor = (level) => RISK_COLORS[level] || RISK_COLORS.medium;

  const getOverallRiskIndicator = (score) => {
    if (score >= 60) return { label: 'Critical Risk', icon: XCircle, color: 'text-red-500' };
    if (score >= 40) return { label: 'High Risk', icon: AlertTriangle, color: 'text-orange-500' };
    if (score >= 20) return { label: 'Moderate Risk', icon: AlertTriangle, color: 'text-yellow-500' };
    return { label: 'Low Risk', icon: CheckCircle, color: 'text-green-500' };
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Shield className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RISK ASSESSMENT
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/thermal-bridge-analysis">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="w-4 h-4 mr-1" /> Thermal Bridges
              </Button>
            </Link>
            <Link to="/scenario-comparison">
              <Button variant="outline" size="sm">
                Next: Scenarios <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            BUILDING RISK & FAILURE PREDICTION
          </h1>
          <p className="text-muted-foreground">
            Evaluate condensation, mould, thermal bridge, and comfort risks
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Input Panel */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Building Parameters</CardTitle>
                <CardDescription>Enter current building conditions</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Wall U-value (W/m²K)</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={params.wall_u_value}
                    onChange={e => updateParam('wall_u_value', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Roof U-value (W/m²K)</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={params.roof_u_value}
                    onChange={e => updateParam('roof_u_value', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Window U-value (W/m²K)</Label>
                  <Input 
                    type="number" 
                    step="0.1"
                    value={params.window_u_value}
                    onChange={e => updateParam('window_u_value', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Airtightness n50 (ACH)</Label>
                  <Input 
                    type="number" 
                    step="0.5"
                    value={params.n50}
                    onChange={e => updateParam('n50', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Year Built</Label>
                  <Input 
                    type="number"
                    value={params.year_built}
                    onChange={e => updateParam('year_built', parseInt(e.target.value))}
                  />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Environmental Conditions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Indoor Temperature (°C)</Label>
                  <Input 
                    type="number"
                    value={params.internal_temp}
                    onChange={e => updateParam('internal_temp', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Indoor Relative Humidity (%)</Label>
                  <Input 
                    type="number"
                    value={params.internal_rh}
                    onChange={e => updateParam('internal_rh', parseFloat(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Ventilation Type</Label>
                  <Select value={params.ventilation_type} onValueChange={v => updateParam('ventilation_type', v)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="natural">Natural Ventilation</SelectItem>
                      <SelectItem value="extract_only">Extract Only</SelectItem>
                      <SelectItem value="mev">MEV (Mechanical Extract)</SelectItem>
                      <SelectItem value="mvhr">MVHR (Heat Recovery)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Wall Construction</Label>
                  <Select value={params.wall_construction} onValueChange={v => updateParam('wall_construction', v)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="cavity">Cavity Wall</SelectItem>
                      <SelectItem value="solid">Solid Wall</SelectItem>
                      <SelectItem value="stone">Stone Wall</SelectItem>
                      <SelectItem value="timber_frame">Timber Frame</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Additional Factors</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <Label>Has Vapour Barrier</Label>
                  <Switch 
                    checked={params.has_vapour_barrier}
                    onCheckedChange={v => updateParam('has_vapour_barrier', v)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <Label>Has MVHR</Label>
                  <Switch 
                    checked={params.has_mvhr}
                    onCheckedChange={v => updateParam('has_mvhr', v)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <Label>Has External Shading</Label>
                  <Switch 
                    checked={params.has_shading}
                    onCheckedChange={v => updateParam('has_shading', v)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <Label>Has Retrofit Insulation</Label>
                  <Switch 
                    checked={params.has_retrofit_insulation}
                    onCheckedChange={v => updateParam('has_retrofit_insulation', v)}
                  />
                </div>
              </CardContent>
            </Card>

            <Button 
              className="w-full" 
              size="lg"
              onClick={runAssessment}
              disabled={assessing}
              data-testid="run-assessment-btn"
            >
              {assessing ? (
                <>
                  <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                  Assessing...
                </>
              ) : (
                <>
                  <Shield className="w-4 h-4 mr-2" />
                  Run Risk Assessment
                </>
              )}
            </Button>
          </div>

          {/* Results Panel */}
          <div className="lg:col-span-2 space-y-6">
            {!result ? (
              <Card className="h-[600px] flex items-center justify-center">
                <div className="text-center">
                  <Shield className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No Assessment Yet</h3>
                  <p className="text-sm text-muted-foreground">
                    Configure building parameters and run assessment
                  </p>
                </div>
              </Card>
            ) : (
              <>
                {/* Overall Risk Score */}
                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-muted-foreground mb-1">Overall Risk Score</p>
                        <div className="flex items-center gap-3">
                          {(() => {
                            const indicator = getOverallRiskIndicator(result.summary.overall_risk_score);
                            const Icon = indicator.icon;
                            return (
                              <>
                                <Icon className={`w-8 h-8 ${indicator.color}`} />
                                <div>
                                  <span className="text-3xl font-bold">
                                    {result.summary.overall_risk_score}
                                  </span>
                                  <span className="text-lg text-muted-foreground">/100</span>
                                </div>
                                <Badge className={`ml-4 ${
                                  result.summary.overall_risk_level === 'critical' ? 'bg-red-500' :
                                  result.summary.overall_risk_level === 'high' ? 'bg-orange-500' :
                                  result.summary.overall_risk_level === 'medium' ? 'bg-yellow-500' : 'bg-green-500'
                                }`}>
                                  {indicator.label}
                                </Badge>
                              </>
                            );
                          })()}
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-muted-foreground">Critical Risks</p>
                        <p className="text-2xl font-bold text-red-500">
                          {result.summary.critical_risks_count}
                        </p>
                      </div>
                    </div>
                    <Progress 
                      value={result.summary.overall_risk_score} 
                      className="mt-4 h-3"
                    />
                  </CardContent>
                </Card>

                {/* Risk Radar Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle>Risk Profile</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <RadarChart data={result.assessments.map(a => ({
                          category: a.category.replace('_', ' '),
                          score: a.risk_score,
                          fullMark: 100
                        }))}>
                          <PolarGrid stroke="#333" />
                          <PolarAngleAxis dataKey="category" stroke="#888" tick={{ fontSize: 11 }} />
                          <PolarRadiusAxis angle={30} domain={[0, 100]} stroke="#555" />
                          <Radar
                            name="Risk Score"
                            dataKey="score"
                            stroke="#EF4444"
                            fill="#EF4444"
                            fillOpacity={0.3}
                          />
                        </RadarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                {/* Individual Risk Cards */}
                <div className="grid md:grid-cols-2 gap-4">
                  {result.assessments.map((assessment, index) => {
                    const Icon = RISK_ICONS[assessment.category] || AlertTriangle;
                    const colors = getRiskLevelColor(assessment.risk_level);
                    
                    return (
                      <Card key={index} className={`border ${colors.border}`}>
                        <CardHeader className="pb-2">
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                              <div className={`p-2 rounded ${colors.bg}`}>
                                <Icon className={`w-4 h-4 ${colors.text}`} />
                              </div>
                              <CardTitle className="text-base capitalize">
                                {assessment.category.replace('_', ' ')}
                              </CardTitle>
                            </div>
                            <Badge className={colors.bg + ' ' + colors.text}>
                              {assessment.risk_level}
                            </Badge>
                          </div>
                        </CardHeader>
                        <CardContent>
                          <div className="mb-3">
                            <div className="flex justify-between text-sm mb-1">
                              <span>Risk Score</span>
                              <span className="font-medium">{assessment.risk_score}/100</span>
                            </div>
                            <Progress value={assessment.risk_score} className="h-2" />
                          </div>
                          
                          {assessment.risk_factors?.length > 0 && (
                            <div className="space-y-1">
                              {assessment.risk_factors.slice(0, 2).map((factor, i) => (
                                <p key={i} className="text-xs text-muted-foreground flex items-start gap-1">
                                  <AlertTriangle className="w-3 h-3 mt-0.5 flex-shrink-0" />
                                  {factor}
                                </p>
                              ))}
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>

                {/* Prioritized Actions */}
                {result.prioritized_actions?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Prioritized Actions</CardTitle>
                      <CardDescription>Recommended improvements to reduce risk</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {result.prioritized_actions.map((action, index) => (
                          <div 
                            key={index} 
                            className={`p-3 rounded-lg border ${
                              action.priority === 'high' ? 'border-red-500/50 bg-red-500/10' : 'border-yellow-500/50 bg-yellow-500/10'
                            }`}
                          >
                            <div className="flex items-start gap-3">
                              <Badge variant={action.priority === 'high' ? 'destructive' : 'secondary'}>
                                {action.priority}
                              </Badge>
                              <div className="flex-1">
                                <p className="font-medium text-sm capitalize">
                                  {action.category.replace('_', ' ')}
                                </p>
                                <p className="text-sm text-muted-foreground">{action.action}</p>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </>
            )}
          </div>
        </div>
        
        {/* Bottom Navigation */}
        <div className="fixed bottom-0 left-0 right-0 bg-card/95 backdrop-blur-md border-t border-border py-4 px-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <Link to="/thermal-bridge-analysis">
              <Button variant="outline" data-testid="nav-back-thermal">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back: Thermal Bridges
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Step 3 of 6</span>
              <div className="flex gap-1">
                {[1,2,3,4,5,6].map(step => (
                  <div 
                    key={step} 
                    className={`w-2 h-2 rounded-full ${step <= 3 ? 'bg-primary' : 'bg-muted'}`}
                  />
                ))}
              </div>
            </div>
            <Link to="/scenario-comparison">
              <Button data-testid="nav-next-scenarios">
                Next: Scenarios <ChevronRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
        
        {/* Spacer for fixed bottom nav */}
        <div className="h-20"></div>
      </main>
    </div>
  );
};

export default RiskAssessment;

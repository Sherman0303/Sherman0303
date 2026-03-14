import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Checkbox } from '@/components/ui/checkbox';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { 
  ArrowLeft, ListOrdered, AlertTriangle, CheckCircle, Clock, 
  Shield, Hammer, Wind, Home, Droplets, Thermometer
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

// Available retrofit measures
const RETROFIT_MEASURES = [
  { id: 'external_wall_insulation', label: 'External Wall Insulation', category: 'insulation' },
  { id: 'internal_wall_insulation', label: 'Internal Wall Insulation', category: 'insulation' },
  { id: 'roof_insulation', label: 'Roof/Loft Insulation', category: 'insulation' },
  { id: 'floor_insulation', label: 'Floor Insulation', category: 'insulation' },
  { id: 'window_replacement', label: 'Window Replacement (Triple Glazing)', category: 'glazing' },
  { id: 'door_replacement', label: 'Door Replacement', category: 'glazing' },
  { id: 'airtightness_membrane', label: 'Airtightness Membrane Installation', category: 'airtightness' },
  { id: 'mvhr_installation', label: 'MVHR Installation', category: 'ventilation' },
  { id: 'mev_installation', label: 'MEV (Extract Ventilation)', category: 'ventilation' },
  { id: 'heat_pump', label: 'Heat Pump Installation', category: 'heating' },
  { id: 'boiler_upgrade', label: 'Boiler Upgrade', category: 'heating' },
  { id: 'solar_panels', label: 'Solar PV Installation', category: 'renewables' },
  { id: 'structural_repairs', label: 'Structural Repairs', category: 'structural' },
  { id: 'damp_proofing', label: 'Damp Proofing', category: 'structural' },
];

const RISK_LEVELS = ['low', 'medium', 'high', 'critical'];

const RetrofitSequencing = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [selectedMeasures, setSelectedMeasures] = useState([]);
  const [riskAssessment, setRiskAssessment] = useState({
    condensation_risk: 'medium',
    mould_risk: 'medium',
    structural_risk: 'low',
    airtightness_risk: 'medium',
  });
  const [buildingData, setBuildingData] = useState({
    building_type: 'residential',
    year_built: 1970,
    floor_area_m2: 100,
  });

  const toggleMeasure = (measureId) => {
    setSelectedMeasures(prev => 
      prev.includes(measureId) 
        ? prev.filter(m => m !== measureId)
        : [...prev, measureId]
    );
  };

  const generateSequence = async () => {
    if (selectedMeasures.length === 0) {
      toast.error('Please select at least one retrofit measure');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/ai-strategy/sequence`, {
        building_data: buildingData,
        selected_measures: selectedMeasures,
        risk_assessment: riskAssessment,
      });
      setResult(response.data);
      toast.success('Retrofit sequence generated');
    } catch (error) {
      toast.error('Failed to generate sequence');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getWarningColor = (type) => {
    switch (type) {
      case 'critical': return 'bg-red-500/10 border-red-500/30 text-red-500';
      case 'high': return 'bg-orange-500/10 border-orange-500/30 text-orange-500';
      case 'medium': return 'bg-amber-500/10 border-amber-500/30 text-amber-500';
      default: return 'bg-blue-500/10 border-blue-500/30 text-blue-500';
    }
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'insulation': return <Thermometer className="w-4 h-4" />;
      case 'glazing': return <Home className="w-4 h-4" />;
      case 'airtightness': return <Shield className="w-4 h-4" />;
      case 'ventilation': return <Wind className="w-4 h-4" />;
      case 'heating': return <Thermometer className="w-4 h-4" />;
      case 'structural': return <Hammer className="w-4 h-4" />;
      default: return <Hammer className="w-4 h-4" />;
    }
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
              <ListOrdered className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT SEQUENCING ENGINE
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT SEQUENCING & BUILDABILITY
          </h1>
          <p className="text-muted-foreground">
            Generate a safe, technically sound order of retrofit works with moisture risk warnings
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Input Panel */}
          <div className="space-y-6">
            {/* Selected Measures */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Hammer className="w-5 h-5 text-primary" />
                  Select Retrofit Measures
                </CardTitle>
                <CardDescription>
                  Choose the measures you plan to implement
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 gap-3">
                  {Object.entries(
                    RETROFIT_MEASURES.reduce((acc, m) => {
                      acc[m.category] = acc[m.category] || [];
                      acc[m.category].push(m);
                      return acc;
                    }, {})
                  ).map(([category, measures]) => (
                    <div key={category} className="space-y-2">
                      <div className="flex items-center gap-2 text-sm font-medium text-muted-foreground uppercase">
                        {getCategoryIcon(category)}
                        {category}
                      </div>
                      <div className="grid grid-cols-1 gap-1 pl-6">
                        {measures.map(measure => (
                          <div key={measure.id} className="flex items-center gap-2">
                            <Checkbox
                              id={measure.id}
                              checked={selectedMeasures.includes(measure.id)}
                              onCheckedChange={() => toggleMeasure(measure.id)}
                              data-testid={`measure-${measure.id}`}
                            />
                            <label 
                              htmlFor={measure.id} 
                              className="text-sm cursor-pointer"
                            >
                              {measure.label}
                            </label>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
                
                <div className="mt-4 p-3 bg-primary/5 rounded border border-primary/20">
                  <p className="text-sm">
                    <strong>Selected:</strong> {selectedMeasures.length} measures
                  </p>
                </div>
              </CardContent>
            </Card>

            {/* Risk Assessment */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-500" />
                  Building Risk Assessment
                </CardTitle>
                <CardDescription>
                  Current risk levels from diagnostic analysis
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="flex items-center gap-2">
                      <Droplets className="w-4 h-4 text-blue-500" />
                      Condensation Risk
                    </Label>
                    <Select
                      value={riskAssessment.condensation_risk}
                      onValueChange={v => setRiskAssessment(p => ({...p, condensation_risk: v}))}
                    >
                      <SelectTrigger data-testid="condensation-risk">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {RISK_LEVELS.map(level => (
                          <SelectItem key={level} value={level} className="capitalize">{level}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-green-500" />
                      Mould Risk
                    </Label>
                    <Select
                      value={riskAssessment.mould_risk}
                      onValueChange={v => setRiskAssessment(p => ({...p, mould_risk: v}))}
                    >
                      <SelectTrigger data-testid="mould-risk">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {RISK_LEVELS.map(level => (
                          <SelectItem key={level} value={level} className="capitalize">{level}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="flex items-center gap-2">
                      <Hammer className="w-4 h-4 text-orange-500" />
                      Structural Risk
                    </Label>
                    <Select
                      value={riskAssessment.structural_risk}
                      onValueChange={v => setRiskAssessment(p => ({...p, structural_risk: v}))}
                    >
                      <SelectTrigger data-testid="structural-risk">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {RISK_LEVELS.map(level => (
                          <SelectItem key={level} value={level} className="capitalize">{level}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label className="flex items-center gap-2">
                      <Wind className="w-4 h-4 text-cyan-500" />
                      Airtightness Risk
                    </Label>
                    <Select
                      value={riskAssessment.airtightness_risk}
                      onValueChange={v => setRiskAssessment(p => ({...p, airtightness_risk: v}))}
                    >
                      <SelectTrigger data-testid="airtightness-risk">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {RISK_LEVELS.map(level => (
                          <SelectItem key={level} value={level} className="capitalize">{level}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Button 
              onClick={generateSequence} 
              className="w-full gap-2" 
              disabled={loading || selectedMeasures.length === 0}
              data-testid="generate-sequence-btn"
            >
              <ListOrdered className="w-4 h-4" />
              {loading ? 'Generating...' : 'Generate Safe Work Sequence'}
            </Button>
          </div>

          {/* Results Panel */}
          <div className="space-y-6">
            {result ? (
              <>
                {/* Summary Card */}
                <Card className="border-primary/30">
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Work Sequence Generated</span>
                      <span className="text-sm font-normal bg-primary/10 text-primary px-3 py-1 rounded">
                        {result.sequence_id}
                      </span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Total Phases</div>
                        <div className="text-2xl font-bold">{result.total_phases}</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground flex items-center gap-1">
                          <Clock className="w-3 h-3" /> Duration
                        </div>
                        <div className="text-2xl font-bold">{result.estimated_duration}</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Warnings */}
                {result.warnings && result.warnings.length > 0 && (
                  <Card className="border-amber-500/30 bg-amber-500/5">
                    <CardHeader className="pb-2">
                      <CardTitle className="text-amber-500 flex items-center gap-2">
                        <AlertTriangle className="w-5 h-5" />
                        Critical Warnings
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {result.warnings.map((warning, idx) => (
                          <div 
                            key={idx} 
                            className={`p-3 rounded border ${getWarningColor(warning.type)}`}
                          >
                            <div className="font-medium mb-1">{warning.message}</div>
                            {warning.rule && (
                              <div className="text-xs opacity-75">Rule: {warning.rule}</div>
                            )}
                            {warning.recommendation && (
                              <div className="text-xs mt-2 p-2 bg-background/50 rounded">
                                <strong>Recommendation:</strong> {warning.recommendation}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Phases Timeline */}
                <Card>
                  <CardHeader>
                    <CardTitle>Work Phases</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {result.phases.map((phase, idx) => (
                        <div 
                          key={idx} 
                          className="relative pl-8 pb-4 border-l-2 border-primary/30 last:border-transparent"
                        >
                          {/* Phase marker */}
                          <div className="absolute left-[-9px] top-0 w-4 h-4 rounded-full bg-primary flex items-center justify-center">
                            <span className="text-[10px] text-primary-foreground font-bold">
                              {phase.phase}
                            </span>
                          </div>
                          
                          {/* Phase content */}
                          <div className="bg-card border border-border rounded-lg p-4">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-semibold">{phase.name}</h4>
                              <span className="text-xs text-muted-foreground flex items-center gap-1">
                                <Clock className="w-3 h-3" />
                                {phase.duration}
                              </span>
                            </div>
                            
                            {/* Tasks */}
                            <div className="mb-3">
                              <div className="text-xs text-muted-foreground mb-1">Tasks:</div>
                              <ul className="text-sm space-y-1">
                                {phase.tasks.map((task, tIdx) => (
                                  <li key={tIdx} className="flex items-start gap-2">
                                    <CheckCircle className="w-3 h-3 mt-1 text-green-500 flex-shrink-0" />
                                    <span>{task}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                            
                            {/* Critical Checks */}
                            {phase.critical_checks && phase.critical_checks.length > 0 && (
                              <div className="bg-amber-500/5 p-2 rounded border border-amber-500/20">
                                <div className="text-xs text-amber-600 font-medium mb-1">
                                  Critical Checks:
                                </div>
                                <ul className="text-xs space-y-1">
                                  {phase.critical_checks.map((check, cIdx) => (
                                    <li key={cIdx} className="flex items-start gap-2">
                                      <AlertTriangle className="w-3 h-3 mt-0.5 text-amber-500 flex-shrink-0" />
                                      <span>{check}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}
                            
                            {/* Dependencies */}
                            {phase.must_complete_before && phase.must_complete_before.length > 0 && (
                              <div className="mt-2 text-xs text-muted-foreground">
                                <strong>Must complete before:</strong> {phase.must_complete_before.join(', ')}
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                {/* Critical Dependencies */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Shield className="w-5 h-5 text-green-500" />
                      Sequencing Rules Applied
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {result.critical_dependencies.map((dep, idx) => (
                        <li key={idx} className="flex items-start gap-2 text-sm">
                          <CheckCircle className="w-4 h-4 mt-0.5 text-green-500 flex-shrink-0" />
                          <span>{dep}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </>
            ) : (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <ListOrdered className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select retrofit measures and generate</p>
                  <p className="text-xs">a safe work sequence</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default RetrofitSequencing;

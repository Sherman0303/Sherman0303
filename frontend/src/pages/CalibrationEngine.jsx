import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { ArrowLeft, Target, Gauge, AlertTriangle, CheckCircle, ThermometerSun } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const CalibrationEngine = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [observationOptions, setObservationOptions] = useState([]);
  const [constructionPeriods, setConstructionPeriods] = useState([]);
  
  const [formData, setFormData] = useState({
    indoor_temp_celsius: 20,
    outdoor_temp_celsius: 5,
    indoor_rh_percent: 50,
    floor_area_m2: 100,
    ceiling_height_m: 2.5,
    construction_period: '1965_1975',
    ach50: '',
    measured_wall_u: '',
    thermal_observations: [],
    element_areas: {
      wall: 80,
      roof: 50,
      floor: 50,
      window: 15
    }
  });

  useEffect(() => {
    loadOptions();
  }, []);

  const loadOptions = async () => {
    try {
      const [obsRes, periodsRes] = await Promise.all([
        axios.get(`${API}/calibration/observation-options`),
        axios.get(`${API}/calibration/construction-periods`)
      ]);
      setObservationOptions(obsRes.data);
      setConstructionPeriods(periodsRes.data);
    } catch (error) {
      console.error('Failed to load options');
    }
  };

  const toggleObservation = (obsId) => {
    setFormData(prev => ({
      ...prev,
      thermal_observations: prev.thermal_observations.includes(obsId)
        ? prev.thermal_observations.filter(o => o !== obsId)
        : [...prev.thermal_observations, obsId]
    }));
  };

  const runCalibration = async () => {
    setLoading(true);
    try {
      const payload = {
        ...formData,
        indoor_temp_celsius: parseFloat(formData.indoor_temp_celsius),
        outdoor_temp_celsius: parseFloat(formData.outdoor_temp_celsius),
        indoor_rh_percent: formData.indoor_rh_percent ? parseFloat(formData.indoor_rh_percent) : null,
        floor_area_m2: parseFloat(formData.floor_area_m2),
        ceiling_height_m: parseFloat(formData.ceiling_height_m),
        ach50: formData.ach50 ? parseFloat(formData.ach50) : null,
        measured_wall_u: formData.measured_wall_u ? parseFloat(formData.measured_wall_u) : null,
        heating_degree_days: 2500
      };
      
      const response = await axios.post(`${API}/calibration/calibrate-model`, payload);
      setResult(response.data);
      toast.success('Calibration complete');
    } catch (error) {
      toast.error('Calibration failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getQualityColor = (quality) => {
    switch (quality) {
      case 'high': return 'text-emerald-500 bg-emerald-500/10';
      case 'medium': return 'text-amber-500 bg-amber-500/10';
      default: return 'text-red-500 bg-red-500/10';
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
              <Target className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                CALIBRATION ENGINE
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            MEASUREMENT CALIBRATION ENGINE
          </h1>
          <p className="text-muted-foreground">
            Calibrate building model using real measurement data from on-site surveys
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Survey Conditions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Indoor Temp (°C)</Label>
                    <Input
                      type="number"
                      value={formData.indoor_temp_celsius}
                      onChange={e => setFormData(p => ({ ...p, indoor_temp_celsius: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Outdoor Temp (°C)</Label>
                    <Input
                      type="number"
                      value={formData.outdoor_temp_celsius}
                      onChange={e => setFormData(p => ({ ...p, outdoor_temp_celsius: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Indoor RH (%)</Label>
                    <Input
                      type="number"
                      value={formData.indoor_rh_percent}
                      onChange={e => setFormData(p => ({ ...p, indoor_rh_percent: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Blower Door ACH50</Label>
                    <Input
                      type="number"
                      placeholder="Optional"
                      value={formData.ach50}
                      onChange={e => setFormData(p => ({ ...p, ach50: e.target.value }))}
                    />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Building Data</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      value={formData.floor_area_m2}
                      onChange={e => setFormData(p => ({ ...p, floor_area_m2: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Ceiling Height (m)</Label>
                    <Input
                      type="number"
                      step="0.1"
                      value={formData.ceiling_height_m}
                      onChange={e => setFormData(p => ({ ...p, ceiling_height_m: e.target.value }))}
                    />
                  </div>
                </div>
                
                <div className="space-y-2">
                  <Label>Construction Period</Label>
                  <Select
                    value={formData.construction_period}
                    onValueChange={v => setFormData(p => ({ ...p, construction_period: v }))}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {constructionPeriods.map(p => (
                        <SelectItem key={p.id} value={p.id}>
                          {p.label} - {p.description}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Measured Wall U-value (optional)</Label>
                  <Input
                    type="number"
                    step="0.1"
                    placeholder="From heat flux sensor"
                    value={formData.measured_wall_u}
                    onChange={e => setFormData(p => ({ ...p, measured_wall_u: e.target.value }))}
                  />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Thermal Observations</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 gap-2">
                  {observationOptions.map(obs => (
                    <div key={obs.id} className="flex items-center gap-2">
                      <Checkbox
                        checked={formData.thermal_observations.includes(obs.id)}
                        onCheckedChange={() => toggleObservation(obs.id)}
                      />
                      <span className="text-sm">{obs.label}</span>
                      <span className="text-xs text-muted-foreground px-2 py-0.5 bg-muted rounded">
                        {obs.category}
                      </span>
                    </div>
                  ))}
                </div>
                
                <Button onClick={runCalibration} className="w-full mt-4" disabled={loading}>
                  {loading ? 'Calibrating...' : 'Run Calibration'}
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Results */}
          <div className="space-y-6">
            {result && (
              <>
                <Card className={`border-2 ${getQualityColor(result.calibration_summary.quality).replace('text-', 'border-').replace('/10', '/30')}`}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Calibration Result</span>
                      <span className={`px-3 py-1 rounded ${getQualityColor(result.calibration_summary.quality)}`}>
                        {result.calibration_summary.quality.toUpperCase()} QUALITY
                      </span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center justify-center mb-4">
                      <div className="relative w-32 h-32">
                        <Gauge className="w-32 h-32 text-muted" />
                        <div className="absolute inset-0 flex items-center justify-center flex-col">
                          <span className="text-3xl font-bold">{result.calibration_summary.confidence_percent}%</span>
                          <span className="text-xs text-muted-foreground">Confidence</span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div className="flex items-center gap-2">
                        {result.calibration_summary.data_sources.blower_door_test ? 
                          <CheckCircle className="w-4 h-4 text-emerald-500" /> : 
                          <span className="w-4 h-4 rounded-full border border-muted-foreground" />}
                        <span>Blower door test</span>
                      </div>
                      <div className="flex items-center gap-2">
                        {result.calibration_summary.data_sources.u_value_measurements ? 
                          <CheckCircle className="w-4 h-4 text-emerald-500" /> : 
                          <span className="w-4 h-4 rounded-full border border-muted-foreground" />}
                        <span>U-value measurements</span>
                      </div>
                      <div className="flex items-center gap-2">
                        {result.calibration_summary.data_sources.thermal_observations ? 
                          <CheckCircle className="w-4 h-4 text-emerald-500" /> : 
                          <span className="w-4 h-4 rounded-full border border-muted-foreground" />}
                        <span>Thermal observations ({result.calibration_summary.data_sources.observation_count})</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Calibrated U-Values</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      {Object.entries(result.calibrated_u_values).map(([element, value]) => (
                        <div key={element} className="p-3 bg-muted rounded">
                          <div className="text-sm text-muted-foreground capitalize">{element}</div>
                          <div className="text-xl font-bold">{value} W/m²K</div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Infiltration Analysis</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">ACH50</div>
                        <div className="text-xl font-bold">{result.infiltration.ach50}</div>
                        <div className="text-xs text-muted-foreground">
                          {result.infiltration.ach50_measured ? 'Measured' : 'Estimated'}
                        </div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Natural ACH</div>
                        <div className="text-xl font-bold">{result.infiltration.adjusted_infiltration_ach}</div>
                      </div>
                      <div className="col-span-2 p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Airtightness Rating</div>
                        <div className={`text-xl font-bold capitalize ${
                          result.infiltration.airtightness_rating === 'good' ? 'text-emerald-500' :
                          result.infiltration.airtightness_rating === 'moderate' ? 'text-amber-500' :
                          'text-red-500'
                        }`}>
                          {result.infiltration.airtightness_rating}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Heat Loss Analysis</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center mb-4">
                      <div className="text-3xl font-bold text-primary">
                        {result.heat_loss_analysis.total_heat_loss_w.toLocaleString()} W
                      </div>
                      <div className="text-sm text-muted-foreground">
                        Total heat loss at ΔT = {result.heat_loss_analysis.delta_t}°C
                      </div>
                    </div>
                    
                    <div className="space-y-2">
                      {Object.entries(result.heat_loss_analysis.heat_loss_breakdown_percent).map(([element, percent]) => (
                        <div key={element} className="flex items-center gap-2">
                          <span className="w-20 text-sm capitalize">{element}</span>
                          <div className="flex-1 h-4 bg-muted rounded overflow-hidden">
                            <div 
                              className="h-full bg-primary" 
                              style={{ width: `${percent}%` }}
                            />
                          </div>
                          <span className="w-12 text-sm text-right">{percent}%</span>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Annual Energy & Condensation</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Annual Heating</div>
                        <div className="text-xl font-bold">{result.annual_energy.annual_heating_kwh.toLocaleString()} kWh</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Energy Intensity</div>
                        <div className="text-xl font-bold">{result.annual_energy.energy_intensity_kwh_m2} kWh/m²</div>
                      </div>
                      <div className={`p-3 rounded ${
                        result.condensation_risk.condensation_risk === 'low' ? 'bg-emerald-500/10' :
                        result.condensation_risk.condensation_risk === 'medium' ? 'bg-amber-500/10' :
                        'bg-red-500/10'
                      }`}>
                        <div className="text-sm text-muted-foreground">Condensation Risk</div>
                        <div className={`text-xl font-bold capitalize ${
                          result.condensation_risk.condensation_risk === 'low' ? 'text-emerald-500' :
                          result.condensation_risk.condensation_risk === 'medium' ? 'text-amber-500' :
                          'text-red-500'
                        }`}>
                          {result.condensation_risk.condensation_risk}
                        </div>
                      </div>
                      <div className={`p-3 rounded ${
                        result.condensation_risk.mould_risk === 'low' ? 'bg-emerald-500/10' :
                        result.condensation_risk.mould_risk === 'medium' ? 'bg-amber-500/10' :
                        'bg-red-500/10'
                      }`}>
                        <div className="text-sm text-muted-foreground">Mould Risk</div>
                        <div className={`text-xl font-bold capitalize ${
                          result.condensation_risk.mould_risk === 'low' ? 'text-emerald-500' :
                          result.condensation_risk.mould_risk === 'medium' ? 'text-amber-500' :
                          'text-red-500'
                        }`}>
                          {result.condensation_risk.mould_risk}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Target className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Enter measurement data to calibrate the model</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default CalibrationEngine;

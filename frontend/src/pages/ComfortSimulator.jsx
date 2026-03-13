import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Checkbox } from '@/components/ui/checkbox';
import { ArrowLeft, Thermometer, Heart, Wind, Droplets, AlertTriangle, CheckCircle } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const ComfortSimulator = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  const [formData, setFormData] = useState({
    current_wall_u: 2.0,
    current_roof_u: 1.5,
    current_window_u: 3.0,
    current_ach50: 15,
    retrofit_wall_u: 0.3,
    retrofit_roof_u: 0.15,
    retrofit_window_u: 1.2,
    retrofit_ach50: 3,
    floor_area: 100,
    external_temp_winter: 0,
    external_temp_summer: 28,
    internal_temp: 21,
    relative_humidity: 50,
    occupants: 3,
    ceiling_height: 2.5,
    install_mvhr: false
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const payload = {};
      Object.keys(formData).forEach(key => {
        payload[key] = typeof formData[key] === 'boolean' ? formData[key] : parseFloat(formData[key]);
      });
      payload.install_mvhr = formData.install_mvhr;
      payload.occupants = parseInt(formData.occupants);
      
      const response = await axios.post(`${API}/comfort/simulate-retrofit`, payload);
      setResult(response.data);
      toast.success('Simulation complete');
    } catch (error) {
      toast.error('Simulation failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-emerald-500';
    if (score >= 70) return 'text-lime-500';
    if (score >= 50) return 'text-amber-500';
    return 'text-red-500';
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
              <Heart className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                COMFORT SIMULATOR
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT IMPACT SIMULATOR
          </h1>
          <p className="text-muted-foreground">
            Simulate the impact of retrofit measures on occupant comfort and health
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Current Building Performance</CardTitle>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>Wall U-value (W/m²K)</Label>
                      <Input
                        type="number"
                        step="0.1"
                        value={formData.current_wall_u}
                        onChange={e => setFormData(p => ({ ...p, current_wall_u: e.target.value }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Roof U-value</Label>
                      <Input
                        type="number"
                        step="0.1"
                        value={formData.current_roof_u}
                        onChange={e => setFormData(p => ({ ...p, current_roof_u: e.target.value }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Window U-value</Label>
                      <Input
                        type="number"
                        step="0.1"
                        value={formData.current_window_u}
                        onChange={e => setFormData(p => ({ ...p, current_window_u: e.target.value }))}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>ACH50 (m³/h/m²)</Label>
                      <Input
                        type="number"
                        step="1"
                        value={formData.current_ach50}
                        onChange={e => setFormData(p => ({ ...p, current_ach50: e.target.value }))}
                      />
                    </div>
                  </div>
                </form>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Proposed Retrofit Performance</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Wall U-value (W/m²K)</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={formData.retrofit_wall_u}
                      onChange={e => setFormData(p => ({ ...p, retrofit_wall_u: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Roof U-value</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={formData.retrofit_roof_u}
                      onChange={e => setFormData(p => ({ ...p, retrofit_roof_u: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Window U-value</Label>
                    <Input
                      type="number"
                      step="0.1"
                      value={formData.retrofit_window_u}
                      onChange={e => setFormData(p => ({ ...p, retrofit_window_u: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>ACH50</Label>
                    <Input
                      type="number"
                      step="0.5"
                      value={formData.retrofit_ach50}
                      onChange={e => setFormData(p => ({ ...p, retrofit_ach50: e.target.value }))}
                    />
                  </div>
                </div>

                <div className="flex items-center gap-2 pt-2">
                  <Checkbox
                    checked={formData.install_mvhr}
                    onCheckedChange={v => setFormData(p => ({ ...p, install_mvhr: v }))}
                  />
                  <Label>Install MVHR (Mechanical Ventilation with Heat Recovery)</Label>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Building & Climate</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      value={formData.floor_area}
                      onChange={e => setFormData(p => ({ ...p, floor_area: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Occupants</Label>
                    <Input
                      type="number"
                      value={formData.occupants}
                      onChange={e => setFormData(p => ({ ...p, occupants: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Winter Ext. Temp (°C)</Label>
                    <Input
                      type="number"
                      value={formData.external_temp_winter}
                      onChange={e => setFormData(p => ({ ...p, external_temp_winter: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Summer Ext. Temp (°C)</Label>
                    <Input
                      type="number"
                      value={formData.external_temp_summer}
                      onChange={e => setFormData(p => ({ ...p, external_temp_summer: e.target.value }))}
                    />
                  </div>
                </div>

                <Button onClick={handleSubmit} className="w-full" disabled={loading}>
                  {loading ? 'Simulating...' : 'Run Simulation'}
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Results */}
          <div className="space-y-6">
            {result && (
              <>
                {/* Comfort Score */}
                <Card className="border-primary/50">
                  <CardHeader>
                    <CardTitle>Comfort Score</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center justify-around text-center">
                      <div>
                        <div className="text-sm text-muted-foreground mb-1">Before</div>
                        <div className={`text-4xl font-bold ${getScoreColor(result.summary.comfort_score_before)}`}>
                          {result.summary.comfort_score_before}
                        </div>
                      </div>
                      <div className="text-3xl text-muted-foreground">→</div>
                      <div>
                        <div className="text-sm text-muted-foreground mb-1">After</div>
                        <div className={`text-4xl font-bold ${getScoreColor(result.summary.comfort_score_after)}`}>
                          {result.summary.comfort_score_after}
                        </div>
                      </div>
                      <div className="text-emerald-500 text-xl font-bold">
                        +{result.summary.comfort_improvement}
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Health Improvements */}
                {result.summary.health_improvements.length > 0 && (
                  <Card className="border-emerald-500/50">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Heart className="w-5 h-5 text-emerald-500" />
                        Health Improvements
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {result.summary.health_improvements.map((item, i) => (
                          <li key={i} className="flex items-center gap-2 text-sm">
                            <CheckCircle className="w-4 h-4 text-emerald-500" />
                            {item}
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                )}

                {/* Health Concerns */}
                {result.summary.health_concerns.length > 0 && (
                  <Card className="border-amber-500/50">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <AlertTriangle className="w-5 h-5 text-amber-500" />
                        Considerations
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {result.summary.health_concerns.map((item, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm">
                            <AlertTriangle className="w-4 h-4 text-amber-500 mt-0.5" />
                            {item}
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                )}

                {/* Surface Temperatures */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Thermometer className="w-5 h-5" />
                      Surface Temperatures
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Wall (Before)</div>
                        <div className="text-xl font-bold">{result.surface_temperatures.before.wall}°C</div>
                      </div>
                      <div className="p-3 bg-emerald-500/10 rounded">
                        <div className="text-sm text-muted-foreground">Wall (After)</div>
                        <div className="text-xl font-bold text-emerald-500">{result.surface_temperatures.after.wall}°C</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Window (Before)</div>
                        <div className="text-xl font-bold">{result.surface_temperatures.before.window}°C</div>
                      </div>
                      <div className="p-3 bg-emerald-500/10 rounded">
                        <div className="text-sm text-muted-foreground">Window (After)</div>
                        <div className="text-xl font-bold text-emerald-500">{result.surface_temperatures.after.window}°C</div>
                      </div>
                    </div>
                    <div className="mt-4 text-center">
                      <span className="text-emerald-500 font-bold">
                        +{result.surface_temperatures.improvement_celsius.toFixed(1)}°C improvement
                      </span>
                    </div>
                  </CardContent>
                </Card>

                {/* Mould Risk */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Droplets className="w-5 h-5" />
                      Mould Risk Assessment
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className={`p-3 rounded ${
                        result.mould_risk.before.risk_level === 'high' ? 'bg-red-500/10' :
                        result.mould_risk.before.risk_level === 'medium' ? 'bg-amber-500/10' :
                        'bg-emerald-500/10'
                      }`}>
                        <div className="text-sm text-muted-foreground">Before</div>
                        <div className={`text-xl font-bold capitalize ${
                          result.mould_risk.before.risk_level === 'high' ? 'text-red-500' :
                          result.mould_risk.before.risk_level === 'medium' ? 'text-amber-500' :
                          'text-emerald-500'
                        }`}>
                          {result.mould_risk.before.risk_level} risk
                        </div>
                        <div className="text-sm">Score: {result.mould_risk.before.risk_score}</div>
                      </div>
                      <div className={`p-3 rounded ${
                        result.mould_risk.after.risk_level === 'high' ? 'bg-red-500/10' :
                        result.mould_risk.after.risk_level === 'medium' ? 'bg-amber-500/10' :
                        'bg-emerald-500/10'
                      }`}>
                        <div className="text-sm text-muted-foreground">After</div>
                        <div className={`text-xl font-bold capitalize ${
                          result.mould_risk.after.risk_level === 'high' ? 'text-red-500' :
                          result.mould_risk.after.risk_level === 'medium' ? 'text-amber-500' :
                          'text-emerald-500'
                        }`}>
                          {result.mould_risk.after.risk_level} risk
                        </div>
                        <div className="text-sm">Score: {result.mould_risk.after.risk_score}</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Air Quality */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Wind className="w-5 h-5" />
                      Air Quality (CO₂)
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Before</div>
                        <div className="text-xl font-bold">{result.air_quality.before.estimated_co2_ppm} ppm</div>
                        <div className="text-sm capitalize">{result.air_quality.before.air_quality}</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">After</div>
                        <div className="text-xl font-bold">{result.air_quality.after.estimated_co2_ppm} ppm</div>
                        <div className="text-sm capitalize">{result.air_quality.after.air_quality}</div>
                        {result.air_quality.mvhr_installed && (
                          <div className="text-xs text-primary mt-1">MVHR Active</div>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Recommendations */}
                {result.recommendations && result.recommendations.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Recommendations</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {result.recommendations.map((rec, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm">
                            <span className="text-primary">•</span>
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!result && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Heart className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Run simulation to see comfort impact</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default ComfortSimulator;

import React, { useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, Camera, Upload, Thermometer, AlertTriangle, 
  CheckCircle, XCircle, Info, Plus, Trash2, Play
} from 'lucide-react';
import { toast } from 'sonner';

const DEFECT_TYPES = {
  thermal_bridge: { name: 'Thermal Bridge', color: '#ef4444' },
  insulation_gap: { name: 'Insulation Gap', color: '#f59e0b' },
  air_leakage: { name: 'Air Leakage', color: '#3b82f6' },
  moisture_area: { name: 'Moisture Area', color: '#8b5cf6' },
  window_seal: { name: 'Window Seal', color: '#ec4899' },
  roof_defect: { name: 'Roof Defect', color: '#06b6d4' }
};

const ThermalDefectMapping = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const canvasRef = useRef(null);
  
  // Survey type
  const [surveyType, setSurveyType] = useState('internal');
  
  // Temperature data (manual input for rule-based analysis)
  const [tempData, setTempData] = useState({
    min_temp: 12,
    max_temp: 22,
    avg_temp: 18
  });
  
  // Detected spots (user can add manually or from image analysis)
  const [hotSpots, setHotSpots] = useState([]);
  const [coldSpots, setColdSpots] = useState([
    { x: 0.2, y: 0.3, width: 0.15, height: 0.1, temperature: 14, area_percent: 3 },
    { x: 0.7, y: 0.1, width: 0.2, height: 0.08, temperature: 13, area_percent: 2 }
  ]);

  const handleImageUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const addSpot = (type) => {
    const newSpot = {
      x: 0.5,
      y: 0.5,
      width: 0.1,
      height: 0.1,
      temperature: type === 'hot' ? tempData.max_temp - 2 : tempData.min_temp + 2,
      area_percent: 2
    };
    
    if (type === 'hot') {
      setHotSpots([...hotSpots, newSpot]);
    } else {
      setColdSpots([...coldSpots, newSpot]);
    }
  };

  const updateSpot = (type, index, field, value) => {
    if (type === 'hot') {
      const updated = [...hotSpots];
      updated[index] = { ...updated[index], [field]: parseFloat(value) };
      setHotSpots(updated);
    } else {
      const updated = [...coldSpots];
      updated[index] = { ...updated[index], [field]: parseFloat(value) };
      setColdSpots(updated);
    }
  };

  const removeSpot = (type, index) => {
    if (type === 'hot') {
      setHotSpots(hotSpots.filter((_, i) => i !== index));
    } else {
      setColdSpots(coldSpots.filter((_, i) => i !== index));
    }
  };

  const analyzeDefects = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/thermal-defects/analyze`, {
        min_temp: tempData.min_temp,
        max_temp: tempData.max_temp,
        avg_temp: tempData.avg_temp,
        hot_spots: hotSpots,
        cold_spots: coldSpots,
        survey_type: surveyType
      }, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      
      setResult(response.data);
      toast.success('Thermal analysis complete!');
    } catch (error) {
      toast.error('Analysis failed: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const getSeverityBadge = (severity) => {
    switch (severity) {
      case 'critical': return <Badge variant="destructive">CRITICAL</Badge>;
      case 'high': return <Badge className="bg-red-500/20 text-red-500">HIGH</Badge>;
      case 'medium': return <Badge className="bg-amber-500/20 text-amber-500">MEDIUM</Badge>;
      case 'low': return <Badge className="bg-green-500/20 text-green-500">LOW</Badge>;
      default: return <Badge variant="secondary">{severity}</Badge>;
    }
  };

  const getConditionColor = (condition) => {
    switch (condition) {
      case 'poor': return 'text-red-500';
      case 'fair': return 'text-amber-500';
      case 'moderate': return 'text-yellow-500';
      case 'good': return 'text-green-500';
      default: return 'text-muted-foreground';
    }
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Camera className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                THERMAL DEFECT MAPPING
              </span>
            </div>
          </div>
          <Button 
            onClick={analyzeDefects} 
            disabled={loading}
            className="gap-2"
            data-testid="analyze-defects-btn"
          >
            <Play className="w-4 h-4" />
            {loading ? 'Analyzing...' : 'Analyze Defects'}
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Input & Image */}
          <div className="lg:col-span-2 space-y-6">
            {/* Info Banner */}
            <Card className="bg-primary/5 border-primary/20">
              <CardContent className="py-4">
                <div className="flex items-start gap-3">
                  <Info className="w-5 h-5 text-primary mt-0.5" />
                  <div>
                    <p className="font-medium text-sm">Thermal Defect Detection</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      Upload a thermal image and define temperature spots to identify thermal bridges, 
                      insulation gaps, air leakage, and moisture areas. The system uses rule-based 
                      gradient detection to classify and assess defects.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Image Upload */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="w-5 h-5 text-primary" />
                  Thermal Image
                </CardTitle>
                <CardDescription>Upload thermal camera image (optional for visualization)</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="border-2 border-dashed border-border rounded-lg p-8 text-center">
                  {imagePreview ? (
                    <div className="relative">
                      <img 
                        src={imagePreview} 
                        alt="Thermal" 
                        className="max-h-64 mx-auto rounded"
                      />
                      <canvas 
                        ref={canvasRef} 
                        className="absolute inset-0 w-full h-full pointer-events-none"
                      />
                      <Button
                        variant="outline"
                        size="sm"
                        className="mt-4"
                        onClick={() => setImagePreview(null)}
                      >
                        Remove Image
                      </Button>
                    </div>
                  ) : (
                    <div>
                      <Camera className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                      <p className="text-muted-foreground mb-4">
                        Drag and drop a thermal image, or click to browse
                      </p>
                      <Input
                        type="file"
                        accept="image/*"
                        onChange={handleImageUpload}
                        className="max-w-xs mx-auto"
                      />
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Temperature Spots */}
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Thermometer className="w-5 h-5 text-primary" />
                      Temperature Anomalies
                    </CardTitle>
                    <CardDescription>Define hot and cold spots detected in the image</CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={() => addSpot('hot')} className="gap-1">
                      <Plus className="w-4 h-4" />
                      Hot Spot
                    </Button>
                    <Button variant="outline" size="sm" onClick={() => addSpot('cold')} className="gap-1">
                      <Plus className="w-4 h-4" />
                      Cold Spot
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {/* Cold Spots (heat loss indicators for internal survey) */}
                {coldSpots.length > 0 && (
                  <div className="mb-4">
                    <Label className="text-blue-400 mb-2 block">Cold Spots ({coldSpots.length})</Label>
                    <div className="space-y-2">
                      {coldSpots.map((spot, index) => (
                        <div key={index} className="flex items-center gap-2 p-2 bg-blue-500/10 rounded border border-blue-500/30">
                          <span className="text-xs w-8">#{index + 1}</span>
                          <Input
                            type="number"
                            value={spot.temperature}
                            onChange={(e) => updateSpot('cold', index, 'temperature', e.target.value)}
                            className="w-20"
                            placeholder="°C"
                          />
                          <span className="text-xs">°C</span>
                          <Input
                            type="number"
                            step="0.1"
                            value={spot.area_percent}
                            onChange={(e) => updateSpot('cold', index, 'area_percent', e.target.value)}
                            className="w-20"
                            placeholder="Area %"
                          />
                          <span className="text-xs">%</span>
                          <Input
                            type="number"
                            step="0.1"
                            value={spot.x}
                            onChange={(e) => updateSpot('cold', index, 'x', e.target.value)}
                            className="w-16"
                            placeholder="X"
                          />
                          <Input
                            type="number"
                            step="0.1"
                            value={spot.y}
                            onChange={(e) => updateSpot('cold', index, 'y', e.target.value)}
                            className="w-16"
                            placeholder="Y"
                          />
                          <Button variant="ghost" size="icon" onClick={() => removeSpot('cold', index)}>
                            <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                          </Button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Hot Spots */}
                {hotSpots.length > 0 && (
                  <div>
                    <Label className="text-red-400 mb-2 block">Hot Spots ({hotSpots.length})</Label>
                    <div className="space-y-2">
                      {hotSpots.map((spot, index) => (
                        <div key={index} className="flex items-center gap-2 p-2 bg-red-500/10 rounded border border-red-500/30">
                          <span className="text-xs w-8">#{index + 1}</span>
                          <Input
                            type="number"
                            value={spot.temperature}
                            onChange={(e) => updateSpot('hot', index, 'temperature', e.target.value)}
                            className="w-20"
                            placeholder="°C"
                          />
                          <span className="text-xs">°C</span>
                          <Input
                            type="number"
                            step="0.1"
                            value={spot.area_percent}
                            onChange={(e) => updateSpot('hot', index, 'area_percent', e.target.value)}
                            className="w-20"
                            placeholder="Area %"
                          />
                          <span className="text-xs">%</span>
                          <Button variant="ghost" size="icon" onClick={() => removeSpot('hot', index)}>
                            <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                          </Button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {coldSpots.length === 0 && hotSpots.length === 0 && (
                  <p className="text-center text-muted-foreground py-4">
                    Add temperature spots to analyze for defects
                  </p>
                )}
              </CardContent>
            </Card>

            {/* Results */}
            {result && (
              <Card className={result.overall_assessment.priority === 'urgent' ? 'border-red-500/50' : ''}>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    {result.defects_found > 0 ? (
                      <AlertTriangle className="w-5 h-5 text-amber-500" />
                    ) : (
                      <CheckCircle className="w-5 h-5 text-green-500" />
                    )}
                    Analysis Results
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {/* Overall Assessment */}
                  <div className="p-4 bg-secondary/30 rounded-lg mb-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium">Overall Condition</span>
                      <span className={`font-bold text-lg ${getConditionColor(result.overall_assessment.condition)}`}>
                        {result.overall_assessment.condition.toUpperCase()}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground">{result.overall_assessment.description}</p>
                    <p className="text-sm mt-2"><strong>Recommended:</strong> {result.overall_assessment.recommended_action}</p>
                  </div>

                  {/* Temperature Summary */}
                  <div className="grid grid-cols-4 gap-4 mb-6">
                    <div className="p-3 bg-blue-500/10 rounded-lg text-center">
                      <p className="text-2xl font-bold text-blue-500">{result.temperature_summary.min}°C</p>
                      <p className="text-xs text-muted-foreground">Min Temp</p>
                    </div>
                    <div className="p-3 bg-green-500/10 rounded-lg text-center">
                      <p className="text-2xl font-bold text-green-500">{result.temperature_summary.average}°C</p>
                      <p className="text-xs text-muted-foreground">Average</p>
                    </div>
                    <div className="p-3 bg-red-500/10 rounded-lg text-center">
                      <p className="text-2xl font-bold text-red-500">{result.temperature_summary.max}°C</p>
                      <p className="text-xs text-muted-foreground">Max Temp</p>
                    </div>
                    <div className="p-3 bg-amber-500/10 rounded-lg text-center">
                      <p className="text-2xl font-bold text-amber-500">{result.defects_found}</p>
                      <p className="text-xs text-muted-foreground">Defects Found</p>
                    </div>
                  </div>

                  {/* Defects List */}
                  {result.defects && result.defects.length > 0 && (
                    <div className="space-y-3">
                      <h4 className="font-medium">Detected Defects</h4>
                      {result.defects.map((defect, index) => (
                        <div 
                          key={index} 
                          className="p-4 bg-secondary/30 rounded-lg border-l-4"
                          style={{ borderLeftColor: DEFECT_TYPES[defect.type]?.color || '#666' }}
                        >
                          <div className="flex items-start justify-between mb-2">
                            <div>
                              <p className="font-medium">{defect.type_name}</p>
                              <p className="text-xs text-muted-foreground">
                                Position: ({defect.location.x.toFixed(2)}, {defect.location.y.toFixed(2)}) | 
                                Area: {defect.location.area_percent}%
                              </p>
                            </div>
                            <div className="flex items-center gap-2">
                              <span className="text-xs text-muted-foreground">{(defect.confidence * 100).toFixed(0)}% conf.</span>
                              {getSeverityBadge(defect.severity)}
                            </div>
                          </div>
                          
                          <p className="text-sm text-muted-foreground mb-3">{defect.description}</p>
                          
                          {/* Temperature Info */}
                          <div className="flex gap-4 text-sm mb-3">
                            <span>Spot: <strong>{defect.temperature.spot_temp}°C</strong></span>
                            <span>Diff: <strong>{defect.temperature.difference}°C</strong></span>
                          </div>
                          
                          {/* Remediation */}
                          <div className="pt-3 border-t border-border">
                            <p className="text-xs font-medium text-muted-foreground mb-1">Remediation Options:</p>
                            <ul className="text-xs space-y-1">
                              {defect.remediation.slice(0, 3).map((rem, i) => (
                                <li key={i} className="text-muted-foreground">• {rem}</li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Column - Settings */}
          <div className="space-y-6">
            {/* Survey Settings */}
            <Card>
              <CardHeader>
                <CardTitle>Survey Settings</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Survey Type</Label>
                  <Select value={surveyType} onValueChange={setSurveyType}>
                    <SelectTrigger data-testid="survey-type-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="internal">Internal Survey</SelectItem>
                      <SelectItem value="external">External Survey</SelectItem>
                    </SelectContent>
                  </Select>
                  <p className="text-xs text-muted-foreground">
                    {surveyType === 'internal' 
                      ? 'Cold spots indicate heat loss / air infiltration'
                      : 'Hot spots indicate heat escaping the building'
                    }
                  </p>
                </div>
              </CardContent>
            </Card>

            {/* Temperature Range */}
            <Card>
              <CardHeader>
                <CardTitle>Temperature Range</CardTitle>
                <CardDescription>Set the temperature bounds from the thermal image</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Minimum Temperature (°C)</Label>
                  <Input
                    type="number"
                    value={tempData.min_temp}
                    onChange={(e) => setTempData({ ...tempData, min_temp: parseFloat(e.target.value) })}
                    data-testid="min-temp"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Maximum Temperature (°C)</Label>
                  <Input
                    type="number"
                    value={tempData.max_temp}
                    onChange={(e) => setTempData({ ...tempData, max_temp: parseFloat(e.target.value) })}
                    data-testid="max-temp"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Average Temperature (°C)</Label>
                  <Input
                    type="number"
                    value={tempData.avg_temp}
                    onChange={(e) => setTempData({ ...tempData, avg_temp: parseFloat(e.target.value) })}
                    data-testid="avg-temp"
                  />
                </div>
              </CardContent>
            </Card>

            {/* Defect Types Reference */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Defect Types</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {Object.entries(DEFECT_TYPES).map(([key, value]) => (
                  <div key={key} className="flex items-center gap-2">
                    <div 
                      className="w-3 h-3 rounded-full" 
                      style={{ backgroundColor: value.color }}
                    />
                    <span className="text-xs">{value.name}</span>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● THERMAL MAPPING</span>
        <span className="text-muted-foreground">|</span>
        <span>Survey: {surveyType}</span>
        <span className="text-muted-foreground">|</span>
        <span>Spots: {hotSpots.length + coldSpots.length}</span>
        <span className="text-muted-foreground">|</span>
        <span>Range: {tempData.min_temp}°C - {tempData.max_temp}°C</span>
      </div>
    </div>
  );
};

export default ThermalDefectMapping;

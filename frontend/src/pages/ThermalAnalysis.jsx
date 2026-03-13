import React, { useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft, Camera, Upload, Thermometer, AlertTriangle, CheckCircle, Image, Wind, Layers } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const COMMON_DEFECTS = [
  { id: 'thermal_bridge', name: 'Thermal Bridges', icon: Layers, description: 'Linear heat loss at junctions and structural elements' },
  { id: 'insulation_defect', name: 'Insulation Defects', icon: Thermometer, description: 'Gaps, compression or missing insulation' },
  { id: 'air_leakage', name: 'Air Leakage', icon: Wind, description: 'Drafts and infiltration points' }
];

const ThermalAnalysis = () => {
  const [loading, setLoading] = useState(false);
  const [imageType, setImageType] = useState('exterior');
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (!file.type.startsWith('image/')) {
        toast.error('Please select an image file');
        return;
      }
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setAnalysisResult(null);
    }
  };

  const analyzeImage = async () => {
    if (!selectedFile) {
      toast.error('Please select an image first');
      return;
    }

    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await axios.post(
        `${API}/thermal-image/analyze?image_type=${imageType}`,
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' }
        }
      );
      setAnalysisResult(response.data);
      toast.success('Analysis complete');
    } catch (error) {
      toast.error('Analysis failed');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'good': return 'text-emerald-500 bg-emerald-500/10';
      case 'moderate': return 'text-amber-500 bg-amber-500/10';
      case 'significant': return 'text-orange-500 bg-orange-500/10';
      case 'severe': return 'text-red-500 bg-red-500/10';
      default: return 'text-muted-foreground bg-muted';
    }
  };

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'high': return 'text-red-500';
      case 'medium': return 'text-amber-500';
      case 'low': return 'text-emerald-500';
      default: return 'text-muted-foreground';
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
              <Camera className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                THERMAL IMAGE ANALYSIS
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            THERMAL IMAGE ANALYSIS
          </h1>
          <p className="text-muted-foreground">
            Upload thermal images from FLIR or similar cameras to detect thermal bridges, insulation defects, and air leakage zones
          </p>
        </div>

        {/* What we detect section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          {COMMON_DEFECTS.map((defect) => (
            <Card key={defect.id} className="bg-card border-border">
              <CardContent className="p-4">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-primary/10 rounded-sm">
                    <defect.icon className="w-5 h-5 text-primary" />
                  </div>
                  <div>
                    <p className="font-semibold">{defect.name}</p>
                    <p className="text-xs text-muted-foreground">{defect.description}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Upload Section */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Upload Thermal Image</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Image Type</Label>
                  <Select value={imageType} onValueChange={setImageType}>
                    <SelectTrigger data-testid="image-type-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="exterior">Exterior (Outside of building)</SelectItem>
                      <SelectItem value="interior">Interior (Inside of building)</SelectItem>
                    </SelectContent>
                  </Select>
                  <p className="text-xs text-muted-foreground">
                    {imageType === 'exterior' 
                      ? 'Hot spots indicate heat escaping through the building envelope' 
                      : 'Cold spots indicate heat loss and potential thermal bridges'}
                  </p>
                </div>

                <div 
                  className="border-2 border-dashed border-border rounded-lg p-8 text-center cursor-pointer hover:border-primary/50 transition-colors"
                  onClick={() => fileInputRef.current?.click()}
                  data-testid="upload-dropzone"
                >
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileSelect}
                    accept="image/*"
                    className="hidden"
                    data-testid="file-input"
                  />
                  {previewUrl ? (
                    <div className="space-y-4">
                      <img 
                        src={previewUrl} 
                        alt="Thermal preview" 
                        className="max-h-64 mx-auto rounded"
                      />
                      <p className="text-sm text-muted-foreground">
                        {selectedFile?.name} ({(selectedFile?.size / 1024).toFixed(1)} KB)
                      </p>
                    </div>
                  ) : (
                    <>
                      <Upload className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                      <p className="text-sm text-muted-foreground">
                        Click to upload or drag and drop
                      </p>
                      <p className="text-xs text-muted-foreground mt-1">
                        Supports JPEG, PNG, TIFF from FLIR, Seek, or similar cameras
                      </p>
                    </>
                  )}
                </div>

                <Button 
                  onClick={analyzeImage} 
                  className="w-full" 
                  disabled={loading || !selectedFile}
                  data-testid="analyze-btn"
                >
                  {loading ? 'Analyzing...' : 'Analyze Thermal Image'}
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Results Section */}
          <div className="space-y-6">
            {analysisResult && analysisResult.status === 'success' && (
              <>
                {/* Performance Score */}
                <Card className={`border-2 ${getSeverityColor(analysisResult.summary.severity).replace('text-', 'border-').replace('/10', '/30')}`}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Thermal Performance</span>
                      <span className={`px-3 py-1 rounded text-sm ${getSeverityColor(analysisResult.summary.severity)}`}>
                        {analysisResult.summary.severity?.toUpperCase()}
                      </span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center mb-6">
                      <div className="text-5xl font-bold mb-2">
                        {analysisResult.performance_score}
                      </div>
                      <div className="text-sm text-muted-foreground">Performance Score (0-100)</div>
                    </div>
                    
                    <div className="grid grid-cols-3 gap-4 text-center">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-2xl font-bold text-red-500">
                          {analysisResult.thermal_bridges?.length || 0}
                        </div>
                        <div className="text-xs text-muted-foreground">Thermal Bridges</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-2xl font-bold text-amber-500">
                          {analysisResult.insulation_defects?.length || 0}
                        </div>
                        <div className="text-xs text-muted-foreground">Insulation Defects</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-2xl font-bold text-blue-500">
                          {analysisResult.air_leakage_zones?.length || 0}
                        </div>
                        <div className="text-xs text-muted-foreground">Air Leakage Zones</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Temperature Analysis */}
                <Card>
                  <CardHeader>
                    <CardTitle>Temperature Distribution</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Avg Temperature Index</div>
                        <div className="text-xl font-bold">{analysisResult.temperature_analysis?.average_temperature_index || 0}</div>
                      </div>
                      <div className="p-3 bg-muted rounded">
                        <div className="text-sm text-muted-foreground">Uniformity Score</div>
                        <div className="text-xl font-bold">{analysisResult.temperature_analysis?.uniformity_score || 0}%</div>
                      </div>
                      <div className="p-3 bg-blue-500/10 rounded">
                        <div className="text-sm text-muted-foreground">Cold Areas</div>
                        <div className="text-xl font-bold text-blue-500">{analysisResult.temperature_analysis?.cold_area_percentage || 0}%</div>
                      </div>
                      <div className="p-3 bg-red-500/10 rounded">
                        <div className="text-sm text-muted-foreground">Hot Areas</div>
                        <div className="text-xl font-bold text-red-500">{analysisResult.temperature_analysis?.hot_area_percentage || 0}%</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Thermal Bridges */}
                {analysisResult.thermal_bridges?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Layers className="w-5 h-5 text-red-500" />
                        Thermal Bridges Detected
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {analysisResult.thermal_bridges.map((bridge, i) => (
                          <div key={i} className="p-3 bg-muted rounded">
                            <div className="flex items-center justify-between mb-1">
                              <span className="font-medium capitalize">{bridge.type} Junction</span>
                              <span className={`px-2 py-0.5 rounded text-xs ${
                                bridge.severity === 'high' ? 'bg-red-500/20 text-red-400' : 'bg-amber-500/20 text-amber-400'
                              }`}>
                                {bridge.severity}
                              </span>
                            </div>
                            <p className="text-sm text-muted-foreground">{bridge.description}</p>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Insulation Defects */}
                {analysisResult.insulation_defects?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Thermometer className="w-5 h-5 text-amber-500" />
                        Insulation Defects
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {analysisResult.insulation_defects.slice(0, 5).map((defect, i) => (
                          <div key={i} className="p-3 bg-muted rounded">
                            <div className="flex items-center justify-between mb-1">
                              <span className="font-medium capitalize">{defect.type?.replace('_', ' ')}</span>
                              <span className={`px-2 py-0.5 rounded text-xs ${
                                defect.severity === 'high' ? 'bg-red-500/20 text-red-400' : 'bg-amber-500/20 text-amber-400'
                              }`}>
                                ΔT: {defect.temperature_difference}°
                              </span>
                            </div>
                            <p className="text-sm text-muted-foreground">{defect.description}</p>
                          </div>
                        ))}
                        {analysisResult.insulation_defects.length > 5 && (
                          <p className="text-sm text-muted-foreground text-center">
                            +{analysisResult.insulation_defects.length - 5} more defects detected
                          </p>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Air Leakage */}
                {analysisResult.air_leakage_zones?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Wind className="w-5 h-5 text-blue-500" />
                        Air Leakage Zones
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {analysisResult.air_leakage_zones.slice(0, 5).map((zone, i) => (
                          <div key={i} className="p-3 bg-muted rounded">
                            <div className="flex items-center justify-between mb-1">
                              <span className="font-medium capitalize">{zone.type} - {zone.location?.replace('_', ' ')}</span>
                              <span className={`px-2 py-0.5 rounded text-xs ${
                                zone.severity === 'high' ? 'bg-red-500/20 text-red-400' : 'bg-amber-500/20 text-amber-400'
                              }`}>
                                {zone.severity}
                              </span>
                            </div>
                            <p className="text-sm text-muted-foreground">{zone.description}</p>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Recommendations */}
                {analysisResult.recommendations?.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <CheckCircle className="w-5 h-5 text-emerald-500" />
                        Recommendations
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {analysisResult.recommendations.map((rec, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm">
                            <AlertTriangle className="w-4 h-4 text-amber-500 mt-0.5 flex-shrink-0" />
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                )}
              </>
            )}

            {!analysisResult && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Image className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Upload a thermal image to see the analysis</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default ThermalAnalysis;

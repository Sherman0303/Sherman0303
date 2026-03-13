import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, FileText, Download, Building2, 
  Thermometer, DollarSign, Home, AlertTriangle
} from 'lucide-react';
import { toast } from 'sonner';

const Reports = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const navigate = useNavigate();
  const [technicalReport, setTechnicalReport] = useState(null);
  const [homeownerReport, setHomeownerReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    fetchReports();
  }, [buildingId]);

  const fetchReports = async () => {
    try {
      const [techResponse, homeResponse] = await Promise.all([
        axios.get(`${API}/buildings/${buildingId}/report?report_type=technical`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`${API}/buildings/${buildingId}/report?report_type=homeowner`, {
          headers: { Authorization: `Bearer ${token}` }
        })
      ]);
      setTechnicalReport(techResponse.data);
      setHomeownerReport(homeResponse.data);
    } catch (error) {
      toast.error('Failed to load reports');
      navigate(`/building/${buildingId}/analysis`);
    }
    setLoading(false);
  };

  const downloadPDF = async () => {
    setDownloading(true);
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}/report/pdf`, {
        headers: { Authorization: `Bearer ${token}` },
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `building_report_${buildingId.slice(0, 8)}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      toast.success('PDF downloaded successfully');
    } catch (error) {
      toast.error('Failed to download PDF');
    }
    setDownloading(false);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const getEpcColor = (rating) => {
    const colors = {
      'A+': 'bg-green-600', 'A': 'bg-green-500', 'B': 'bg-lime-500',
      'C': 'bg-yellow-500', 'D': 'bg-orange-400', 'E': 'bg-orange-500',
      'F': 'bg-red-400', 'G': 'bg-red-500'
    };
    return colors[rating] || 'bg-gray-500';
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to={`/building/${buildingId}/analysis`}>
              <Button variant="ghost" size="icon">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <FileText className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                REPORTS
              </span>
            </div>
          </div>
          <Button onClick={downloadPDF} disabled={downloading} className="gap-2" data-testid="download-pdf-btn">
            <Download className="w-4 h-4" />
            {downloading ? 'Generating...' : 'Download PDF'}
          </Button>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <Tabs defaultValue="technical" className="space-y-6">
          <TabsList className="bg-card border border-border">
            <TabsTrigger value="technical" data-testid="technical-report-tab">Technical Report</TabsTrigger>
            <TabsTrigger value="homeowner" data-testid="homeowner-report-tab">Homeowner Summary</TabsTrigger>
          </TabsList>

          {/* Technical Report */}
          <TabsContent value="technical">
            {technicalReport && (
              <div className="space-y-6">
                <Card className="bg-card border-border">
                  <CardHeader className="border-b border-border">
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle 
                          className="text-2xl uppercase"
                          style={{ fontFamily: 'Barlow Condensed' }}
                        >
                          {technicalReport.title}
                        </CardTitle>
                        <CardDescription>
                          Generated: {new Date(technicalReport.generated_at).toLocaleString()}
                        </CardDescription>
                      </div>
                      <Badge variant="outline">Technical Assessment</Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="p-6 space-y-8">
                    {/* Building Summary */}
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4 flex items-center gap-2"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        <Building2 className="w-5 h-5 text-primary" />
                        Building Summary
                      </h3>
                      <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-4">
                        {Object.entries(technicalReport.building_summary || {}).map(([key, value]) => (
                          <div key={key} className="p-3 bg-secondary/30 rounded-sm border border-border">
                            <p className="text-xs text-muted-foreground uppercase">{key.replace(/_/g, ' ')}</p>
                            <p className="font-mono-data text-sm">{value}</p>
                          </div>
                        ))}
                      </div>
                    </section>

                    {/* Climate Conditions */}
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4 flex items-center gap-2"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        <Thermometer className="w-5 h-5 text-primary" />
                        Climate Conditions
                      </h3>
                      <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-4">
                        <div className="p-3 bg-secondary/30 rounded-sm border border-border">
                          <p className="text-xs text-muted-foreground uppercase">Heating Degree Days</p>
                          <p className="font-mono-data text-lg">{technicalReport.climate_conditions?.heating_degree_days}</p>
                        </div>
                        <div className="p-3 bg-secondary/30 rounded-sm border border-border">
                          <p className="text-xs text-muted-foreground uppercase">Avg Temperature</p>
                          <p className="font-mono-data text-lg">{technicalReport.climate_conditions?.avg_temperature}°C</p>
                        </div>
                        <div className="p-3 bg-secondary/30 rounded-sm border border-border">
                          <p className="text-xs text-muted-foreground uppercase">Avg Humidity</p>
                          <p className="font-mono-data text-lg">{technicalReport.climate_conditions?.avg_humidity}%</p>
                        </div>
                        <div className="p-3 bg-secondary/30 rounded-sm border border-border">
                          <p className="text-xs text-muted-foreground uppercase">Solar Radiation</p>
                          <p className="font-mono-data text-lg">{technicalReport.climate_conditions?.solar_radiation} W/m²</p>
                        </div>
                      </div>
                    </section>

                    {/* Thermal Analysis */}
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        Thermal Analysis
                      </h3>
                      <div className="grid md:grid-cols-2 gap-6">
                        <div>
                          <h4 className="text-sm font-semibold mb-3">U-Values</h4>
                          <div className="space-y-2">
                            {Object.entries(technicalReport.thermal_analysis?.u_values || {}).filter(([k]) => k !== 'calibration_method').map(([key, value]) => (
                              <div key={key} className="flex justify-between p-2 bg-secondary/30 rounded-sm">
                                <span className="text-sm capitalize">{key.replace(/_/g, ' ')}</span>
                                <span className="font-mono-data">{typeof value === 'number' ? value.toFixed(3) : value} W/(m²·K)</span>
                              </div>
                            ))}
                          </div>
                        </div>
                        <div>
                          <h4 className="text-sm font-semibold mb-3">Heat Losses</h4>
                          <div className="space-y-2">
                            {Object.entries(technicalReport.thermal_analysis?.heat_losses || {}).slice(0, 6).map(([key, value]) => (
                              <div key={key} className="flex justify-between p-2 bg-secondary/30 rounded-sm">
                                <span className="text-sm capitalize">{key.replace(/_/g, ' ').replace('w', '')}</span>
                                <span className="font-mono-data">{Math.round(value)} W</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                    </section>

                    {/* Energy Performance */}
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        Energy Performance
                      </h3>
                      <div className="grid sm:grid-cols-3 gap-4">
                        <div className="p-4 bg-primary/10 rounded-sm border border-primary/30 text-center">
                          <p className="text-xs text-muted-foreground uppercase">Annual Demand</p>
                          <p className="font-mono-data text-2xl font-bold">{Math.round(technicalReport.energy_performance?.annual_demand_kwh || 0).toLocaleString()}</p>
                          <p className="text-xs text-muted-foreground">kWh/year</p>
                        </div>
                        <div className="p-4 bg-secondary/30 rounded-sm border border-border text-center">
                          <p className="text-xs text-muted-foreground uppercase">Energy Intensity</p>
                          <p className="font-mono-data text-2xl font-bold">{Math.round(technicalReport.energy_performance?.energy_intensity_kwh_m2 || 0)}</p>
                          <p className="text-xs text-muted-foreground">kWh/m²/year</p>
                        </div>
                        <div className="p-4 bg-secondary/30 rounded-sm border border-border text-center">
                          <p className="text-xs text-muted-foreground uppercase">CO₂ Emissions</p>
                          <p className="font-mono-data text-2xl font-bold">{Math.round(technicalReport.energy_performance?.co2_emissions_kg || 0).toLocaleString()}</p>
                          <p className="text-xs text-muted-foreground">kg CO₂/year</p>
                        </div>
                      </div>
                    </section>

                    {/* EPC Rating */}
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        Energy Rating
                      </h3>
                      <div className="flex items-center gap-6">
                        <div className={`text-4xl font-bold font-mono-data px-6 py-4 rounded-sm ${getEpcColor(technicalReport.epc_rating)}`}>
                          {technicalReport.epc_rating}
                        </div>
                        <div>
                          <p className="text-muted-foreground">
                            Current estimated EPC rating based on calculated energy intensity
                          </p>
                        </div>
                      </div>
                    </section>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>

          {/* Homeowner Report */}
          <TabsContent value="homeowner">
            {homeownerReport && (
              <Card className="bg-card border-border">
                <CardHeader className="border-b border-border">
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle 
                        className="text-2xl uppercase"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        {homeownerReport.title}
                      </CardTitle>
                      <CardDescription>
                        Generated: {new Date(homeownerReport.generated_at).toLocaleString()}
                      </CardDescription>
                    </div>
                    <Badge>Homeowner Summary</Badge>
                  </div>
                </CardHeader>
                <CardContent className="p-6 space-y-8">
                  {/* Your Home */}
                  <section>
                    <h3 
                      className="text-lg font-semibold uppercase mb-4 flex items-center gap-2"
                      style={{ fontFamily: 'Barlow Condensed' }}
                    >
                      <Home className="w-5 h-5 text-primary" />
                      Your Home
                    </h3>
                    <div className="grid sm:grid-cols-3 gap-4">
                      <div className="p-4 bg-secondary/30 rounded-sm border border-border text-center">
                        <p className="text-xs text-muted-foreground uppercase">Location</p>
                        <p className="font-semibold">{homeownerReport.your_home?.location}</p>
                      </div>
                      <div className="p-4 bg-secondary/30 rounded-sm border border-border text-center">
                        <p className="text-xs text-muted-foreground uppercase">Energy Rating</p>
                        <div className={`inline-block text-2xl font-bold font-mono-data px-4 py-2 rounded-sm ${getEpcColor(homeownerReport.your_home?.energy_rating)}`}>
                          {homeownerReport.your_home?.energy_rating}
                        </div>
                      </div>
                      <div className="p-4 bg-secondary/30 rounded-sm border border-border text-center">
                        <p className="text-xs text-muted-foreground uppercase">Health Score</p>
                        <p className="text-2xl font-bold font-mono-data text-primary">{homeownerReport.your_home?.health_score}</p>
                      </div>
                    </div>
                  </section>

                  {/* Energy Costs */}
                  <section>
                    <h3 
                      className="text-lg font-semibold uppercase mb-4 flex items-center gap-2"
                      style={{ fontFamily: 'Barlow Condensed' }}
                    >
                      <DollarSign className="w-5 h-5 text-primary" />
                      Energy Costs
                    </h3>
                    <div className="grid sm:grid-cols-2 gap-4">
                      <div className="p-4 bg-red-500/10 rounded-sm border border-red-500/30 text-center">
                        <p className="text-xs text-muted-foreground uppercase">Annual Energy Use</p>
                        <p className="text-2xl font-bold font-mono-data">{homeownerReport.energy_costs?.annual_energy_use}</p>
                      </div>
                      <div className="p-4 bg-red-500/10 rounded-sm border border-red-500/30 text-center">
                        <p className="text-xs text-muted-foreground uppercase">Estimated Annual Cost</p>
                        <p className="text-2xl font-bold font-mono-data text-red-400">{homeownerReport.energy_costs?.estimated_annual_cost}</p>
                      </div>
                    </div>
                  </section>

                  {/* Key Issues */}
                  {homeownerReport.key_issues && homeownerReport.key_issues.length > 0 && (
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4 flex items-center gap-2 text-yellow-500"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        <AlertTriangle className="w-5 h-5" />
                        Key Issues Found
                      </h3>
                      <div className="space-y-2">
                        {homeownerReport.key_issues.map((issue, index) => (
                          <div 
                            key={index}
                            className="flex items-center gap-3 p-3 bg-yellow-500/10 rounded-sm border border-yellow-500/30"
                          >
                            <AlertTriangle className="w-5 h-5 text-yellow-500 shrink-0" />
                            <span>{issue}</span>
                          </div>
                        ))}
                      </div>
                    </section>
                  )}

                  {/* Recommended Improvements */}
                  {homeownerReport.recommended_improvements && homeownerReport.recommended_improvements.length > 0 && (
                    <section>
                      <h3 
                        className="text-lg font-semibold uppercase mb-4"
                        style={{ fontFamily: 'Barlow Condensed' }}
                      >
                        Recommended Improvements
                      </h3>
                      <div className="grid sm:grid-cols-2 gap-4">
                        {homeownerReport.recommended_improvements.map((improvement, index) => (
                          <Card key={index} className="bg-secondary/30 border-border">
                            <CardContent className="p-4">
                              <h4 className="font-semibold mb-2">{improvement.name}</h4>
                              <div className="space-y-2 text-sm">
                                <div className="flex justify-between">
                                  <span className="text-muted-foreground">Savings</span>
                                  <span className="text-green-500 font-mono-data">{improvement.savings}</span>
                                </div>
                                <div className="flex justify-between">
                                  <span className="text-muted-foreground">Cost</span>
                                  <span className="font-mono-data">{improvement.cost}</span>
                                </div>
                                <div className="flex justify-between">
                                  <span className="text-muted-foreground">Payback</span>
                                  <span className="font-mono-data">{improvement.payback}</span>
                                </div>
                              </div>
                            </CardContent>
                          </Card>
                        ))}
                      </div>
                    </section>
                  )}
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● REPORTS</span>
        <span className="text-muted-foreground">|</span>
        <span>Building: {technicalReport?.building_summary?.name}</span>
        <span className="text-muted-foreground">|</span>
        <span>EPC: {technicalReport?.epc_rating}</span>
      </div>
    </div>
  );
};

export default Reports;

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { 
  ArrowLeft, FileText, Download, Settings, Eye, 
  Building, User, Briefcase, Palette, Image,
  CheckCircle, ChevronRight, Loader2
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const REPORT_STYLES = [
  { 
    id: 'professional', 
    name: 'Professional', 
    description: 'Clean, technical format for professional assessments',
    color: '#0066CC'
  },
  { 
    id: 'client_friendly', 
    name: 'Client Friendly', 
    description: 'Easy-to-understand format with visual indicators',
    color: '#008855'
  },
  { 
    id: 'detailed', 
    name: 'Detailed Technical', 
    description: 'Comprehensive report with all technical data',
    color: '#333333'
  }
];

const REPORT_SECTIONS = [
  { id: 'executive_summary', name: 'Executive Summary', default: true },
  { id: 'building_description', name: 'Building Description', default: true },
  { id: 'thermal_analysis', name: 'Thermal Analysis', default: true },
  { id: 'heat_loss_breakdown', name: 'Heat Loss Breakdown', default: true },
  { id: 'condensation_risk', name: 'Condensation Risk', default: true },
  { id: 'moisture_analysis', name: 'Moisture Analysis', default: false },
  { id: 'thermal_images', name: 'Thermal Images', default: false },
  { id: 'retrofit_recommendations', name: 'Retrofit Recommendations', default: true },
  { id: 'cost_estimates', name: 'Cost Estimates', default: true },
  { id: 'energy_savings', name: 'Energy Savings Projection', default: true },
  { id: 'payback_analysis', name: 'Payback Analysis', default: false },
  { id: 'epc_comparison', name: 'EPC Rating Comparison', default: true },
  { id: 'next_steps', name: 'Recommended Next Steps', default: true },
  { id: 'disclaimer', name: 'Disclaimer', default: true }
];

const ClientReportGenerator = () => {
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [buildings, setBuildings] = useState([]);
  const [selectedBuilding, setSelectedBuilding] = useState('');
  const [buildingData, setBuildingData] = useState(null);
  const [activeTab, setActiveTab] = useState('content');

  // Report configuration
  const [reportStyle, setReportStyle] = useState('professional');
  const [selectedSections, setSelectedSections] = useState(
    REPORT_SECTIONS.filter(s => s.default).map(s => s.id)
  );
  
  // Client info
  const [clientName, setClientName] = useState('');
  const [clientEmail, setClientEmail] = useState('');
  const [clientAddress, setClientAddress] = useState('');
  
  // Consultant info
  const [consultantName, setConsultantName] = useState('');
  const [consultantCompany, setConsultantCompany] = useState('');
  const [consultantPhone, setConsultantPhone] = useState('');
  const [consultantEmail, setConsultantEmail] = useState('');
  
  // Branding
  const [primaryColor, setPrimaryColor] = useState('#0066CC');
  const [includeCompanyLogo, setIncludeCompanyLogo] = useState(false);
  const [customFooter, setCustomFooter] = useState('');

  // Currency
  const [currency, setCurrency] = useState('EUR');
  const [currencySymbol, setCurrencySymbol] = useState('€');

  useEffect(() => {
    loadBuildings();
  }, []);

  useEffect(() => {
    if (selectedBuilding) {
      loadBuildingData(selectedBuilding);
    }
  }, [selectedBuilding]);

  const loadBuildings = async () => {
    try {
      const token = localStorage.getItem('bpd_token');
      console.log('Loading buildings, token exists:', !!token);
      if (!token) return;
      
      const res = await axios.get(`${API}/buildings`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      console.log('Buildings loaded:', res.data?.length, res.data);
      setBuildings(res.data || []);
    } catch (e) {
      console.error('Failed to load buildings:', e);
    }
  };

  const loadBuildingData = async (buildingId) => {
    setLoading(true);
    try {
      const token = localStorage.getItem('bpd_token');
      const res = await axios.get(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBuildingData(res.data);
      
      // Auto-set address if available
      if (res.data?.input_data?.name) {
        setClientAddress(res.data.input_data.name);
      }
      
      // Auto-set currency based on country
      const country = res.data?.input_data?.country;
      if (country) {
        setCurrencyFromCountry(country);
      }
    } catch (e) {
      toast.error('Failed to load building data');
    } finally {
      setLoading(false);
    }
  };

  const setCurrencyFromCountry = (country) => {
    const currencyMap = {
      'United Kingdom': { code: 'GBP', symbol: '£' },
      'UK': { code: 'GBP', symbol: '£' },
      'United States': { code: 'USD', symbol: '$' },
      'USA': { code: 'USD', symbol: '$' },
      'Romania': { code: 'RON', symbol: 'lei' },
      'Poland': { code: 'PLN', symbol: 'zł' },
      'Czech Republic': { code: 'CZK', symbol: 'Kč' },
      'Hungary': { code: 'HUF', symbol: 'Ft' },
      'Switzerland': { code: 'CHF', symbol: 'CHF' },
      'Sweden': { code: 'SEK', symbol: 'kr' },
      'Norway': { code: 'NOK', symbol: 'kr' },
      'Denmark': { code: 'DKK', symbol: 'kr' },
      'Japan': { code: 'JPY', symbol: '¥' },
      'Australia': { code: 'AUD', symbol: 'A$' },
      'Canada': { code: 'CAD', symbol: 'C$' }
    };
    
    const curr = currencyMap[country];
    if (curr) {
      setCurrency(curr.code);
      setCurrencySymbol(curr.symbol);
    } else {
      // Default to EUR for other countries
      setCurrency('EUR');
      setCurrencySymbol('€');
    }
  };

  const toggleSection = (sectionId) => {
    setSelectedSections(prev => 
      prev.includes(sectionId)
        ? prev.filter(s => s !== sectionId)
        : [...prev, sectionId]
    );
  };

  const generateReport = async () => {
    if (!selectedBuilding) {
      toast.error('Please select a building first');
      return;
    }
    
    setGenerating(true);
    try {
      const token = localStorage.getItem('bpd_token');
      
      // Request comprehensive PDF report from backend
      const response = await axios.get(
        `${API}/buildings/${selectedBuilding}/report/comprehensive-pdf`,
        {
          headers: { Authorization: `Bearer ${token}` },
          responseType: 'blob'
        }
      );
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      const buildingName = buildings.find(b => b.building_id === selectedBuilding)?.input_data?.name || selectedBuilding.substring(0, 8);
      link.setAttribute('download', `RetrofitIQ_Report_${buildingName.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      toast.success('Comprehensive report generated and downloaded!');
    } catch (e) {
      toast.error('Failed to generate report');
      console.error(e);
    } finally {
      setGenerating(false);
    }
  };

  const getEPCColor = (rating) => {
    const colors = {
      'A+': '#00A651', 'A': '#00A651', 'B': '#8CC63F',
      'C': '#F7EC13', 'D': '#F7941D', 'E': '#F26522',
      'F': '#ED1C24', 'G': '#B90018'
    };
    return colors[rating] || '#666666';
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
              <FileText className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                CLIENT REPORT GENERATOR
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            GENERATE CLIENT REPORT
          </h1>
          <p className="text-muted-foreground">
            Create professional multi-page PDF reports for your clients
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Left Column - Configuration */}
          <div className="lg:col-span-2 space-y-6">
            {/* Building Selection */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Building className="w-5 h-5" />
                  Select Building
                </CardTitle>
              </CardHeader>
              <CardContent>
                <Select value={selectedBuilding} onValueChange={setSelectedBuilding}>
                  <SelectTrigger data-testid="building-select">
                    <SelectValue placeholder="Select a building project" />
                  </SelectTrigger>
                  <SelectContent>
                    {buildings.map(b => (
                      <SelectItem key={b.building_id} value={b.building_id}>
                        {b.input_data?.name || b.building_id}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                
                {buildingData && (
                  <div className="mt-4 p-4 bg-muted rounded-lg">
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-muted-foreground">Location:</span>
                        <span className="ml-2 font-medium">
                          {buildingData.input_data?.city}, {buildingData.input_data?.country}
                        </span>
                      </div>
                      <div>
                        <span className="text-muted-foreground">Type:</span>
                        <span className="ml-2 font-medium">{buildingData.input_data?.building_type}</span>
                      </div>
                      <div>
                        <span className="text-muted-foreground">Floor Area:</span>
                        <span className="ml-2 font-medium">{buildingData.input_data?.total_floor_area_m2} m²</span>
                      </div>
                      <div>
                        <span className="text-muted-foreground">EPC Rating:</span>
                        <Badge 
                          style={{ backgroundColor: getEPCColor(buildingData.analysis_results?.epc_rating) }}
                          className="ml-2"
                        >
                          {buildingData.analysis_results?.epc_rating || 'N/A'}
                        </Badge>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList className="grid grid-cols-4 w-full">
                <TabsTrigger value="content">
                  <FileText className="w-4 h-4 mr-1" />
                  Content
                </TabsTrigger>
                <TabsTrigger value="client">
                  <User className="w-4 h-4 mr-1" />
                  Client
                </TabsTrigger>
                <TabsTrigger value="consultant">
                  <Briefcase className="w-4 h-4 mr-1" />
                  Consultant
                </TabsTrigger>
                <TabsTrigger value="branding">
                  <Palette className="w-4 h-4 mr-1" />
                  Branding
                </TabsTrigger>
              </TabsList>

              {/* Content Configuration */}
              <TabsContent value="content" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Report Style</CardTitle>
                    <CardDescription>Choose the overall format of your report</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-4">
                      {REPORT_STYLES.map(style => (
                        <div
                          key={style.id}
                          className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
                            reportStyle === style.id 
                              ? 'border-primary bg-primary/5' 
                              : 'border-border hover:border-primary/50'
                          }`}
                          onClick={() => setReportStyle(style.id)}
                        >
                          <div 
                            className="w-8 h-8 rounded mb-2"
                            style={{ backgroundColor: style.color }}
                          />
                          <div className="font-medium text-sm">{style.name}</div>
                          <div className="text-xs text-muted-foreground mt-1">
                            {style.description}
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Report Sections</CardTitle>
                    <CardDescription>Select which sections to include in the report</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-3">
                      {REPORT_SECTIONS.map(section => (
                        <div
                          key={section.id}
                          className={`p-3 rounded-lg border flex items-center justify-between cursor-pointer transition-all ${
                            selectedSections.includes(section.id)
                              ? 'border-primary bg-primary/5'
                              : 'border-border hover:border-primary/30'
                          }`}
                          onClick={() => toggleSection(section.id)}
                        >
                          <span className="text-sm">{section.name}</span>
                          {selectedSections.includes(section.id) && (
                            <CheckCircle className="w-4 h-4 text-primary" />
                          )}
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Client Info */}
              <TabsContent value="client" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Client Information</CardTitle>
                    <CardDescription>Details to appear on the report cover</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <Label>Client Name</Label>
                      <Input 
                        value={clientName}
                        onChange={e => setClientName(e.target.value)}
                        placeholder="e.g., Mr. John Smith"
                        data-testid="client-name-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Client Email</Label>
                      <Input 
                        type="email"
                        value={clientEmail}
                        onChange={e => setClientEmail(e.target.value)}
                        placeholder="client@example.com"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Property Address</Label>
                      <Input 
                        value={clientAddress}
                        onChange={e => setClientAddress(e.target.value)}
                        placeholder="Full property address"
                      />
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Currency Settings</CardTitle>
                    <CardDescription>Currency for cost estimates in the report</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Currency Code</Label>
                        <Select value={currency} onValueChange={setCurrency}>
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="EUR">EUR (Euro)</SelectItem>
                            <SelectItem value="GBP">GBP (British Pound)</SelectItem>
                            <SelectItem value="USD">USD (US Dollar)</SelectItem>
                            <SelectItem value="RON">RON (Romanian Leu)</SelectItem>
                            <SelectItem value="PLN">PLN (Polish Zloty)</SelectItem>
                            <SelectItem value="CHF">CHF (Swiss Franc)</SelectItem>
                            <SelectItem value="SEK">SEK (Swedish Krona)</SelectItem>
                            <SelectItem value="AUD">AUD (Australian Dollar)</SelectItem>
                            <SelectItem value="CAD">CAD (Canadian Dollar)</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                      <div className="space-y-2">
                        <Label>Currency Symbol</Label>
                        <Input 
                          value={currencySymbol}
                          onChange={e => setCurrencySymbol(e.target.value)}
                          placeholder="€"
                        />
                      </div>
                    </div>
                    <p className="text-xs text-muted-foreground mt-2">
                      Currency is auto-set based on building location. Override manually if needed.
                    </p>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Consultant Info */}
              <TabsContent value="consultant" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Consultant Information</CardTitle>
                    <CardDescription>Your details as the report author</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <Label>Your Name</Label>
                      <Input 
                        value={consultantName}
                        onChange={e => setConsultantName(e.target.value)}
                        placeholder="e.g., Jane Doe"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Company Name</Label>
                      <Input 
                        value={consultantCompany}
                        onChange={e => setConsultantCompany(e.target.value)}
                        placeholder="e.g., ABC Energy Consultants"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Phone</Label>
                        <Input 
                          value={consultantPhone}
                          onChange={e => setConsultantPhone(e.target.value)}
                          placeholder="+44 123 456 7890"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Email</Label>
                        <Input 
                          type="email"
                          value={consultantEmail}
                          onChange={e => setConsultantEmail(e.target.value)}
                          placeholder="you@company.com"
                        />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Branding */}
              <TabsContent value="branding" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Report Branding</CardTitle>
                    <CardDescription>Customize the visual appearance</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <Label>Primary Color</Label>
                      <div className="flex gap-3">
                        <Input 
                          type="color"
                          value={primaryColor}
                          onChange={e => setPrimaryColor(e.target.value)}
                          className="w-16 h-10 p-1"
                        />
                        <Input 
                          value={primaryColor}
                          onChange={e => setPrimaryColor(e.target.value)}
                          placeholder="#0066CC"
                          className="flex-1"
                        />
                      </div>
                    </div>

                    <Separator />

                    <div className="flex items-center justify-between">
                      <div>
                        <Label>Include Company Logo</Label>
                        <p className="text-xs text-muted-foreground">Add your logo to the report header</p>
                      </div>
                      <Switch 
                        checked={includeCompanyLogo}
                        onCheckedChange={setIncludeCompanyLogo}
                      />
                    </div>

                    {includeCompanyLogo && (
                      <div className="p-4 border-2 border-dashed border-border rounded-lg text-center">
                        <Image className="w-8 h-8 mx-auto text-muted-foreground mb-2" />
                        <p className="text-sm text-muted-foreground">
                          Logo upload coming soon
                        </p>
                      </div>
                    )}

                    <Separator />

                    <div className="space-y-2">
                      <Label>Custom Footer Text</Label>
                      <Textarea 
                        value={customFooter}
                        onChange={e => setCustomFooter(e.target.value)}
                        placeholder="Optional text to appear in the report footer..."
                        rows={2}
                      />
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>

          {/* Right Column - Preview & Actions */}
          <div className="space-y-6">
            {/* Preview Card */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Eye className="w-5 h-5" />
                  Report Preview
                </CardTitle>
              </CardHeader>
              <CardContent>
                {buildingData ? (
                  <div className="space-y-4">
                    <div 
                      className="p-4 rounded-lg text-white text-center"
                      style={{ backgroundColor: primaryColor }}
                    >
                      <div className="text-lg font-bold">Building Performance</div>
                      <div className="text-sm opacity-90">Assessment Report</div>
                    </div>
                    
                    <div className="text-sm space-y-2">
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Building:</span>
                        <span className="font-medium">{buildingData.input_data?.name || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Sections:</span>
                        <span className="font-medium">{selectedSections.length}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Style:</span>
                        <span className="font-medium capitalize">{reportStyle.replace('_', ' ')}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Currency:</span>
                        <span className="font-medium">{currencySymbol} ({currency})</span>
                      </div>
                    </div>

                    <Separator />

                    <div className="text-xs text-muted-foreground">
                      <div>Prepared for: {clientName || 'Client Name'}</div>
                      <div>Prepared by: {consultantName || 'Consultant Name'}</div>
                      {consultantCompany && <div>{consultantCompany}</div>}
                    </div>
                  </div>
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <FileText className="w-10 h-10 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">Select a building to preview</p>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Generate Button */}
            <Button 
              className="w-full h-12"
              onClick={generateReport}
              disabled={!selectedBuilding || generating}
              data-testid="generate-report-btn"
            >
              {generating ? (
                <>
                  <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Download className="w-5 h-5 mr-2" />
                  Generate & Download PDF
                </>
              )}
            </Button>

            {/* Section Summary */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Included Sections</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-1 text-xs">
                  {REPORT_SECTIONS.filter(s => selectedSections.includes(s.id)).map(section => (
                    <div key={section.id} className="flex items-center gap-2">
                      <CheckCircle className="w-3 h-3 text-primary" />
                      <span>{section.name}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Quick Tips */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Tips</CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-muted-foreground space-y-2">
                <p>• Include thermal images for a more comprehensive report</p>
                <p>• Add retrofit analysis before generating for cost estimates</p>
                <p>• Client-friendly format is best for homeowner reports</p>
                <p>• Professional format includes more technical detail</p>
              </CardContent>
            </Card>
          </div>
        </div>
        
        {/* Bottom Navigation */}
        <div className="fixed bottom-0 left-0 right-0 bg-card/95 backdrop-blur-md border-t border-border py-4 px-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <Link to="/retrofit-work-plan">
              <Button variant="outline" data-testid="nav-back-workplan">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back: Work Plan
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Step 6 of 6</span>
              <div className="flex gap-1">
                {[1,2,3,4,5,6].map(step => (
                  <div 
                    key={step} 
                    className={`w-2 h-2 rounded-full bg-primary`}
                  />
                ))}
              </div>
            </div>
            <Link to="/dashboard">
              <Button data-testid="nav-finish-dashboard">
                <CheckCircle className="w-4 h-4 mr-2" /> Complete & Return to Dashboard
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

export default ClientReportGenerator;

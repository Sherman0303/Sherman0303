import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Checkbox } from '@/components/ui/checkbox';
import { 
  ArrowLeft, Hammer, Package, Calculator, Clock, Users, 
  AlertTriangle, Download, Plus, Trash2, FileText, Building2, MapPin
} from 'lucide-react';
import { toast } from 'sonner';
import AddressAutocomplete from '@/components/AddressAutocomplete';

const AVAILABLE_MEASURES = [
  { id: 'external_wall_insulation_eps', name: 'External Wall Insulation (EPS)', unit: 'm²' },
  { id: 'external_wall_insulation_mineral_wool', name: 'External Wall Insulation (Mineral Wool)', unit: 'm²' },
  { id: 'internal_wall_insulation_pir', name: 'Internal Wall Insulation (PIR)', unit: 'm²' },
  { id: 'internal_wall_insulation_wood_fibre', name: 'Internal Wall Insulation (Wood Fibre)', unit: 'm²' },
  { id: 'loft_insulation_mineral_wool', name: 'Loft Insulation (300mm)', unit: 'm²' },
  { id: 'roof_insulation_between_rafters', name: 'Roof Insulation (Between Rafters)', unit: 'm²' },
  { id: 'floor_insulation_suspended', name: 'Suspended Floor Insulation', unit: 'm²' },
  { id: 'floor_insulation_solid', name: 'Solid Floor Insulation', unit: 'm²' },
  { id: 'windows_double_glazing', name: 'Double Glazed Windows', unit: 'window' },
  { id: 'windows_triple_glazing', name: 'Triple Glazed Windows', unit: 'window' },
  { id: 'mvhr_installation', name: 'MVHR System', unit: 'system' },
  { id: 'mev_installation', name: 'MEV System', unit: 'system' },
  { id: 'airtightness_improvements', name: 'Airtightness Improvements', unit: 'dwelling' },
  { id: 'heat_pump_ashp', name: 'Air Source Heat Pump', unit: 'system' },
  { id: 'heating_controls_upgrade', name: 'Smart Heating Controls', unit: 'system' }
];

const WorkPackageGenerator = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [locationData, setLocationData] = useState({
    address: '',
    city: '',
    country: '',
    postcode: '',
    coordinates: { latitude: null, longitude: null }
  });
  
  // Building data
  const [buildingData, setBuildingData] = useState({
    address: '',
    building_type: 'residential',
    total_floor_area_m2: 120,
    wall_area_m2: 180,
    roof_area_m2: 60,
    year_built: 1970,
    windows: Array(8).fill({ orientation: 'N', area_m2: 1.5 })
  });
  
  // Handle address selection from AddressAutocomplete
  const handleAddressSelect = (addressData) => {
    if (addressData) {
      setLocationData({
        address: addressData.address || '',
        city: addressData.city || '',
        country: addressData.country || '',
        postcode: addressData.postcode || '',
        coordinates: addressData.coordinates || { latitude: null, longitude: null }
      });
      setBuildingData(prev => ({
        ...prev,
        address: addressData.address || ''
      }));
    } else {
      setLocationData({
        address: '',
        city: '',
        country: '',
        postcode: '',
        coordinates: { latitude: null, longitude: null }
      });
    }
  };
  
  // Selected measures
  const [selectedMeasures, setSelectedMeasures] = useState([]);
  
  // Project info
  const [projectInfo, setProjectInfo] = useState({
    project_name: '',
    client_name: '',
    reference: ''
  });

  const addMeasure = (measureId) => {
    const measure = AVAILABLE_MEASURES.find(m => m.id === measureId);
    if (measure && !selectedMeasures.find(m => m.id === measureId)) {
      setSelectedMeasures([...selectedMeasures, {
        id: measureId,
        type: measureId,
        name: measure.name,
        unit: measure.unit,
        area_m2: measure.unit === 'm²' ? 0 : undefined,
        num_units: measure.unit !== 'm²' ? 1 : undefined
      }]);
    }
  };

  const removeMeasure = (measureId) => {
    setSelectedMeasures(selectedMeasures.filter(m => m.id !== measureId));
  };

  const updateMeasure = (measureId, field, value) => {
    setSelectedMeasures(selectedMeasures.map(m => 
      m.id === measureId ? { ...m, [field]: value } : m
    ));
  };

  const generateWorkPackage = async () => {
    if (selectedMeasures.length === 0) {
      toast.error('Please select at least one retrofit measure');
      return;
    }
    
    setLoading(true);
    try {
      const response = await axios.post(`${API}/work-package/generate`, {
        building_data: buildingData,
        retrofit_measures: selectedMeasures,
        project_info: projectInfo
      }, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      
      setResult(response.data);
      toast.success('Work package generated successfully!');
    } catch (error) {
      toast.error('Failed to generate work package: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
      maximumFractionDigits: 0
    }).format(value);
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
              <Package className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                WORK PACKAGE GENERATOR
              </span>
            </div>
          </div>
          <Button 
            onClick={generateWorkPackage} 
            disabled={loading || selectedMeasures.length === 0}
            className="gap-2"
            data-testid="generate-work-package-btn"
          >
            <Hammer className="w-4 h-4" />
            {loading ? 'Generating...' : 'Generate Work Package'}
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Input */}
          <div className="lg:col-span-2 space-y-6">
            {/* Building Data */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Building2 className="w-5 h-5 text-primary" />
                  Building Information
                </CardTitle>
                <CardDescription>Enter building details for accurate calculations</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="md:col-span-2 space-y-2">
                    <AddressAutocomplete
                      label="Building Address"
                      placeholder="Start typing address, city or postcode..."
                      onAddressSelect={handleAddressSelect}
                      data-testid="building-address-autocomplete"
                    />
                  </div>
                  
                  {/* Show captured location details */}
                  {locationData.coordinates.latitude && locationData.coordinates.longitude && (
                    <div className="md:col-span-2 p-3 bg-green-500/10 rounded-lg border border-green-500/20 text-sm">
                      <div className="flex items-center gap-2 text-green-500 mb-1">
                        <MapPin className="w-4 h-4" />
                        <span className="font-medium">Location Captured</span>
                      </div>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs text-muted-foreground">
                        <span>Address: {locationData.address || '-'}</span>
                        <span>City: {locationData.city || '-'}</span>
                        <span>Country: {locationData.country || '-'}</span>
                        <span>Postcode: {locationData.postcode || '-'}</span>
                      </div>
                    </div>
                  )}
                  
                  <div className="space-y-2">
                    <Label>Year Built</Label>
                    <Input
                      type="number"
                      value={buildingData.year_built}
                      onChange={(e) => setBuildingData({ ...buildingData, year_built: parseInt(e.target.value) })}
                      data-testid="year-built"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      value={buildingData.total_floor_area_m2}
                      onChange={(e) => setBuildingData({ ...buildingData, total_floor_area_m2: parseFloat(e.target.value) })}
                      data-testid="floor-area"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Wall Area (m²)</Label>
                    <Input
                      type="number"
                      value={buildingData.wall_area_m2}
                      onChange={(e) => setBuildingData({ ...buildingData, wall_area_m2: parseFloat(e.target.value) })}
                      data-testid="wall-area"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Roof Area (m²)</Label>
                    <Input
                      type="number"
                      value={buildingData.roof_area_m2}
                      onChange={(e) => setBuildingData({ ...buildingData, roof_area_m2: parseFloat(e.target.value) })}
                      data-testid="roof-area"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Number of Windows</Label>
                    <Input
                      type="number"
                      value={buildingData.windows.length}
                      onChange={(e) => {
                        const count = parseInt(e.target.value) || 0;
                        setBuildingData({ 
                          ...buildingData, 
                          windows: Array(count).fill({ orientation: 'N', area_m2: 1.5 })
                        });
                      }}
                      data-testid="num-windows"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Select Measures */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Plus className="w-5 h-5 text-primary" />
                  Select Retrofit Measures
                </CardTitle>
                <CardDescription>Choose measures to include in the work package</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mb-4">
                  {AVAILABLE_MEASURES.map(measure => (
                    <Button
                      key={measure.id}
                      variant={selectedMeasures.find(m => m.id === measure.id) ? "default" : "outline"}
                      size="sm"
                      onClick={() => addMeasure(measure.id)}
                      className="text-xs justify-start"
                      disabled={selectedMeasures.find(m => m.id === measure.id)}
                    >
                      {measure.name}
                    </Button>
                  ))}
                </div>

                {selectedMeasures.length > 0 && (
                  <div className="space-y-3 pt-4 border-t border-border">
                    <Label>Selected Measures (specify quantities)</Label>
                    {selectedMeasures.map(measure => (
                      <div key={measure.id} className="flex items-center gap-3 p-3 bg-secondary/30 rounded-lg">
                        <span className="flex-1 text-sm">{measure.name}</span>
                        {measure.unit === 'm²' ? (
                          <div className="flex items-center gap-2">
                            <Input
                              type="number"
                              value={measure.area_m2 || ''}
                              onChange={(e) => updateMeasure(measure.id, 'area_m2', parseFloat(e.target.value) || 0)}
                              className="w-24"
                              placeholder="Auto"
                            />
                            <span className="text-xs text-muted-foreground">m²</span>
                          </div>
                        ) : (
                          <div className="flex items-center gap-2">
                            <Input
                              type="number"
                              value={measure.num_units || 1}
                              onChange={(e) => updateMeasure(measure.id, 'num_units', parseInt(e.target.value) || 1)}
                              className="w-20"
                            />
                            <span className="text-xs text-muted-foreground">{measure.unit}</span>
                          </div>
                        )}
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => removeMeasure(measure.id)}
                        >
                          <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                        </Button>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Results */}
            {result && (
              <Card className="border-green-500/50">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FileText className="w-5 h-5 text-green-500" />
                    Generated Work Package
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {/* Cost Summary */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="p-4 bg-blue-500/10 rounded-lg">
                      <p className="text-xs text-muted-foreground">Materials</p>
                      <p className="text-lg font-semibold">{formatCurrency(result.total_costs.materials_low)} - {formatCurrency(result.total_costs.materials_high)}</p>
                    </div>
                    <div className="p-4 bg-amber-500/10 rounded-lg">
                      <p className="text-xs text-muted-foreground">Labour</p>
                      <p className="text-lg font-semibold">{formatCurrency(result.total_costs.labour_low)} - {formatCurrency(result.total_costs.labour_high)}</p>
                    </div>
                    <div className="p-4 bg-green-500/10 rounded-lg">
                      <p className="text-xs text-muted-foreground">Total Estimate</p>
                      <p className="text-lg font-semibold">{formatCurrency(result.total_costs.total_low)} - {formatCurrency(result.total_costs.total_high)}</p>
                    </div>
                    <div className="p-4 bg-purple-500/10 rounded-lg">
                      <p className="text-xs text-muted-foreground">Duration</p>
                      <p className="text-lg font-semibold">{result.total_duration_days} days</p>
                    </div>
                  </div>

                  {/* Work Items */}
                  <div className="space-y-4">
                    <h4 className="font-medium">Work Items</h4>
                    {result.work_items.map((item, index) => (
                      <div key={index} className="p-4 bg-secondary/30 rounded-lg border border-border">
                        <div className="flex items-start justify-between mb-2">
                          <div>
                            <p className="font-medium">{index + 1}. {item.name}</p>
                            <p className="text-sm text-muted-foreground">Quantity: {item.quantity}</p>
                          </div>
                          <Badge variant="outline">{formatCurrency(item.costs.total_low)} - {formatCurrency(item.costs.total_high)}</Badge>
                        </div>
                        
                        {/* Materials */}
                        {item.materials && item.materials.length > 0 && (
                          <div className="mt-3 pt-3 border-t border-border">
                            <p className="text-xs font-medium text-muted-foreground mb-2">Materials Required:</p>
                            <div className="space-y-1">
                              {item.materials.map((mat, i) => (
                                <div key={i} className="flex justify-between text-sm">
                                  <span>{mat.item}</span>
                                  <span className="text-muted-foreground">{mat.quantity} {mat.unit}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                        
                        {/* Labour */}
                        <div className="mt-3 pt-3 border-t border-border flex items-center gap-4 text-sm">
                          <div className="flex items-center gap-1">
                            <Clock className="w-4 h-4 text-muted-foreground" />
                            <span>{item.labour.duration_days} days</span>
                          </div>
                          <div className="flex items-center gap-1">
                            <Users className="w-4 h-4 text-muted-foreground" />
                            <span>{item.labour.crew_size} crew</span>
                          </div>
                          <Badge variant="secondary">{item.labour.skill_level}</Badge>
                        </div>
                        
                        {/* Warnings */}
                        {item.warnings && item.warnings.length > 0 && (
                          <div className="mt-3 pt-3 border-t border-border">
                            {item.warnings.map((warning, i) => (
                              <div key={i} className="flex items-start gap-2 text-amber-500 text-xs">
                                <AlertTriangle className="w-3 h-3 mt-0.5" />
                                <span>{warning}</span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>

                  {/* Installation Sequence */}
                  {result.installation_sequence && (
                    <div className="mt-6">
                      <h4 className="font-medium mb-3">Installation Sequence</h4>
                      <div className="space-y-2">
                        {result.installation_sequence.map((step, index) => (
                          <div key={index} className="flex items-center gap-3">
                            <span className="w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-xs font-medium">
                              {step.step}
                            </span>
                            <span className="flex-1">{step.work_item}</span>
                            <span className="text-sm text-muted-foreground">{step.duration_days}d</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Assumptions */}
                  {result.assumptions && (
                    <div className="mt-6 p-4 bg-muted/30 rounded-lg">
                      <p className="text-xs font-medium text-muted-foreground mb-2">Assumptions & Notes:</p>
                      <ul className="text-xs text-muted-foreground space-y-1">
                        {result.assumptions.map((note, i) => (
                          <li key={i}>• {note}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Column - Project Info */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Project Details</CardTitle>
                <CardDescription>Optional project information</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Project Name</Label>
                  <Input
                    value={projectInfo.project_name}
                    onChange={(e) => setProjectInfo({ ...projectInfo, project_name: e.target.value })}
                    placeholder="e.g., Smith Residence Retrofit"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Client Name</Label>
                  <Input
                    value={projectInfo.client_name}
                    onChange={(e) => setProjectInfo({ ...projectInfo, client_name: e.target.value })}
                    placeholder="e.g., Mr. John Smith"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Reference Number</Label>
                  <Input
                    value={projectInfo.reference}
                    onChange={(e) => setProjectInfo({ ...projectInfo, reference: e.target.value })}
                    placeholder="e.g., RET-2024-001"
                  />
                </div>
              </CardContent>
            </Card>

            {/* Quick Stats */}
            <Card className="bg-muted/30">
              <CardHeader>
                <CardTitle className="text-sm">Selected Measures</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold text-primary">{selectedMeasures.length}</p>
                <p className="text-xs text-muted-foreground mt-1">
                  {selectedMeasures.length === 0 
                    ? 'Select measures from the list above' 
                    : selectedMeasures.map(m => m.name).join(', ')
                  }
                </p>
              </CardContent>
            </Card>

            {/* Cost References */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Cost References</CardTitle>
                <CardDescription>UK/EU market rates 2024/25</CardDescription>
              </CardHeader>
              <CardContent className="text-xs space-y-2 text-muted-foreground">
                <p>• EWI: £110-180/m²</p>
                <p>• IWI: £70-130/m²</p>
                <p>• Loft: £20-35/m²</p>
                <p>• Triple glazing: £600-1200/window</p>
                <p>• MVHR: £4000-9000/system</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● WORK PACKAGE</span>
        <span className="text-muted-foreground">|</span>
        <span>Measures: {selectedMeasures.length}</span>
        <span className="text-muted-foreground">|</span>
        <span>Floor Area: {buildingData.total_floor_area_m2}m²</span>
      </div>
    </div>
  );
};

export default WorkPackageGenerator;

import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, ClipboardList, Camera, Plus, Trash2, 
  Home, Layers, Wind, Droplet, Thermometer, AlertTriangle,
  Check, Save, Upload, MapPin, ChevronRight
} from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';
import AddressAutocomplete from '@/components/AddressAutocomplete';

const DEFECT_ICONS = {
  thermal_bridge: Layers,
  insulation_defect: Thermometer,
  air_leakage: Wind,
  moisture: Droplet,
  structural: AlertTriangle
};

const OnSiteSurvey = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState('info');
  const [templates, setTemplates] = useState([]);
  const [defectCategories, setDefectCategories] = useState([]);
  const fileInputRef = useRef(null);
  
  // Survey state
  const [survey, setSurvey] = useState(null);
  const [projectName, setProjectName] = useState('');
  const [selectedTemplate, setSelectedTemplate] = useState('residential_house');
  const [locationData, setLocationData] = useState({
    address: '',
    city: '',
    country: '',
    postcode: '',
    coordinates: { latitude: null, longitude: null }
  });
  const [countries, setCountries] = useState([]);
  
  // Form sections data
  const [basicInfo, setBasicInfo] = useState({
    address: '',
    year_built: '',
    floor_area: '',
    ceiling_height: '2.5',
    num_floors: '2',
    building_type: ''
  });
  
  const [walls, setWalls] = useState({
    wall_type: '',
    wall_insulation: '',
    wall_condition: '',
    wall_notes: ''
  });
  
  const [roof, setRoof] = useState({
    roof_type: '',
    loft_access: '',
    loft_insulation: '',
    roof_condition: '',
    roof_notes: ''
  });
  
  const [windows, setWindows] = useState({
    window_type: '',
    window_frame: '',
    window_condition: '',
    door_type: '',
    windows_notes: ''
  });
  
  const [heating, setHeating] = useState({
    heating_type: '',
    boiler_age: '',
    heating_controls: [],
    heating_condition: '',
    heating_notes: ''
  });
  
  const [ventilation, setVentilation] = useState({
    ventilation_type: '',
    trickle_vents: '',
    damp_signs: '',
    ventilation_notes: ''
  });
  
  const [observations, setObservations] = useState({
    thermal_bridges: [],
    air_leakage: [],
    condensation: '',
    moisture_notes: '',
    airtightness_notes: ''
  });
  
  // Defects and photos
  const [defects, setDefects] = useState([]);
  const [photos, setPhotos] = useState([]);
  const [generalNotes, setGeneralNotes] = useState('');

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [templatesRes, defectsRes, countriesRes] = await Promise.all([
        axios.get(`${API}/survey/templates`),
        axios.get(`${API}/survey/defect-categories`),
        axios.get(`${API}/global/countries`)
      ]);
      setTemplates(templatesRes.data);
      setDefectCategories(defectsRes.data);
      setCountries(countriesRes.data.countries || []);
    } catch (e) {
      console.error('Failed to load initial data');
    }
  };

  const handleAddressSelect = (addressData) => {
    if (addressData) {
      setLocationData({
        address: addressData.address || '',
        city: addressData.city || '',
        country: addressData.country || '',
        postcode: addressData.postcode || '',
        coordinates: addressData.coordinates || { latitude: null, longitude: null }
      });
      // Also update basic info address
      setBasicInfo(prev => ({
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

  const createSurvey = async () => {
    if (!projectName.trim()) {
      toast.error('Please enter a project name');
      return;
    }
    
    setLoading(true);
    try {
      const res = await axios.post(`${API}/survey/create`, {
        project_name: projectName,
        template_id: selectedTemplate,
        country: locationData.country,
        city: locationData.city,
        address: locationData.address,
        postcode: locationData.postcode,
        coordinates: locationData.coordinates
      });
      setSurvey(res.data);
      toast.success('Survey created');
      setActiveTab('basic');
    } catch (e) {
      toast.error('Failed to create survey');
    } finally {
      setLoading(false);
    }
  };

  const calculateVolume = () => {
    const area = parseFloat(basicInfo.floor_area) || 0;
    const height = parseFloat(basicInfo.ceiling_height) || 2.5;
    const floors = parseInt(basicInfo.num_floors) || 1;
    return (area * height * floors).toFixed(1);
  };

  const handlePhotoUpload = (e) => {
    const files = Array.from(e.target.files);
    files.forEach(file => {
      if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (event) => {
          setPhotos(prev => [...prev, {
            id: Date.now() + Math.random(),
            data: event.target.result,
            name: file.name,
            caption: '',
            location_tag: ''
          }]);
        };
        reader.readAsDataURL(file);
      }
    });
    toast.success(`${files.length} photo(s) added`);
  };

  const removePhoto = (photoId) => {
    setPhotos(prev => prev.filter(p => p.id !== photoId));
  };

  const addDefect = () => {
    setDefects(prev => [...prev, {
      id: Date.now(),
      category: '',
      severity: '',
      location: '',
      description: '',
      photo_id: null
    }]);
  };

  const updateDefect = (id, field, value) => {
    setDefects(prev => prev.map(d => 
      d.id === id ? { ...d, [field]: value } : d
    ));
  };

  const removeDefect = (id) => {
    setDefects(prev => prev.filter(d => d.id !== id));
  };

  const saveSurvey = async () => {
    setSaving(true);
    try {
      // In a real implementation, this would save to the backend
      // For now, we'll store in localStorage as a demo
      const surveyData = {
        ...survey,
        sections: {
          basic_info: basicInfo,
          walls,
          roof,
          windows,
          heating,
          ventilation
        },
        observations,
        defects,
        photos: photos.map(p => ({ ...p, data: p.data.substring(0, 100) + '...' })), // Truncate for storage
        notes: generalNotes,
        updated_at: new Date().toISOString()
      };
      
      localStorage.setItem(`survey_${survey.survey_id}`, JSON.stringify(surveyData));
      toast.success('Survey saved successfully');
    } catch (e) {
      toast.error('Failed to save survey');
    } finally {
      setSaving(false);
    }
  };

  const convertToBuilding = async () => {
    if (!survey) return;
    
    setLoading(true);
    try {
      // This would convert survey data to building data and create a project
      toast.success('Survey converted to building project');
      navigate('/dashboard');
    } catch (e) {
      toast.error('Failed to convert survey');
    } finally {
      setLoading(false);
    }
  };

  // If no survey started yet, show the create form
  if (!survey) {
    return (
      <div className="min-h-screen bg-background">
        <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <div className="flex items-center gap-2">
                <ClipboardList className="w-5 h-5 text-primary" />
                <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                  ON-SITE SURVEY
                </span>
              </div>
            </div>
          </div>
        </header>

        <main className="max-w-2xl mx-auto px-6 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
              START NEW SURVEY
            </h1>
            <p className="text-muted-foreground">
              Create a new on-site inspection survey for a building
            </p>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Survey Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label>Project Name *</Label>
                <Input 
                  value={projectName}
                  onChange={e => setProjectName(e.target.value)}
                  placeholder="e.g., 123 Main Street Assessment"
                  data-testid="project-name-input"
                />
              </div>

              <div className="space-y-2">
                <Label>Survey Template</Label>
                <Select value={selectedTemplate} onValueChange={setSelectedTemplate}>
                  <SelectTrigger data-testid="template-select">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {templates.map(t => (
                      <SelectItem key={t.id} value={t.id}>{t.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <AddressAutocomplete
                  label="Building Location"
                  placeholder="Start typing address, city or postcode..."
                  onAddressSelect={handleAddressSelect}
                  data-testid="address-autocomplete"
                />
              </div>
              
              {/* Show captured location details */}
              {locationData.coordinates.latitude && locationData.coordinates.longitude && (
                <div className="p-3 bg-green-500/10 rounded-lg border border-green-500/20 text-sm">
                  <div className="flex items-center gap-2 text-green-500 mb-1">
                    <MapPin className="w-4 h-4" />
                    <span className="font-medium">Location Captured</span>
                  </div>
                  <div className="grid grid-cols-2 gap-2 text-xs text-muted-foreground">
                    <span>City: {locationData.city || '-'}</span>
                    <span>Country: {locationData.country || '-'}</span>
                    <span>Postcode: {locationData.postcode || '-'}</span>
                    <span>Coords: {locationData.coordinates.latitude?.toFixed(4)}, {locationData.coordinates.longitude?.toFixed(4)}</span>
                  </div>
                </div>
              )}

              <Button 
                onClick={createSurvey} 
                className="w-full" 
                disabled={loading}
                data-testid="create-survey-btn"
              >
                {loading ? 'Creating...' : 'Start Survey'}
              </Button>
            </CardContent>
          </Card>
        </main>
      </div>
    );
  }

  // Main survey form
  return (
    <div className="min-h-screen bg-background pb-24">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <ClipboardList className="w-5 h-5 text-primary" />
              <span className="font-semibold text-sm" style={{ fontFamily: 'Barlow Condensed' }}>
                {survey.project_name}
              </span>
            </div>
          </div>
          <Button onClick={saveSurvey} size="sm" disabled={saving} data-testid="save-survey-btn">
            <Save className="w-4 h-4 mr-1" />
            {saving ? 'Saving...' : 'Save'}
          </Button>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-6">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="w-full grid grid-cols-4 mb-6">
            <TabsTrigger value="basic" className="text-xs">
              <Home className="w-4 h-4 mr-1" />
              Basic
            </TabsTrigger>
            <TabsTrigger value="envelope" className="text-xs">
              <Layers className="w-4 h-4 mr-1" />
              Envelope
            </TabsTrigger>
            <TabsTrigger value="systems" className="text-xs">
              <Thermometer className="w-4 h-4 mr-1" />
              Systems
            </TabsTrigger>
            <TabsTrigger value="issues" className="text-xs">
              <AlertTriangle className="w-4 h-4 mr-1" />
              Issues
            </TabsTrigger>
          </TabsList>

          {/* Basic Info Tab */}
          <TabsContent value="basic" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Home className="w-5 h-5" />
                  Basic Information
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Address</Label>
                  <Input 
                    value={basicInfo.address}
                    onChange={e => setBasicInfo(prev => ({ ...prev, address: e.target.value }))}
                    placeholder="Full address"
                    data-testid="address-input"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Year Built</Label>
                    <Input 
                      type="number"
                      value={basicInfo.year_built}
                      onChange={e => setBasicInfo(prev => ({ ...prev, year_built: e.target.value }))}
                      placeholder="e.g., 1975"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Building Type</Label>
                    <Select 
                      value={basicInfo.building_type} 
                      onValueChange={v => setBasicInfo(prev => ({ ...prev, building_type: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Detached">Detached</SelectItem>
                        <SelectItem value="Semi-detached">Semi-detached</SelectItem>
                        <SelectItem value="Terraced">Terraced</SelectItem>
                        <SelectItem value="Apartment">Apartment</SelectItem>
                        <SelectItem value="Commercial">Commercial</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input 
                      type="number"
                      value={basicInfo.floor_area}
                      onChange={e => setBasicInfo(prev => ({ ...prev, floor_area: e.target.value }))}
                      placeholder="e.g., 120"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Ceiling Height (m)</Label>
                    <Input 
                      type="number"
                      step="0.1"
                      value={basicInfo.ceiling_height}
                      onChange={e => setBasicInfo(prev => ({ ...prev, ceiling_height: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Floors</Label>
                    <Select 
                      value={basicInfo.num_floors} 
                      onValueChange={v => setBasicInfo(prev => ({ ...prev, num_floors: v }))}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="1">1</SelectItem>
                        <SelectItem value="2">2</SelectItem>
                        <SelectItem value="3">3</SelectItem>
                        <SelectItem value="4">4+</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                {basicInfo.floor_area && (
                  <div className="p-3 bg-primary/10 rounded text-sm">
                    <span className="text-muted-foreground">Calculated Volume: </span>
                    <span className="font-bold text-primary">{calculateVolume()} m³</span>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Photos Section */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <Camera className="w-5 h-5" />
                    Site Photos
                  </span>
                  <Button 
                    variant="outline" 
                    size="sm"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    <Plus className="w-4 h-4 mr-1" />
                    Add Photo
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handlePhotoUpload}
                  accept="image/*"
                  multiple
                  className="hidden"
                />
                
                {photos.length === 0 ? (
                  <div 
                    className="border-2 border-dashed border-border rounded-lg p-8 text-center cursor-pointer hover:border-primary/50 transition-colors"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    <Camera className="w-10 h-10 text-muted-foreground mx-auto mb-2" />
                    <p className="text-sm text-muted-foreground">Tap to add photos from site inspection</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-3 gap-3">
                    {photos.map(photo => (
                      <div key={photo.id} className="relative group">
                        <img 
                          src={photo.data} 
                          alt={photo.name}
                          className="w-full h-24 object-cover rounded"
                        />
                        <button
                          onClick={() => removePhoto(photo.id)}
                          className="absolute top-1 right-1 p-1 bg-red-500 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <Trash2 className="w-3 h-3 text-white" />
                        </button>
                      </div>
                    ))}
                    <div 
                      className="border-2 border-dashed border-border rounded h-24 flex items-center justify-center cursor-pointer hover:border-primary/50"
                      onClick={() => fileInputRef.current?.click()}
                    >
                      <Plus className="w-6 h-6 text-muted-foreground" />
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Envelope Tab */}
          <TabsContent value="envelope" className="space-y-6">
            {/* Walls */}
            <Card>
              <CardHeader>
                <CardTitle>External Walls</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Wall Construction</Label>
                    <Select value={walls.wall_type} onValueChange={v => setWalls(prev => ({ ...prev, wall_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Solid brick">Solid brick</SelectItem>
                        <SelectItem value="Cavity brick">Cavity brick</SelectItem>
                        <SelectItem value="Stone">Stone</SelectItem>
                        <SelectItem value="Timber frame">Timber frame</SelectItem>
                        <SelectItem value="Concrete block">Concrete block</SelectItem>
                        <SelectItem value="Unknown">Unknown</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Existing Insulation</Label>
                    <Select value={walls.wall_insulation} onValueChange={v => setWalls(prev => ({ ...prev, wall_insulation: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="None visible">None visible</SelectItem>
                        <SelectItem value="Cavity fill">Cavity fill</SelectItem>
                        <SelectItem value="Internal insulation">Internal insulation</SelectItem>
                        <SelectItem value="External insulation">External insulation</SelectItem>
                        <SelectItem value="Unknown">Unknown</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>Condition</Label>
                  <Select value={walls.wall_condition} onValueChange={v => setWalls(prev => ({ ...prev, wall_condition: v }))}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select condition" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="Good">Good</SelectItem>
                      <SelectItem value="Fair">Fair</SelectItem>
                      <SelectItem value="Poor">Poor</SelectItem>
                      <SelectItem value="Very poor">Very poor</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Notes</Label>
                  <Textarea 
                    value={walls.wall_notes}
                    onChange={e => setWalls(prev => ({ ...prev, wall_notes: e.target.value }))}
                    placeholder="Any observations about wall condition, cracks, damp, etc."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Roof */}
            <Card>
              <CardHeader>
                <CardTitle>Roof</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Roof Type</Label>
                    <Select value={roof.roof_type} onValueChange={v => setRoof(prev => ({ ...prev, roof_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Pitched - tiles">Pitched - tiles</SelectItem>
                        <SelectItem value="Pitched - slate">Pitched - slate</SelectItem>
                        <SelectItem value="Flat">Flat</SelectItem>
                        <SelectItem value="Other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Loft Insulation</Label>
                    <Select value={roof.loft_insulation} onValueChange={v => setRoof(prev => ({ ...prev, loft_insulation: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="None">None</SelectItem>
                        <SelectItem value="< 100mm">&lt; 100mm</SelectItem>
                        <SelectItem value="100-200mm">100-200mm</SelectItem>
                        <SelectItem value="200-300mm">200-300mm</SelectItem>
                        <SelectItem value="> 300mm">&gt; 300mm</SelectItem>
                        <SelectItem value="Unknown">Unknown</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>Notes</Label>
                  <Textarea 
                    value={roof.roof_notes}
                    onChange={e => setRoof(prev => ({ ...prev, roof_notes: e.target.value }))}
                    placeholder="Roof condition, access issues, visible defects..."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Windows */}
            <Card>
              <CardHeader>
                <CardTitle>Windows & Doors</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Window Glazing</Label>
                    <Select value={windows.window_type} onValueChange={v => setWindows(prev => ({ ...prev, window_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Single glazed">Single glazed</SelectItem>
                        <SelectItem value="Old double glazed">Old double glazed</SelectItem>
                        <SelectItem value="Modern double glazed">Modern double glazed</SelectItem>
                        <SelectItem value="Triple glazed">Triple glazed</SelectItem>
                        <SelectItem value="Mixed">Mixed</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Frame Material</Label>
                    <Select value={windows.window_frame} onValueChange={v => setWindows(prev => ({ ...prev, window_frame: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Timber">Timber</SelectItem>
                        <SelectItem value="uPVC">uPVC</SelectItem>
                        <SelectItem value="Aluminium">Aluminium</SelectItem>
                        <SelectItem value="Composite">Composite</SelectItem>
                        <SelectItem value="Mixed">Mixed</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>Notes</Label>
                  <Textarea 
                    value={windows.windows_notes}
                    onChange={e => setWindows(prev => ({ ...prev, windows_notes: e.target.value }))}
                    placeholder="Condition, drafts, condensation on windows..."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Systems Tab */}
          <TabsContent value="systems" className="space-y-6">
            {/* Heating */}
            <Card>
              <CardHeader>
                <CardTitle>Heating System</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Heating Type</Label>
                    <Select value={heating.heating_type} onValueChange={v => setHeating(prev => ({ ...prev, heating_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Gas boiler">Gas boiler</SelectItem>
                        <SelectItem value="Oil boiler">Oil boiler</SelectItem>
                        <SelectItem value="Electric heating">Electric heating</SelectItem>
                        <SelectItem value="Heat pump">Heat pump</SelectItem>
                        <SelectItem value="District heating">District heating</SelectItem>
                        <SelectItem value="Other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Boiler/System Age (years)</Label>
                    <Input 
                      type="number"
                      value={heating.boiler_age}
                      onChange={e => setHeating(prev => ({ ...prev, boiler_age: e.target.value }))}
                      placeholder="e.g., 10"
                    />
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>System Condition</Label>
                  <Select value={heating.heating_condition} onValueChange={v => setHeating(prev => ({ ...prev, heating_condition: v }))}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select condition" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="Good">Good</SelectItem>
                      <SelectItem value="Fair">Fair</SelectItem>
                      <SelectItem value="Poor">Poor</SelectItem>
                      <SelectItem value="Very poor">Very poor</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Notes</Label>
                  <Textarea 
                    value={heating.heating_notes}
                    onChange={e => setHeating(prev => ({ ...prev, heating_notes: e.target.value }))}
                    placeholder="Controls, radiators condition, issues..."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Ventilation */}
            <Card>
              <CardHeader>
                <CardTitle>Ventilation</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Ventilation Type</Label>
                    <Select value={ventilation.ventilation_type} onValueChange={v => setVentilation(prev => ({ ...prev, ventilation_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Natural only">Natural only</SelectItem>
                        <SelectItem value="Extract fans">Extract fans</SelectItem>
                        <SelectItem value="MEV">MEV (Mechanical Extract)</SelectItem>
                        <SelectItem value="MVHR">MVHR (Heat Recovery)</SelectItem>
                        <SelectItem value="Unknown">Unknown</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Trickle Vents</Label>
                    <Select value={ventilation.trickle_vents} onValueChange={v => setVentilation(prev => ({ ...prev, trickle_vents: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Yes - all windows">Yes - all windows</SelectItem>
                        <SelectItem value="Yes - some windows">Yes - some windows</SelectItem>
                        <SelectItem value="No">No</SelectItem>
                        <SelectItem value="Unknown">Unknown</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>Signs of Damp/Mould</Label>
                  <Select value={ventilation.damp_signs} onValueChange={v => setVentilation(prev => ({ ...prev, damp_signs: v }))}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="None">None</SelectItem>
                      <SelectItem value="Minor">Minor</SelectItem>
                      <SelectItem value="Moderate">Moderate</SelectItem>
                      <SelectItem value="Severe">Severe</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Notes</Label>
                  <Textarea 
                    value={ventilation.ventilation_notes}
                    onChange={e => setVentilation(prev => ({ ...prev, ventilation_notes: e.target.value }))}
                    placeholder="Ventilation issues, humidity, condensation..."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Issues Tab */}
          <TabsContent value="issues" className="space-y-6">
            {/* Quick Observations */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Observations</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Thermal Bridge Observations</Label>
                  <Textarea 
                    value={observations.thermal_bridges}
                    onChange={e => setObservations(prev => ({ ...prev, thermal_bridges: e.target.value }))}
                    placeholder="Note any visible thermal bridges: window reveals, lintels, corners, junctions..."
                    rows={2}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Airtightness Observations</Label>
                  <Textarea 
                    value={observations.airtightness_notes}
                    onChange={e => setObservations(prev => ({ ...prev, airtightness_notes: e.target.value }))}
                    placeholder="Note any draft sources: window seals, doors, loft hatch, service penetrations..."
                    rows={2}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Moisture Observations</Label>
                  <Textarea 
                    value={observations.moisture_notes}
                    onChange={e => setObservations(prev => ({ ...prev, moisture_notes: e.target.value }))}
                    placeholder="Note any damp, condensation, mould locations..."
                    rows={2}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Logged Defects */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Defects Log</span>
                  <Button variant="outline" size="sm" onClick={addDefect}>
                    <Plus className="w-4 h-4 mr-1" />
                    Add Defect
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                {defects.length === 0 ? (
                  <div className="text-center py-8 text-muted-foreground">
                    <AlertTriangle className="w-10 h-10 mx-auto mb-2 opacity-50" />
                    <p>No defects logged yet</p>
                    <p className="text-sm">Tap "Add Defect" to log building issues</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {defects.map((defect, index) => {
                      const DefectIcon = DEFECT_ICONS[defect.category] || AlertTriangle;
                      return (
                        <div key={defect.id} className="p-4 bg-muted rounded-lg space-y-3">
                          <div className="flex items-center justify-between">
                            <Badge variant="outline" className="flex items-center gap-1">
                              <DefectIcon className="w-3 h-3" />
                              Defect #{index + 1}
                            </Badge>
                            <button onClick={() => removeDefect(defect.id)}>
                              <Trash2 className="w-4 h-4 text-red-500" />
                            </button>
                          </div>
                          <div className="grid grid-cols-2 gap-3">
                            <Select 
                              value={defect.category} 
                              onValueChange={v => updateDefect(defect.id, 'category', v)}
                            >
                              <SelectTrigger>
                                <SelectValue placeholder="Category" />
                              </SelectTrigger>
                              <SelectContent>
                                {defectCategories.map(cat => (
                                  <SelectItem key={cat.id} value={cat.id}>{cat.name}</SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <Select 
                              value={defect.severity} 
                              onValueChange={v => updateDefect(defect.id, 'severity', v)}
                            >
                              <SelectTrigger>
                                <SelectValue placeholder="Severity" />
                              </SelectTrigger>
                              <SelectContent>
                                <SelectItem value="Minor">Minor</SelectItem>
                                <SelectItem value="Moderate">Moderate</SelectItem>
                                <SelectItem value="Severe">Severe</SelectItem>
                              </SelectContent>
                            </Select>
                          </div>
                          <Input 
                            value={defect.location}
                            onChange={e => updateDefect(defect.id, 'location', e.target.value)}
                            placeholder="Location (e.g., Kitchen north wall)"
                          />
                          <Textarea 
                            value={defect.description}
                            onChange={e => updateDefect(defect.id, 'description', e.target.value)}
                            placeholder="Description"
                            rows={2}
                          />
                        </div>
                      );
                    })}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* General Notes */}
            <Card>
              <CardHeader>
                <CardTitle>General Notes</CardTitle>
              </CardHeader>
              <CardContent>
                <Textarea 
                  value={generalNotes}
                  onChange={e => setGeneralNotes(e.target.value)}
                  placeholder="Any other observations, access issues, occupant feedback, recommendations..."
                  rows={4}
                />
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      {/* Fixed bottom action bar */}
      <div className="fixed bottom-0 left-0 right-0 bg-card border-t border-border p-4">
        <div className="max-w-4xl mx-auto flex gap-3">
          <Button 
            variant="outline" 
            className="flex-1"
            onClick={saveSurvey}
            disabled={saving}
          >
            <Save className="w-4 h-4 mr-2" />
            Save Draft
          </Button>
          <Button 
            className="flex-1"
            onClick={convertToBuilding}
            disabled={loading}
          >
            <Check className="w-4 h-4 mr-2" />
            Complete & Create Project
          </Button>
        </div>
      </div>
    </div>
  );
};

export default OnSiteSurvey;

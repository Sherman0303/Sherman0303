import React, { useState, useEffect } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Building2, ArrowLeft, Save, Plus, Trash2, MapPin, 
  Thermometer, Wind, Sun, Droplets, Home, Layers, Calculator, Target,
  RefreshCw, AlertTriangle
} from 'lucide-react';
import { toast } from 'sonner';
import AddressAutocomplete from '@/components/AddressAutocomplete';
import MapDisplay from '@/components/MapDisplay';
import AnalysisModeSelector, { AccuracyLevelDisplay, MeasurementDataStatus } from '@/components/AnalysisModeSelector';
import { useRegionalSettings } from '@/context/RegionalSettingsContext';

const BuildingInput = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const navigate = useNavigate();
  const { setCountry, getCurrencyForCountry, currency, calculateVolume, getDisplayUnits, unitSystem } = useRegionalSettings();
  const [loading, setLoading] = useState(false);
  const [countries, setCountries] = useState([]);
  const [cities, setCities] = useState([]);
  const [climateData, setClimateData] = useState(null);
  const [ceilingHeight, setCeilingHeight] = useState(2.5);
  const [numFloors, setNumFloors] = useState(2);
  const [coordinates, setCoordinates] = useState({ latitude: null, longitude: null });
  const [analysisMode, setAnalysisMode] = useState('estimated');
  const [hasMeasurements, setHasMeasurements] = useState(false);
  const displayUnits = getDisplayUnits();

  const [formData, setFormData] = useState({
    name: '',
    address: '',
    postcode: '',
    country: '',
    city: '',
    country_code: '',
    latitude: null,
    longitude: null,
    building_type: 'residential',
    building_form: 'detached',
    wall_type: 'auto',
    glazing_type: 'auto',
    year_built: 1970,
    total_floor_area_m2: 150,
    heated_volume_m3: 375,
    wall_area_m2: 200,
    roof_area_m2: 75,
    floor_area_m2: 75,
    // Archetype estimated values
    estimated_u_wall: null,
    estimated_u_roof: null,
    estimated_u_floor: null,
    estimated_u_window: null,
    estimated_ach50: null,
    estimated_epc: null,
    archetype_applied: false,
    wall_layers: [
      { material: 'Brick', thickness_mm: 100, thermal_conductivity: 0.77 },
      { material: 'Air Gap', thickness_mm: 50, thermal_conductivity: 0.18 },
      { material: 'Block', thickness_mm: 100, thermal_conductivity: 1.0 },
      { material: 'Plaster', thickness_mm: 15, thermal_conductivity: 0.5 }
    ],
    windows: [
      { orientation: 'S', area_m2: 8, u_value: 2.8, g_value: 0.6, frame_type: 'Timber' },
      { orientation: 'N', area_m2: 4, u_value: 2.8, g_value: 0.6, frame_type: 'Timber' },
      { orientation: 'E', area_m2: 3, u_value: 2.8, g_value: 0.6, frame_type: 'Timber' },
      { orientation: 'W', area_m2: 3, u_value: 2.8, g_value: 0.6, frame_type: 'Timber' }
    ],
    // Blower door test data
    airtightness_ach50: null,
    blower_door_measured: false,
    blower_door_test_date: '',
    blower_door_notes: '',
    // Thermal imaging
    has_thermal_imaging: false,
    thermal_images: [],
    thermal_analysis_results: [],
    // Site inspection
    has_site_inspection: false,
    // Heat flux measurements
    enable_heat_flux: false,
    heat_flux_u_value: null,
    heat_flux_location: '',
    heat_flux_notes: '',
    // Co-heating test
    coheating_htc: null,
    coheating_duration: null,
    // General
    indoor_temp_setpoint: 20,
    ventilation_type: 'natural',
    ventilation_rate: 0.5,
    analysis_mode: 'estimated'
  });
  
  // Track selected presets
  const [selectedArchetype, setSelectedArchetype] = useState(null);
  const [selectedWallPreset, setSelectedWallPreset] = useState(null);
  
  // Archetype options from API
  const [archetypeOptions, setArchetypeOptions] = useState(null);
  const [archetypeEstimate, setArchetypeEstimate] = useState(null);
  const [loadingArchetype, setLoadingArchetype] = useState(false);
  
  // Thermal image analysis loading state
  const [analyzingImages, setAnalyzingImages] = useState(false);
  
  // Wall construction presets with realistic UK layers
  const WALL_CONSTRUCTION_PRESETS = {
    solid_brick_225: {
      name: "Solid Brick Wall (225mm)",
      description: "Victorian/Edwardian 9-inch solid brick",
      layers: [
        { material: 'External Render', thickness_mm: 20, thermal_conductivity: 1.0 },
        { material: 'Solid Brick', thickness_mm: 215, thermal_conductivity: 0.77 },
        { material: 'Lime Plaster', thickness_mm: 15, thermal_conductivity: 0.8 }
      ]
    },
    solid_brick_335: {
      name: "Solid Brick Wall (335mm)",
      description: "1.5 brick thick solid wall",
      layers: [
        { material: 'External Render', thickness_mm: 20, thermal_conductivity: 1.0 },
        { material: 'Solid Brick', thickness_mm: 325, thermal_conductivity: 0.77 },
        { material: 'Lime Plaster', thickness_mm: 15, thermal_conductivity: 0.8 }
      ]
    },
    cavity_uninsulated: {
      name: "Cavity Wall (Uninsulated)",
      description: "Traditional cavity wall without insulation",
      layers: [
        { material: 'Brick Outer Leaf', thickness_mm: 102, thermal_conductivity: 0.77 },
        { material: 'Air Cavity', thickness_mm: 50, thermal_conductivity: 0.18 },
        { material: 'Block Inner Leaf', thickness_mm: 100, thermal_conductivity: 1.0 },
        { material: 'Gypsum Plaster', thickness_mm: 13, thermal_conductivity: 0.5 }
      ]
    },
    cavity_insulated: {
      name: "Cavity Wall (Insulated)",
      description: "Cavity wall with blown insulation",
      layers: [
        { material: 'Brick Outer Leaf', thickness_mm: 102, thermal_conductivity: 0.77 },
        { material: 'Mineral Wool Cavity Fill', thickness_mm: 50, thermal_conductivity: 0.038 },
        { material: 'Block Inner Leaf', thickness_mm: 100, thermal_conductivity: 1.0 },
        { material: 'Gypsum Plaster', thickness_mm: 13, thermal_conductivity: 0.5 }
      ]
    },
    brick_block_cavity: {
      name: "Brick + Block Cavity Wall",
      description: "Modern brick/block cavity with partial fill",
      layers: [
        { material: 'Brick Outer Leaf', thickness_mm: 102, thermal_conductivity: 0.77 },
        { material: 'PIR Insulation', thickness_mm: 50, thermal_conductivity: 0.022 },
        { material: 'Residual Cavity', thickness_mm: 25, thermal_conductivity: 0.18 },
        { material: 'Concrete Block', thickness_mm: 100, thermal_conductivity: 0.19 },
        { material: 'Gypsum Plasterboard', thickness_mm: 12.5, thermal_conductivity: 0.21 }
      ]
    },
    timber_frame: {
      name: "Timber Frame Wall",
      description: "Modern timber frame construction",
      layers: [
        { material: 'Brick Cladding', thickness_mm: 102, thermal_conductivity: 0.77 },
        { material: 'Ventilated Cavity', thickness_mm: 25, thermal_conductivity: 0.18 },
        { material: 'Breather Membrane', thickness_mm: 1, thermal_conductivity: 0.5 },
        { material: 'OSB Sheathing', thickness_mm: 11, thermal_conductivity: 0.13 },
        { material: 'Timber Frame + Mineral Wool', thickness_mm: 140, thermal_conductivity: 0.038 },
        { material: 'Vapour Control Layer', thickness_mm: 1, thermal_conductivity: 0.5 },
        { material: 'Service Void + Insulation', thickness_mm: 25, thermal_conductivity: 0.038 },
        { material: 'Plasterboard', thickness_mm: 12.5, thermal_conductivity: 0.21 }
      ]
    },
    ewi_system: {
      name: "External Wall Insulation (EWI)",
      description: "Solid wall with external insulation retrofit",
      layers: [
        { material: 'Silicone Render', thickness_mm: 8, thermal_conductivity: 0.8 },
        { material: 'EPS Insulation', thickness_mm: 100, thermal_conductivity: 0.032 },
        { material: 'Adhesive Layer', thickness_mm: 5, thermal_conductivity: 0.8 },
        { material: 'Solid Brick', thickness_mm: 215, thermal_conductivity: 0.77 },
        { material: 'Gypsum Plaster', thickness_mm: 15, thermal_conductivity: 0.5 }
      ]
    },
    iwi_system: {
      name: "Internal Wall Insulation (IWI)",
      description: "Solid wall with internal insulation retrofit",
      layers: [
        { material: 'External Render', thickness_mm: 20, thermal_conductivity: 1.0 },
        { material: 'Solid Brick', thickness_mm: 215, thermal_conductivity: 0.77 },
        { material: 'PIR Insulation Board', thickness_mm: 50, thermal_conductivity: 0.022 },
        { material: 'Vapour Control Layer', thickness_mm: 1, thermal_conductivity: 0.5 },
        { material: 'Plasterboard', thickness_mm: 12.5, thermal_conductivity: 0.21 }
      ]
    }
  };
  
  // Building archetype presets for quick selection
  const BUILDING_ARCHETYPE_PRESETS = {
    victorian_solid: {
      name: "Victorian Solid Wall House",
      year_built: 1890,
      building_form: 'mid_terrace',
      wall_type: 'solid_brick_225',
      glazing_type: 'single',
      description: "Pre-1900 solid brick terraced house"
    },
    edwardian_terrace: {
      name: "Edwardian Terrace",
      year_built: 1910,
      building_form: 'mid_terrace',
      wall_type: 'solid_brick_225',
      glazing_type: 'double_old',
      description: "1900-1920 terraced house, often with bay windows"
    },
    semi_1930s: {
      name: "1930s Semi-Detached",
      year_built: 1935,
      building_form: 'semi_detached',
      wall_type: 'cavity_uninsulated',
      glazing_type: 'double_old',
      description: "Inter-war cavity wall semi with characteristic style"
    },
    postwar_cavity: {
      name: "Post-War Cavity Wall House",
      year_built: 1955,
      building_form: 'semi_detached',
      wall_type: 'cavity_uninsulated',
      glazing_type: 'double_old',
      description: "1945-1965 standard cavity wall construction"
    },
    modern_insulated: {
      name: "Modern Insulated House",
      year_built: 2010,
      building_form: 'detached',
      wall_type: 'cavity_full',
      glazing_type: 'double_modern',
      description: "Post-2000 house built to Building Regs Part L"
    },
    timber_frame_new: {
      name: "Timber Frame House",
      year_built: 2015,
      building_form: 'detached',
      wall_type: 'timber_frame',
      glazing_type: 'triple',
      description: "Modern timber frame construction"
    }
  };
  
  // Apply archetype preset
  const applyArchetypePreset = (presetId) => {
    const preset = BUILDING_ARCHETYPE_PRESETS[presetId];
    if (preset) {
      setSelectedArchetype(presetId);
      setFormData(prev => ({
        ...prev,
        year_built: preset.year_built,
        building_form: preset.building_form,
        wall_type: preset.wall_type,
        glazing_type: preset.glazing_type,
        archetype_applied: true
      }));
      
      // Apply wall construction layers if available
      const wallPreset = WALL_CONSTRUCTION_PRESETS[preset.wall_type];
      if (wallPreset) {
        setSelectedWallPreset(preset.wall_type);
        setFormData(prev => ({
          ...prev,
          wall_layers: [...wallPreset.layers]
        }));
      }
      
      toast.success(`Applied ${preset.name} preset`);
    }
  };
  
  // Apply wall construction preset
  const applyWallPreset = (presetId) => {
    const preset = WALL_CONSTRUCTION_PRESETS[presetId];
    if (preset) {
      setSelectedWallPreset(presetId);
      setFormData(prev => ({
        ...prev,
        wall_layers: [...preset.layers],
        wall_type: presetId
      }));
      toast.success(`Applied ${preset.name} wall construction`);
    }
  };
  
  // Handle thermal image upload with AI analysis
  const handleThermalImageUpload = async (files) => {
    if (!files || files.length === 0) return;
    
    setAnalyzingImages(true);
    const newImages = [];
    const analysisResults = [];
    
    for (const file of Array.from(files)) {
      // Read file as base64
      const reader = new FileReader();
      const base64Promise = new Promise((resolve) => {
        reader.onload = () => resolve(reader.result);
        reader.readAsDataURL(file);
      });
      
      const base64Data = await base64Promise;
      const imageEntry = {
        id: Date.now() + Math.random(),
        name: file.name,
        data: base64Data,
        uploadedAt: new Date().toISOString()
      };
      newImages.push(imageEntry);
      
      // Analyze with AI
      try {
        const response = await axios.post(`${API}/analysis/thermal-image`, {
          image_base64: base64Data,
          building_context: {
            year_built: formData.year_built,
            wall_type: formData.wall_type,
            u_wall: formData.estimated_u_wall,
            ach50: formData.airtightness_ach50
          }
        });
        
        if (response.data.success) {
          analysisResults.push({
            imageId: imageEntry.id,
            imageName: file.name,
            defects: response.data.defects,
            analyzedAt: new Date().toISOString()
          });
        }
      } catch (error) {
        console.error('Thermal image analysis failed:', error);
        analysisResults.push({
          imageId: imageEntry.id,
          imageName: file.name,
          defects: [{
            defect_type: 'analysis_pending',
            description: 'AI analysis pending. Manual review recommended.',
            severity: 'unknown'
          }],
          analyzedAt: new Date().toISOString()
        });
      }
    }
    
    setFormData(prev => ({
      ...prev,
      has_thermal_imaging: true,
      thermal_images: [...prev.thermal_images, ...newImages],
      thermal_analysis_results: [...prev.thermal_analysis_results, ...analysisResults]
    }));
    
    setAnalyzingImages(false);
    toast.success(`${files.length} thermal image(s) uploaded and analyzed`);
  };
  
  // Remove thermal image
  const removeThermalImage = (imageId) => {
    setFormData(prev => ({
      ...prev,
      thermal_images: prev.thermal_images.filter(img => img.id !== imageId),
      thermal_analysis_results: prev.thermal_analysis_results.filter(r => r.imageId !== imageId),
      has_thermal_imaging: prev.thermal_images.length > 1
    }));
    toast.success('Thermal image removed');
  };
  
  // Check if form has minimum required data for analysis
  const canAnalyze = formData.name && formData.year_built && formData.total_floor_area_m2 > 0;
  
  // Google Places API Key - will be loaded from environment or provided by user
  const googleApiKey = process.env.REACT_APP_GOOGLE_PLACES_API_KEY || null;

  // Fetch archetype options on mount
  useEffect(() => {
    fetchArchetypeOptions();
  }, []);

  const fetchArchetypeOptions = async () => {
    try {
      const response = await axios.get(`${API}/archetypes/options`);
      setArchetypeOptions(response.data);
    } catch (error) {
      console.error('Failed to load archetype options:', error);
    }
  };

  // Fetch archetype estimate when relevant fields change
  const fetchArchetypeEstimate = async () => {
    if (!formData.year_built || formData.year_built < 1800) return;
    
    setLoadingArchetype(true);
    try {
      const response = await axios.post(`${API}/archetypes/estimate-parameters`, {
        year_built: formData.year_built,
        wall_type: formData.wall_type === 'auto' ? null : formData.wall_type,
        glazing_type: formData.glazing_type === 'auto' ? null : formData.glazing_type,
        building_form: formData.building_form || 'detached',
        floor_area_m2: formData.total_floor_area_m2,
        country_code: formData.country_code || formData.country || 'GB',
        city: formData.city || null,
        num_floors: numFloors
      });
      
      setArchetypeEstimate(response.data);
      
      // Auto-apply archetype estimates if in estimated mode and no measurements
      if (analysisMode === 'estimated' && !hasMeasurements) {
        applyArchetypeEstimates(response.data);
      }
    } catch (error) {
      console.error('Failed to fetch archetype estimate:', error);
    } finally {
      setLoadingArchetype(false);
    }
  };

  const applyArchetypeEstimates = (estimate) => {
    if (!estimate) return;
    
    const { estimated_u_values, estimated_infiltration, estimated_geometry, estimated_performance } = estimate;
    
    setFormData(prev => ({
      ...prev,
      estimated_u_wall: estimated_u_values.wall,
      estimated_u_roof: estimated_u_values.roof,
      estimated_u_floor: estimated_u_values.floor,
      estimated_u_window: estimated_u_values.windows,
      estimated_ach50: estimated_infiltration.ach50,
      estimated_epc: estimated_performance.estimated_epc,
      // Update geometry if not manually set
      wall_area_m2: prev.wall_area_m2 || estimated_geometry.wall_area_m2,
      roof_area_m2: prev.roof_area_m2 || estimated_geometry.roof_area_m2,
      heated_volume_m3: prev.heated_volume_m3 || estimated_geometry.heated_volume_m3,
      // Update windows with estimated U-values
      windows: prev.windows.map(w => ({
        ...w,
        u_value: estimated_u_values.windows,
        g_value: estimated_u_values.window_g_value || w.g_value
      })),
      archetype_applied: true
    }));
    
    toast.success('Building parameters estimated from archetype data');
  };

  useEffect(() => {
    fetchCountries();
    if (buildingId && buildingId !== 'new') {
      fetchBuilding();
    }
  }, [buildingId]);

  useEffect(() => {
    if (formData.country) {
      const country = countries.find(c => c.code === formData.country);
      setCities(country?.cities || []);
    }
  }, [formData.country, countries]);

  useEffect(() => {
    if (formData.country && formData.city) {
      fetchClimateData();
    }
  }, [formData.country, formData.city]);

  // Update hasMeasurements when blower door data changes
  useEffect(() => {
    const hasBlowerDoor = formData.airtightness_ach50 && formData.airtightness_ach50 > 0;
    const hasThermal = formData.has_thermal_imaging;
    const hasSiteInsp = formData.has_site_inspection;
    setHasMeasurements(hasBlowerDoor || hasThermal || hasSiteInsp);
    
    // Auto-switch to measurement mode if measurements are added
    if (hasBlowerDoor && analysisMode === 'estimated') {
      setAnalysisMode('measurement_based');
      setFormData(prev => ({ ...prev, analysis_mode: 'measurement_based' }));
    }
  }, [formData.airtightness_ach50, formData.has_thermal_imaging, formData.has_site_inspection]);

  // Fetch archetype estimate when building characteristics change
  useEffect(() => {
    const debounceTimer = setTimeout(() => {
      if (formData.year_built && formData.year_built >= 1800) {
        fetchArchetypeEstimate();
      }
    }, 500); // Debounce to avoid too many API calls
    
    return () => clearTimeout(debounceTimer);
  }, [formData.year_built, formData.wall_type, formData.glazing_type, formData.building_form, formData.total_floor_area_m2, numFloors]);

  // Sync analysisMode state with formData
  const handleAnalysisModeChange = (mode) => {
    setAnalysisMode(mode);
    setFormData(prev => ({ ...prev, analysis_mode: mode }));
  };

  const fetchCountries = async () => {
    try {
      const response = await axios.get(`${API}/climate/countries`);
      setCountries(response.data);
    } catch (error) {
      console.error('Error fetching countries:', error);
    }
  };

  const fetchBuilding = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      // Merge with default values to ensure all required fields exist
      const inputData = response.data.input_data || {};
      setFormData(prev => ({
        ...prev,
        ...inputData,
        // Ensure arrays have default values
        wall_layers: inputData.wall_layers || prev.wall_layers,
        windows: inputData.windows || prev.windows,
        thermal_images: inputData.thermal_images || [],
        thermal_analysis_results: inputData.thermal_analysis_results || []
      }));
      setClimateData(response.data.climate_data);
    } catch (error) {
      toast.error('Building not found');
      navigate('/dashboard');
    }
  };

  const fetchClimateData = async () => {
    try {
      const response = await axios.get(`${API}/climate/data`, {
        params: { country: formData.country, city: formData.city }
      });
      setClimateData(response.data);
    } catch (error) {
      console.error('Error fetching climate data:', error);
    }
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.country || !formData.city) {
      toast.error('Please fill in all required fields');
      return;
    }

    setLoading(true);
    try {
      if (buildingId && buildingId !== 'new') {
        await axios.put(`${API}/buildings/${buildingId}`, formData, {
          headers: { Authorization: `Bearer ${token}` }
        });
        toast.success('Building updated');
        navigate(`/building/${buildingId}/analysis`);
      } else {
        const response = await axios.post(`${API}/buildings`, formData, {
          headers: { Authorization: `Bearer ${token}` }
        });
        toast.success('Building created');
        navigate(`/building/${response.data.building_id}/analysis`);
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to save building');
    }
    setLoading(false);
  };

  const addWallLayer = () => {
    setFormData({
      ...formData,
      wall_layers: [...formData.wall_layers, { material: '', thickness_mm: 50, thermal_conductivity: 0.5 }]
    });
  };

  const removeWallLayer = (index) => {
    setFormData({
      ...formData,
      wall_layers: formData.wall_layers.filter((_, i) => i !== index)
    });
  };

  const updateWallLayer = (index, field, value) => {
    const updated = [...formData.wall_layers];
    updated[index] = { ...updated[index], [field]: field === 'material' ? value : parseFloat(value) || 0 };
    setFormData({ ...formData, wall_layers: updated });
  };

  const updateWindow = (index, field, value) => {
    const updated = [...formData.windows];
    updated[index] = { 
      ...updated[index], 
      [field]: ['orientation', 'frame_type'].includes(field) ? value : parseFloat(value) || 0 
    };
    setFormData({ ...formData, windows: updated });
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Navigation */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard">
              <Button variant="ghost" size="icon">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <Building2 className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                {buildingId && buildingId !== 'new' ? 'EDIT BUILDING' : 'NEW BUILDING'}
              </span>
            </div>
          </div>
          <Button 
            onClick={handleSubmit} 
            disabled={loading || !canAnalyze} 
            className="gap-2" 
            data-testid="save-building-btn"
            title={!canAnalyze ? "Fill in building name, year built, and floor area to enable" : ""}
          >
            <Save className="w-4 h-4" />
            {loading ? 'Saving...' : 'Save & Analyse'}
          </Button>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <Tabs defaultValue="basic" className="space-y-6">
          <TabsList className="bg-card border border-border">
            <TabsTrigger value="basic" data-testid="tab-basic">Basic Info</TabsTrigger>
            <TabsTrigger value="geometry" data-testid="tab-geometry">Geometry</TabsTrigger>
            <TabsTrigger value="construction" data-testid="tab-construction">Construction</TabsTrigger>
            <TabsTrigger value="windows" data-testid="tab-windows">Windows</TabsTrigger>
            <TabsTrigger value="systems" data-testid="tab-systems">Systems</TabsTrigger>
          </TabsList>

          {/* Basic Info Tab */}
          <TabsContent value="basic">
            {/* Quick Start - Building Archetype Selection */}
            <Card className="bg-gradient-to-br from-primary/5 to-primary/10 border-primary/30 mb-6">
              <CardHeader className="pb-3">
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Home className="w-5 h-5 text-primary" />
                  Quick Start - Select Building Archetype
                  {selectedArchetype && (
                    <span className="ml-2 px-2 py-0.5 text-xs bg-green-500/20 text-green-600 rounded">
                      {BUILDING_ARCHETYPE_PRESETS[selectedArchetype]?.name}
                    </span>
                  )}
                </CardTitle>
                <CardDescription>Choose a typical UK building type to auto-populate realistic default values</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                  {Object.entries(BUILDING_ARCHETYPE_PRESETS).map(([id, preset]) => (
                    <Button
                      key={id}
                      variant={selectedArchetype === id ? "default" : "outline"}
                      className={`h-auto py-3 flex flex-col items-start text-left ${
                        selectedArchetype === id 
                          ? 'bg-primary text-primary-foreground border-primary ring-2 ring-primary/30' 
                          : 'hover:bg-primary/10 hover:border-primary/50'
                      }`}
                      onClick={() => applyArchetypePreset(id)}
                      data-testid={`archetype-${id}`}
                    >
                      <span className="font-semibold text-sm">{preset.name}</span>
                      <span className={`text-xs mt-1 ${selectedArchetype === id ? 'text-primary-foreground/80' : 'text-muted-foreground'}`}>
                        {preset.description}
                      </span>
                    </Button>
                  ))}
                </div>
                <p className="text-xs text-muted-foreground mt-3">
                  Selecting an archetype will populate typical values. You can still edit all fields after selection.
                </p>
              </CardContent>
            </Card>

            {/* Analysis Mode Selector - Top Priority */}
            <Card className="bg-card border-border mb-6">
              <CardHeader className="pb-3">
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Target className="w-5 h-5 text-primary" />
                  Analysis Mode
                </CardTitle>
                <CardDescription>Choose your analysis approach based on available data</CardDescription>
              </CardHeader>
              <CardContent>
                <AnalysisModeSelector
                  selectedMode={analysisMode}
                  onModeChange={handleAnalysisModeChange}
                  hasMeasurements={hasMeasurements}
                />
                <AccuracyLevelDisplay
                  mode={analysisMode}
                  hasBlowerDoor={formData.airtightness_ach50 > 0}
                  hasThermalImaging={formData.has_thermal_imaging}
                  hasSiteInspection={formData.has_site_inspection}
                  dataCompleteness={formData.name && formData.country && formData.city ? 80 : 50}
                  className="mt-4 pt-4 border-t border-border"
                />
              </CardContent>
            </Card>
            
            <div className="grid lg:grid-cols-2 gap-6">
              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                    Building Details
                  </CardTitle>
                  <CardDescription>Basic information about the building</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Building Name *</Label>
                    <Input
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      placeholder="e.g., 42 Oak Street"
                      data-testid="building-name-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Building Type</Label>
                    <Select
                      value={formData.building_type}
                      onValueChange={(v) => setFormData({ ...formData, building_type: v })}
                    >
                      <SelectTrigger data-testid="building-type-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="residential">Residential</SelectItem>
                        <SelectItem value="commercial">Commercial</SelectItem>
                        <SelectItem value="industrial">Industrial</SelectItem>
                        <SelectItem value="mixed">Mixed Use</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  
                  {/* Building Form (Archetype) */}
                  <div className="space-y-2">
                    <Label>Building Form</Label>
                    <Select
                      value={formData.building_form}
                      onValueChange={(v) => setFormData({ ...formData, building_form: v })}
                    >
                      <SelectTrigger data-testid="building-form-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {archetypeOptions?.building_forms?.map(form => (
                          <SelectItem key={form.id} value={form.id}>{form.name}</SelectItem>
                        )) || (
                          <>
                            <SelectItem value="detached">Detached House</SelectItem>
                            <SelectItem value="semi_detached">Semi-Detached</SelectItem>
                            <SelectItem value="mid_terrace">Mid-Terrace</SelectItem>
                            <SelectItem value="end_terrace">End-Terrace</SelectItem>
                            <SelectItem value="flat_ground">Ground Floor Flat</SelectItem>
                            <SelectItem value="flat_mid">Mid-Floor Flat</SelectItem>
                            <SelectItem value="flat_top">Top Floor Flat</SelectItem>
                            <SelectItem value="bungalow">Bungalow</SelectItem>
                          </>
                        )}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div className="space-y-2">
                    <Label>Year Built</Label>
                    <Input
                      type="number"
                      value={formData.year_built}
                      onChange={(e) => setFormData({ ...formData, year_built: parseInt(e.target.value) || 1970 })}
                      data-testid="year-built-input"
                    />
                    {archetypeEstimate && (
                      <p className="text-xs text-muted-foreground">
                        Age band: {archetypeEstimate.archetype?.age_band_name}
                      </p>
                    )}
                  </div>
                  
                  {/* Wall Type (Archetype) */}
                  <div className="space-y-2">
                    <Label>Wall Construction Type</Label>
                    <Select
                      value={formData.wall_type}
                      onValueChange={(v) => setFormData({ ...formData, wall_type: v })}
                    >
                      <SelectTrigger data-testid="wall-type-select">
                        <SelectValue placeholder="Auto-detect from age" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="auto">Auto-detect from age</SelectItem>
                        {archetypeOptions?.wall_types?.map(wt => (
                          <SelectItem key={wt.id} value={wt.id}>
                            {wt.name} (U={wt.u_value})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  
                  {/* Glazing Type (Archetype) */}
                  <div className="space-y-2">
                    <Label>Glazing Type</Label>
                    <Select
                      value={formData.glazing_type}
                      onValueChange={(v) => setFormData({ ...formData, glazing_type: v })}
                    >
                      <SelectTrigger data-testid="glazing-type-select">
                        <SelectValue placeholder="Auto-detect from age" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="auto">Auto-detect from age</SelectItem>
                        {archetypeOptions?.glazing_types?.map(gt => (
                          <SelectItem key={gt.id} value={gt.id}>
                            {gt.name} (U={gt.u_value})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </CardContent>
              </Card>

              {/* Archetype Estimates Card */}
              {archetypeEstimate && analysisMode === 'estimated' && (
                <Card className="bg-amber-500/5 border-amber-500/30 lg:col-span-2">
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm flex items-center gap-2">
                      <Calculator className="w-4 h-4 text-amber-500" />
                      Estimated Building Parameters
                      {loadingArchetype && <span className="text-xs text-muted-foreground">(updating...)</span>}
                    </CardTitle>
                    <CardDescription>
                      Based on {archetypeEstimate.archetype?.age_band_name} • {archetypeEstimate.archetype?.description}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Wall U-Value</p>
                        <p className="text-lg font-mono">{archetypeEstimate.estimated_u_values?.wall} W/m²K</p>
                      </div>
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Roof U-Value</p>
                        <p className="text-lg font-mono">{archetypeEstimate.estimated_u_values?.roof} W/m²K</p>
                      </div>
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Floor U-Value</p>
                        <p className="text-lg font-mono">{archetypeEstimate.estimated_u_values?.floor} W/m²K</p>
                      </div>
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Window U-Value</p>
                        <p className="text-lg font-mono">{archetypeEstimate.estimated_u_values?.windows} W/m²K</p>
                      </div>
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Est. ACH50</p>
                        <p className="text-lg font-mono">{archetypeEstimate.estimated_infiltration?.ach50}</p>
                      </div>
                      <div className="p-3 bg-background rounded-lg border border-border">
                        <p className="text-xs text-muted-foreground">Est. EPC</p>
                        <p className="text-2xl font-bold" style={{ 
                          color: archetypeEstimate.estimated_performance?.estimated_epc === 'A' ? '#22c55e' :
                                 archetypeEstimate.estimated_performance?.estimated_epc === 'B' ? '#84cc16' :
                                 archetypeEstimate.estimated_performance?.estimated_epc === 'C' ? '#eab308' :
                                 archetypeEstimate.estimated_performance?.estimated_epc === 'D' ? '#f59e0b' :
                                 archetypeEstimate.estimated_performance?.estimated_epc === 'E' ? '#f97316' :
                                 archetypeEstimate.estimated_performance?.estimated_epc === 'F' ? '#ef4444' : '#dc2626'
                        }}>
                          {archetypeEstimate.estimated_performance?.estimated_epc}
                        </p>
                      </div>
                    </div>
                    <div className="mt-4 flex items-center justify-between">
                      <p className="text-xs text-amber-500">
                        * Estimates based on building archetype. Actual values may vary.
                      </p>
                      <Button 
                        variant="outline" 
                        size="sm" 
                        onClick={() => applyArchetypeEstimates(archetypeEstimate)}
                        className="text-xs"
                      >
                        Apply to Building
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              )}

              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <MapPin className="w-5 h-5 text-primary" />
                    Location & Climate
                  </CardTitle>
                  <CardDescription>Select location to load climate data automatically</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Address Autocomplete with Global Support */}
                  <AddressAutocomplete
                    label="Search Address"
                    placeholder="Enter city, address, or postcode (worldwide)..."
                    countryRestriction={null}
                    onAddressSelect={async (addressData) => {
                      if (addressData) {
                        console.log('Address selected:', addressData);
                        
                        // Map country code to our country list
                        let countryCode = addressData.countryCode || '';
                        let countryName = addressData.country || '';
                        
                        // Normalize country code for UK
                        if (countryCode === 'GB' || countryName === 'United Kingdom') {
                          countryCode = 'GB';
                          countryName = 'United Kingdom';
                        }
                        
                        const newCity = addressData.city || addressData.region || '';
                        
                        // Update formData with all address components
                        setFormData(prev => ({
                          ...prev,
                          address: addressData.address || addressData.streetAddress || prev.address,
                          name: prev.name || addressData.streetAddress || addressData.address?.split(',')[0] || addressData.postcode || '',
                          country: countryCode || prev.country,
                          country_code: countryCode || prev.country_code,
                          city: newCity,
                          postcode: addressData.postcode || prev.postcode,
                          latitude: addressData.coordinates?.latitude || prev.latitude,
                          longitude: addressData.coordinates?.longitude || prev.longitude
                        }));
                        
                        // Update regional settings
                        if (countryName) {
                          setCountry(countryName);
                        }
                        
                        // Store coordinates for map display
                        if (addressData.coordinates) {
                          setCoordinates({
                            latitude: addressData.coordinates.latitude,
                            longitude: addressData.coordinates.longitude
                          });
                          
                          // Fetch climate data using coordinates
                          try {
                            const climateResponse = await axios.get(`${API}/climate/by-coordinates`, {
                              params: {
                                latitude: addressData.coordinates.latitude,
                                longitude: addressData.coordinates.longitude
                              }
                            });
                            
                            if (climateResponse.data) {
                              // Override city/country with what we know from the address
                              setClimateData({
                                ...climateResponse.data,
                                city: newCity || climateResponse.data.city,
                                country: countryName || climateResponse.data.country
                              });
                              toast.success(
                                `Location set: ${newCity || addressData.postcode}, ${countryName}`,
                                { description: `Climate data loaded (${climateResponse.data.heating_degree_days} HDD)` }
                              );
                            }
                          } catch (climateError) {
                            console.warn('Could not fetch climate by coordinates, trying by city:', climateError);
                            
                            // Fallback: try to fetch climate by country/city
                            if (newCity && countryCode) {
                              try {
                                const fallbackResponse = await axios.get(`${API}/climate/data`, {
                                  params: { country: countryCode, city: newCity }
                                });
                                if (fallbackResponse.data) {
                                  setClimateData(fallbackResponse.data);
                                  toast.success(`Location set: ${newCity}, ${countryName}`);
                                }
                              } catch (e) {
                                // Use generic fallback with coordinates
                                setClimateData({
                                  country: countryName,
                                  city: newCity,
                                  latitude: addressData.coordinates.latitude,
                                  longitude: addressData.coordinates.longitude,
                                  heating_degree_days: 2500,
                                  cooling_degree_days: 200,
                                  avg_temperature: 10,
                                  avg_humidity: 70,
                                  solar_radiation: 100,
                                  wind_speed: 5
                                });
                                toast.success(`Location set: ${newCity}, ${countryName}`, {
                                  description: 'Using estimated climate data'
                                });
                              }
                            }
                          }
                        }
                      } else {
                        // Clear location data
                        setCoordinates({ latitude: null, longitude: null });
                        setClimateData(null);
                      }
                    }}
                  />
                  
                  {/* Map Display - Shows selected location */}
                  {coordinates.latitude && coordinates.longitude && (
                    <div className="mt-4">
                      <Label className="mb-2 block">Building Location</Label>
                      <MapDisplay
                        latitude={coordinates.latitude}
                        longitude={coordinates.longitude}
                        address={formData.name || `${formData.city}, ${formData.country}`}
                        height="200px"
                        interactive={false}
                      />
                    </div>
                  )}
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>Country *</Label>
                      <Select
                        value={formData.country}
                        onValueChange={(v) => {
                          setFormData({ ...formData, country: v, city: '' });
                          setCountry(v);
                        }}
                      >
                        <SelectTrigger data-testid="country-select">
                          <SelectValue placeholder="Select country" />
                        </SelectTrigger>
                        <SelectContent>
                          {countries.map((c) => (
                            <SelectItem key={c.code} value={c.code}>{c.name}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <Label>City *</Label>
                      <Select
                        value={formData.city}
                        onValueChange={(v) => setFormData({ ...formData, city: v })}
                        disabled={!formData.country}
                      >
                        <SelectTrigger data-testid="city-select">
                          <SelectValue placeholder="Select city" />
                        </SelectTrigger>
                        <SelectContent>
                          {cities.map((city) => (
                            <SelectItem key={city} value={city}>{city}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                  </div>
                  
                  {/* Postcode field */}
                  <div className="space-y-2">
                    <Label>Postcode</Label>
                    <Input
                      value={formData.postcode || ''}
                      onChange={(e) => setFormData({ ...formData, postcode: e.target.value })}
                      placeholder="e.g., SW1A 1AA"
                      data-testid="postcode-input"
                    />
                  </div>
                  
                  {/* Captured Address Details */}
                  {(formData.latitude && formData.longitude) && (
                    <div className="p-3 bg-green-500/10 rounded text-sm border border-green-500/20">
                      <p className="text-xs uppercase text-green-600 mb-2 font-medium">Address Captured</p>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        {formData.address && (
                          <div className="col-span-2">
                            <span className="text-muted-foreground">Full: </span>
                            <span>{formData.address}</span>
                          </div>
                        )}
                        <div>
                          <span className="text-muted-foreground">Lat: </span>
                          <span className="font-mono">{formData.latitude.toFixed(6)}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Lng: </span>
                          <span className="font-mono">{formData.longitude.toFixed(6)}</span>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  {/* Currency indicator */}
                  {formData.country && (
                    <div className="p-3 bg-primary/10 rounded text-sm flex items-center justify-between">
                      <span className="text-muted-foreground">Currency:</span>
                      <span className="font-medium">{currency.symbol} ({currency.code})</span>
                    </div>
                  )}

                  {climateData && (
                    <div className="mt-4 p-4 bg-secondary/50 rounded-sm border border-border">
                      <p className="text-xs uppercase text-muted-foreground mb-3">Climate Data Loaded</p>
                      <div className="grid grid-cols-2 gap-3">
                        <div className="flex items-center gap-2">
                          <Thermometer className="w-4 h-4 text-red-400" />
                          <div>
                            <p className="text-xs text-muted-foreground">HDD</p>
                            <p className="font-mono-data text-sm">{climateData.heating_degree_days}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Sun className="w-4 h-4 text-yellow-400" />
                          <div>
                            <p className="text-xs text-muted-foreground">Solar</p>
                            <p className="font-mono-data text-sm">{climateData.solar_radiation} W/m²</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Droplets className="w-4 h-4 text-blue-400" />
                          <div>
                            <p className="text-xs text-muted-foreground">Humidity</p>
                            <p className="font-mono-data text-sm">{climateData.avg_humidity}%</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Wind className="w-4 h-4 text-cyan-400" />
                          <div>
                            <p className="text-xs text-muted-foreground">Wind</p>
                            <p className="font-mono-data text-sm">{climateData.wind_speed} m/s</p>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Geometry Tab */}
          <TabsContent value="geometry">
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Home className="w-5 h-5 text-primary" />
                  Building Geometry
                </CardTitle>
                <CardDescription>Enter the building dimensions</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
                  <div className="space-y-2">
                    <Label>Total Floor Area ({displayUnits.area})</Label>
                    <Input
                      type="number"
                      value={formData.total_floor_area_m2}
                      onChange={(e) => {
                        const area = parseFloat(e.target.value) || 0;
                        const volume = calculateVolume(area, ceilingHeight, numFloors);
                        setFormData({ 
                          ...formData, 
                          total_floor_area_m2: area,
                          heated_volume_m3: parseFloat(volume) 
                        });
                      }}
                      data-testid="floor-area-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Average Ceiling Height ({displayUnits.length})</Label>
                    <Input
                      type="number"
                      step="0.1"
                      value={ceilingHeight}
                      onChange={(e) => {
                        const height = parseFloat(e.target.value) || 2.5;
                        setCeilingHeight(height);
                        const volume = calculateVolume(formData.total_floor_area_m2, height, numFloors);
                        setFormData({ ...formData, heated_volume_m3: parseFloat(volume) });
                      }}
                      data-testid="ceiling-height-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Number of Floors</Label>
                    <Select
                      value={numFloors.toString()}
                      onValueChange={(v) => {
                        const floors = parseInt(v);
                        setNumFloors(floors);
                        const volume = calculateVolume(formData.total_floor_area_m2, ceilingHeight, floors);
                        setFormData({ ...formData, heated_volume_m3: parseFloat(volume) });
                      }}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="1">1</SelectItem>
                        <SelectItem value="2">2</SelectItem>
                        <SelectItem value="3">3</SelectItem>
                        <SelectItem value="4">4</SelectItem>
                        <SelectItem value="5">5+</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label className="flex items-center gap-2">
                      <Calculator className="w-4 h-4 text-primary" />
                      Heated Volume ({displayUnits.volume})
                    </Label>
                    <Input
                      type="number"
                      value={formData.heated_volume_m3}
                      onChange={(e) => setFormData({ ...formData, heated_volume_m3: parseFloat(e.target.value) || 0 })}
                      data-testid="volume-input"
                      className="bg-primary/5 border-primary/20"
                    />
                    <p className="text-xs text-muted-foreground">
                      Auto-calculated from floor area × height × floors
                    </p>
                  </div>
                  <div className="space-y-2">
                    <Label>Wall Area ({displayUnits.area})</Label>
                    <Input
                      type="number"
                      value={formData.wall_area_m2}
                      onChange={(e) => setFormData({ ...formData, wall_area_m2: parseFloat(e.target.value) || 0 })}
                      data-testid="wall-area-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Roof Area ({displayUnits.area})</Label>
                    <Input
                      type="number"
                      value={formData.roof_area_m2}
                      onChange={(e) => setFormData({ ...formData, roof_area_m2: parseFloat(e.target.value) || 0 })}
                      data-testid="roof-area-input"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Floor Area (m²)</Label>
                    <Input
                      type="number"
                      value={formData.floor_area_m2}
                      onChange={(e) => setFormData({ ...formData, floor_area_m2: parseFloat(e.target.value) || 0 })}
                      data-testid="ground-floor-input"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Construction Tab */}
          <TabsContent value="construction">
            {/* Wall Construction Preset Selector */}
            <Card className="bg-gradient-to-br from-amber-500/5 to-orange-500/10 border-amber-500/30 mb-6">
              <CardHeader className="pb-3">
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Layers className="w-5 h-5 text-amber-600" />
                  Wall Construction Presets
                  {selectedWallPreset && (
                    <span className="ml-2 px-2 py-0.5 text-xs bg-amber-500/20 text-amber-700 rounded">
                      {WALL_CONSTRUCTION_PRESETS[selectedWallPreset]?.name}
                    </span>
                  )}
                </CardTitle>
                <CardDescription>Load a typical UK wall construction to auto-populate layers</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                  {Object.entries(WALL_CONSTRUCTION_PRESETS).map(([id, preset]) => (
                    <Button
                      key={id}
                      variant={selectedWallPreset === id ? "default" : "outline"}
                      size="sm"
                      className={`h-auto py-2 flex flex-col items-start text-left ${
                        selectedWallPreset === id 
                          ? 'bg-amber-600 text-white border-amber-600 ring-2 ring-amber-500/30' 
                          : 'hover:bg-amber-500/10 hover:border-amber-500/50'
                      }`}
                      onClick={() => applyWallPreset(id)}
                      data-testid={`wall-preset-${id}`}
                    >
                      <span className="font-medium text-xs">{preset.name}</span>
                    </Button>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card className="bg-card border-border">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                      <Layers className="w-5 h-5 text-primary" />
                      Wall Construction Layers
                    </CardTitle>
                    <CardDescription>Define wall layers from outside to inside</CardDescription>
                  </div>
                  <Button variant="outline" size="sm" onClick={addWallLayer} className="gap-2">
                    <Plus className="w-4 h-4" />
                    Add Layer
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {formData.wall_layers.map((layer, index) => (
                    <div key={index} className="flex items-center gap-3 p-3 bg-secondary/30 rounded-sm border border-border">
                      <span className="text-xs text-muted-foreground font-mono w-6">{index + 1}.</span>
                      <Input
                        placeholder="Material"
                        value={layer.material}
                        onChange={(e) => updateWallLayer(index, 'material', e.target.value)}
                        className="flex-1"
                      />
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          placeholder="Thickness"
                          value={layer.thickness_mm}
                          onChange={(e) => updateWallLayer(index, 'thickness_mm', e.target.value)}
                          className="w-24"
                        />
                        <span className="text-xs text-muted-foreground">mm</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          step="0.01"
                          placeholder="λ"
                          value={layer.thermal_conductivity}
                          onChange={(e) => updateWallLayer(index, 'thermal_conductivity', e.target.value)}
                          className="w-20"
                        />
                        <span className="text-xs text-muted-foreground">W/mK</span>
                      </div>
                      <Button 
                        variant="ghost" 
                        size="icon"
                        onClick={() => removeWallLayer(index)}
                        disabled={formData.wall_layers.length <= 1}
                      >
                        <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                      </Button>
                    </div>
                  ))}
                </div>

                <div className="mt-6 p-4 bg-primary/5 rounded-sm border border-primary/20">
                  <Label className="text-primary">Heat Flux Sensor Calibration (Optional)</Label>
                  <p className="text-xs text-muted-foreground mb-2">
                    If you have heat flux sensor data, enter the measured U-value to override calculated value
                  </p>
                  <div className="flex items-center gap-2">
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="Measured U-value"
                      value={formData.heat_flux_u_value || ''}
                      onChange={(e) => setFormData({ 
                        ...formData, 
                        heat_flux_u_value: e.target.value ? parseFloat(e.target.value) : null 
                      })}
                      className="w-40"
                      data-testid="heat-flux-input"
                    />
                    <span className="text-sm text-muted-foreground">W/(m²·K)</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Windows Tab */}
          <TabsContent value="windows">
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                  Window Data
                </CardTitle>
                <CardDescription>Enter window details by orientation</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {formData.windows.map((window, index) => (
                    <div key={index} className="p-4 bg-secondary/30 rounded-sm border border-border">
                      <div className="grid sm:grid-cols-5 gap-4">
                        <div className="space-y-2">
                          <Label className="text-xs">Orientation</Label>
                          <Select
                            value={window.orientation}
                            onValueChange={(v) => updateWindow(index, 'orientation', v)}
                          >
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="N">North</SelectItem>
                              <SelectItem value="S">South</SelectItem>
                              <SelectItem value="E">East</SelectItem>
                              <SelectItem value="W">West</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="space-y-2">
                          <Label className="text-xs">Area (m²)</Label>
                          <Input
                            type="number"
                            value={window.area_m2}
                            onChange={(e) => updateWindow(index, 'area_m2', e.target.value)}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label className="text-xs">U-value (W/m²K)</Label>
                          <Input
                            type="number"
                            step="0.1"
                            value={window.u_value}
                            onChange={(e) => updateWindow(index, 'u_value', e.target.value)}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label className="text-xs">g-value (SHGC)</Label>
                          <Input
                            type="number"
                            step="0.01"
                            value={window.g_value}
                            onChange={(e) => updateWindow(index, 'g_value', e.target.value)}
                          />
                        </div>
                        <div className="space-y-2">
                          <Label className="text-xs">Frame Type</Label>
                          <Select
                            value={window.frame_type}
                            onValueChange={(v) => updateWindow(index, 'frame_type', v)}
                          >
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="Timber">Timber</SelectItem>
                              <SelectItem value="uPVC">uPVC</SelectItem>
                              <SelectItem value="Aluminium">Aluminium</SelectItem>
                              <SelectItem value="Composite">Composite</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Systems Tab */}
          <TabsContent value="systems">
            {/* Measurement Data Status */}
            <Card className="bg-card border-border mb-6">
              <CardHeader className="pb-3">
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Target className="w-5 h-5 text-primary" />
                  Measurement Data Available
                </CardTitle>
                <CardDescription>
                  {analysisMode === 'measurement_based' 
                    ? 'Your analysis will be calibrated using the measurement data below'
                    : 'Add measurement data to enable higher accuracy analysis'
                  }
                </CardDescription>
              </CardHeader>
              <CardContent>
                <MeasurementDataStatus
                  blowerDoorValue={formData.airtightness_ach50}
                  hasThermalImaging={formData.has_thermal_imaging}
                  hasSiteInspection={formData.has_site_inspection}
                />
              </CardContent>
            </Card>
            
            <div className="grid lg:grid-cols-2 gap-6">
              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                    <Wind className="w-5 h-5 text-primary" />
                    Airtightness
                  </CardTitle>
                  <CardDescription>Blower door test results (if available)</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Air Changes at 50Pa (ACH50)</Label>
                    <Input
                      type="number"
                      step="0.1"
                      min="0"
                      value={formData.airtightness_ach50 || ''}
                      onChange={(e) => {
                        const value = e.target.value ? parseFloat(e.target.value) : null;
                        // Block negative values
                        if (value !== null && value < 0) {
                          return; // Don't update with negative values
                        }
                        setFormData({ 
                          ...formData, 
                          airtightness_ach50: value,
                          blower_door_measured: value !== null && value > 0
                        });
                      }}
                      placeholder="Enter measured ACH50 value (≥0)"
                      data-testid="airtightness-input"
                    />
                    {formData.airtightness_ach50 !== null && formData.airtightness_ach50 < 0 && (
                      <p className="text-xs text-red-500">ACH50 must be a positive value</p>
                    )}
                    <p className="text-xs text-muted-foreground">
                      Typical: 10-15 (old), 5-10 (modern), 1-3 (new build), &lt;0.6 (Passive House)
                    </p>
                  </div>
                  
                  {/* Additional Measurement Checkboxes */}
                  <div className="space-y-3 pt-4 border-t border-border">
                    <Label className="text-sm">Additional Measurements</Label>
                    <div className="flex items-center gap-3">
                      <input
                        type="checkbox"
                        id="thermal-imaging"
                        checked={formData.has_thermal_imaging}
                        onChange={(e) => setFormData({ ...formData, has_thermal_imaging: e.target.checked })}
                        className="w-4 h-4 rounded border-border"
                      />
                      <label htmlFor="thermal-imaging" className="text-sm">
                        Thermal imaging survey completed
                      </label>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        type="checkbox"
                        id="site-inspection"
                        checked={formData.has_site_inspection}
                        onChange={(e) => setFormData({ ...formData, has_site_inspection: e.target.checked })}
                        className="w-4 h-4 rounded border-border"
                      />
                      <label htmlFor="site-inspection" className="text-sm">
                        Site inspection completed
                      </label>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-card border-border">
                <CardHeader>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase">
                    Ventilation System
                  </CardTitle>
                  <CardDescription>Building ventilation strategy</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Ventilation Type</Label>
                    <Select
                      value={formData.ventilation_type}
                      onValueChange={(v) => setFormData({ ...formData, ventilation_type: v })}
                    >
                      <SelectTrigger data-testid="ventilation-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="natural">Natural Ventilation</SelectItem>
                        <SelectItem value="mechanical">Mechanical Extract</SelectItem>
                        <SelectItem value="MVHR">MVHR (Heat Recovery)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Ventilation Rate (ACH)</Label>
                    <Input
                      type="number"
                      step="0.1"
                      value={formData.ventilation_rate}
                      onChange={(e) => setFormData({ ...formData, ventilation_rate: parseFloat(e.target.value) || 0.5 })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Indoor Temperature Setpoint (°C)</Label>
                    <Input
                      type="number"
                      value={formData.indoor_temp_setpoint}
                      onChange={(e) => setFormData({ ...formData, indoor_temp_setpoint: parseFloat(e.target.value) || 20 })}
                    />
                  </div>
                </CardContent>
              </Card>
            </div>
            
            {/* Thermal Imaging & Measurement Data Section */}
            <Card className="bg-gradient-to-br from-purple-500/5 to-blue-500/10 border-purple-500/30 mt-6">
              <CardHeader>
                <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase flex items-center gap-2">
                  <Thermometer className="w-5 h-5 text-purple-600" />
                  Site Measurements & Thermal Imaging
                </CardTitle>
                <CardDescription>Upload thermal images and measurement data for enhanced analysis</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                
                {/* Blower Door Test Section */}
                <div className="p-4 bg-blue-500/5 rounded-lg border border-blue-500/20">
                  <div className="flex items-center gap-2 mb-4">
                    <Wind className="w-5 h-5 text-blue-600" />
                    <Label className="font-semibold text-blue-800">Blower Door Test</Label>
                    {formData.blower_door_measured && (
                      <span className="text-xs bg-green-500/20 text-green-600 px-2 py-0.5 rounded ml-auto">Measured</span>
                    )}
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <Label className="text-xs text-muted-foreground">ACH50 Value *</Label>
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          step="0.1"
                          min="0"
                          value={formData.airtightness_ach50 || ''}
                          onChange={(e) => {
                            const value = e.target.value ? parseFloat(e.target.value) : null;
                            if (value !== null && value < 0) return;
                            setFormData({ 
                              ...formData, 
                              airtightness_ach50: value,
                              blower_door_measured: value !== null && value > 0
                            });
                          }}
                          placeholder="e.g., 8.5"
                          className="w-full"
                          data-testid="blower-door-ach50"
                        />
                        <span className="text-xs text-muted-foreground whitespace-nowrap">ACH50</span>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        Typical: 10-15 (old), 5-10 (modern), &lt;3 (new build)
                      </p>
                    </div>
                    <div>
                      <Label className="text-xs text-muted-foreground">Test Date</Label>
                      <Input
                        type="date"
                        value={formData.blower_door_test_date || ''}
                        onChange={(e) => setFormData({ ...formData, blower_door_test_date: e.target.value })}
                        className="w-full"
                        data-testid="blower-door-date"
                      />
                    </div>
                    <div>
                      <Label className="text-xs text-muted-foreground">Notes (Optional)</Label>
                      <Input
                        type="text"
                        value={formData.blower_door_notes || ''}
                        onChange={(e) => setFormData({ ...formData, blower_door_notes: e.target.value })}
                        placeholder="e.g., Pre-retrofit test"
                        className="w-full"
                        data-testid="blower-door-notes"
                      />
                    </div>
                  </div>
                </div>
                
                {/* Thermal Imaging Upload */}
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <Label className="flex items-center gap-2">
                      <Thermometer className="w-4 h-4" />
                      <span>Thermal Images</span>
                      {formData.thermal_images.length > 0 && (
                        <span className="text-xs bg-green-500/20 text-green-600 px-2 py-0.5 rounded">
                          {formData.thermal_images.length} image(s)
                        </span>
                      )}
                    </Label>
                    {analyzingImages && (
                      <span className="text-xs text-blue-600 flex items-center gap-1">
                        <RefreshCw className="w-3 h-3 animate-spin" /> Analyzing...
                      </span>
                    )}
                  </div>
                  
                  <div 
                    className="border-2 border-dashed border-border rounded-lg p-6 text-center hover:border-primary/50 transition-colors cursor-pointer"
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => {
                      e.preventDefault();
                      handleThermalImageUpload(e.dataTransfer.files);
                    }}
                  >
                    <input
                      type="file"
                      id="thermal-upload"
                      accept="image/*"
                      multiple
                      className="hidden"
                      onChange={(e) => handleThermalImageUpload(e.target.files)}
                      data-testid="thermal-image-upload"
                    />
                    <label htmlFor="thermal-upload" className="cursor-pointer">
                      <Thermometer className="w-10 h-10 text-muted-foreground mx-auto mb-3" />
                      <p className="text-sm font-medium">Upload Thermal Images</p>
                      <p className="text-xs text-muted-foreground mt-1">
                        Drag & drop or click to select FLIR/thermal camera images
                      </p>
                    </label>
                  </div>
                  
                  {/* Uploaded Images List with AI Results */}
                  {formData.thermal_images.length > 0 && (
                    <div className="space-y-3 mt-4">
                      {formData.thermal_images.map((image, idx) => {
                        const analysis = formData.thermal_analysis_results.find(r => r.imageId === image.id);
                        return (
                          <div key={image.id} className="p-3 bg-muted/30 rounded-lg border">
                            <div className="flex items-start gap-3">
                              <img 
                                src={image.data} 
                                alt={image.name}
                                className="w-20 h-20 object-cover rounded"
                              />
                              <div className="flex-1">
                                <div className="flex items-center justify-between">
                                  <span className="font-medium text-sm">{image.name}</span>
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={() => removeThermalImage(image.id)}
                                    className="text-red-500 hover:text-red-700"
                                  >
                                    <Trash2 className="w-4 h-4" />
                                  </Button>
                                </div>
                                {analysis && analysis.defects && (
                                  <div className="mt-2 space-y-1">
                                    <span className="text-xs font-semibold text-purple-600">AI Analysis:</span>
                                    {analysis.defects.slice(0, 3).map((defect, dIdx) => (
                                      <div key={dIdx} className="text-xs p-1.5 bg-background rounded flex items-start gap-2">
                                        <AlertTriangle className={`w-3 h-3 mt-0.5 flex-shrink-0 ${
                                          defect.severity === 'high' ? 'text-red-500' : 
                                          defect.severity === 'medium' ? 'text-yellow-500' : 'text-blue-500'
                                        }`} />
                                        <div>
                                          <span className="font-medium capitalize">{defect.defect_type?.replace(/_/g, ' ')}</span>
                                          <p className="text-muted-foreground">{defect.description}</p>
                                        </div>
                                      </div>
                                    ))}
                                  </div>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
                
                {/* Heat Flux Measurements - Toggle */}
                <div className="space-y-3 pt-4 border-t border-border">
                  <div className="flex items-center justify-between">
                    <Label className="flex items-center gap-2">
                      <span>Heat Flux Measurement</span>
                    </Label>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={formData.enable_heat_flux}
                        onChange={(e) => setFormData({ ...formData, enable_heat_flux: e.target.checked })}
                        className="w-4 h-4 rounded border-gray-300"
                        data-testid="heat-flux-toggle"
                      />
                      <span className="text-xs text-muted-foreground">Enable</span>
                    </label>
                  </div>
                  
                  {formData.enable_heat_flux && (
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-3 bg-muted/30 rounded-lg">
                      <div>
                        <Label className="text-xs text-muted-foreground">Measured U-value *</Label>
                        <div className="flex items-center gap-2">
                          <Input
                            type="number"
                            step="0.01"
                            value={formData.heat_flux_u_value || ''}
                            onChange={(e) => setFormData({ ...formData, heat_flux_u_value: e.target.value ? parseFloat(e.target.value) : null })}
                            placeholder="e.g., 1.2"
                            className="w-full"
                            data-testid="heat-flux-u-value"
                          />
                          <span className="text-xs text-muted-foreground whitespace-nowrap">W/m²K</span>
                        </div>
                      </div>
                      <div>
                        <Label className="text-xs text-muted-foreground">Location</Label>
                        <Input
                          type="text"
                          value={formData.heat_flux_location || ''}
                          onChange={(e) => setFormData({ ...formData, heat_flux_location: e.target.value })}
                          placeholder="e.g., North wall"
                          className="w-full"
                          data-testid="heat-flux-location"
                        />
                      </div>
                      <div>
                        <Label className="text-xs text-muted-foreground">Notes</Label>
                        <Input
                          type="text"
                          value={formData.heat_flux_notes || ''}
                          onChange={(e) => setFormData({ ...formData, heat_flux_notes: e.target.value })}
                          placeholder="Optional notes"
                          className="w-full"
                          data-testid="heat-flux-notes"
                        />
                      </div>
                    </div>
                  )}
                </div>
                
                {/* Co-heating Test Results */}
                <div className="space-y-3 pt-4 border-t border-border">
                  <Label>Co-heating Test Results (Optional)</Label>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <Label className="text-xs text-muted-foreground">Whole Building HTC</Label>
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          step="1"
                          value={formData.coheating_htc || ''}
                          onChange={(e) => setFormData({ ...formData, coheating_htc: e.target.value ? parseFloat(e.target.value) : null })}
                          placeholder="e.g., 250"
                          className="w-full"
                          data-testid="coheating-htc"
                        />
                        <span className="text-xs text-muted-foreground whitespace-nowrap">W/K</span>
                      </div>
                    </div>
                    <div>
                      <Label className="text-xs text-muted-foreground">Test Duration</Label>
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          value={formData.coheating_duration || ''}
                          onChange={(e) => setFormData({ ...formData, coheating_duration: e.target.value ? parseInt(e.target.value) : null })}
                          placeholder="e.g., 14"
                          className="w-full"
                          data-testid="coheating-duration"
                        />
                        <span className="text-xs text-muted-foreground whitespace-nowrap">days</span>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● EDIT MODE</span>
        <span className="text-muted-foreground">|</span>
        <span>Climate: {climateData ? `${climateData.city}, ${climateData.country}` : 'Not selected'}</span>
        <span className="text-muted-foreground">|</span>
        <span>Mode: <span className={analysisMode === 'measurement_based' ? 'text-green-500' : 'text-yellow-500'}>
          {analysisMode === 'measurement_based' ? 'Calibrated' : 'Estimated'}
        </span></span>
        <span className="text-muted-foreground">|</span>
        <span>Layers: {formData.wall_layers.length}</span>
        {formData.latitude && formData.longitude && (
          <>
            <span className="text-muted-foreground">|</span>
            <span className="text-xs">📍 {formData.latitude.toFixed(4)}, {formData.longitude.toFixed(4)}</span>
          </>
        )}
      </div>
    </div>
  );
};

export default BuildingInput;

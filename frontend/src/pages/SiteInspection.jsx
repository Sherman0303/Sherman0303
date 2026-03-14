import React, { useState, useEffect } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { 
  ArrowLeft, Clipboard, Camera, Wind, Thermometer, Droplets, 
  Plus, Check, AlertTriangle, Upload, MapPin, Save, CheckCircle
} from 'lucide-react';
import axios from 'axios';
import { API, useAuth } from '@/App';
import { toast } from 'sonner';

const SiteInspection = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [inspection, setInspection] = useState(null);
  const [activeSection, setActiveSection] = useState('blower-door');
  const [options, setOptions] = useState({
    leakageLocations: [],
    construction: {},
    defectTypes: []
  });

  // Form states
  const [blowerDoor, setBlowerDoor] = useState({
    ach50: '',
    building_volume_m3: '',
    test_date: new Date().toISOString().split('T')[0],
    weather_conditions: '',
    notes: ''
  });

  const [airLeakage, setAirLeakage] = useState({
    location_type: '',
    room: '',
    severity: 'moderate',
    description: ''
  });

  const [construction, setConstruction] = useState({
    element: 'wall',
    construction_type: '',
    insulation_present: false,
    insulation_thickness_mm: '',
    condition: 'fair',
    notes: ''
  });

  const [humidity, setHumidity] = useState({
    room: '',
    indoor_rh_percent: '',
    indoor_temp_c: '',
    condensation_present: false,
    mould_present: false,
    notes: ''
  });

  const [note, setNote] = useState({
    category: 'general',
    title: '',
    description: '',
    priority: 'medium'
  });

  useEffect(() => {
    loadOptions();
    if (buildingId) {
      createOrLoadInspection();
    }
  }, [buildingId]);

  const loadOptions = async () => {
    try {
      const [leakageRes, constructionRes, defectRes] = await Promise.all([
        axios.get(`${API}/inspection/options/leakage-locations`),
        axios.get(`${API}/inspection/options/construction`),
        axios.get(`${API}/inspection/options/defect-types`)
      ]);
      setOptions({
        leakageLocations: leakageRes.data.locations || [],
        construction: constructionRes.data.options || {},
        defectTypes: defectRes.data.defect_types || []
      });
    } catch (error) {
      console.error('Failed to load options:', error);
    }
  };

  const createOrLoadInspection = async () => {
    setLoading(true);
    try {
      // Try to load existing inspection first
      const existingRes = await axios.get(
        `${API}/inspection/building/${buildingId}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      if (existingRes.data.inspections?.length > 0) {
        const latest = existingRes.data.inspections[0];
        if (latest.status !== 'completed') {
          setInspection(latest);
          toast.info('Continuing existing inspection');
          return;
        }
      }
      
      // Create new inspection
      const createRes = await axios.post(
        `${API}/inspection/create`,
        { building_id: buildingId },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      // Load the new inspection
      const inspRes = await axios.get(
        `${API}/inspection/${createRes.data.inspection_id}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setInspection(inspRes.data);
      toast.success('New inspection created');
      
    } catch (error) {
      toast.error('Failed to initialize inspection');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const saveBlowerDoor = async () => {
    if (!blowerDoor.ach50) {
      toast.error('Please enter ACH50 value');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(
        `${API}/inspection/blower-door`,
        {
          inspection_id: inspection.inspection_id,
          blower_door: {
            ach50: parseFloat(blowerDoor.ach50),
            building_volume_m3: blowerDoor.building_volume_m3 ? parseFloat(blowerDoor.building_volume_m3) : null,
            test_date: blowerDoor.test_date,
            weather_conditions: blowerDoor.weather_conditions,
            notes: blowerDoor.notes
          }
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Blower door results saved');
      
      // Refresh inspection
      const res = await axios.get(
        `${API}/inspection/${inspection.inspection_id}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setInspection(res.data);
      
    } catch (error) {
      toast.error('Failed to save');
    } finally {
      setLoading(false);
    }
  };

  const saveAirLeakage = async () => {
    if (!airLeakage.location_type) {
      toast.error('Select a location type');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(
        `${API}/inspection/air-leakage`,
        {
          inspection_id: inspection.inspection_id,
          air_leakage: airLeakage
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Air leakage point added');
      setAirLeakage({ location_type: '', room: '', severity: 'moderate', description: '' });
      
      // Refresh
      const res = await axios.get(
        `${API}/inspection/${inspection.inspection_id}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setInspection(res.data);
      
    } catch (error) {
      toast.error('Failed to save');
    } finally {
      setLoading(false);
    }
  };

  const saveConstruction = async () => {
    if (!construction.construction_type) {
      toast.error('Select construction type');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(
        `${API}/inspection/construction`,
        {
          inspection_id: inspection.inspection_id,
          element: construction.element,
          construction: {
            element: construction.element,
            construction_type: construction.construction_type,
            insulation_present: construction.insulation_present,
            insulation_thickness_mm: construction.insulation_thickness_mm ? parseFloat(construction.insulation_thickness_mm) : null,
            condition: construction.condition,
            notes: construction.notes
          }
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success(`${construction.element} construction saved`);
      
      // Refresh
      const res = await axios.get(
        `${API}/inspection/${inspection.inspection_id}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setInspection(res.data);
      
    } catch (error) {
      toast.error('Failed to save');
    } finally {
      setLoading(false);
    }
  };

  const saveHumidity = async () => {
    if (!humidity.room || !humidity.indoor_rh_percent) {
      toast.error('Enter room and humidity');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(
        `${API}/inspection/humidity`,
        {
          inspection_id: inspection.inspection_id,
          humidity: {
            room: humidity.room,
            indoor_rh_percent: parseFloat(humidity.indoor_rh_percent),
            indoor_temp_c: parseFloat(humidity.indoor_temp_c) || 20,
            condensation_present: humidity.condensation_present,
            mould_present: humidity.mould_present,
            notes: humidity.notes
          }
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Humidity reading added');
      setHumidity({ room: '', indoor_rh_percent: '', indoor_temp_c: '', condensation_present: false, mould_present: false, notes: '' });
      
      // Refresh
      const res = await axios.get(
        `${API}/inspection/${inspection.inspection_id}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setInspection(res.data);
      
    } catch (error) {
      toast.error('Failed to save');
    } finally {
      setLoading(false);
    }
  };

  const completeInspection = async () => {
    setLoading(true);
    try {
      const res = await axios.post(
        `${API}/inspection/${inspection.inspection_id}/complete`,
        {},
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success(`Inspection complete! Quality score: ${res.data.data_quality_score}%`);
      navigate('/dashboard');
    } catch (error) {
      toast.error('Failed to complete inspection');
    } finally {
      setLoading(false);
    }
  };

  const getAirtightnessRating = (ach50) => {
    if (!ach50) return null;
    if (ach50 <= 1) return { label: 'Excellent (Passivhaus)', color: 'text-emerald-500' };
    if (ach50 <= 3) return { label: 'Very Good', color: 'text-green-500' };
    if (ach50 <= 5) return { label: 'Good', color: 'text-lime-500' };
    if (ach50 <= 7) return { label: 'Average', color: 'text-yellow-500' };
    if (ach50 <= 10) return { label: 'Below Average', color: 'text-orange-500' };
    return { label: 'Poor', color: 'text-red-500' };
  };

  const sections = [
    { id: 'blower-door', label: 'Blower Door', icon: Wind },
    { id: 'leakage', label: 'Air Leakage', icon: MapPin },
    { id: 'construction', label: 'Construction', icon: Clipboard },
    { id: 'humidity', label: 'Humidity', icon: Droplets },
    { id: 'summary', label: 'Summary', icon: CheckCircle },
  ];

  if (!inspection) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <Wind className="w-12 h-12 mx-auto mb-4 animate-spin text-primary" />
          <p>Initializing inspection...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Mobile Header */}
      <header className="border-b border-border bg-card sticky top-0 z-50">
        <div className="px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="text-muted-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div>
              <div className="font-semibold text-sm" style={{ fontFamily: 'Barlow Condensed' }}>
                SITE INSPECTION
              </div>
              <div className="text-xs text-muted-foreground">{inspection.inspection_id}</div>
            </div>
          </div>
          <Button size="sm" onClick={completeInspection} disabled={loading}>
            <Check className="w-4 h-4 mr-1" /> Complete
          </Button>
        </div>
        
        {/* Section Tabs - Horizontal Scroll */}
        <div className="flex overflow-x-auto px-2 pb-2 gap-1 no-scrollbar">
          {sections.map(s => (
            <button
              key={s.id}
              onClick={() => setActiveSection(s.id)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs whitespace-nowrap transition-colors ${
                activeSection === s.id 
                  ? 'bg-primary text-primary-foreground' 
                  : 'bg-muted text-muted-foreground'
              }`}
            >
              <s.icon className="w-3.5 h-3.5" />
              {s.label}
            </button>
          ))}
        </div>
      </header>

      <main className="px-4 py-4 max-w-lg mx-auto">
        {/* Blower Door Section */}
        {activeSection === 'blower-door' && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                <Wind className="w-5 h-5 text-primary" />
                Blower Door Test
              </CardTitle>
              <CardDescription>Enter airtightness test results</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>ACH50 (Air changes/hour at 50Pa) *</Label>
                <Input
                  type="number"
                  step="0.1"
                  value={blowerDoor.ach50}
                  onChange={e => setBlowerDoor(p => ({...p, ach50: e.target.value}))}
                  placeholder="e.g., 8.5"
                  className="text-lg"
                  data-testid="ach50-input"
                />
                {blowerDoor.ach50 && (
                  <div className={`mt-2 text-sm ${getAirtightnessRating(parseFloat(blowerDoor.ach50))?.color}`}>
                    {getAirtightnessRating(parseFloat(blowerDoor.ach50))?.label}
                  </div>
                )}
              </div>
              
              <div>
                <Label>Building Volume (m³)</Label>
                <Input
                  type="number"
                  value={blowerDoor.building_volume_m3}
                  onChange={e => setBlowerDoor(p => ({...p, building_volume_m3: e.target.value}))}
                  placeholder="e.g., 250"
                />
              </div>
              
              <div>
                <Label>Test Date</Label>
                <Input
                  type="date"
                  value={blowerDoor.test_date}
                  onChange={e => setBlowerDoor(p => ({...p, test_date: e.target.value}))}
                />
              </div>
              
              <div>
                <Label>Weather Conditions</Label>
                <Input
                  value={blowerDoor.weather_conditions}
                  onChange={e => setBlowerDoor(p => ({...p, weather_conditions: e.target.value}))}
                  placeholder="e.g., Calm, 12°C"
                />
              </div>
              
              <div>
                <Label>Notes</Label>
                <Textarea
                  value={blowerDoor.notes}
                  onChange={e => setBlowerDoor(p => ({...p, notes: e.target.value}))}
                  placeholder="Additional observations..."
                  rows={3}
                />
              </div>
              
              <Button onClick={saveBlowerDoor} className="w-full" disabled={loading}>
                <Save className="w-4 h-4 mr-2" /> Save Results
              </Button>
              
              {inspection.blower_door && (
                <div className="p-3 bg-emerald-500/10 rounded-lg border border-emerald-500/30">
                  <div className="flex items-center gap-2 text-emerald-500 text-sm">
                    <Check className="w-4 h-4" />
                    Saved: ACH50 = {inspection.blower_door.ach50}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Air Leakage Section */}
        {activeSection === 'leakage' && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                <MapPin className="w-5 h-5 text-primary" />
                Air Leakage Points
              </CardTitle>
              <CardDescription>Mark locations of air leakage</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>Location Type *</Label>
                <Select
                  value={airLeakage.location_type}
                  onValueChange={v => setAirLeakage(p => ({...p, location_type: v}))}
                >
                  <SelectTrigger data-testid="leakage-type">
                    <SelectValue placeholder="Select location..." />
                  </SelectTrigger>
                  <SelectContent>
                    {options.leakageLocations.map(loc => (
                      <SelectItem key={loc.id} value={loc.id}>{loc.label}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              
              <div>
                <Label>Room</Label>
                <Input
                  value={airLeakage.room}
                  onChange={e => setAirLeakage(p => ({...p, room: e.target.value}))}
                  placeholder="e.g., Master bedroom"
                />
              </div>
              
              <div>
                <Label>Severity</Label>
                <Select
                  value={airLeakage.severity}
                  onValueChange={v => setAirLeakage(p => ({...p, severity: v}))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="minor">Minor</SelectItem>
                    <SelectItem value="moderate">Moderate</SelectItem>
                    <SelectItem value="severe">Severe</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              
              <div>
                <Label>Description</Label>
                <Textarea
                  value={airLeakage.description}
                  onChange={e => setAirLeakage(p => ({...p, description: e.target.value}))}
                  placeholder="Describe the leakage..."
                  rows={2}
                />
              </div>
              
              <Button onClick={saveAirLeakage} className="w-full" disabled={loading}>
                <Plus className="w-4 h-4 mr-2" /> Add Leakage Point
              </Button>
              
              {/* Saved leakage points */}
              {inspection.air_leakage_points?.length > 0 && (
                <div className="space-y-2 pt-4 border-t">
                  <Label className="text-muted-foreground">Saved Points:</Label>
                  {inspection.air_leakage_points.map((p, i) => (
                    <div key={i} className="flex items-center justify-between p-2 bg-muted rounded text-sm">
                      <span className="capitalize">{p.location_type?.replace(/_/g, ' ')}</span>
                      <span className={`px-2 py-0.5 rounded text-xs ${
                        p.severity === 'severe' ? 'bg-red-500/20 text-red-500' :
                        p.severity === 'moderate' ? 'bg-amber-500/20 text-amber-500' :
                        'bg-blue-500/20 text-blue-500'
                      }`}>{p.severity}</span>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Construction Section */}
        {activeSection === 'construction' && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                <Clipboard className="w-5 h-5 text-primary" />
                Construction Survey
              </CardTitle>
              <CardDescription>Record construction details</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>Element *</Label>
                <Select
                  value={construction.element}
                  onValueChange={v => setConstruction(p => ({...p, element: v, construction_type: ''}))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="wall">Walls</SelectItem>
                    <SelectItem value="roof">Roof</SelectItem>
                    <SelectItem value="floor">Floor</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              
              <div>
                <Label>Construction Type *</Label>
                <Select
                  value={construction.construction_type}
                  onValueChange={v => setConstruction(p => ({...p, construction_type: v}))}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select type..." />
                  </SelectTrigger>
                  <SelectContent>
                    {(options.construction[construction.element] || []).map(opt => (
                      <SelectItem key={opt.id} value={opt.id}>{opt.label}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              
              <div className="flex items-center gap-2">
                <Checkbox
                  id="insulation"
                  checked={construction.insulation_present}
                  onCheckedChange={v => setConstruction(p => ({...p, insulation_present: v}))}
                />
                <Label htmlFor="insulation">Insulation Present</Label>
              </div>
              
              {construction.insulation_present && (
                <div>
                  <Label>Insulation Thickness (mm)</Label>
                  <Input
                    type="number"
                    value={construction.insulation_thickness_mm}
                    onChange={e => setConstruction(p => ({...p, insulation_thickness_mm: e.target.value}))}
                    placeholder="e.g., 100"
                  />
                </div>
              )}
              
              <div>
                <Label>Condition</Label>
                <Select
                  value={construction.condition}
                  onValueChange={v => setConstruction(p => ({...p, condition: v}))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="good">Good</SelectItem>
                    <SelectItem value="fair">Fair</SelectItem>
                    <SelectItem value="poor">Poor</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              
              <div>
                <Label>Notes</Label>
                <Textarea
                  value={construction.notes}
                  onChange={e => setConstruction(p => ({...p, notes: e.target.value}))}
                  placeholder="Additional observations..."
                  rows={2}
                />
              </div>
              
              <Button onClick={saveConstruction} className="w-full" disabled={loading}>
                <Save className="w-4 h-4 mr-2" /> Save Construction Data
              </Button>
              
              {/* Saved construction data */}
              <div className="space-y-2 pt-4 border-t">
                <Label className="text-muted-foreground">Saved Data:</Label>
                {inspection.wall_construction && (
                  <div className="p-2 bg-emerald-500/10 rounded text-sm flex items-center gap-2">
                    <Check className="w-4 h-4 text-emerald-500" />
                    Walls: {inspection.wall_construction.construction_type?.replace(/_/g, ' ')}
                  </div>
                )}
                {inspection.roof_construction && (
                  <div className="p-2 bg-emerald-500/10 rounded text-sm flex items-center gap-2">
                    <Check className="w-4 h-4 text-emerald-500" />
                    Roof: {inspection.roof_construction.construction_type?.replace(/_/g, ' ')}
                  </div>
                )}
                {inspection.floor_construction && (
                  <div className="p-2 bg-emerald-500/10 rounded text-sm flex items-center gap-2">
                    <Check className="w-4 h-4 text-emerald-500" />
                    Floor: {inspection.floor_construction.construction_type?.replace(/_/g, ' ')}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Humidity Section */}
        {activeSection === 'humidity' && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                <Droplets className="w-5 h-5 text-primary" />
                Humidity Readings
              </CardTitle>
              <CardDescription>Record moisture and humidity data</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>Room *</Label>
                <Input
                  value={humidity.room}
                  onChange={e => setHumidity(p => ({...p, room: e.target.value}))}
                  placeholder="e.g., Kitchen"
                />
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label>Humidity (%) *</Label>
                  <Input
                    type="number"
                    value={humidity.indoor_rh_percent}
                    onChange={e => setHumidity(p => ({...p, indoor_rh_percent: e.target.value}))}
                    placeholder="e.g., 65"
                  />
                </div>
                <div>
                  <Label>Temperature (°C)</Label>
                  <Input
                    type="number"
                    step="0.1"
                    value={humidity.indoor_temp_c}
                    onChange={e => setHumidity(p => ({...p, indoor_temp_c: e.target.value}))}
                    placeholder="e.g., 20"
                  />
                </div>
              </div>
              
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2">
                  <Checkbox
                    id="condensation"
                    checked={humidity.condensation_present}
                    onCheckedChange={v => setHumidity(p => ({...p, condensation_present: v}))}
                  />
                  <Label htmlFor="condensation">Condensation</Label>
                </div>
                <div className="flex items-center gap-2">
                  <Checkbox
                    id="mould"
                    checked={humidity.mould_present}
                    onCheckedChange={v => setHumidity(p => ({...p, mould_present: v}))}
                  />
                  <Label htmlFor="mould">Mould</Label>
                </div>
              </div>
              
              <div>
                <Label>Notes</Label>
                <Textarea
                  value={humidity.notes}
                  onChange={e => setHumidity(p => ({...p, notes: e.target.value}))}
                  placeholder="Location of condensation, mould extent..."
                  rows={2}
                />
              </div>
              
              <Button onClick={saveHumidity} className="w-full" disabled={loading}>
                <Plus className="w-4 h-4 mr-2" /> Add Reading
              </Button>
              
              {/* Saved humidity readings */}
              {inspection.humidity_readings?.length > 0 && (
                <div className="space-y-2 pt-4 border-t">
                  <Label className="text-muted-foreground">Saved Readings:</Label>
                  {inspection.humidity_readings.map((h, i) => (
                    <div key={i} className="flex items-center justify-between p-2 bg-muted rounded text-sm">
                      <span>{h.room}</span>
                      <div className="flex items-center gap-2">
                        <span>{h.indoor_rh_percent}% RH</span>
                        {h.condensation_present && <span className="text-amber-500">💧</span>}
                        {h.mould_present && <span className="text-red-500">🔴</span>}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Summary Section */}
        {activeSection === 'summary' && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-base">
                <CheckCircle className="w-5 h-5 text-primary" />
                Inspection Summary
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className={`p-3 rounded-lg border ${inspection.blower_door ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-muted border-border'}`}>
                  <div className="text-xs text-muted-foreground">Blower Door</div>
                  <div className="font-medium">
                    {inspection.blower_door ? `ACH50: ${inspection.blower_door.ach50}` : 'Not recorded'}
                  </div>
                </div>
                <div className={`p-3 rounded-lg border ${inspection.air_leakage_points?.length > 0 ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-muted border-border'}`}>
                  <div className="text-xs text-muted-foreground">Air Leaks</div>
                  <div className="font-medium">{inspection.air_leakage_points?.length || 0} points</div>
                </div>
                <div className={`p-3 rounded-lg border ${inspection.wall_construction ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-muted border-border'}`}>
                  <div className="text-xs text-muted-foreground">Wall Type</div>
                  <div className="font-medium text-sm truncate">
                    {inspection.wall_construction?.construction_type?.replace(/_/g, ' ') || 'Not recorded'}
                  </div>
                </div>
                <div className={`p-3 rounded-lg border ${inspection.humidity_readings?.length > 0 ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-muted border-border'}`}>
                  <div className="text-xs text-muted-foreground">Humidity</div>
                  <div className="font-medium">{inspection.humidity_readings?.length || 0} readings</div>
                </div>
              </div>
              
              <div className="p-4 bg-primary/5 rounded-lg border border-primary/20">
                <div className="text-sm text-muted-foreground mb-1">Data Quality Score</div>
                <div className="text-2xl font-bold text-primary">
                  {inspection.data_quality_score || 0}%
                </div>
                <div className="text-xs text-muted-foreground mt-1">
                  {(inspection.data_quality_score || 0) >= 40 ? '✅ Ready for calibration' : '⚠️ More data needed'}
                </div>
              </div>
              
              <Button onClick={completeInspection} className="w-full" disabled={loading} size="lg">
                <Check className="w-5 h-5 mr-2" /> Complete Inspection
              </Button>
            </CardContent>
          </Card>
        )}
      </main>
    </div>
  );
};

export default SiteInspection;

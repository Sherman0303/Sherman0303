import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Building2, ArrowLeft, Wrench, CheckCircle, AlertTriangle, ChevronDown, ChevronUp, FileText } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';
import { toast } from 'sonner';

const ConstructionDetails = () => {
  const [junctions, setJunctions] = useState([]);
  const [selectedJunction, setSelectedJunction] = useState(null);
  const [junctionDetail, setJunctionDetail] = useState(null);
  const [airtightnessChecklist, setAirtightnessChecklist] = useState(null);
  const [loading, setLoading] = useState(false);
  const [expandedSections, setExpandedSections] = useState({});

  useEffect(() => {
    loadJunctions();
    loadAirtightnessChecklist();
  }, []);

  const loadJunctions = async () => {
    try {
      const response = await axios.get(`${API}/construction-details/junctions`);
      setJunctions(response.data);
    } catch (error) {
      toast.error('Failed to load junction types');
    }
  };

  const loadAirtightnessChecklist = async () => {
    try {
      const response = await axios.get(`${API}/construction-details/airtightness-checklist`);
      setAirtightnessChecklist(response.data);
    } catch (error) {
      console.error('Failed to load checklist');
    }
  };

  const loadJunctionDetail = async (junctionType) => {
    setSelectedJunction(junctionType);
    setLoading(true);
    try {
      const response = await axios.get(`${API}/construction-details/junctions/${junctionType}`);
      setJunctionDetail(response.data);
    } catch (error) {
      toast.error('Failed to load detail');
    } finally {
      setLoading(false);
    }
  };

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'Windows & Doors': return '🪟';
      case 'Wall Insulation': return '🧱';
      case 'Junctions': return '📐';
      case 'Airtightness': return '💨';
      default: return '🔧';
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Wrench className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                CONSTRUCTION DETAILS
              </span>
            </div>
          </div>
          <Link to="/dashboard">
            <Button variant="outline" size="sm">Back to Dashboard</Button>
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            CONSTRUCTION DETAIL GENERATOR
          </h1>
          <p className="text-muted-foreground">
            Step-by-step construction details for thermal bridge and airtightness solutions
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Junction List */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Detail Types</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {junctions.map((junction) => (
                  <button
                    key={junction.id}
                    onClick={() => loadJunctionDetail(junction.id)}
                    className={`w-full text-left p-3 rounded border transition-colors ${
                      selectedJunction === junction.id 
                        ? 'border-primary bg-primary/10' 
                        : 'border-border hover:border-primary/50'
                    }`}
                    data-testid={`junction-${junction.id}`}
                  >
                    <div className="flex items-center gap-2">
                      <span>{getCategoryIcon(junction.category)}</span>
                      <div>
                        <div className="font-medium text-sm">{junction.title}</div>
                        <div className="text-xs text-muted-foreground">{junction.category}</div>
                      </div>
                    </div>
                  </button>
                ))}
              </CardContent>
            </Card>

            {/* Airtightness Quick Checklist */}
            {airtightnessChecklist && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <CheckCircle className="w-5 h-5 text-emerald-500" />
                    Airtightness Checklist
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  {Object.entries(airtightnessChecklist).map(([section, items]) => (
                    <div key={section}>
                      <button
                        onClick={() => toggleSection(section)}
                        className="w-full flex items-center justify-between p-2 bg-muted rounded hover:bg-muted/80"
                      >
                        <span className="text-sm font-medium capitalize">{section.replace(/_/g, ' ')}</span>
                        {expandedSections[section] ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                      </button>
                      {expandedSections[section] && (
                        <ul className="mt-2 space-y-1 pl-4">
                          {items.map((item, i) => (
                            <li key={i} className="text-xs text-muted-foreground flex items-start gap-2">
                              <span className="text-primary mt-0.5">•</span>
                              {item}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </CardContent>
              </Card>
            )}
          </div>

          {/* Detail View */}
          <div className="lg:col-span-2 space-y-6">
            {loading && (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin w-8 h-8 border-2 border-primary border-t-transparent rounded-full" />
              </div>
            )}

            {junctionDetail && !loading && (
              <>
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <span>{getCategoryIcon(junctionDetail.category)}</span>
                      {junctionDetail.title}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-muted-foreground mb-4">{junctionDetail.description}</p>
                    
                    {/* Layers */}
                    {junctionDetail.layers && (
                      <div className="mb-6">
                        <h3 className="font-semibold mb-2">Construction Layers</h3>
                        <div className="space-y-2">
                          {junctionDetail.layers.map((layer, i) => (
                            <div key={i} className="flex items-center gap-3 p-2 bg-muted rounded">
                              <span className="w-6 h-6 rounded bg-primary/20 flex items-center justify-center text-xs font-mono">
                                {i + 1}
                              </span>
                              <div className="flex-1">
                                <div className="font-medium text-sm">{layer.name}</div>
                                <div className="text-xs text-muted-foreground">{layer.purpose}</div>
                              </div>
                              <span className="text-xs text-primary">{layer.position}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Installation Sequence */}
                <Card>
                  <CardHeader>
                    <CardTitle>Installation Sequence</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ol className="space-y-3">
                      {junctionDetail.installation_sequence?.map((step, i) => (
                        <li key={i} className="flex gap-3 text-sm">
                          <span className="w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-xs font-mono flex-shrink-0">
                            {i + 1}
                          </span>
                          <span>{step.replace(/^\d+\.\s*/, '')}</span>
                        </li>
                      ))}
                    </ol>
                  </CardContent>
                </Card>

                {/* Critical Details & Thermal Bridge Prevention */}
                <div className="grid md:grid-cols-2 gap-6">
                  {junctionDetail.critical_details && (
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <AlertTriangle className="w-5 h-5 text-amber-500" />
                          Critical Details
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ul className="space-y-2">
                          {junctionDetail.critical_details.map((detail, i) => (
                            <li key={i} className="text-sm flex items-start gap-2">
                              <span className="text-amber-500 mt-1">•</span>
                              {detail}
                            </li>
                          ))}
                        </ul>
                      </CardContent>
                    </Card>
                  )}

                  {junctionDetail.thermal_bridge_prevention && (
                    <Card>
                      <CardHeader>
                        <CardTitle>Thermal Bridge Prevention</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ul className="space-y-2">
                          {junctionDetail.thermal_bridge_prevention.map((item, i) => (
                            <li key={i} className="text-sm flex items-start gap-2">
                              <span className="text-primary mt-1">•</span>
                              {item}
                            </li>
                          ))}
                        </ul>
                      </CardContent>
                    </Card>
                  )}
                </div>

                {/* Airtightness & Quality Verification */}
                <div className="grid md:grid-cols-2 gap-6">
                  {junctionDetail.airtightness_checklist && (
                    <Card className="border-emerald-500/50">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <CheckCircle className="w-5 h-5 text-emerald-500" />
                          Airtightness Checklist
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ul className="space-y-2">
                          {junctionDetail.airtightness_checklist.map((item, i) => (
                            <li key={i} className="text-sm flex items-start gap-2">
                              <span className="text-emerald-500 mt-1">✓</span>
                              {item}
                            </li>
                          ))}
                        </ul>
                      </CardContent>
                    </Card>
                  )}

                  {junctionDetail.quality_verification && (
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <FileText className="w-5 h-5" />
                          Quality Verification
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ul className="space-y-2">
                          {junctionDetail.quality_verification.map((item, i) => (
                            <li key={i} className="text-sm flex items-start gap-2">
                              <span className="text-primary mt-1">□</span>
                              {item}
                            </li>
                          ))}
                        </ul>
                      </CardContent>
                    </Card>
                  )}
                </div>
              </>
            )}

            {!junctionDetail && !loading && (
              <div className="flex items-center justify-center h-64 border-2 border-dashed border-border rounded-lg">
                <div className="text-center text-muted-foreground">
                  <Wrench className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Select a detail type to view construction guidance</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default ConstructionDetails;

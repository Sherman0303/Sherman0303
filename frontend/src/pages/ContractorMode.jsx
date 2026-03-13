import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  ArrowLeft, Wrench, CheckCircle, AlertTriangle, 
  ListChecks, Package, FileText, Shield
} from 'lucide-react';
import { toast } from 'sonner';

const ContractorMode = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const [guidanceList, setGuidanceList] = useState([]);
  const [selectedGuidance, setSelectedGuidance] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchGuidanceList();
  }, []);

  const fetchGuidanceList = async () => {
    try {
      const response = await axios.get(`${API}/contractor/guidance`);
      setGuidanceList(response.data);
      if (response.data.length > 0) {
        fetchGuidanceDetails(response.data[0].id);
      }
    } catch (error) {
      toast.error('Failed to load contractor guidance');
    }
    setLoading(false);
  };

  const fetchGuidanceDetails = async (guidanceId) => {
    try {
      const response = await axios.get(`${API}/contractor/guidance/${guidanceId}`);
      setSelectedGuidance(response.data);
    } catch (error) {
      toast.error('Failed to load guidance details');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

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
              <Wrench className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                CONTRACTOR MODE
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 
            className="text-3xl font-bold uppercase tracking-wide"
            style={{ fontFamily: 'Barlow Condensed' }}
          >
            Installation Guidance
          </h1>
          <p className="text-muted-foreground">
            Step-by-step retrofit installation procedures based on Passive House methodology
          </p>
        </div>

        <div className="grid lg:grid-cols-4 gap-6">
          {/* Guidance Selection */}
          <div className="space-y-3">
            <p className="text-xs uppercase text-muted-foreground font-semibold mb-2">Select Guidance</p>
            {guidanceList.map((guide) => (
              <Card 
                key={guide.id}
                className={`bg-card border-border cursor-pointer card-hover ${
                  selectedGuidance?.title === guide.title ? 'border-primary' : ''
                }`}
                onClick={() => fetchGuidanceDetails(guide.id)}
                data-testid={`guidance-${guide.id}`}
              >
                <CardContent className="p-4">
                  <Badge variant="outline" className="mb-2">{guide.category}</Badge>
                  <h3 className="font-semibold text-sm">{guide.title}</h3>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Guidance Details */}
          <div className="lg:col-span-3">
            {selectedGuidance ? (
              <Card className="bg-card border-border">
                <CardHeader>
                  <div className="flex items-center gap-2 mb-2">
                    <Badge>{selectedGuidance.category}</Badge>
                  </div>
                  <CardTitle style={{ fontFamily: 'Barlow Condensed' }} className="uppercase text-2xl">
                    {selectedGuidance.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="materials" className="space-y-6">
                    <TabsList className="bg-secondary">
                      <TabsTrigger value="materials" className="gap-2">
                        <Package className="w-4 h-4" />
                        Materials
                      </TabsTrigger>
                      <TabsTrigger value="installation" className="gap-2">
                        <ListChecks className="w-4 h-4" />
                        Installation
                      </TabsTrigger>
                      <TabsTrigger value="airtightness" className="gap-2">
                        <Shield className="w-4 h-4" />
                        Airtightness
                      </TabsTrigger>
                      <TabsTrigger value="quality" className="gap-2">
                        <CheckCircle className="w-4 h-4" />
                        Quality
                      </TabsTrigger>
                    </TabsList>

                    {/* Materials Tab */}
                    <TabsContent value="materials">
                      <div className="space-y-3">
                        <h3 
                          className="text-lg font-semibold uppercase flex items-center gap-2"
                          style={{ fontFamily: 'Barlow Condensed' }}
                        >
                          <Package className="w-5 h-5 text-primary" />
                          Required Materials
                        </h3>
                        <div className="grid sm:grid-cols-2 gap-3">
                          {selectedGuidance.materials.map((material, index) => (
                            <div 
                              key={index}
                              className="flex items-start gap-3 p-3 bg-secondary/30 rounded-sm border border-border"
                            >
                              <div className="w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center text-xs font-mono">
                                {index + 1}
                              </div>
                              <span className="text-sm">{material}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </TabsContent>

                    {/* Installation Tab */}
                    <TabsContent value="installation">
                      <div className="space-y-3">
                        <h3 
                          className="text-lg font-semibold uppercase flex items-center gap-2"
                          style={{ fontFamily: 'Barlow Condensed' }}
                        >
                          <ListChecks className="w-5 h-5 text-primary" />
                          Installation Sequence
                        </h3>
                        <div className="space-y-3">
                          {selectedGuidance.installation_steps.map((step, index) => (
                            <div 
                              key={index}
                              className="flex items-start gap-3 p-4 bg-secondary/30 rounded-sm border border-border"
                            >
                              <div className="w-8 h-8 rounded-sm bg-primary text-primary-foreground flex items-center justify-center text-sm font-mono font-bold shrink-0">
                                {step.match(/^\d+/) || index + 1}
                              </div>
                              <span className="text-sm pt-1">{step.replace(/^\d+\.\s*/, '')}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </TabsContent>

                    {/* Airtightness Tab */}
                    <TabsContent value="airtightness">
                      <div className="space-y-3">
                        <h3 
                          className="text-lg font-semibold uppercase flex items-center gap-2"
                          style={{ fontFamily: 'Barlow Condensed' }}
                        >
                          <Shield className="w-5 h-5 text-primary" />
                          Airtightness Detailing
                        </h3>
                        <div className="space-y-3">
                          {selectedGuidance.airtightness_details.map((detail, index) => (
                            <div 
                              key={index}
                              className="flex items-start gap-3 p-3 bg-primary/5 rounded-sm border border-primary/20"
                            >
                              <CheckCircle className="w-5 h-5 text-primary shrink-0 mt-0.5" />
                              <span className="text-sm">{detail}</span>
                            </div>
                          ))}
                        </div>
                        
                        {selectedGuidance.warnings && selectedGuidance.warnings.length > 0 && (
                          <div className="mt-6">
                            <h4 
                              className="text-lg font-semibold uppercase flex items-center gap-2 mb-3 text-yellow-500"
                              style={{ fontFamily: 'Barlow Condensed' }}
                            >
                              <AlertTriangle className="w-5 h-5" />
                              Warnings
                            </h4>
                            <div className="space-y-2">
                              {selectedGuidance.warnings.map((warning, index) => (
                                <div 
                                  key={index}
                                  className="flex items-start gap-3 p-3 bg-yellow-500/10 rounded-sm border border-yellow-500/30"
                                >
                                  <AlertTriangle className="w-5 h-5 text-yellow-500 shrink-0 mt-0.5" />
                                  <span className="text-sm">{warning}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </TabsContent>

                    {/* Quality Tab */}
                    <TabsContent value="quality">
                      <div className="space-y-3">
                        <h3 
                          className="text-lg font-semibold uppercase flex items-center gap-2"
                          style={{ fontFamily: 'Barlow Condensed' }}
                        >
                          <CheckCircle className="w-5 h-5 text-green-500" />
                          Quality Control Checks
                        </h3>
                        <div className="space-y-3">
                          {selectedGuidance.quality_checks.map((check, index) => (
                            <div 
                              key={index}
                              className="flex items-center gap-3 p-3 bg-green-500/5 rounded-sm border border-green-500/20"
                            >
                              <div className="w-6 h-6 rounded-sm bg-green-500/20 flex items-center justify-center">
                                <CheckCircle className="w-4 h-4 text-green-500" />
                              </div>
                              <span className="text-sm flex-1">{check}</span>
                              <Badge variant="outline" className="text-green-500 border-green-500">
                                Required
                              </Badge>
                            </div>
                          ))}
                        </div>

                        <div className="mt-6 p-4 bg-secondary/30 rounded-sm border border-border">
                          <h4 className="font-semibold mb-2 flex items-center gap-2">
                            <FileText className="w-4 h-4 text-primary" />
                            Verification Steps
                          </h4>
                          <ul className="space-y-2 text-sm text-muted-foreground">
                            <li className="flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-primary" />
                              Conduct blower door test after completion
                            </li>
                            <li className="flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-primary" />
                              Perform thermal imaging scan
                            </li>
                            <li className="flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-primary" />
                              Document all installations with photos
                            </li>
                            <li className="flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-primary" />
                              Complete quality checklist sign-off
                            </li>
                          </ul>
                        </div>
                      </div>
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>
            ) : (
              <Card className="bg-card border-border border-dashed">
                <CardContent className="py-12 text-center">
                  <Wrench className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                  <h3 
                    className="text-lg font-semibold mb-2 uppercase"
                    style={{ fontFamily: 'Barlow Condensed' }}
                  >
                    Select a Guidance Topic
                  </h3>
                  <p className="text-muted-foreground">
                    Choose a retrofit method from the list to view installation details
                  </p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● CONTRACTOR MODE</span>
        <span className="text-muted-foreground">|</span>
        <span>Available Guides: {guidanceList.length}</span>
        <span className="text-muted-foreground">|</span>
        <span>Selected: {selectedGuidance?.title || 'None'}</span>
      </div>
    </div>
  );
};

export default ContractorMode;

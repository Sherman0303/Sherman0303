import React, { useState, useEffect } from 'react';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  ArrowLeft, Database, Boxes, Layers, Square, Wind, Search
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { toast } from 'sonner';

const MaterialsDatabase = () => {
  const [materials, setMaterials] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    fetchMaterials();
  }, []);

  const fetchMaterials = async () => {
    try {
      const response = await axios.get(`${API}/materials`);
      setMaterials(response.data);
    } catch (error) {
      toast.error('Failed to load materials database');
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const filterMaterials = (materialsList) => {
    if (!searchTerm) return Object.entries(materialsList);
    return Object.entries(materialsList).filter(([key, mat]) => 
      mat.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      mat.category?.toLowerCase().includes(searchTerm.toLowerCase())
    );
  };

  const getCategoryIcon = (category) => {
    switch(category) {
      case 'insulation': return <Layers className="w-4 h-4" />;
      case 'masonry': return <Boxes className="w-4 h-4" />;
      case 'glazing': return <Square className="w-4 h-4" />;
      case 'membrane': return <Wind className="w-4 h-4" />;
      default: return <Database className="w-4 h-4" />;
    }
  };

  const getCarbonBadge = (carbon) => {
    if (carbon < 0) return <Badge className="bg-green-600">Carbon Negative</Badge>;
    if (carbon < 1) return <Badge className="bg-green-500">Low Carbon</Badge>;
    if (carbon < 3) return <Badge variant="secondary">Moderate</Badge>;
    return <Badge variant="destructive">High Carbon</Badge>;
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
              <Database className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                MATERIALS DATABASE
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Search */}
        <div className="mb-6">
          <div className="relative max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              placeholder="Search materials..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>
        </div>

        <Tabs defaultValue="insulation" className="space-y-6">
          <TabsList className="bg-card border border-border flex-wrap h-auto">
            <TabsTrigger value="insulation" className="gap-2">
              <Layers className="w-4 h-4" />
              Insulation
            </TabsTrigger>
            <TabsTrigger value="wall_materials" className="gap-2">
              <Boxes className="w-4 h-4" />
              Wall Materials
            </TabsTrigger>
            <TabsTrigger value="windows" className="gap-2">
              <Square className="w-4 h-4" />
              Windows
            </TabsTrigger>
            <TabsTrigger value="airtightness" className="gap-2">
              <Wind className="w-4 h-4" />
              Airtightness
            </TabsTrigger>
            <TabsTrigger value="render_systems" className="gap-2">
              <Layers className="w-4 h-4" />
              Render Systems
            </TabsTrigger>
          </TabsList>

          {/* Insulation */}
          <TabsContent value="insulation">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filterMaterials(materials?.insulation || {}).map(([key, mat]) => (
                <Card key={key} className="bg-card border-border card-hover">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{mat.name}</CardTitle>
                      {getCarbonBadge(mat.embodied_carbon)}
                    </div>
                    <CardDescription className="text-xs">{mat.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">λ (W/mK)</p>
                        <p className="font-mono-data font-bold">{mat.thermal_conductivity}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">Density (kg/m³)</p>
                        <p className="font-mono-data font-bold">{mat.density}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">μ Factor</p>
                        <p className="font-mono-data font-bold">{mat.vapour_resistance_factor}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">EC (kgCO₂/kg)</p>
                        <p className={`font-mono-data font-bold ${mat.embodied_carbon < 0 ? 'text-green-500' : ''}`}>
                          {mat.embodied_carbon}
                        </p>
                      </div>
                    </div>
                    {mat.fire_rating && (
                      <div className="mt-2 text-xs">
                        <span className="text-muted-foreground">Fire Rating: </span>
                        <Badge variant="outline" className="text-xs">{mat.fire_rating}</Badge>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Wall Materials */}
          <TabsContent value="wall_materials">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filterMaterials(materials?.wall_materials || {}).map(([key, mat]) => (
                <Card key={key} className="bg-card border-border card-hover">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{mat.name}</CardTitle>
                      <Badge variant="outline">{mat.category}</Badge>
                    </div>
                    <CardDescription className="text-xs">{mat.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">λ (W/mK)</p>
                        <p className="font-mono-data font-bold">{mat.thermal_conductivity}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">Density (kg/m³)</p>
                        <p className="font-mono-data font-bold">{mat.density}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">μ Factor</p>
                        <p className="font-mono-data font-bold">{mat.vapour_resistance_factor}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">EC (kgCO₂/kg)</p>
                        <p className={`font-mono-data font-bold ${mat.embodied_carbon < 0 ? 'text-green-500' : ''}`}>
                          {mat.embodied_carbon}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Windows */}
          <TabsContent value="windows">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filterMaterials(materials?.windows || {}).map(([key, mat]) => (
                <Card key={key} className="bg-card border-border card-hover">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{mat.name}</CardTitle>
                      <Badge variant="outline">{mat.category}</Badge>
                    </div>
                    <CardDescription className="text-xs">{mat.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      {mat.u_value && (
                        <div className="p-2 bg-secondary/30 rounded-sm">
                          <p className="text-xs text-muted-foreground">U-value (W/m²K)</p>
                          <p className="font-mono-data font-bold">{mat.u_value}</p>
                        </div>
                      )}
                      {mat.g_value && (
                        <div className="p-2 bg-secondary/30 rounded-sm">
                          <p className="text-xs text-muted-foreground">g-value (SHGC)</p>
                          <p className="font-mono-data font-bold">{mat.g_value}</p>
                        </div>
                      )}
                      {mat.embodied_carbon && (
                        <div className="p-2 bg-secondary/30 rounded-sm">
                          <p className="text-xs text-muted-foreground">EC (kgCO₂/m²)</p>
                          <p className="font-mono-data font-bold">{mat.embodied_carbon}</p>
                        </div>
                      )}
                      {mat.cost_per_m2 && (
                        <div className="p-2 bg-secondary/30 rounded-sm">
                          <p className="text-xs text-muted-foreground">Cost (€/m²)</p>
                          <p className="font-mono-data font-bold">{mat.cost_per_m2}</p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Airtightness */}
          <TabsContent value="airtightness">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filterMaterials(materials?.airtightness || {}).map(([key, mat]) => (
                <Card key={key} className="bg-card border-border card-hover">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{mat.name}</CardTitle>
                      <Badge variant="outline">{mat.category}</Badge>
                    </div>
                    <CardDescription className="text-xs">{mat.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      {mat.sd_value && (
                        <div className="p-2 bg-secondary/30 rounded-sm">
                          <p className="text-xs text-muted-foreground">Sd Value (m)</p>
                          <p className="font-mono-data font-bold">{mat.sd_value}</p>
                        </div>
                      )}
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">EC (kgCO₂/kg)</p>
                        <p className="font-mono-data font-bold">{mat.embodied_carbon}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Render Systems */}
          <TabsContent value="render_systems">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filterMaterials(materials?.render_systems || {}).map(([key, mat]) => (
                <Card key={key} className="bg-card border-border card-hover">
                  <CardHeader className="pb-2">
                    <CardTitle className="text-base">{mat.name}</CardTitle>
                    <CardDescription className="text-xs">{mat.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">λ (W/mK)</p>
                        <p className="font-mono-data font-bold">{mat.thermal_conductivity}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">EC (kgCO₂/kg)</p>
                        <p className="font-mono-data font-bold">{mat.embodied_carbon}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">Cost (€/m²)</p>
                        <p className="font-mono-data font-bold">{mat.cost_per_m2}</p>
                      </div>
                      <div className="p-2 bg-secondary/30 rounded-sm">
                        <p className="text-xs text-muted-foreground">Lifespan</p>
                        <p className="font-mono-data font-bold">{mat.lifespan_years} years</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className="text-primary">● MATERIALS DATABASE</span>
        <span className="text-muted-foreground">|</span>
        <span>Categories: 5</span>
        <span className="text-muted-foreground">|</span>
        <span>Total Materials: {Object.values(materials || {}).reduce((acc, cat) => acc + Object.keys(cat).length, 0)}</span>
      </div>
    </div>
  );
};

export default MaterialsDatabase;

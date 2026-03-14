import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { 
  ArrowLeft, Database, TrendingUp, BarChart3, Building2, 
  Lightbulb, Shield, CheckCircle
} from 'lucide-react';
import axios from 'axios';
import { API, useAuth } from '@/App';
import { toast } from 'sonner';

const RetrofitIntelligence = () => {
  const { token } = useAuth();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState(null);
  const [archetypes, setArchetypes] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [statsRes, archRes] = await Promise.all([
        axios.get(`${API}/intelligence/statistics`),
        axios.get(`${API}/intelligence/archetypes`)
      ]);
      setStats(statsRes.data);
      setArchetypes(archRes.data);
    } catch (error) {
      console.error('Failed to load intelligence data:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatArchetype = (arch) => {
    return arch.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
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
              <Database className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                RETROFIT INTELLIGENCE
              </span>
            </div>
          </div>
          <Button variant="outline" size="sm" onClick={loadData} disabled={loading}>
            Refresh
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT INTELLIGENCE DATABASE
          </h1>
          <p className="text-muted-foreground">
            Anonymized project data powering smarter retrofit recommendations
          </p>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[1, 2, 3].map(i => (
              <Card key={i} className="animate-pulse">
                <CardContent className="p-6">
                  <div className="h-8 bg-muted rounded w-1/2 mb-4"></div>
                  <div className="h-4 bg-muted rounded w-3/4"></div>
                </CardContent>
              </Card>
            ))}
          </div>
        ) : stats?.total_projects === 0 ? (
          <Card className="border-dashed">
            <CardContent className="p-12 text-center">
              <Database className="w-16 h-16 mx-auto mb-4 text-muted-foreground opacity-50" />
              <h3 className="text-xl font-semibold mb-2">Building Intelligence Database</h3>
              <p className="text-muted-foreground mb-6 max-w-md mx-auto">
                As you analyze buildings and complete retrofit projects, anonymized data will be stored 
                to improve future recommendations for similar buildings.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-2xl mx-auto text-left">
                <div className="p-4 bg-muted/50 rounded-lg">
                  <Shield className="w-6 h-6 text-emerald-500 mb-2" />
                  <h4 className="font-medium text-sm">Privacy First</h4>
                  <p className="text-xs text-muted-foreground">All PII is stripped. Only technical data is stored.</p>
                </div>
                <div className="p-4 bg-muted/50 rounded-lg">
                  <TrendingUp className="w-6 h-6 text-blue-500 mb-2" />
                  <h4 className="font-medium text-sm">Pattern Learning</h4>
                  <p className="text-xs text-muted-foreground">Find what works for similar buildings.</p>
                </div>
                <div className="p-4 bg-muted/50 rounded-lg">
                  <Lightbulb className="w-6 h-6 text-amber-500 mb-2" />
                  <h4 className="font-medium text-sm">Better Advice</h4>
                  <p className="text-xs text-muted-foreground">Recommendations based on real outcomes.</p>
                </div>
              </div>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-6">
            {/* Summary Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-4 text-center">
                  <Building2 className="w-8 h-8 mx-auto mb-2 text-primary" />
                  <div className="text-3xl font-bold">{stats.total_projects}</div>
                  <div className="text-xs text-muted-foreground">Total Projects</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 text-center">
                  <CheckCircle className="w-8 h-8 mx-auto mb-2 text-emerald-500" />
                  <div className="text-3xl font-bold">{stats.high_quality_records || 0}</div>
                  <div className="text-xs text-muted-foreground">High Quality</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 text-center">
                  <TrendingUp className="w-8 h-8 mx-auto mb-2 text-blue-500" />
                  <div className="text-3xl font-bold">{stats.records_with_outcomes || 0}</div>
                  <div className="text-xs text-muted-foreground">With Outcomes</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 text-center">
                  <BarChart3 className="w-8 h-8 mx-auto mb-2 text-amber-500" />
                  <div className="text-3xl font-bold">
                    {stats.average_energy_savings_percent ? `${stats.average_energy_savings_percent}%` : 'N/A'}
                  </div>
                  <div className="text-xs text-muted-foreground">Avg Savings</div>
                </CardContent>
              </Card>
            </div>

            {/* By Climate Zone */}
            {stats.by_climate_zone && Object.keys(stats.by_climate_zone).length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>By Climate Zone</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-4 gap-4">
                    {Object.entries(stats.by_climate_zone).map(([zone, count]) => (
                      <div key={zone} className="p-3 bg-muted rounded text-center">
                        <div className="text-xl font-bold">{count}</div>
                        <div className="text-xs text-muted-foreground capitalize">{zone}</div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* By Construction Period */}
            {stats.by_construction_period && Object.keys(stats.by_construction_period).length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>By Construction Period</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
                    {Object.entries(stats.by_construction_period).map(([period, count]) => (
                      <div key={period} className="p-3 bg-muted rounded text-center">
                        <div className="text-lg font-bold">{count}</div>
                        <div className="text-xs text-muted-foreground">{period.replace(/_/g, '-')}</div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Top Measures */}
            {stats.top_measures && stats.top_measures.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>Most Common Measures</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {stats.top_measures.map((item, idx) => (
                      <div key={idx} className="flex items-center gap-3">
                        <span className="text-xs text-muted-foreground w-6">{idx + 1}.</span>
                        <div className="flex-1 h-6 bg-muted rounded overflow-hidden">
                          <div 
                            className="h-full bg-primary/60"
                            style={{ width: `${(item.count / stats.top_measures[0].count) * 100}%` }}
                          />
                        </div>
                        <span className="text-sm min-w-[200px]">{formatArchetype(item.measure)}</span>
                        <span className="text-sm font-mono w-12 text-right">{item.count}</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Data Quality */}
            <Card>
              <CardHeader>
                <CardTitle>Data Quality</CardTitle>
                <CardDescription>Average completeness of stored records</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <div className="flex-1 h-4 bg-muted rounded overflow-hidden">
                    <div 
                      className={`h-full ${stats.average_data_completeness >= 70 ? 'bg-emerald-500' : stats.average_data_completeness >= 50 ? 'bg-amber-500' : 'bg-red-500'}`}
                      style={{ width: `${stats.average_data_completeness}%` }}
                    />
                  </div>
                  <span className="text-lg font-bold">{stats.average_data_completeness}%</span>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </main>
    </div>
  );
};

export default RetrofitIntelligence;

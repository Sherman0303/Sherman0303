import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  ArrowLeft, AlertTriangle, CheckCircle, Shield, 
  Droplets, Wind, Thermometer, XCircle
} from 'lucide-react';
import { toast } from 'sonner';

const RetrofitRisks = () => {
  const { buildingId } = useParams();
  const { token } = useAuth();
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRiskData();
  }, [buildingId]);

  const fetchRiskData = async () => {
    try {
      const response = await axios.get(`${API}/buildings/${buildingId}/retrofit-risks`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setRiskData(response.data);
    } catch (error) {
      toast.error('Failed to load risk assessment');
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

  const getRiskIcon = (type) => {
    switch(type) {
      case 'interstitial_condensation': return <Droplets className="w-5 h-5" />;
      case 'moisture_accumulation': return <Droplets className="w-5 h-5" />;
      case 'thermal_bridge': return <Thermometer className="w-5 h-5" />;
      case 'ventilation_imbalance': return <Wind className="w-5 h-5" />;
      default: return <AlertTriangle className="w-5 h-5" />;
    }
  };

  const getSeverityColor = (severity) => {
    switch(severity) {
      case 'high': return 'text-red-500 bg-red-500/10 border-red-500/30';
      case 'medium': return 'text-yellow-500 bg-yellow-500/10 border-yellow-500/30';
      default: return 'text-blue-500 bg-blue-500/10 border-blue-500/30';
    }
  };

  const score = riskData?.risk_assessment_score || 0;
  const risks = riskData?.critical_risks || [];
  const warnings = riskData?.warnings || [];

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
              <Shield className="w-6 h-6 text-primary" />
              <span 
                className="font-semibold text-lg tracking-tight"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                RETROFIT RISK ASSESSMENT
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Risk Score Card */}
        <Card className="bg-card border-border mb-8">
          <CardContent className="p-6">
            <div className="grid md:grid-cols-3 gap-6">
              <div className="text-center">
                <p className="text-xs text-muted-foreground uppercase mb-2">Risk Assessment Score</p>
                <div className={`text-5xl font-bold font-mono-data ${
                  score >= 80 ? 'text-green-500' :
                  score >= 50 ? 'text-yellow-500' : 'text-red-500'
                }`}>
                  {score}
                </div>
                <Progress value={score} className="h-2 mt-4" />
              </div>
              <div className="text-center">
                <p className="text-xs text-muted-foreground uppercase mb-2">Risk Level</p>
                <Badge 
                  variant={riskData?.risk_level === 'low' ? 'default' : riskData?.risk_level === 'medium' ? 'secondary' : 'destructive'}
                  className="text-lg px-4 py-2"
                >
                  {riskData?.risk_level?.toUpperCase()}
                </Badge>
              </div>
              <div className="text-center">
                <p className="text-xs text-muted-foreground uppercase mb-2">Total Issues</p>
                <div className="flex items-center justify-center gap-4">
                  <div>
                    <span className="text-2xl font-bold text-red-500">{risks.length}</span>
                    <p className="text-xs text-muted-foreground">Critical</p>
                  </div>
                  <div>
                    <span className="text-2xl font-bold text-yellow-500">{warnings.length}</span>
                    <p className="text-xs text-muted-foreground">Warnings</p>
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Recommendation */}
        <Card className={`mb-8 ${
          risks.length > 0 ? 'bg-red-500/5 border-red-500/30' : 'bg-green-500/5 border-green-500/30'
        }`}>
          <CardContent className="p-4">
            <div className="flex items-start gap-3">
              {risks.length > 0 ? (
                <AlertTriangle className="w-6 h-6 text-red-500 shrink-0" />
              ) : (
                <CheckCircle className="w-6 h-6 text-green-500 shrink-0" />
              )}
              <div>
                <h3 className="font-semibold mb-1">Recommendation</h3>
                <p className="text-sm text-muted-foreground">{riskData?.recommendation}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Critical Risks */}
        {risks.length > 0 && (
          <div className="mb-8">
            <h2 
              className="text-xl font-bold uppercase mb-4 flex items-center gap-2 text-red-500"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              <XCircle className="w-5 h-5" />
              Critical Risks
            </h2>
            <div className="space-y-4">
              {risks.map((risk, index) => (
                <Card key={index} className={`border ${getSeverityColor(risk.severity)}`}>
                  <CardContent className="p-4">
                    <div className="flex items-start gap-4">
                      <div className={`p-2 rounded-sm ${getSeverityColor(risk.severity)}`}>
                        {getRiskIcon(risk.type)}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-2">
                          <h3 className="font-semibold">{risk.title}</h3>
                          <Badge variant="destructive">{risk.severity.toUpperCase()}</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground mb-4">{risk.description}</p>
                        
                        <div className="bg-secondary/50 rounded-sm p-3">
                          <p className="text-xs uppercase text-muted-foreground mb-2 font-semibold">Mitigation Measures</p>
                          <ul className="space-y-1">
                            {risk.mitigation.map((m, i) => (
                              <li key={i} className="flex items-start gap-2 text-sm">
                                <CheckCircle className="w-4 h-4 text-green-500 shrink-0 mt-0.5" />
                                <span>{m}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* Warnings */}
        {warnings.length > 0 && (
          <div>
            <h2 
              className="text-xl font-bold uppercase mb-4 flex items-center gap-2 text-yellow-500"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              <AlertTriangle className="w-5 h-5" />
              Warnings
            </h2>
            <div className="space-y-4">
              {warnings.map((warning, index) => (
                <Card key={index} className={`border ${getSeverityColor(warning.severity)}`}>
                  <CardContent className="p-4">
                    <div className="flex items-start gap-4">
                      <div className={`p-2 rounded-sm ${getSeverityColor(warning.severity)}`}>
                        {getRiskIcon(warning.type)}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-2">
                          <h3 className="font-semibold">{warning.title}</h3>
                          <Badge variant="secondary">{warning.severity.toUpperCase()}</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground mb-4">{warning.description}</p>
                        
                        <div className="bg-secondary/50 rounded-sm p-3">
                          <p className="text-xs uppercase text-muted-foreground mb-2 font-semibold">Mitigation Measures</p>
                          <ul className="space-y-1">
                            {warning.mitigation.map((m, i) => (
                              <li key={i} className="flex items-start gap-2 text-sm">
                                <CheckCircle className="w-4 h-4 text-green-500 shrink-0 mt-0.5" />
                                <span>{m}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* No Issues */}
        {risks.length === 0 && warnings.length === 0 && (
          <Card className="bg-green-500/5 border-green-500/30">
            <CardContent className="py-12 text-center">
              <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
              <h3 
                className="text-lg font-semibold mb-2 uppercase"
                style={{ fontFamily: 'Barlow Condensed' }}
              >
                No Significant Risks Detected
              </h3>
              <p className="text-muted-foreground">
                The proposed retrofit strategy appears safe based on the building's current conditions.
              </p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border bg-background">
        <span className={score >= 80 ? 'text-green-500' : score >= 50 ? 'text-yellow-500' : 'text-red-500'}>
          ● RISK LEVEL: {riskData?.risk_level?.toUpperCase()}
        </span>
        <span className="text-muted-foreground">|</span>
        <span>Score: {score}/100</span>
        <span className="text-muted-foreground">|</span>
        <span>Issues: {riskData?.total_issues}</span>
      </div>
    </div>
  );
};

export default RetrofitRisks;

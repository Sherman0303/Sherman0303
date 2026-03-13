import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Building2, BarChart3, Thermometer, FileText, Wrench, Zap, Shield, Globe } from 'lucide-react';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="border-b border-border bg-background/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Building2 className="w-6 h-6 text-primary" />
            <span className="font-semibold text-lg tracking-tight" style={{ fontFamily: 'Barlow Condensed' }}>
              BPD PLATFORM
            </span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/login">
              <Button variant="ghost" data-testid="login-nav-btn">Login</Button>
            </Link>
            <Link to="/register">
              <Button data-testid="get-started-btn">Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div 
          className="absolute inset-0 bg-cover bg-center opacity-20"
          style={{ backgroundImage: 'url(https://images.unsplash.com/photo-1760210885713-624a29a48633?crop=entropy&cs=srgb&fm=jpg&q=85)' }}
        />
        <div className="absolute inset-0 bg-gradient-to-b from-background via-background/95 to-background" />
        
        <div className="relative max-w-7xl mx-auto px-6 py-24 lg:py-32">
          <div className="max-w-3xl">
            <h1 
              className="text-4xl sm:text-5xl lg:text-6xl font-bold text-foreground mb-6"
              style={{ fontFamily: 'Barlow Condensed' }}
            >
              BUILDING PERFORMANCE
              <span className="block text-primary">DIAGNOSTIC PLATFORM</span>
            </h1>
            <p className="text-lg text-muted-foreground mb-8 max-w-2xl">
              Analyse existing buildings and generate realistic retrofit solutions based on 
              building physics calculations and real measurements taken on site.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link to="/register">
                <Button size="lg" className="gap-2" data-testid="hero-get-started-btn">
                  <Zap className="w-4 h-4" />
                  Start Analysis
                </Button>
              </Link>
              <Link to="/login">
                <Button size="lg" variant="outline" data-testid="hero-login-btn">
                  Sign In
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-20 cad-grid">
        <div className="max-w-7xl mx-auto px-6">
          <h2 
            className="text-3xl font-bold text-center mb-4 uppercase tracking-wide"
            style={{ fontFamily: 'Barlow Condensed' }}
          >
            Core Capabilities
          </h2>
          <p className="text-muted-foreground text-center mb-12 max-w-2xl mx-auto">
            Professional building diagnostics powered by physics-based calculations and AI analysis
          </p>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              {
                icon: Thermometer,
                title: 'Heat Loss Analysis',
                description: 'Calculate transmission, ventilation, and infiltration losses using building physics'
              },
              {
                icon: BarChart3,
                title: 'Retrofit Comparison',
                description: 'Compare 4 retrofit scenarios from basic to Passive House level'
              },
              {
                icon: Wrench,
                title: 'Contractor Mode',
                description: 'Step-by-step installation guidance with quality control checks'
              },
              {
                icon: FileText,
                title: 'Report Generator',
                description: 'Technical reports, contractor guides, and homeowner summaries'
              },
              {
                icon: Shield,
                title: 'Risk Assessment',
                description: 'Condensation, mould risk, and thermal bridge identification'
              },
              {
                icon: Zap,
                title: 'Energy Demand',
                description: 'Annual energy calculations with CO₂ emissions tracking'
              },
              {
                icon: Globe,
                title: 'Global Coverage',
                description: 'Climate data from any location with automatic currency conversion'
              },
              {
                icon: Building2,
                title: 'Building Health',
                description: 'Comprehensive scoring system with EPC rating estimation'
              }
            ].map((feature, index) => (
              <div 
                key={index}
                className="bg-card border border-border rounded-sm p-6 card-hover"
                data-testid={`feature-card-${index}`}
              >
                <feature.icon className="w-8 h-8 text-primary mb-4" />
                <h3 
                  className="text-lg font-semibold mb-2 uppercase"
                  style={{ fontFamily: 'Barlow Condensed' }}
                >
                  {feature.title}
                </h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-card/50">
        <div className="max-w-7xl mx-auto px-6">
          <h2 
            className="text-3xl font-bold text-center mb-12 uppercase tracking-wide"
            style={{ fontFamily: 'Barlow Condensed' }}
          >
            How It Works
          </h2>

          <div className="grid md:grid-cols-4 gap-8">
            {[
              { step: '01', title: 'Input Building Data', desc: 'Enter geometry, materials, windows, and airtightness' },
              { step: '02', title: 'Select Location', desc: 'Choose country and city for automatic climate data' },
              { step: '03', title: 'Run Analysis', desc: 'Physics-based calculations determine performance' },
              { step: '04', title: 'Compare Options', desc: 'Review retrofit scenarios with costs and savings' }
            ].map((item, index) => (
              <div key={index} className="text-center">
                <div 
                  className="text-5xl font-bold text-primary/30 mb-4"
                  style={{ fontFamily: 'JetBrains Mono' }}
                >
                  {item.step}
                </div>
                <h3 
                  className="text-lg font-semibold mb-2 uppercase"
                  style={{ fontFamily: 'Barlow Condensed' }}
                >
                  {item.title}
                </h3>
                <p className="text-sm text-muted-foreground">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <h2 
            className="text-3xl font-bold mb-4 uppercase"
            style={{ fontFamily: 'Barlow Condensed' }}
          >
            Ready to Optimise Your Building?
          </h2>
          <p className="text-muted-foreground mb-8 max-w-xl mx-auto">
            Start your building diagnostic analysis today and discover the most effective retrofit solutions.
          </p>
          <Link to="/register">
            <Button size="lg" className="gap-2" data-testid="cta-get-started-btn">
              Create Free Account
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Building2 className="w-5 h-5 text-primary" />
            <span className="text-sm text-muted-foreground">Building Performance Diagnostic Platform</span>
          </div>
          <p className="text-xs text-muted-foreground">
            Building physics calculations inspired by Passive House methodology
          </p>
        </div>
      </footer>

      {/* Status Bar */}
      <div className="status-bar fixed bottom-0 left-0 right-0 border-t border-border">
        <span className="text-primary">● SYSTEM READY</span>
        <span className="text-muted-foreground">|</span>
        <span>Global Climate Data: Active</span>
        <span className="text-muted-foreground">|</span>
        <span>Currency Rates: Live</span>
      </div>
    </div>
  );
};

export default LandingPage;

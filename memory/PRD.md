# RetrofitIQ - Product Requirements Document

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Completed Features

### Authentication
- ✅ JWT-based custom authentication
- ✅ Emergent-managed Google OAuth 2.0

### Core Analysis Engines (Phase 1-3)
- ✅ Quick Building Diagnostic Engine
- ✅ Detailed Building Analysis (heat loss, U-values, condensation)
- ✅ Wall Assembly Builder with materials database
- ✅ Measurement Calibration Engine (blower door tests)
- ✅ AI Retrofit Advisor (OpenAI GPT-5.2)
- ✅ Thermal Image Upload and Analysis
- ✅ Construction Detail Generator
- ✅ PDF Report Export
- ✅ Comfort, Health & Moisture Simulators
- ✅ Retrofit Cost Intelligence Engine
- ✅ Embodied Carbon Calculator
- ✅ Digital Twin for scenario simulation
- ✅ Retrofit Solutions Marketplace

### Phase 4 - Global & Survey (Completed)
- ✅ Global Location Engine (204 countries)
- ✅ On-Site Survey Mode (mobile-first UI)
- ✅ Client Report Generator
- ✅ Airtightness & Ventilation Advisor

### Usability Improvements (Completed)
- ✅ Automatic currency by country
- ✅ Automatic volume calculation
- ✅ Address autocomplete with map display
- ✅ Regional unit system (metric/imperial)

### Phase 5 - Technical Modules (Completed March 2026)
- ✅ Thermal Bridge / Psi-Value Junction Engine
- ✅ Building Risk & Failure Prediction Module
- ✅ Retrofit Measure Library + Smart Recommendations
- ✅ Retrofit Scenario Comparison Engine (6 scenarios)
- ✅ Retrofit Work Plan Engine (contractor implementation guide)
- ✅ Dashboard unified grid layout (22 tools, no gaps)

## Architecture

```
/app/
├── backend/
│   ├── server.py                  # Main API (3900+ lines)
│   ├── thermal_bridge_engine.py   # Psi-value calculations
│   ├── risk_prediction.py         # Risk assessment
│   ├── retrofit_measures.py       # Measure library
│   ├── scenario_comparison.py     # Scenario engine
│   ├── retrofit_work_plan.py      # Work plan generation (NEW)
│   ├── regional_settings.py       # Currency/units
│   └── ... (other modules)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AddressAutocomplete.jsx
│   │   │   ├── MapDisplay.jsx
│   │   │   └── ui/
│   │   ├── context/
│   │   │   └── RegionalSettingsContext.jsx
│   │   └── pages/
│   │       ├── ThermalBridgeAnalysis.jsx
│   │       ├── RiskAssessment.jsx
│   │       ├── ScenarioComparison.jsx
│   │       ├── RetrofitWorkPlan.jsx
│   │       ├── Dashboard.jsx (unified grid)
│   │       └── ... (all pages)
```

## API Endpoints (Phase 5)

### Thermal Bridge Analysis
- `GET /api/thermal-bridge/junction-types` - List 14 junction types
- `GET /api/thermal-bridge/psi-presets` - Psi-value database
- `POST /api/thermal-bridge/analyze-junction` - Single junction analysis
- `POST /api/thermal-bridge/analyze-building` - Full building analysis

### Risk Assessment
- `GET /api/risk/categories` - 8 risk categories
- `POST /api/risk/comprehensive-assessment` - Full risk assessment

### Retrofit Measures
- `GET /api/measures/all` - Full measure library (13+ measures)
- `GET /api/measures/categories` - 10 categories
- `POST /api/measures/recommend` - Smart recommendations
- `POST /api/measures/calculate-impact` - Impact calculation

### Scenario Comparison
- `GET /api/scenarios/presets` - 6 preset scenarios
- `POST /api/scenarios/compare` - Multi-scenario comparison
- `POST /api/scenarios/create` - Custom scenario

### Work Plan (NEW)
- `GET /api/work-plan/templates` - 3 work plan templates
- `GET /api/work-plan/phases` - 10 work phases
- `POST /api/work-plan/generate` - Generate complete work plan
- `GET /api/work-plan/checklist/{measure_type}` - Contractor checklist

## In Progress / Future

### P1 - Technical Debt
- 🔄 Refactor server.py (3900+ lines) into modular routers

### P2 - Additional Features
- 🔄 Airtightness Strategy & Leakage Map
- 🔄 FLIR + Blower Door Diagnostic Integration
- 🔄 Phased Retrofit Planner (3-10 year roadmap)

### P3 - Client Management
- 🔄 Project Management & Portfolio Module
- 🔄 Real Building Calibration Engine

## Technical Stack
- **Backend:** FastAPI, Python, MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI, Recharts
- **Auth:** JWT, Google OAuth 2.0
- **AI:** OpenAI GPT-5.2 (Emergent LLM Key)
- **Maps:** OpenStreetMap, Open-Meteo geocoding

## Test Credentials
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## Last Updated
March 14, 2026 - Phase 5 Advanced Technical Modules Complete

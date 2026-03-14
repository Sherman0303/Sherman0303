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

### Phase 4 - Global & Survey (Completed March 2026)
- ✅ Global Location Engine (204 countries)
- ✅ On-Site Survey Mode (mobile-first UI)
- ✅ Client Report Generator
- ✅ Airtightness & Ventilation Advisor

### Usability Improvements (Completed March 2026)
- ✅ Automatic currency by country
- ✅ Automatic volume calculation
- ✅ Address autocomplete with map display
- ✅ Regional unit system (metric/imperial)

### Phase 5 - Technical Modules (March 2026)
- ✅ Thermal Bridge / Psi-Value Junction Engine
- ✅ Building Risk & Failure Prediction Module
- ✅ Retrofit Measure Library + Smart Recommendations
- ✅ Retrofit Scenario Comparison Engine (4 scenarios)

## In Progress

### Remaining Technical Modules
- 🔄 Airtightness Strategy & Leakage Map
- 🔄 FLIR + Blower Door Diagnostic Integration
- 🔄 Retrofit Work Plan Engine
- 🔄 Retrofit Roadmap / Phased Planner
- 🔄 Real Building Calibration Engine

### Client Management
- 🔄 Project Management & Portfolio Module

## Architecture

```
/app/
├── backend/
│   ├── server.py                  # Main API (3700+ lines)
│   ├── thermal_bridge_engine.py   # NEW: Psi-value calculations
│   ├── risk_prediction.py         # NEW: Risk assessment
│   ├── retrofit_measures.py       # NEW: Measure library
│   ├── scenario_comparison.py     # NEW: Scenario engine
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
│   │       ├── OnSiteSurvey.jsx
│   │       ├── ClientReportGenerator.jsx
│   │       └── ... (all pages)
```

## New API Endpoints (Phase 5)

### Thermal Bridge Analysis
- `GET /api/thermal-bridge/junction-types` - List 14 junction types
- `GET /api/thermal-bridge/psi-presets` - Psi-value database
- `POST /api/thermal-bridge/analyze-junction` - Single junction analysis
- `POST /api/thermal-bridge/analyze-building` - Full building analysis

### Risk Assessment
- `GET /api/risk/categories` - 8 risk categories
- `POST /api/risk/comprehensive-assessment` - Full risk assessment

### Retrofit Measures
- `GET /api/measures/all` - Full measure library
- `GET /api/measures/categories` - 10 categories
- `POST /api/measures/recommend` - Smart recommendations
- `POST /api/measures/calculate-impact` - Impact calculation

### Scenario Comparison
- `GET /api/scenarios/presets` - 6 preset scenarios
- `POST /api/scenarios/compare` - Multi-scenario comparison
- `POST /api/scenarios/create` - Custom scenario

## Technical Stack
- **Backend:** FastAPI, Python, MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI
- **Auth:** JWT, Google OAuth 2.0
- **AI:** OpenAI GPT-5.2 (Emergent LLM Key)
- **Maps:** OpenStreetMap, Open-Meteo geocoding

## Test Credentials
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## Last Updated
March 14, 2026

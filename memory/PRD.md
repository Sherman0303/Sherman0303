# RetrofitIQ - Product Requirements Document

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Core Features (Completed)

### Authentication
- ✅ JWT-based custom authentication
- ✅ Emergent-managed Google OAuth 2.0

### Building Analysis Engines
- ✅ Quick Building Diagnostic Engine
- ✅ Detailed Building Analysis (heat loss, U-values, condensation)
- ✅ Wall Assembly Builder with materials database
- ✅ Measurement Calibration Engine (blower door tests)
- ✅ AI Retrofit Advisor (OpenAI GPT-5.2)
- ✅ Thermal Image Upload and Analysis
- ✅ Construction Detail Generator
- ✅ Retrofit Scenario Comparison & Roadmap Planner
- ✅ PDF Report Export (quick & detailed)
- ✅ Retrofit Grant/Regulation Checker
- ✅ Comfort, Health & Moisture Simulators
- ✅ Retrofit Cost Intelligence Engine
- ✅ Embodied Carbon Calculator
- ✅ Digital Twin for scenario simulation
- ✅ Dynamic Retrofit Optimisation Engine
- ✅ Retrofit Solutions Marketplace

### Phase 4 Modules (Completed - March 2026)
- ✅ Global Location Engine (204 countries worldwide)
- ✅ On-Site Survey Mode (mobile-first inspection UI)
- ✅ Client Report Generator (professional PDF reports)
- ✅ Airtightness & Ventilation Advisor

### Usability Improvements (Completed - March 2026)
- ✅ Automatic currency selection by country
- ✅ Automatic volume calculation (floor area × height × floors)
- ✅ Address autocomplete with geocoding
- ✅ Unit system adaptation (metric/imperial)
- ✅ Regional settings API

## Technical Stack
- **Backend:** FastAPI, Python, MongoDB (motor)
- **Frontend:** React, Tailwind CSS, Shadcn/UI
- **Auth:** JWT, Google OAuth 2.0
- **AI:** OpenAI GPT-5.2 (via Emergent LLM Key)
- **APIs:** Open-Meteo (climate/geocoding), ExchangeRate-API
- **PDF:** fpdf2

## Architecture

```
/app/
├── backend/
│   ├── server.py           # Main API (needs refactoring)
│   ├── regional_settings.py # NEW: Currency, units, conversions
│   ├── thermal_analysis.py
│   ├── global_location.py
│   ├── survey_mode.py
│   ├── report_generator.py
│   ├── ventilation_advisor.py
│   └── ... (other modules)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AddressAutocomplete.jsx  # NEW
│   │   │   └── ui/
│   │   ├── context/
│   │   │   └── RegionalSettingsContext.jsx  # NEW
│   │   └── pages/
│   │       ├── OnSiteSurvey.jsx          # NEW
│   │       ├── ClientReportGenerator.jsx  # NEW
│   │       └── ... (all pages)
```

## API Endpoints

### Regional Settings (NEW)
- `GET /api/regional/currency/{country}` - Get currency info
- `GET /api/regional/settings/{country}` - Full regional settings
- `GET /api/regional/currencies` - List all currencies
- `POST /api/regional/calculate-volume` - Volume calculation
- `POST /api/regional/convert` - Unit conversions

### Global Location
- `GET /api/global/countries` - 204 countries
- `POST /api/global/analyze-location` - Location + climate data

## Prioritized Backlog

### P0 - Next Sprint (Technical Modules)
1. Thermal Bridge / Psi-Value Junction Engine
2. Airtightness Strategy & Leakage Map
3. Retrofit Scenario Comparison Engine
4. FLIR + Blower Door Diagnostic Integration
5. Retrofit Work Plan Engine

### P1 - Technical Debt
1. Refactor server.py into routers/ structure
2. Move Pydantic models to models/ directory

### P2 - UI Enhancements
1. Result Overview Cards (Performance Score, EPC, risks)
2. Structured Workflow Navigation (Survey → Analysis → Planning → Reporting)
3. Dedicated Project Page with tabs

### P3 - Future
1. Enhanced Materials Database (real data)
2. Economic Retrofit Simulator
3. Portfolio Cost Dashboard

## Test Credentials
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## Last Updated
March 14, 2026

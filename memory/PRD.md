# RetrofitIQ - Building Retrofit Intelligence Platform

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions. The platform supports a "measurement-driven" approach where real site data calibrates a theoretical building model to create a "digital twin."

## Target Users
- Retrofit consultants
- Building surveyors
- Energy assessors
- Construction professionals
- Property developers

## Core Workflow
**Diagnostics → Analysis → Strategy → Cost Optimisation → Execution → Reporting**

Implemented as: **Building Input → Thermal Bridges → Risk Assessment → Scenarios → Work Plan → Client Report**

---

## COMPLETED FEATURES

### Authentication (DONE)
- JWT-based custom authentication
- Emergent-managed Google OAuth 2.0
- Test account: test@retrofitiq.com / Test123!

### Building Input & Data Entry (DONE)
- 5-tab interface: Basic Info, Geometry, Construction, Windows, Systems
- Building archetype engine with UK building age estimation
- Address autocomplete (Google Places API ready, Open-Meteo fallback)
- Multi-floor geometry calculator
- Window orientation and area input

### Regional Settings & Currency (DONE - March 14, 2026)
- Default to UK (GBP £) for all new projects
- Automatic currency detection based on country selection
- Currency displayed correctly on:
  - Cost Optimisation page
  - Scenario Comparison page
  - Contractor Estimate page
  - Retrofit Work Plan page

### Thermal Analysis Tools (DONE)
- Thermal Bridge Analysis (Psi-value calculator)
- Heat loss breakdown calculations
- U-value estimation from building age
- Wall assembly builder

### Risk Assessment (DONE)
- Building risk & failure prediction
- Condensation risk analysis
- Glaser analysis for interstitial condensation
- Moisture simulation

### Scenario Comparison (DONE)
- 6 preset scenarios: Baseline, Minimal, Standard, Enhanced, Deep, EnerPHit
- Custom scenario builder
- EPC rating comparison
- Cost vs savings visualization

### Retrofit Work Plan (DONE)
- Measures library with costs (£/m²)
- Work package generator
- Retrofit sequencing for safe work order

### Contractor Materials & Cost Database (DONE)
- 149 UK retrofit materials with pricing
- 19 retrofit system assemblies (IWI, EWI, Loft, Floor, MVHR, Windows, Airtightness)
- 9 UK regional labour rate adjustments
- Real UK supplier references (Jewson, Travis Perkins, Buildbase, etc.)

### Cost Optimisation Engine (DONE)
- Multi-scenario comparison
- ROI and payback calculations
- Investment optimization

### Site Inspection Mode (DONE)
- Mobile-friendly interface
- On-site data capture forms
- Photo documentation support

### Measured-Performance Calibration Engine (DONE)
- Blower door test integration
- Thermal imaging data input
- Digital twin confidence scoring

### Client Report Generator (DONE)
- PDF export functionality
- Multiple report styles (Professional, Client-Friendly, Technical)
- Customizable sections
- Executive summary generation

### Retrofit Intelligence Database (DONE)
- Anonymized project data storage
- Building archetype patterns
- Performance outcome tracking

---

## IN PROGRESS / REMAINING WORK

### P1 - Materials Database Expansion
- Status: Backend complete, frontend needs supplier links display
- Add clickable supplier links to ContractorEstimate.jsx

### P1 - Retrofit Decision AI
- Status: Backend module exists, frontend not created
- Create AI recommendations page
- Connect to retrofit_decision_ai.py

### P1 - Refactor server.py (5000+ lines)
- Status: POSTPONED by user request
- Split into domain-specific router files when ready

### P2 - AI Strategy Engine Timeout
- Status: Known issue on preview environment
- Consider background task implementation

### P2 - Google Places API Integration
- Status: Ready to integrate when API key provided
- Currently using Open-Meteo fallback

---

## TECHNICAL ARCHITECTURE

### Backend (FastAPI + Python)
- /app/backend/server.py - Main API (5000+ lines, needs refactoring)
- /app/backend/contractor_database.py - Materials & systems data
- /app/backend/cost_optimisation.py - Scenario simulation
- /app/backend/calibration_engine.py - Digital twin calibration
- /app/backend/site_inspection.py - On-site data capture
- /app/backend/pdf_report_generator.py - PDF generation
- /app/backend/retrofit_decision_ai.py - AI recommendations

### Frontend (React + Tailwind)
- /app/frontend/src/pages/Dashboard.jsx - Main hub
- /app/frontend/src/pages/BuildingInput.jsx - Data entry
- /app/frontend/src/pages/CostOptimisation.jsx - Cost analysis
- /app/frontend/src/pages/ContractorEstimate.jsx - Contractor pricing
- /app/frontend/src/pages/ScenarioComparison.jsx - Scenario comparison
- /app/frontend/src/pages/ClientReportGenerator.jsx - Report export
- /app/frontend/src/context/RegionalSettingsContext.jsx - Currency/units

### Database (MongoDB)
- projects collection
- buildings collection
- site_inspections collection
- retrofit_intelligence_data collection

### Third-Party Integrations
- OpenAI GPT-5.2 (Emergent LLM Key)
- Google Places API (pending user key)
- Open-Meteo API (climate data)
- Emergent Google OAuth

---

## KEY API ENDPOINTS

### Authentication
- POST /api/auth/login
- POST /api/auth/register
- GET /api/auth/me

### Buildings
- POST /api/buildings
- GET /api/buildings
- GET /api/buildings/{id}

### Analysis
- POST /api/thermal-bridge/calculate
- POST /api/scenarios/compare
- POST /api/risk/analyze

### Contractor
- GET /api/contractor/systems (19 systems)
- GET /api/contractor/materials (149 materials)
- GET /api/contractor/labour-rates
- POST /api/contractor/estimate

### Reports
- POST /api/reports/generate-pdf
- POST /api/reports/generate-base64

### Cost Optimisation
- GET /api/cost-optimisation/templates
- POST /api/cost-optimisation/compare

---

## LAST UPDATED
March 14, 2026 - Workflow fixes & GBP currency implementation

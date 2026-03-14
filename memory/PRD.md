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

## COMPLETED FEATURES (Session: March 14, 2026)

### 1. Building Archetype Quick-Select (NEW)
- **6 UK building presets:**
  - Victorian Solid Wall House (1890)
  - Edwardian Terrace (1910)
  - 1930s Semi-Detached (1935)
  - Post-War Cavity Wall House (1955)
  - Modern Insulated House (2010)
  - Timber Frame House (2015)
- One-click preset loads: year_built, building_form, wall_type, glazing_type, wall_layers

### 2. Wall Construction Presets (NEW)
- **8 UK wall construction types:**
  - Solid Brick Wall (225mm) - Victorian/Edwardian
  - Solid Brick Wall (335mm) - 1.5 brick thick
  - Cavity Wall (Uninsulated) - Traditional
  - Cavity Wall (Insulated) - Blown insulation
  - Brick + Block Cavity Wall - Modern with PIR
  - Timber Frame Wall - Modern construction
  - External Wall Insulation (EWI) - Retrofit
  - Internal Wall Insulation (IWI) - Retrofit
- Each preset loads realistic UK layers with thermal conductivity values

### 3. Thermal Imaging & Measurement Section (NEW)
- **Thermal image upload** with drag-drop interface
- **Heat flux sensor data** inputs (U-value, location)
- **Co-heating test results** (HTC, duration)
- Integrates with measurement-based analysis mode

### 4. ACH50 Validation (FIXED)
- Input blocks negative values (min="0")
- Validation message for invalid entries
- Auto-enables measurement-based mode when blower door data entered

### 5. Materials Database Enhanced (IMPROVED)
- **149 UK retrofit materials** with real pricing
- **Search functionality** - Filter by product name, manufacturer
- **Category filter** - 10 categories (PIR, Mineral Wool, EPS, etc.)
- **Supplier links** for each product:
  - Jewson (orange)
  - Travis Perkins (blue)
  - Insulation Superstore (green)
- Links open supplier search with pre-filled product name

### 6. Google Places Address Autocomplete (INTEGRATED)
- API key: AIzaSyDi9p3eQk5TkWT5USxMcHM2A_upK9OleRo
- Auto-fills: address, city, postcode, country, coordinates
- Open-Meteo fallback available

### 7. GBP Currency Default (FIXED)
- Default currency changed from EUR to GBP (£)
- UK as default country
- Currency displayed correctly on:
  - Cost Optimisation page
  - Scenario Comparison page
  - Contractor Estimate page
  - Materials Database

---

## PREVIOUSLY COMPLETED FEATURES

### Authentication
- JWT-based custom authentication
- Emergent-managed Google OAuth 2.0
- Test account: test@retrofitiq.com / Test123!

### Building Analysis Engine
- 13 UK building age bands (Pre-1900 to Passive House)
- Automatic U-value estimation from age
- Building form factors (detached, terrace, flat)
- Climate data integration

### Thermal Analysis Tools
- Thermal Bridge Analysis (Psi-value calculator)
- Heat loss breakdown calculations
- Wall assembly builder
- Glaser condensation analysis

### Risk Assessment
- Building risk & failure prediction
- Condensation risk analysis
- Moisture simulation

### Scenario Comparison
- 6 preset scenarios (Baseline to EnerPHit)
- Custom scenario builder
- EPC rating comparison
- Cost vs savings visualization

### Contractor Materials & Cost Database
- **149 UK retrofit materials** with real pricing
- **19 retrofit system assemblies** (IWI, EWI, Loft, Floor, MVHR, Windows)
- **9 UK regional labour rates**
- Real UK supplier references

### Client Report Generator
- PDF export functionality
- Multiple report styles
- Customizable sections

### Site Inspection Mode
- Mobile-friendly interface
- On-site data capture forms

### Digital Twin Calibration
- Blower door test integration
- Thermal imaging data input
- Confidence scoring

---

## TECHNICAL ARCHITECTURE

### Backend (FastAPI + Python)
```
/app/backend/
├── server.py                 # Main API (5000+ lines)
├── building_archetypes.py    # Archetype & wall type data
├── contractor_database.py    # 149 materials, 19 systems
├── cost_optimisation.py      # Scenario simulation
├── calibration_engine.py     # Digital twin calibration
├── site_inspection.py        # On-site data capture
├── pdf_report_generator.py   # PDF generation
└── retrofit_decision_ai.py   # AI recommendations
```

### Frontend (React + Tailwind)
```
/app/frontend/src/
├── pages/
│   ├── BuildingInput.jsx      # Enhanced with archetype/wall presets
│   ├── ContractorEstimate.jsx # Enhanced with search/filter/links
│   ├── CostOptimisation.jsx   # GBP currency
│   ├── ScenarioComparison.jsx # GBP currency
│   └── ...
├── components/
│   ├── AddressAutocomplete.jsx # Google Places integration
│   └── ...
└── context/
    └── RegionalSettingsContext.jsx # UK/GBP defaults
```

### Environment Variables
```
# Frontend
REACT_APP_GOOGLE_PLACES_API_KEY=AIzaSyDi9p3eQk5TkWT5USxMcHM2A_upK9OleRo

# Backend
MONGO_URL=mongodb://localhost:27017
DB_NAME=bpd_db
```

---

## KEY API ENDPOINTS

### Building Archetypes
- GET /api/archetypes/options - Wall types, glazing, building forms
- POST /api/archetypes/estimate-parameters - U-value estimation

### Contractor Database
- GET /api/contractor/materials - 149 materials
- GET /api/contractor/systems - 19 retrofit systems
- GET /api/contractor/regions - 9 UK regions
- POST /api/contractor/estimate - Cost calculation

### Reports
- POST /api/reports/generate-pdf
- POST /api/reports/generate-base64

### Analysis
- POST /api/thermal-bridge/calculate
- POST /api/scenarios/compare
- POST /api/risk/analyze

---

## REMAINING WORK

### P1 - Retrofit Decision AI
- Backend exists (`retrofit_decision_ai.py`)
- Frontend page not created yet

### P2 - server.py Refactoring
- 5000+ lines, needs splitting into domain routers
- User postponed this work

### P2 - AI Strategy Engine Timeout
- Known issue on preview environment
- Consider background task implementation

---

## TESTING STATUS

### Test Report: iteration_11.json
- **Backend**: 100% (15/15 tests passed)
- **Frontend**: 100% (All UI features verified)

### Verified Features
✅ Building archetype presets load correctly
✅ Wall construction presets with realistic layers
✅ Thermal imaging upload section visible
✅ ACH50 blocks negative values
✅ Materials search/filter/supplier links work
✅ GBP currency displayed correctly
✅ 6-step workflow navigation functional

---

## CREDENTIALS
- **Test Account**: test@retrofitiq.com / Test123!
- **Google Places API**: AIzaSyDi9p3eQk5TkWT5USxMcHM2A_upK9OleRo

---

## LAST UPDATED
March 14, 2026 - Building archetypes, wall presets, thermal imaging section, materials database improvements

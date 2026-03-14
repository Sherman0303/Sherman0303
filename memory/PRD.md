# RetrofitIQ - Product Requirements Document

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Platform Vision
Transform RetrofitIQ into a **complete retrofit intelligence workflow system** that combines all analysis modules into one unified decision engine, guiding consultants from building diagnosis through final client report and retrofit strategy.

---

## COMPLETED FEATURES

### Phase A: Dashboard Restructure ✅

**Dashboard Layout:**
- Workflow Progress Bar (6 steps with completion tracking)
- Building Performance Score (0-100 with circular gauge)
- Report Insight Preview panel
- 4 organized sections: Core Workflow, Advanced Analysis, Field Tools, Funding
- "Start New Retrofit Analysis" CTA button
- Secondary tools dropdown menu

### Phase B: Intelligence Layer ✅

**1. AI Retrofit Strategy Engine**
- Combines ALL building data into one unified recommendation
- GPT-5.2 integration with rule-based fallback
- API: `POST /api/ai-strategy/comprehensive`
- Outputs: Executive summary, diagnosis, risks, strategy, sequencing, costs, savings, roadmap

**2. Retrofit Sequencing Engine**
- Determines safe order of works to prevent moisture risks
- Generates phased work plans with warnings
- API: `POST /api/ai-strategy/sequence`
- Rules: Ventilation before airtightness, structural before insulation, interim testing

**3. Scenario Optimization**
- Ranks scenarios by cost, savings, payback, or balanced criteria
- API: `POST /api/ai-strategy/optimize`

**4. Phased Roadmap Generator**
- Multi-year retrofit planning
- API: `POST /api/ai-strategy/roadmap`

### Phase C: Reports & Management ✅

**1. Professional PDF Client Report Generator**
- Comprehensive 10-page PDF report
- Includes: Cover, summary, diagnosis, risks, strategy, sequence, costs, savings, next steps
- API: `POST /api/reports/generate-pdf`, `POST /api/reports/generate-base64`

**2. Project & Client Management System**
- Structure: Projects → Buildings → Analyses → Reports
- Full CRUD operations
- Portfolio analytics
- Client list management
- APIs:
  - `POST/GET /api/projects`
  - `GET /api/projects/{id}`
  - `PUT/DELETE /api/projects/{id}`
  - `GET /api/projects/analytics`
  - `GET /api/projects/clients`

### Phase D: Analysis Modes & Address Autocomplete ✅ (Dec 2025)

**1. Analysis Mode Selector**
- Two analysis workflows: Estimated vs Measurement-Based
- **Estimated Mode (50-80% accuracy):** Uses building typology assumptions (age, construction type, typical infiltration)
- **Measurement-Based Mode (75-95% accuracy):** Calibrated with blower door test, thermal imaging, site inspection
- Auto-switch to Measurement-Based when ACH50 data is entered
- Accuracy level indicator shows confidence based on data completeness
- APIs:
  - `GET /api/analysis-modes/info` - Mode definitions
  - `POST /api/analysis-modes/estimate-infiltration` - Infiltration by building age
  - `POST /api/analysis-modes/convert-blower-door` - ACH50 to natural infiltration
  - `POST /api/analysis-modes/accuracy-level` - Accuracy determination

**2. Address Autocomplete**
- Google Places API integration (user provides key)
- Open-Meteo geocoding fallback when no API key
- Captures: address, country, city, postcode, latitude, longitude
- Auto-populates location fields and coordinates
- Map display shows selected building location
- **Integrated in:** Building Input page AND Quick Diagnostic tool

**3. Enhanced Building Input**
- Analysis Mode selector card at top of Basic Info tab
- Measurement data status panel in Systems tab
- Postcode field added to location section
- Status bar shows current analysis mode (Estimated/Calibrated)
- Form captures coordinates for climate data lookup

### Phase D.2: Glaser Condensation Analysis ✅ (Dec 2025)

**1. Glaser Method Implementation (ISO 13788)**
- Temperature profile through wall layers
- Vapour pressure calculations (saturation vs actual)
- Condensation accumulation zone identification
- Drying potential analysis
- Visual chart highlighting risk layers
- API: `POST /api/moisture/glaser-analysis`

**2. Wall Assembly Builder**
- Layer-by-layer wall definition (outside to inside)
- Material database with λ (thermal conductivity) and μ (vapour resistance) values
- R-value calculation per layer
- Total wall thickness display

**3. Analysis Features**
- Boundary conditions: Internal/External temp and humidity
- Quick presets: Cold Winter, Mild Winter, High Humidity, Low Heating
- Results: Overall risk, R-total, Sd-total, Interstitial risk
- Interface data table with temperature, pressure at each layer
- Condensation risk zones highlighted

---

## UPCOMING FEATURES

### Priority 1: Glaser Method Condensation Analysis
- Condensation accumulation calculations for wall assemblies
- Drying potential analysis
- Temperature/vapor pressure profiles through wall layers
- API: `POST /api/glaser/analyze`

### Priority 2: Work Package Generator
- Convert retrofit strategy to contractor-ready work packages
- Material specifications
- Work sequences and dependencies
- Cost breakdowns per work item

### Priority 3: Thermal Defect Mapping
- Thermal image upload and analysis
- Defect identification and marking
- Integration with risk assessment

### Priority 4: Site Inspection Mode
- Mobile-friendly inspection checklist
- Photo upload for defects/thermal bridges
- Thermal camera image upload
- Quick notes and measurements
- Cloud storage for images

### Priority 5: Post-Retrofit Risk Prediction
- Predict condensation/mould risks after retrofit
- Ventilation imbalance warnings
- Monitoring recommendations

### Priority 6: Cost & ROI Intelligence
- Automatic cost estimates
- Energy savings calculations
- Payback period estimation
- Grant funding integration

---

## ARCHITECTURE

```
/app/
├── backend/
│   ├── server.py                    # Main API (4100+ lines - needs refactoring)
│   ├── ai_strategy_engine.py        # AI + Sequencing Engine
│   ├── analysis_modes.py            # Estimated vs Measurement-Based modes
│   ├── client_report_generator.py   # PDF Generation
│   ├── project_management.py        # Projects/Clients
│   ├── thermal_bridge_engine.py
│   ├── risk_prediction.py
│   ├── retrofit_measures.py
│   ├── scenario_comparison.py
│   └── retrofit_work_plan.py
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── AnalysisModeSelector.jsx  # Mode selection
│       │   └── AddressAutocomplete.jsx   # Google Places/Open-Meteo
│       └── pages/
│           ├── Dashboard.jsx        # Workflow dashboard
│           ├── BuildingInput.jsx    # Building data entry with modes
│           ├── ThermalBridgeAnalysis.jsx
│           ├── RiskAssessment.jsx
│           ├── ScenarioComparison.jsx
│           └── RetrofitWorkPlan.jsx
```

## API ENDPOINTS

### AI Strategy Engine
- `POST /api/ai-strategy/comprehensive` - Full AI strategy (GPT-5.2 + fallback)
- `POST /api/ai-strategy/sequence` - Work sequencing
- `POST /api/ai-strategy/optimize` - Scenario optimization
- `POST /api/ai-strategy/roadmap` - Phased roadmap

### Reports
- `POST /api/reports/generate-pdf` - Download PDF
- `POST /api/reports/generate-base64` - PDF as base64

### Projects
- `POST/GET /api/projects` - Create/List
- `GET/PUT/DELETE /api/projects/{id}` - Single project ops
- `GET /api/projects/analytics` - Portfolio stats
- `GET /api/projects/clients` - Client list

---

## TEST CREDENTIALS
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## TECHNICAL STACK
- **Backend:** FastAPI, Python, MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI
- **AI:** OpenAI GPT-5.2 (Emergent LLM Key)
- **PDF:** fpdf2 library

---

## LAST UPDATED
March 14, 2026 - Phase B & C Complete

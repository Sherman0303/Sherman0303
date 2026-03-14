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

### Priority 1: Site Inspection Mode
- Mobile-friendly inspection checklist
- Photo upload for defects/thermal bridges
- Cloud storage for images

### Priority 2: Integration Improvements
- Connect Performance Pathways to Work Package Generator
- Link archetype estimates to all analysis modules
- Enhanced PDF report with pathway comparison

### Priority 3: Post-Retrofit Risk Prediction
- Predict risks that might arise after retrofit
- Moisture movement analysis
- Ventilation adequacy assessment

---

## RECENTLY COMPLETED (Dec 2025)

### Phase E.8: Site Inspection Mode (Mobile-Friendly) ✅
- **Mobile-optimized UI** for on-site data collection
- **Blower Door Test**: ACH50 input with instant airtightness rating
- **Air Leakage Mapping**: 12 location types (windows, doors, skirting, loft hatch, etc.)
- **Construction Survey**: Wall/Roof/Floor type identification with insulation detection
- **Humidity Readings**: Room-by-room RH% with condensation/mould flags
- **Data Quality Score**: Auto-calculated 0-100% based on completeness
- **Calibration Ready Check**: Determines if enough data for digital twin
- APIs:
  - `POST /api/inspection/create` - Create new inspection
  - `POST /api/inspection/blower-door` - Save airtightness results
  - `POST /api/inspection/air-leakage` - Add leakage point
  - `POST /api/inspection/construction` - Save construction data
  - `POST /api/inspection/humidity` - Add humidity reading
  - `POST /api/inspection/{id}/complete` - Complete and calculate quality
  - `POST /api/inspection/{id}/calibrate` - Convert to calibration input
- Frontend page: `/site-inspection/:buildingId`
- Automatically feeds into Calibration Engine for measurement-driven modeling

### Phase E.7: Contractor Materials & Cost Database ✅
- **149 Real UK Retrofit Materials** from major suppliers:
  - PIR/Phenolic boards (Kingspan, Celotex, Recticel)
  - Mineral wool (Rockwool, Knauf, Isover, Superglass)
  - EPS/XPS insulation (Jablite, Kay-Metzeler, Dow, Ravatherm)
  - Natural insulation (Thermafleece, Steico, Pavatex, Warmcel)
  - Airtightness products (Pro Clima, Siga, Isocell, 3M)
  - Vapour control layers (Visqueen, Pro Clima, Siga)
  - Plasterboard (British Gypsum, Knauf)
  - Fixings & anchors (Fischer, Rawlplug)
  - Adhesives & render (K-Rend, Sto, Weber)
  - MVHR systems (Zehnder, Blauberg, Vent-Axia, Nuaire)
  - Triple glazing windows
  - Floor & roof insulation
- **19 System Assemblies**:
  - 3 IWI systems (Standard, Premium, Budget)
  - 3 EWI systems (PIR Render, Deep Retrofit, EPS Economy)
  - 3 Loft systems (Standard, Deep, Boarding)
  - 2 Floor systems (Solid, Suspended)
  - 2 Airtightness systems (Standard, Premium)
  - 3 MVHR systems (Small, Medium, Premium)
  - 3 Window systems (Standard, Premium, Passivhaus)
- **Regional Labour Rates**: 9 UK regions with multipliers (London +35% to NI -12%)
- **Cost Calculation Features**:
  - Material quantities auto-calculated from area
  - Labour costs by region and work type
  - Contingency percentage (default 10%)
  - Detailed material breakdown with quantities
  - U-value achieved per system
- APIs:
  - `GET /api/contractor/materials` - All 149 materials
  - `GET /api/contractor/systems` - All 19 systems
  - `GET /api/contractor/labour-rates` - Regional rates
  - `POST /api/contractor/estimate` - Full multi-system estimate
  - `POST /api/contractor/calculate-system` - Single system cost
- Frontend page: `/contractor-estimate` with tabs for System Estimate, Materials DB, Labour Rates

### Phase E.5: Retrofit Intelligence Database ✅
- Stores anonymized project data automatically (no PII)
- Technical data: archetype, climate zone, construction period, measures, outcomes
- Pattern matching for similar buildings
- Platform statistics dashboard
- APIs:
  - `POST /api/intelligence/record` - Store anonymized project data
  - `GET /api/intelligence/statistics` - Platform-wide stats
  - `POST /api/intelligence/find-similar` - Find similar projects
  - `POST /api/intelligence/recommendations` - Pattern-based recommendations
  - `GET /api/intelligence/archetypes` - List archetypes in database
- Frontend page: `/retrofit-intelligence`

### Phase E.6: Retrofit Simulation & Cost Optimisation Engine ✅
- Multi-scenario simulation with 6 predefined templates:
  - Quick Wins, Standard Retrofit, Deep Retrofit, Net Zero Pathway, Fabric First, Heating Focus
- Custom package builder with 17 measures
- Financial calculations:
  - Investment cost estimation
  - Annual energy/cost savings
  - Payback period
  - NPV (20-year at 3.5% discount)
  - ROI percentage
- Post-retrofit EPC prediction
- Risk level assessment (low/medium/high)
- Buildability score
- APIs:
  - `POST /api/cost-optimisation/simulate` - Simulate predefined scenario
  - `POST /api/cost-optimisation/simulate-custom` - Simulate custom package
  - `POST /api/cost-optimisation/compare` - Compare multiple scenarios
  - `GET /api/cost-optimisation/measures` - Available measures
  - `GET /api/cost-optimisation/templates` - Scenario templates
- Frontend page: `/cost-optimisation`

### Phase E.2: Measured-Performance Calibration Engine ✅
- Full calibration using blower door, thermal observations, measured U-values
- Adjusts infiltration, heat loss, and calculates condensation risks
- Creates calibrated "digital twin" model with confidence scoring
- APIs:
  - `POST /api/calibration/calibrate-model`
  - `GET /api/calibration/observation-options`
  - `GET /api/calibration/construction-periods`
- Frontend page: `/calibration`

### Phase E.3: Retrofit Sequencing & Buildability Engine ✅
- Safe work order generation based on building physics principles
- Multi-phase work sequence with duration estimates
- Critical warnings for moisture risks
- Compatibility checks between measures
- Dependencies and "must complete before" constraints
- API: `POST /api/ai-strategy/sequence`
- Frontend page: `/retrofit-sequencing`
- Example sequence: Survey → Structural → External Works → Windows → Internal Insulation → Airtightness → Ventilation → Heating → Finishes → Commissioning

### Phase E.4: Digital Twin Dashboard Summary ✅
- New "Digital Twin Status" section on Dashboard
- Shows calibration status for each building (Estimated vs Calibrated)
- Confidence level indicator (45-95% based on data completeness)
- Visual badges for measurement data availability:
  - Blower Door test
  - Thermal imaging
  - Heat Flux sensor
  - Site inspection
- Color-coded confidence: Green (≥75%), Amber (55-75%), Red (<55%)

### Phase D.7: Building Archetype Integration ✅
- Connected archetype engine to Building Input form
- Auto-populates U-values, infiltration, EPC when age/type selected
- Shows "Estimated from archetype" panel with:
  - Wall, Roof, Floor, Window U-values
  - Estimated ACH50 and EPC rating
- Building form selector (detached, semi-detached, terrace, flat, bungalow)
- Wall construction type selector
- Glazing type selector

### Phase E.1: Performance Pathway Engine ✅
- 4 performance pathways: Standard, Deep Retrofit, High Performance, EnerPHit
- For each pathway calculates:
  - Target heating demand (kWh/m²a)
  - Target ACH50
  - Required U-values
  - Energy savings (kWh and %)
  - Investment range
  - Simple payback years
  - Typical measures required
- Visual comparison chart (bar chart)
- EnerPHit targets inspired by Passive House principles (≤25 kWh/m²a, ≤1.0 ACH50)
- APIs:
  - `POST /api/performance-pathways/generate`
  - `GET /api/performance-pathways/summary`
  - `GET /api/performance-pathways/{level}`

### Phase D.3: Work Package Generator ✅
- Contractor-ready work packages from retrofit strategies
- 15 retrofit measures with UK/EU cost ranges
- Material quantity calculations with wastage
- Labour requirements and crew sizing
- Installation sequence generation
- APIs:
  - `POST /api/work-package/generate`
  - `GET /api/work-package/available-measures`
  - `POST /api/work-package/calculate-materials`

### Phase D.4: Building Archetype Engine ✅
- 13 building age bands (Pre-1900 to 2022+)
- 8 wall construction types with U-values
- 4 glazing types with U and g-values
- 8 building form factors
- Auto-estimates: U-values, infiltration, EPC rating
- Climate data by country and city
- APIs:
  - `POST /api/archetypes/estimate-parameters`
  - `GET /api/archetypes/options`
  - `POST /api/archetypes/climate-data`

### Phase D.5: Retrofit Priority Scoring ✅
- Cost-benefit ranking of 14 retrofit measures
- Weighted scoring: Energy (35%), Risk (25%), Cost (25%), Payback (15%)
- High/Medium/Low priority tiers
- Financial analysis: NPV, payback, annual savings
- Strategic recommendations
- APIs:
  - `POST /api/retrofit-priority/rank-measures`
  - `POST /api/retrofit-priority/score-measure`
  - `GET /api/retrofit-priority/default-weights`

### Phase D.6: Thermal Defect Mapping ✅
- Rule-based thermal defect detection
- 6 defect types: Thermal Bridge, Insulation Gap, Air Leakage, Moisture Area, Window Seal, Roof Defect
- Temperature gradient analysis
- Severity classification (Critical/High/Medium/Low)
- Remediation suggestions
- Internal/External survey modes
- APIs:
  - `POST /api/thermal-defects/analyze`
  - `GET /api/thermal-defects/defect-types`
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

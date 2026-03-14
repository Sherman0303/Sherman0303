# RetrofitIQ - Product Requirements Document

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Platform Transformation Vision
Transform RetrofitIQ from a collection of analysis tools into a **complete retrofit intelligence workflow system** that guides consultants from building diagnosis through final client report and retrofit strategy.

---

## Phase A: Dashboard Restructure ✅ COMPLETED (March 2026)

### Implemented Features:

**1. New Dashboard Layout**
- Renamed to "Retrofit Intelligence Dashboard"
- Organized into 4 clear sections instead of a single grid

**2. Core Retrofit Workflow Section (6 main tools)**
- Quick Diagnostic
- Thermal Bridge Analysis
- Risk Assessment
- Scenario Comparison
- Retrofit Work Plan
- Client Report

**3. Advanced Analysis Section (5 tools)**
- Wall Assembly Builder
- Moisture Simulation
- Comfort Simulator
- Cost Intelligence
- Construction Details

**4. Field Inspection Tools Section (3 tools)**
- On-Site Survey
- Thermal Analysis
- Calibration Engine

**5. Funding & Marketplace Section (2 tools)**
- Grant Checker
- Solutions Marketplace

**6. Secondary Tools Menu (dropdown)**
- Digital Twin
- Embodied Carbon
- Global Location
- Retrofit Optimizer
- Retrofit Roadmap
- Ventilation Advisor

**7. "Start New Retrofit Analysis" Button**
- Prominent CTA at top of dashboard
- Guides users into the workflow

**8. Visual Workflow Progress Bar**
- 6-step workflow: Building Input → Thermal Bridges → Risk Assessment → Scenarios → Work Plan → Client Report
- Shows current step and completion status
- Step tracking based on building analysis state

---

## Phase B: Intelligence Layer (UPCOMING)

### To Implement:

**1. AI Retrofit Strategy Engine**
- Auto-generate recommended strategies based on building analysis
- Outputs:
  - Optimal insulation strategy
  - Thermal bridge mitigation approach
  - Airtightness improvements
  - Ventilation strategy
  - Estimated energy savings
  - Cost and payback summary
- Uses OpenAI GPT-5.2 (Emergent LLM Key)

**2. Scenario Optimization**
- Suggest best retrofit strategy
- Compare by cost, savings, and payback period
- Highlight recommended option

**3. Retrofit Roadmap Generator**
- Generate phased retrofit plan (Phase 1, 2, 3...)
- Example phases:
  - Phase 1: Airtightness improvements
  - Phase 2: Wall insulation
  - Phase 3: Ventilation improvements

---

## Phase C: Reports & Project Management (FUTURE)

### To Implement:

**1. Enhanced Client Report Generator**
- Professional PDF including:
  - Building summary
  - Thermal bridge risks
  - Condensation and mould risk analysis
  - Retrofit measures
  - Scenario comparison
  - Cost estimates
  - Payback period
  - Retrofit work plan
  - Priority recommendations

**2. Project & Client Management**
- Structure: Projects → Buildings → Analyses → Reports
- Save projects and manage clients
- Generate multiple reports per project

---

## Architecture

```
/app/
├── backend/
│   ├── server.py                  # Main API (3900+ lines)
│   ├── retrofit_work_plan.py      # Work plan generation
│   ├── thermal_bridge_engine.py   # Psi-value calculations
│   ├── risk_prediction.py         # Risk assessment
│   ├── retrofit_measures.py       # Measure library
│   ├── scenario_comparison.py     # Scenario engine
│   └── regional_settings.py       # Currency/units
├── frontend/
│   └── src/
│       └── pages/
│           ├── Dashboard.jsx      # NEW: Restructured dashboard
│           ├── ThermalBridgeAnalysis.jsx
│           ├── RiskAssessment.jsx
│           ├── ScenarioComparison.jsx
│           ├── RetrofitWorkPlan.jsx
│           └── ClientReportGenerator.jsx
```

## Test Credentials
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## Technical Stack
- **Backend:** FastAPI, Python, MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI, Recharts
- **Auth:** JWT, Google OAuth 2.0
- **AI:** OpenAI GPT-5.2 (Emergent LLM Key)

---

## Last Updated
March 14, 2026 - Phase A Dashboard Restructure Complete

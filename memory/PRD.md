# RetrofitIQ - Product Requirements Document

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Platform Transformation Vision
Transform RetrofitIQ from a collection of analysis tools into a **complete retrofit intelligence workflow system** that guides consultants from building diagnosis through final client report and retrofit strategy.

---

## Phase A: Dashboard Restructure ✅ COMPLETED

### Implemented Features:

**1. Enhanced Workflow Progress Bar**
- 6-step workflow visualization
- Progress indicator: "X / 6 steps completed"
- Percentage complete display
- Clickable steps when unlocked
- Steps auto-unlock after previous step completion

**2. Building Performance Score**
- Dynamic score display (0-100)
- Circular progress gauge
- Color-coded scoring (green/yellow/orange/red)
- Score trend indicator

**3. Report Insight Preview Panel**
- Energy Reduction percentage
- Main Building Risk
- Recommended Strategy
- Payback Period

**4. Emphasized Core Workflow Section**
- Gradient background highlighting
- "START HERE" badge
- Visual distinction from other sections

**5. Organized Tool Sections**
- Core Retrofit Workflow (6 main tools)
- Advanced Analysis (5 tools)
- Field Inspection Tools (3 tools - ordered: Survey → Analysis → Calibration)
- Funding & Marketplace (2 tools)

**6. Secondary Tools Dropdown**
- Digital Twin, Embodied Carbon, Global Location, Retrofit Optimizer, etc.

---

## Phase B: Intelligence Layer ✅ IN PROGRESS

### Implemented:

**1. AI Retrofit Strategy Engine** (`ai_strategy_engine.py`)
- GPT-5.2 integration via Emergent LLM Key
- Generates comprehensive retrofit strategies
- Fallback rule-based engine when AI unavailable
- API: `POST /api/ai-strategy/generate`

**2. Scenario Optimization Engine**
- Multi-scenario comparison and ranking
- Optimization criteria: cost, savings, payback, balanced
- Recommendation with rationale
- API: `POST /api/ai-strategy/optimize`

**3. Phased Roadmap Generator**
- Multi-year retrofit roadmap
- Phase breakdown with milestones
- Budget distribution
- API: `POST /api/ai-strategy/roadmap`

### Strategy Output Includes:
- Executive summary
- Target performance (EPC, U-value, airtightness)
- Insulation strategy (walls, roof, floor)
- Thermal bridge mitigation
- Airtightness improvements
- Ventilation strategy
- Windows and doors specification
- Energy savings estimation
- Cost estimates and payback
- Comfort improvements
- Implementation phases
- Risks and considerations

---

## Phase C: Reports & Project Management (UPCOMING)

### To Implement:

**1. Enhanced Client Report Generator**
- Professional PDF with all analysis sections

**2. Project & Client Management**
- Structure: Projects → Buildings → Analyses → Reports

---

## API Endpoints

### AI Strategy Engine (NEW)
- `POST /api/ai-strategy/generate` - Generate AI retrofit strategy
- `POST /api/ai-strategy/optimize` - Find optimal scenario
- `POST /api/ai-strategy/roadmap` - Generate phased roadmap

### Core Workflow APIs
- `POST /api/thermal-bridge/analyze-building`
- `POST /api/risk/comprehensive-assessment`
- `POST /api/scenarios/compare`
- `POST /api/work-plan/generate`

---

## Architecture

```
/app/
├── backend/
│   ├── server.py
│   ├── ai_strategy_engine.py      # NEW: AI Strategy Engine
│   ├── retrofit_work_plan.py
│   ├── thermal_bridge_engine.py
│   ├── risk_prediction.py
│   ├── scenario_comparison.py
│   └── retrofit_measures.py
├── frontend/
│   └── src/
│       └── pages/
│           └── Dashboard.jsx       # ENHANCED: Workflow system
```

## Test Credentials
- **Email:** test@retrofitiq.com
- **Password:** Test123!

## Technical Stack
- **Backend:** FastAPI, Python, MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI
- **AI:** OpenAI GPT-5.2 (Emergent LLM Key)

---

## Last Updated
March 14, 2026 - Phase A Complete, Phase B In Progress

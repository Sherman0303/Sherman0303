# RetrofitIQ - Building Performance Diagnostic Platform

## Product Overview
RetrofitIQ is a professional web application that analyzes existing buildings and generates realistic retrofit solutions based on building physics calculations and real-world measurements.

## Tech Stack
- **Backend:** FastAPI (Python)
- **Frontend:** React with Tailwind CSS
- **Database:** MongoDB
- **AI Integration:** OpenAI GPT-5.2 via Emergent LLM Key

---

## Implemented Features

### P0: Platform Stabilization ✅
- AI Advisor timeout fix (120s)
- Global rebrand to "RetrofitIQ"

### P1: Core Analysis Tools ✅

#### Quick Building Diagnostic Engine
- Instant building assessment from minimal inputs
- EPC rating estimation (A+ to G)
- Heat loss breakdown analysis
- Prioritized retrofit recommendations
- **Quick Assessment PDF Report** - One-page client summary

#### Wall Assembly Builder
- 6 wall type templates (solid, cavity, timber frame, concrete, block, steel frame)
- Layer-by-layer definition with 25+ materials
- U-value calculation (ISO 6946)
- Regulation compliance checking
- Retrofit insulation calculator

#### Construction Detail Generator
- Junction detail library (windows, walls, roof, floor)
- Installation sequences
- Thermal bridge prevention guidance
- Airtightness checklists

### P2: Advanced Analysis Tools ✅ (March 2026)

#### Retrofit Grant & Regulation Checker
- **5 Countries:** UK, Ireland, Germany, France, Netherlands
- **UK Grants:** BUS (£7,500), GBIS, HUG2 (£25,000), ECO4
- Eligibility assessment based on building/household details
- Application links and validity dates
- Building regulation requirements by country

#### Comfort & Health Simulator
- Comfort score (0-100) before/after retrofit
- Surface temperature calculations
- Mould risk assessment
- Indoor air quality (CO₂) estimation
- Draught risk analysis
- MVHR impact simulation
- Health improvements and concerns identification

#### Dynamic Condensation/Moisture Simulation
- **ISO 13788 Glaser Method**
- 3 preset wall types with layer visualization
- Temperature and vapour pressure profiles
- Interstitial condensation risk detection
- Retrofit impact analysis (EWI/IWI/Cavity)
- VCL recommendations

### MVP Features (Previously Completed) ✅
- JWT + Google OAuth Authentication
- Project/Building management
- Climate data integration (Open-Meteo API)
- Currency conversion (ExchangeRate-API)
- AI Retrofit Advisor (GPT-5.2)
- Heat loss calculations
- Retrofit scenario comparison

---

## Backlog (P3)

### Future Enhancements
- 🔲 Thermal Image Upload and Analysis
- 🔲 Retrofit Cost Intelligence Engine
- 🔲 Dynamic Retrofit Optimisation Engine
- 🔲 Building Performance Digital Twin
- 🔲 Passive House Compliance Module
- 🔲 Project Benchmarking Database

---

## API Endpoints

### Quick Diagnostic
- `POST /api/quick-diagnostic` - Run assessment
- `POST /api/quick-diagnostic/pdf` - Generate PDF report

### Wall Assembly
- `GET /api/wall-assembly/templates` - Wall type templates
- `POST /api/wall-assembly/calculate` - Calculate U-value
- `POST /api/wall-assembly/retrofit-u-value` - Retrofit improvement

### Construction Details
- `GET /api/construction-details/junctions` - Junction types
- `GET /api/construction-details/airtightness-checklist`

### Grants & Regulations (P2)
- `GET /api/grants/countries` - List countries
- `GET /api/grants/{country}` - Country grants
- `POST /api/grants/check-eligibility` - Check eligibility
- `GET /api/regulations/{country}` - Building regulations

### Comfort Simulator (P2)
- `POST /api/comfort/simulate-retrofit` - Full simulation
- `GET /api/comfort/surface-temp` - Surface temperature

### Moisture Simulation (P2)
- `POST /api/moisture/glaser-analysis` - Glaser analysis
- `POST /api/moisture/retrofit-impact` - Retrofit moisture impact

---

## Test Reports
- `/app/test_reports/iteration_1.json` - MVP testing
- `/app/test_reports/iteration_2.json` - P1 features (100% pass)
- `/app/test_reports/iteration_3.json` - P2 features (100% pass)

## Test Credentials
- Email: test@retrofitiq.com
- Password: Test123!

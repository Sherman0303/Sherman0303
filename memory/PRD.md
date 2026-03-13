# RetrofitIQ - Building Performance Diagnostic Platform

## Product Overview
RetrofitIQ is a professional web application that analyzes existing buildings and generates realistic retrofit solutions based on building physics calculations and real-world measurements.

## Core Requirements
- Building energy performance analysis
- Retrofit scenario comparison and recommendations
- AI-powered advisory system
- Professional PDF report generation
- Construction detail guidance for thermal bridges and airtightness

## Tech Stack
- **Backend:** FastAPI (Python)
- **Frontend:** React with Tailwind CSS
- **Database:** MongoDB
- **AI Integration:** OpenAI GPT-5.2 via Emergent LLM Key

## User Personas
1. **Building Surveyors** - Need quick building assessments and detailed U-value calculations
2. **Retrofit Contractors** - Require construction details and installation sequences
3. **Energy Consultants** - Want comprehensive analysis reports and scenario comparisons
4. **Homeowners** - Need simple diagnostics and cost/benefit information

---

## Implemented Features (P0 + P1) ✅

### P0: Platform Stabilization (Completed: March 2026)
- ✅ AI Advisor timeout fix (increased to 120s)
- ✅ Global rebrand to "RetrofitIQ"
- ✅ Backend API health verification

### P1: Core Analysis Tools (Completed: March 2026)

#### Quick Building Diagnostic Engine
- ✅ Instant building assessment from minimal inputs
- ✅ Location-based climate data integration
- ✅ EPC rating estimation (A+ to G scale)
- ✅ Energy intensity calculation (kWh/m²/year)
- ✅ Heat loss breakdown analysis
- ✅ Prioritized retrofit recommendations
- ✅ Cost estimation ranges
- **Supported Building Types:** Detached, Semi-detached, Terraced, Flat (Low/High Rise), Bungalow, Commercial
- **Supported Wall Types:** Solid Brick, Cavity (Un/Insulated), Timber Frame, Concrete Panel, Stone

#### Wall Assembly Builder
- ✅ Layer-by-layer wall definition interface
- ✅ 6 wall type templates with default configurations:
  - Solid Wall (masonry)
  - Cavity Wall (configurable ventilation/insulation)
  - Timber Frame Wall
  - Concrete Wall
  - Block Wall
  - Steel Frame Wall
- ✅ Comprehensive materials database:
  - Masonry (brick, concrete, stone, AAC blocks)
  - Timber & Boards (softwood, OSB, plywood, plasterboard)
  - Insulation (mineral wool, PIR, EPS, XPS, wood fibre, phenolic foam)
  - Finishes (plaster, render, membranes)
- ✅ U-value calculation (ISO 6946 method)
- ✅ R-value layer breakdown
- ✅ Thermal bridging calculations
- ✅ Vapour resistance analysis
- ✅ Regulation compliance checking (UK Part L, Passive House, EnerPHit)
- ✅ Retrofit insulation calculator
- ✅ Thickness recommendation tool

#### Construction Detail Generator
- ✅ Junction type library:
  - Window Installation (Passive House standard)
  - External Wall Insulation (EWI/ETICS)
  - Internal Wall Insulation (IWI)
  - Roof to Wall Junction
  - Floor to Wall Junction
  - Service Penetrations
- ✅ Layer-by-layer construction sequences
- ✅ Critical detail highlighting
- ✅ Thermal bridge prevention guidance
- ✅ Airtightness installation checklists
- ✅ Quality verification procedures
- ✅ Construction package generator

### MVP Features (Previously Completed)
- ✅ JWT + Google OAuth Authentication
- ✅ Project/Building management
- ✅ Basic building data input
- ✅ Climate data integration (Open-Meteo API)
- ✅ Currency conversion (ExchangeRate-API)
- ✅ AI Retrofit Advisor (GPT-5.2)
- ✅ Heat loss calculations
- ✅ Retrofit scenario comparison
- ✅ Dark theme professional UI

---

## Backlog (P2 + P3)

### P2: Advanced Analysis (Next Priority)
- 🔲 Retrofit Grant and Regulation Checker
- 🔲 Retrofit Impact Simulator (Comfort/Health metrics)
- 🔲 Dynamic Condensation/Moisture Simulation
- 🔲 Hygrothermal Safety Indicator
- 🔲 Measurement Calibration Engine
- 🔲 Thermal Image Upload and Analysis

### P3: Future Enhancements
- 🔲 Retrofit Cost Intelligence Engine
- 🔲 Dynamic Retrofit Optimisation Engine
- 🔲 Building Performance Digital Twin
- 🔲 Passive House Compliance Module
- 🔲 Project Benchmarking Database

---

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/google-login` - Google OAuth
- `GET /api/auth/me` - Get current user

### Quick Diagnostic
- `POST /api/quick-diagnostic` - Run quick assessment
- `GET /api/quick-diagnostic/wall-types` - Get wall type options
- `GET /api/quick-diagnostic/building-types` - Get building type options

### Wall Assembly
- `GET /api/wall-assembly/templates` - Get wall type templates
- `GET /api/wall-assembly/materials` - Get material database
- `GET /api/wall-assembly/cavity-configs` - Get cavity options
- `POST /api/wall-assembly/create-from-template` - Create assembly
- `POST /api/wall-assembly/calculate` - Calculate U-value
- `POST /api/wall-assembly/retrofit-u-value` - Calculate retrofit improvement
- `POST /api/wall-assembly/recommend-thickness` - Get thickness recommendation

### Construction Details
- `GET /api/construction-details/junctions` - List junction types
- `GET /api/construction-details/junctions/{type}` - Get junction detail
- `GET /api/construction-details/retrofit` - List retrofit details
- `GET /api/construction-details/airtightness-checklist` - Get checklist
- `POST /api/construction-details/generate-package` - Generate package

### Buildings & Analysis
- `GET /api/buildings` - List user buildings
- `POST /api/buildings` - Create building
- `GET /api/buildings/{id}/analysis` - Get analysis results
- `POST /api/analysis/{id}/ai-recommendations` - Get AI advice

---

## Test Credentials
- Email: test@retrofitiq.com
- Password: Test123!

## Test Reports
- `/app/test_reports/iteration_1.json` - Initial MVP testing
- `/app/test_reports/iteration_2.json` - P1 features testing (100% pass)

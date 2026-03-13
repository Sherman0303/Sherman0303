# Building Performance Diagnostic Platform - PRD

## Original Problem Statement
Build a professional web application called Building Performance Diagnostic Platform to analyse existing buildings and generate realistic retrofit solutions based on building physics calculations and real measurements taken on site.

## User Personas
1. **Building Consultants** - Need detailed technical analysis and reports
2. **Energy Assessors** - Require EPC rating calculations and compliance checks
3. **Retrofit Contractors** - Need installation guidance and quality control checklists
4. **Property Managers** - Want summary reports and cost-benefit analysis
5. **Homeowners** - Need simplified summaries and improvement recommendations

## Core Requirements (Static)
- Building physics calculations (heat loss, U-values, condensation risk)
- Climate data integration (global coverage)
- Currency conversion support
- Retrofit scenario comparison (4 levels)
- Contractor installation guidance
- Report generation (technical & homeowner)
- AI-powered retrofit recommendations
- JWT + Google OAuth authentication

## Architecture
- **Backend**: FastAPI with MongoDB
- **Frontend**: React with Tailwind CSS, Shadcn/UI components
- **AI**: OpenAI GPT-5.2 via Emergent LLM key
- **Climate Data**: Open-Meteo API
- **Exchange Rates**: ExchangeRate-API

## What's Been Implemented (MVP - Jan 2026)

### Backend Features
- ✅ User authentication (JWT + Google OAuth via Emergent Auth)
- ✅ Climate data API with 20 countries and major cities
- ✅ Exchange rates API with automatic updates
- ✅ Building CRUD operations
- ✅ Building physics engine:
  - Wall U-value calculation from layers
  - Heat flux sensor calibration support
  - Transmission heat loss (walls, roof, floor, windows)
  - Ventilation heat loss
  - Infiltration heat loss (from blower door ACH50)
  - Solar gains calculation
  - Condensation risk analysis (dew point)
  - Mould risk assessment
- ✅ Building Health Score calculation
- ✅ EPC rating estimation
- ✅ Retrofit scenario analysis (4 options: basic, standard, deep, passive)
- ✅ Passive House feasibility assessment
- ✅ Contractor guidance system
- ✅ Report generation (technical & homeowner)
- ✅ AI retrofit recommendations (GPT-5.2)

### Frontend Features
- ✅ Dark theme professional engineering dashboard
- ✅ Landing page with platform overview
- ✅ User registration and login
- ✅ Dashboard with project overview
- ✅ Building input form with:
  - Basic info (name, type, year built)
  - Location selection with climate data auto-load
  - Geometry inputs (areas, volumes)
  - Wall construction layers
  - Window data by orientation
  - Airtightness and ventilation settings
- ✅ Analysis dashboard with:
  - Heat loss breakdown charts
  - Building health score visualization
  - U-values display
  - Condensation risk assessment
  - EPC rating
- ✅ Retrofit comparison with 4 scenarios
- ✅ Passive House feasibility checker
- ✅ Contractor mode with installation guidance
- ✅ Reports (technical and homeowner)
- ✅ AI recommendations integration

## Prioritized Backlog

### P0 (Critical for MVP - Done)
- ✅ Core building physics engine
- ✅ Authentication system
- ✅ Building data input
- ✅ Analysis dashboard
- ✅ Retrofit comparison

### P1 (High Priority - Next Phase)
- File uploads for thermal images
- Thermal defect mapping visualization
- Advanced AI analysis with image interpretation
- PDF report export
- Multi-project comparison

### P2 (Medium Priority)
- Retrofit benchmarking database
- Global retrofit cost database
- Digital Retrofit Passport
- Retrofit certification system

### P3 (Future)
- Measurement-driven calibration engine
- Automatic thermal bridge detection
- Air leakage estimation mapping
- Retrofit material compatibility checker
- Quote generator
- Site inspection checklist

## Next Tasks
1. Implement PDF export for reports
2. Add thermal image upload and analysis
3. Enhance AI recommendations with building-specific insights
4. Add multi-currency display in cost estimates
5. Implement project comparison feature

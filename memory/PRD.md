# RetrofitIQ - Product Requirements Document

## Project Overview
RetrofitIQ is a professional web application for analyzing existing buildings and generating realistic retrofit solutions based on building physics calculations, real-world measurements, and AI-driven advice.

## Original Problem Statement
Build a platform that helps building professionals and homeowners analyze buildings and plan energy efficiency retrofits with accurate cost estimates, performance predictions, and compliance checking.

## Tech Stack
- **Frontend:** React, JavaScript, Tailwind CSS, Shadcn/UI, Recharts
- **Backend:** FastAPI, Python, MongoDB (via motor)
- **Authentication:** JWT + Google OAuth 2.0 (Emergent-managed)
- **Integrations:** OpenAI GPT-5.2 (AI Advisor), Open-Meteo API, ExchangeRate-API, FPDF

---

## Implementation Status

### ✅ P0 - Core Infrastructure (COMPLETE)
- [x] JWT Authentication with registration/login
- [x] Google OAuth 2.0 social login
- [x] MongoDB database setup
- [x] Project/Building CRUD operations
- [x] Rebranding to RetrofitIQ
- [x] AI Advisor timeout fix

### ✅ P1 - Core Analysis Tools (COMPLETE)
- [x] Quick Building Diagnostic Engine
- [x] Wall Assembly Builder with U-value calculator
- [x] Construction Details Generator (thermal bridges, airtightness)
- [x] Quick Assessment PDF Report generation

### ✅ P2 - Enhanced Features (COMPLETE)
- [x] Retrofit Grant & Regulation Checker (multi-country)
- [x] Comfort & Health Impact Simulator
- [x] Dynamic Condensation/Moisture Simulation
- [x] Thermal Image Upload & Analysis (backend)
- [x] Measurement Calibration Engine (backend)
- [x] Retrofit Roadmap Generator

### ✅ P3 - Advanced Modules (COMPLETE - Dec 2025)
- [x] **Cost Intelligence Engine** - Location-based cost estimates with payback calculation
- [x] **Climate & Location Engine** - Global support with HDD/CDD and regulations
- [x] **Solutions Marketplace** - Professional retrofit products database
- [x] **Building Digital Twin** - Scenario simulation and comparison
- [x] **Dynamic Retrofit Optimizer** - Find optimal strategies based on goals
- [x] **Embodied Carbon Calculator** - Material carbon analysis

---

## Available Modules (Dashboard)

| Module | Route | Description |
|--------|-------|-------------|
| Quick Diagnostic | `/quick-diagnostic` | Instant building assessment |
| Wall Assembly Builder | `/wall-assembly` | Layer-by-layer U-value calculator |
| Construction Details | `/construction-details` | Thermal bridge solutions |
| Grant Checker | `/grants` | Government funding finder |
| Comfort Simulator | `/comfort` | Health & comfort impact |
| Moisture Simulation | `/moisture` | Condensation risk analysis |
| Thermal Analysis | `/thermal-analysis` | Thermal image defect detection |
| Calibration Engine | `/calibration` | Real measurement calibration |
| Retrofit Roadmap | `/retrofit-roadmap` | Phased upgrade planning |
| Cost Intelligence | `/cost-intelligence` | Retrofit cost estimates |
| Solutions Marketplace | `/solutions` | Professional products |
| Digital Twin | `/digital-twin` | Building simulation |
| Retrofit Optimizer | `/optimizer` | Optimal strategy finder |
| Embodied Carbon | `/embodied-carbon` | Material carbon analysis |

---

## API Endpoints

### Cost Intelligence
- `POST /api/cost/estimate` - Estimate retrofit costs
- `POST /api/cost/compare-packages` - Compare all packages
- `GET /api/cost/labor-rates/{country}` - Get labor rates
- `GET /api/cost/materials` - Get material costs

### Climate & Location
- `GET /api/climate/locations` - List all countries
- `GET /api/climate/locations/{country}/cities` - Get cities
- `GET /api/climate/regulations/{country}` - Get regulations
- `POST /api/climate/check-compliance` - Check compliance
- `GET /api/climate/targets/{country}/{city}` - Get targets

### Solutions Marketplace
- `GET /api/marketplace/categories` - Product categories
- `GET /api/marketplace/products/{category}` - Products by category
- `GET /api/marketplace/kit/{target}` - Retrofit kits
- `GET /api/marketplace/recommend/{issue}` - Issue recommendations

### Digital Twin
- `POST /api/twin/create` - Create building model
- `POST /api/twin/standard-comparison` - Standard scenarios
- `POST /api/twin/compare` - Custom comparison
- `GET /api/twin/scenarios` - Get scenarios

### Retrofit Optimizer
- `POST /api/optimizer/optimize` - Run optimization
- `GET /api/optimizer/presets` - Get presets
- `GET /api/optimizer/measures` - Available measures

### Embodied Carbon
- `POST /api/carbon/calculate` - Full retrofit carbon
- `POST /api/carbon/compare-insulation` - Compare materials
- `GET /api/carbon/materials` - Materials database
- `GET /api/carbon/recommendations/{element}` - Low-carbon options

---

## Testing
- **Test User:** test@retrofitiq.com / Test123!
- **Test Reports:** `/app/test_reports/iteration_4.json`
- **Backend Tests:** `/app/backend/tests/test_p3_features.py`

---

## Future Enhancements (Backlog)

### P4 - Visual & Integration
- [ ] Thermal Image visual highlighting with OpenCV
- [ ] Interactive 3D building viewer
- [ ] Integration with BIM/IFC files

### P5 - Passive House
- [ ] Passive House Compliance Checker
- [ ] EnerPHit Retrofit Pathway
- [ ] PHPP export compatibility

### P6 - Business Features
- [ ] Multi-user project collaboration
- [ ] Contractor quoting integration
- [ ] Building performance monitoring

---

## Code Architecture

```
/app/
├── backend/
│   ├── server.py              # Main API server (monolithic - refactoring needed)
│   ├── cost_intelligence.py   # Cost estimation engine
│   ├── climate_engine.py      # Climate & location data
│   ├── solutions_marketplace.py # Product database
│   ├── digital_twin.py        # Building simulation
│   ├── retrofit_optimizer.py  # Optimization engine
│   ├── embodied_carbon.py     # Carbon calculations
│   ├── thermal_analysis.py    # Thermal image analysis
│   ├── calibration_engine.py  # Measurement calibration
│   └── tests/
│       └── test_p3_features.py
├── frontend/
│   ├── src/
│   │   ├── App.js             # Main router
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── CostIntelligence.jsx
│   │   │   ├── DigitalTwin.jsx
│   │   │   ├── RetrofitOptimizer.jsx
│   │   │   ├── EmbodiedCarbonCalc.jsx
│   │   │   ├── SolutionsMarketplace.jsx
│   │   │   └── [14+ more pages]
│   │   └── components/ui/
│   └── package.json
└── memory/
    └── PRD.md
```

---

## Known Issues

### Technical Debt
1. **server.py is monolithic** - Should be refactored into separate routers
2. **Thermal image analysis is simulated** - Needs OpenCV implementation

---

## Change Log

### December 2025
- Implemented P3 features: Cost Intelligence, Climate Engine, Solutions Marketplace, Digital Twin, Retrofit Optimizer, Embodied Carbon Calculator
- All 35 backend tests passing
- All 5 new frontend pages functional
- Dashboard updated with links to all new tools

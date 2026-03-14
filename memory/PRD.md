# RetrofitIQ - Building Retrofit Intelligence Platform

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions. Guide consultants through a complete workflow: Diagnostics → Analysis → Strategy → Cost Optimisation → Execution → Reporting.

## Core Workflow (MVP)
**Building Input → Thermal Bridges → Risk Assessment → Scenarios → Work Plan → Client Report**

---

## SESSION UPDATE (March 14, 2026) - MVP Simplification & Address Lookup Fix

### Phase 1 - UI Simplification & Project Management ✅

**1. Simplified Dashboard UI**
- Removed non-essential sections: Funding Marketplace, Intelligence Database, Digital Twin Status, Advanced Analysis
- Focus on 6 core workflow modules only:
  1. Building Input
  2. Thermal Bridge Analysis
  3. Risk Assessment
  4. Retrofit Scenarios
  5. Work Plan
  6. Client Report
- Clean MVP badge on header

**2. Project Management**
- Added 3-dot menu on each project card
- **Open Project** - Navigate to building details
- **Rename** - Dialog to change project name
- **Delete** - Confirm and remove project
- New PATCH endpoint: `/api/buildings/{id}` for updates

**3. Dynamic Report Insight Preview**
- Values now calculated from actual building data (not static)
- Energy Reduction Potential: Based on current vs target energy intensity
- Main Risk: From condensation/mould analysis with actual margins
- Recommended Strategy: Based on U-values and ACH50
- Payback Period: Calculated from energy savings and estimated costs
- Shows "LIVE" badge to indicate dynamic calculation

### Address Lookup & Climate Autofill - FIXED ✅

**4. Global AddressAutocomplete Component - STANDARDIZED (March 2026)**
- Reusable component: `/app/frontend/src/components/AddressAutocomplete.jsx`
- **Providers used**:
  - Nominatim (OpenStreetMap) - Primary for global addresses
  - Open-Meteo - For global city/place names
  - postcodes.io - Fast UK postcode lookup
- **Now used consistently across ALL pages:**
  - ✅ BuildingInput.jsx - "Building Address" label
  - ✅ OnSiteSurvey.jsx - "Building Location" label
  - ✅ QuickDiagnostic.jsx - "Building Location" label
  - ✅ WorkPackageGenerator.jsx - "Building Address" label
  - ✅ GlobalLocation.jsx - "Building Address" label
- Supports global searches (tested with UK, Romania, etc.)

**5. Automatic Field Population**
After selecting an address, the system auto-fills:
- Full address
- Postcode (📮)
- City (🏙️)
- Country with flag emoji (🇬🇧, 🇷🇴, etc.)
- Coordinates (📍 lat, lon)

**6. Climate Data Auto-Load**
- New endpoint: `GET /api/climate/by-coordinates?latitude=X&longitude=Y`
- Fetches heating degree days, temperature, humidity from Open-Meteo
- Reverse geocodes to get city name
- Toast notification: "Location set: E15 4DE, United Kingdom" + "Climate data loaded (2406 HDD)"

**7. Visual Feedback**
- Green border on input when location selected
- "✓ Location selected" indicator
- Green "Location Captured" box showing full address with city, country, postcode, coordinates
- Provider attribution shown (via nominatim, via openmeteo, via postcodes.io)

### Phase 2 - AI Thermal Image Analysis ✅

**4. AI Thermal Image Analysis (GPT-5.2 Vision)**
- New endpoint: `POST /api/thermal-image/ai-analyze`
- Uses OpenAI GPT-5.2 vision via Emergent LLM Key
- Detects:
  - Thermal bridges (heat loss at junctions)
  - Cold spots (insulation gaps)
  - Air leakage patterns
  - Insulation defects
  - Temperature scale from image (if visible)

**5. Technical Defect Analysis**
Each defect includes:
- Type (thermal_bridge, cold_spot, air_leakage, insulation_gap)
- Location (window-wall junction, external corner, etc.)
- Severity (low, medium, high, critical)
- Temperature difference (if readable)
- Probable cause (technical explanation)
- Dew point / condensation risk
- Recommended retrofit action
- Confidence score (0-1)

**6. Retrofit Sequencing Engine**
Generates correct order of retrofit works:
1. Airtightness improvements (must come first)
2. Ventilation system installation
3. Thermal bridge treatment
4. Main insulation works
5. Window replacement (if needed)
6. Final commissioning

**7. Blower Door Correlation**
When ACH50 data is available:
- Correlates thermal findings with airtightness test
- Determines if defects are air leakage vs thermal bridges
- Prioritizes recommendations accordingly

---

## API ENDPOINTS

### Core Building APIs
- `GET /api/buildings` - List user's buildings
- `GET /api/buildings/{id}` - Get building details
- `POST /api/buildings` - Create new building
- `PATCH /api/buildings/{id}` - Update building (rename) ✅ NEW
- `DELETE /api/buildings/{id}` - Delete building

### AI Analysis APIs
- `POST /api/thermal-image/ai-analyze` - AI thermal image analysis ✅ NEW
- `POST /api/buildings/{id}/thermal-images/analyze` - Analyze all building's thermal images
- `POST /api/analysis/diagnosis-summary` - AI building diagnosis
- `POST /api/analysis/retrofit-priority` - AI retrofit prioritization

### Report APIs
- `GET /api/buildings/{id}/report/comprehensive-pdf` - Download PDF report

---

## TESTING STATUS

### Test Report: iteration_19.json (Latest)
- **Backend**: N/A (frontend-only testing)
- **Frontend**: 100% (all AddressAutocomplete features working on all 3 pages)

### Verified Features:
✅ Simplified dashboard with 6 core modules
✅ Hidden non-essential sections
✅ Project rename/delete via 3-dot menu
✅ Dynamic Report Insight Preview (LIVE values)
✅ AI thermal image analysis with defect detection
✅ Retrofit sequencing based on defects
✅ Login flow
✅ Building CRUD operations
✅ **Global AddressAutocomplete on all pages** (QuickDiagnostic, OnSiteSurvey, WorkPackageGenerator)

---

## UPCOMING TASKS

### P1 - High Priority
- **Integrate Thermal Analysis into Building Input** - Connect image upload UI to AI analysis
- **Update PDF Report** - Include AI thermal analysis results with defect images
- **Climate-based Adaptation** - Use coordinates for location-aware recommendations

### P2 - Medium Priority
- **Cost & Payback Integration** - Connect retrofit scenarios to ROI calculations
- **Refactor server.py** - Break into domain-specific routers

---

## CREDENTIALS
- **Test Account**: test@retrofitiq.com / Test123!
- **Emergent LLM Key**: For AI-powered analysis (GPT-5.2 vision)

---

## KEY FILES
- `/app/frontend/src/components/AddressAutocomplete.jsx` - **Global address search component** (Nominatim, Open-Meteo, postcodes.io)
- `/app/frontend/src/pages/Dashboard.jsx` - Simplified MVP dashboard
- `/app/frontend/src/pages/OnSiteSurvey.jsx` - Uses AddressAutocomplete
- `/app/frontend/src/pages/QuickDiagnostic.jsx` - Uses AddressAutocomplete
- `/app/frontend/src/pages/WorkPackageGenerator.jsx` - Uses AddressAutocomplete
- `/app/backend/ai_thermal_image_analysis.py` - AI thermal image analysis module
- `/app/backend/comprehensive_pdf_report.py` - PDF generation
- `/app/backend/server.py` - Main API endpoints

---

## ARCHITECTURE

```
Frontend (React)
├── Dashboard.jsx - Simplified with project management
├── BuildingInput.jsx - Building data entry + thermal images
├── ClientReportGenerator.jsx - PDF report generation
└── ... (other workflow pages)

Backend (FastAPI)
├── server.py - Main API routes
├── ai_thermal_image_analysis.py - GPT-5.2 vision analysis
├── ai_retrofit_analysis.py - Diagnosis & priority AI
├── comprehensive_pdf_report.py - PDF generation
└── ... (other modules)

Database (MongoDB)
├── users - User accounts
├── buildings - Building data + analysis results
└── ... (other collections)
```

# RetrofitIQ - Building Retrofit Intelligence Platform

## Original Problem Statement
Build a professional web application named **RetrofitIQ** for analyzing existing buildings and generating realistic retrofit solutions. The platform supports a "measurement-driven" approach where real site data calibrates a theoretical building model to create a "digital twin."

## Core Workflow
**Building Input → Thermal Bridges → Risk Assessment → Scenarios → Work Plan → Client Report**

---

## IMPLEMENTED FEATURES (Session: March 14, 2026)

### 1. Archetype Selection with Persistence ✅ (FIXED)
- **6 UK building presets:** Victorian, Edwardian, 1930s Semi, Post-War, Modern, Timber Frame
- Selection now **visually persists** with blue highlight and badge
- Toast notification confirms selection
- Auto-populates: year_built, building_form, wall_type, glazing_type, wall_layers

### 2. Wall Construction Presets with Persistence ✅ (FIXED)
- **8 UK wall types:** Solid Brick (225mm/335mm), Cavity (uninsulated/insulated), Brick+Block, Timber Frame, EWI, IWI
- Selection now **visually persists** with amber highlight and badge
- Layers load correctly with realistic thermal conductivity values

### 3. Blower Door Test Section ✅ (NEW)
- Dedicated section in Systems tab
- **Inputs:**
  - ACH50 Value (with validation ≥0)
  - Test Date
  - Notes (Optional)
- "Measured" badge appears when value entered
- Typical values hint displayed

### 4. Heat Flux Measurement Toggle ✅ (NEW)
- Toggle checkbox to enable/disable
- **When enabled, shows:**
  - Measured U-value (W/m²K)
  - Location
  - Notes
- Fields hide when disabled

### 5. Thermal Image Upload ✅ (FIXED)
- Drag & drop upload area
- Accepts multiple images
- Each image stored with:
  - Preview thumbnail
  - AI analysis results (defects, severity, recommendations)
  - Remove button
- AI analysis detects: heat loss areas, thermal bridges, insulation gaps

### 6. Save & Analyse Button ✅ (FIXED)
- Now enables when minimum data is provided:
  - Building name
  - Year built (has default)
  - Floor area (has default)
- Tooltip shows requirements when disabled

### 7. Google Places Address Autocomplete ✅
- API key: `AIzaSyDi9p3eQk5TkWT5USxMcHM2A_upK9OleRo`
- UK addresses prioritized
- Auto-fills: address, city, postcode, country, coordinates
- Open-Meteo fallback available

### 8. Retrofit Priority Analysis ✅
- Page: `/retrofit-priority-analysis`
- **Heat Loss Breakdown** pie chart (Walls, Windows, Roof, Floor, Infiltration, Thermal Bridges)
- **AI Diagnostic Summary** (rule-based fallback when AI unavailable)
- **6 Prioritized Recommendations** with:
  - Priority level (Critical/High/Medium/Low)
  - Measure description
  - Energy impact
  - Estimated cost
  - Payback period
  - Explanation

---

## TESTING STATUS

### Test Report: iteration_13.json
- **Frontend**: 100% (8/8 features verified)
- All archetype/wall preset persistence working
- Blower Door section visible with all inputs
- Heat Flux toggle functioning correctly
- Thermal image upload accepting files
- Save & Analyse button enabling properly

---

## KEY API ENDPOINTS

### Analysis (AI-Powered)
- `POST /api/analysis/heat-loss-breakdown` - Calculate heat loss by element
- `POST /api/analysis/retrofit-priority` - Get prioritized recommendations
- `POST /api/analysis/diagnosis-summary` - AI diagnostic summary
- `POST /api/analysis/thermal-image` - Analyze thermal images

### Contractor Database
- `GET /api/contractor/materials` - 149 materials
- `GET /api/contractor/materials?category=<category>` - Filter by category
- `GET /api/contractor/systems` - 19 retrofit systems

---

## FRONTEND COMPONENT STRUCTURE

### BuildingInput.jsx States
```javascript
// Preset selection persistence
const [selectedArchetype, setSelectedArchetype] = useState(null);
const [selectedWallPreset, setSelectedWallPreset] = useState(null);

// Thermal image storage
formData.thermal_images: []
formData.thermal_analysis_results: []

// Blower door data
formData.airtightness_ach50: null
formData.blower_door_test_date: ''
formData.blower_door_notes: ''

// Heat flux toggle
formData.enable_heat_flux: false
formData.heat_flux_u_value: null
formData.heat_flux_location: ''

// Analysis validation
const canAnalyze = formData.name && formData.year_built && formData.total_floor_area_m2 > 0;
```

---

## CREDENTIALS
- **Test Account**: test@retrofitiq.com / Test123!
- **Google Places API**: AIzaSyDi9p3eQk5TkWT5USxMcHM2A_upK9OleRo
- **Emergent LLM Key**: sk-emergent-eB4EdEa1d95E26e46B

---

## REMAINING WORK

### P1
- PDF Report Generation with thermal diagnostics
- ROI/Payback analysis in report

### P2
- Refactor server.py (5000+ lines)
- Enhanced AI thermal image analysis with GPT-4 Vision

---

## LAST UPDATED
March 14, 2026 - Comprehensive UI fixes: archetype/wall preset persistence, blower door section, heat flux toggle, thermal image upload with AI analysis

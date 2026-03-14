import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, useLocation, useNavigate } from "react-router-dom";
import axios from "axios";
import { Toaster } from "@/components/ui/sonner";

// Pages
import LandingPage from "@/pages/LandingPage";
import LoginPage from "@/pages/LoginPage";
import RegisterPage from "@/pages/RegisterPage";
import Dashboard from "@/pages/Dashboard";
import BuildingInput from "@/pages/BuildingInput";
import AnalysisDashboard from "@/pages/AnalysisDashboard";
import RetrofitComparison from "@/pages/RetrofitComparison";
import ContractorMode from "@/pages/ContractorMode";
import Reports from "@/pages/Reports";
import AuthCallback from "@/pages/AuthCallback";
import EmbodiedCarbon from "@/pages/EmbodiedCarbon";
import RetrofitRisks from "@/pages/RetrofitRisks";
import RetrofitRoadmap from "@/pages/RetrofitRoadmap";
import ProjectComparison from "@/pages/ProjectComparison";
import MaterialsDatabase from "@/pages/MaterialsDatabase";
import QuickDiagnostic from "@/pages/QuickDiagnostic";
import WallAssemblyBuilder from "@/pages/WallAssemblyBuilder";
import ConstructionDetails from "@/pages/ConstructionDetails";
import GrantChecker from "@/pages/GrantChecker";
import ComfortSimulator from "@/pages/ComfortSimulator";
import MoistureSimulation from "@/pages/MoistureSimulation";
import ThermalAnalysis from "@/pages/ThermalAnalysis";
import CalibrationEngine from "@/pages/CalibrationEngine";
import RetrofitRoadmapPage from "@/pages/RetrofitRoadmapPage";
import CostIntelligence from "@/pages/CostIntelligence";
import SolutionsMarketplace from "@/pages/SolutionsMarketplace";
import DigitalTwin from "@/pages/DigitalTwin";
import RetrofitOptimizer from "@/pages/RetrofitOptimizer";
import EmbodiedCarbonCalc from "@/pages/EmbodiedCarbonCalc";
import GlobalLocation from "@/pages/GlobalLocation";
import VentilationAdvisor from "@/pages/VentilationAdvisor";
import OnSiteSurvey from "@/pages/OnSiteSurvey";
import ClientReportGenerator from "@/pages/ClientReportGenerator";
import ThermalBridgeAnalysis from "@/pages/ThermalBridgeAnalysis";
import RiskAssessment from "@/pages/RiskAssessment";
import ScenarioComparison from "@/pages/ScenarioComparison";
import RetrofitWorkPlan from "@/pages/RetrofitWorkPlan";
import GlaserAnalysis from "@/pages/GlaserAnalysis";
import WorkPackageGenerator from "@/pages/WorkPackageGenerator";
import RetrofitPriorityScoring from "@/pages/RetrofitPriorityScoring";
import ThermalDefectMapping from "@/pages/ThermalDefectMapping";
import PerformancePathways from "@/pages/PerformancePathways";
import RetrofitSequencing from "@/pages/RetrofitSequencing";
import RetrofitIntelligence from "@/pages/RetrofitIntelligence";
import CostOptimisation from "@/pages/CostOptimisation";
import ContractorEstimate from "@/pages/ContractorEstimate";
import SiteInspection from "@/pages/SiteInspection";
import RetrofitPriorityAnalysis from "@/pages/RetrofitPriorityAnalysis";
import { RegionalSettingsProvider } from "@/context/RegionalSettingsContext";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext(null);

export const useAuth = () => useContext(AuthContext);

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('bpd_token'));
  const [loading, setLoading] = useState(true);

  const checkAuth = useCallback(async () => {
    // CRITICAL: If returning from OAuth callback, skip the /me check.
    // AuthCallback will exchange the session_id and establish the session first.
    if (window.location.hash?.includes('session_id=')) {
      setLoading(false);
      return;
    }

    if (token) {
      try {
        const response = await axios.get(`${API}/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
          withCredentials: true
        });
        setUser(response.data);
      } catch (error) {
        localStorage.removeItem('bpd_token');
        setToken(null);
        setUser(null);
      }
    }
    setLoading(false);
  }, [token]);

  useEffect(() => {
    checkAuth();
  }, [checkAuth]);

  const login = async (email, password) => {
    const response = await axios.post(`${API}/auth/login`, { email, password });
    const { token: newToken, user: userData } = response.data;
    localStorage.setItem('bpd_token', newToken);
    setToken(newToken);
    setUser(userData);
    return userData;
  };

  const register = async (email, password, name) => {
    const response = await axios.post(`${API}/auth/register`, { email, password, name });
    const { token: newToken, user: userData } = response.data;
    localStorage.setItem('bpd_token', newToken);
    setToken(newToken);
    setUser(userData);
    return userData;
  };

  const loginWithGoogle = () => {
    // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    const redirectUrl = window.location.origin + '/auth/callback';
    window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
  };

  const setAuthFromCallback = (userData, sessionToken) => {
    setUser(userData);
    if (sessionToken) {
      localStorage.setItem('bpd_token', sessionToken);
      setToken(sessionToken);
    }
  };

  const logout = async () => {
    try {
      await axios.post(`${API}/auth/logout`, {}, { withCredentials: true });
    } catch (e) {
      console.error('Logout error:', e);
    }
    localStorage.removeItem('bpd_token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, loginWithGoogle, setAuthFromCallback, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

// Protected Route
const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          <p className="text-muted-foreground font-mono text-sm">Loading system...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
};

// App Router
function AppRouter() {
  const location = useLocation();

  // Check URL fragment for session_id - handle OAuth callback
  if (location.hash?.includes('session_id=')) {
    return <AuthCallback />;
  }

  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/auth/callback" element={<AuthCallback />} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/building/new" element={<ProtectedRoute><BuildingInput /></ProtectedRoute>} />
      <Route path="/building/:buildingId" element={<ProtectedRoute><BuildingInput /></ProtectedRoute>} />
      <Route path="/building/:buildingId/analysis" element={<ProtectedRoute><AnalysisDashboard /></ProtectedRoute>} />
      <Route path="/building/:buildingId/retrofit" element={<ProtectedRoute><RetrofitComparison /></ProtectedRoute>} />
      <Route path="/building/:buildingId/contractor" element={<ProtectedRoute><ContractorMode /></ProtectedRoute>} />
      <Route path="/building/:buildingId/reports" element={<ProtectedRoute><Reports /></ProtectedRoute>} />
      <Route path="/building/:buildingId/carbon" element={<ProtectedRoute><EmbodiedCarbon /></ProtectedRoute>} />
      <Route path="/building/:buildingId/risks" element={<ProtectedRoute><RetrofitRisks /></ProtectedRoute>} />
      <Route path="/building/:buildingId/roadmap" element={<ProtectedRoute><RetrofitRoadmap /></ProtectedRoute>} />
      <Route path="/compare" element={<ProtectedRoute><ProjectComparison /></ProtectedRoute>} />
      <Route path="/materials" element={<ProtectedRoute><MaterialsDatabase /></ProtectedRoute>} />
      <Route path="/quick-diagnostic" element={<ProtectedRoute><QuickDiagnostic /></ProtectedRoute>} />
      <Route path="/wall-assembly" element={<ProtectedRoute><WallAssemblyBuilder /></ProtectedRoute>} />
      <Route path="/construction-details" element={<ProtectedRoute><ConstructionDetails /></ProtectedRoute>} />
      <Route path="/grants" element={<ProtectedRoute><GrantChecker /></ProtectedRoute>} />
      <Route path="/comfort" element={<ProtectedRoute><ComfortSimulator /></ProtectedRoute>} />
      <Route path="/moisture" element={<ProtectedRoute><MoistureSimulation /></ProtectedRoute>} />
      <Route path="/thermal-analysis" element={<ProtectedRoute><ThermalAnalysis /></ProtectedRoute>} />
      <Route path="/calibration" element={<ProtectedRoute><CalibrationEngine /></ProtectedRoute>} />
      <Route path="/retrofit-roadmap" element={<ProtectedRoute><RetrofitRoadmapPage /></ProtectedRoute>} />
      <Route path="/cost-intelligence" element={<ProtectedRoute><CostIntelligence /></ProtectedRoute>} />
      <Route path="/solutions" element={<ProtectedRoute><SolutionsMarketplace /></ProtectedRoute>} />
      <Route path="/digital-twin" element={<ProtectedRoute><DigitalTwin /></ProtectedRoute>} />
      <Route path="/optimizer" element={<ProtectedRoute><RetrofitOptimizer /></ProtectedRoute>} />
      <Route path="/embodied-carbon" element={<ProtectedRoute><EmbodiedCarbonCalc /></ProtectedRoute>} />
      <Route path="/global-location" element={<ProtectedRoute><GlobalLocation /></ProtectedRoute>} />
      <Route path="/ventilation" element={<ProtectedRoute><VentilationAdvisor /></ProtectedRoute>} />
      <Route path="/on-site-survey" element={<ProtectedRoute><OnSiteSurvey /></ProtectedRoute>} />
      <Route path="/client-report" element={<ProtectedRoute><ClientReportGenerator /></ProtectedRoute>} />
      <Route path="/thermal-bridge-analysis" element={<ProtectedRoute><ThermalBridgeAnalysis /></ProtectedRoute>} />
      <Route path="/risk-assessment" element={<ProtectedRoute><RiskAssessment /></ProtectedRoute>} />
      <Route path="/scenario-comparison" element={<ProtectedRoute><ScenarioComparison /></ProtectedRoute>} />
      <Route path="/retrofit-work-plan" element={<ProtectedRoute><RetrofitWorkPlan /></ProtectedRoute>} />
      <Route path="/glaser-analysis" element={<ProtectedRoute><GlaserAnalysis /></ProtectedRoute>} />
      <Route path="/work-package-generator" element={<ProtectedRoute><WorkPackageGenerator /></ProtectedRoute>} />
      <Route path="/retrofit-priority" element={<ProtectedRoute><RetrofitPriorityScoring /></ProtectedRoute>} />
      <Route path="/thermal-defect-mapping" element={<ProtectedRoute><ThermalDefectMapping /></ProtectedRoute>} />
      <Route path="/performance-pathways" element={<ProtectedRoute><PerformancePathways /></ProtectedRoute>} />
      <Route path="/retrofit-sequencing" element={<ProtectedRoute><RetrofitSequencing /></ProtectedRoute>} />
      <Route path="/retrofit-intelligence" element={<ProtectedRoute><RetrofitIntelligence /></ProtectedRoute>} />
      <Route path="/cost-optimisation" element={<ProtectedRoute><CostOptimisation /></ProtectedRoute>} />
      <Route path="/contractor-estimate" element={<ProtectedRoute><ContractorEstimate /></ProtectedRoute>} />
      <Route path="/site-inspection/:buildingId" element={<ProtectedRoute><SiteInspection /></ProtectedRoute>} />
      <Route path="/site-inspection" element={<ProtectedRoute><SiteInspection /></ProtectedRoute>} />
      <Route path="/retrofit-priority-analysis" element={<ProtectedRoute><RetrofitPriorityAnalysis /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <RegionalSettingsProvider>
          <AppRouter />
          <Toaster position="top-right" />
        </RegionalSettingsProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;

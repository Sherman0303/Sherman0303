import React, { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, API } from '@/App';
import axios from 'axios';
import { Building2 } from 'lucide-react';

const AuthCallback = () => {
  const navigate = useNavigate();
  const { setAuthFromCallback } = useAuth();
  const hasProcessed = useRef(false);

  useEffect(() => {
    // Use ref to prevent double processing in StrictMode
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const processCallback = async () => {
      const hash = window.location.hash;
      const sessionIdMatch = hash.match(/session_id=([^&]+)/);
      
      if (sessionIdMatch) {
        const sessionId = sessionIdMatch[1];
        
        try {
          const response = await axios.get(`${API}/auth/session`, {
            params: { session_id: sessionId },
            withCredentials: true
          });
          
          setAuthFromCallback(response.data, response.data.session_token);
          
          // Clean URL and navigate
          window.history.replaceState({}, document.title, '/dashboard');
          navigate('/dashboard', { replace: true, state: { user: response.data } });
        } catch (error) {
          console.error('Auth callback error:', error);
          navigate('/login', { replace: true });
        }
      } else {
        navigate('/login', { replace: true });
      }
    };

    processCallback();
  }, [navigate, setAuthFromCallback]);

  return (
    <div className="min-h-screen bg-background flex items-center justify-center">
      <div className="flex flex-col items-center gap-4">
        <Building2 className="w-12 h-12 text-primary animate-pulse" />
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
        <p className="text-muted-foreground font-mono text-sm">Authenticating...</p>
      </div>
    </div>
  );
};

export default AuthCallback;

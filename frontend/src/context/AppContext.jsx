import React, { createContext, useContext, useState, useEffect } from 'react';
import { fetchCart, fetchCurrentUser } from '../api';
import { getMandiCommodityForCrop } from '../utils/cropCommodityMap';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  // Check technical details flag (?tech=1 URL query, sessionStorage, or env flag)
  const getInitialTechDetails = () => {
    try {
      if (typeof window !== 'undefined') {
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get('tech') === '1') {
          sessionStorage.setItem('agri_show_tech_details', 'true');
          return true;
        }
        if (sessionStorage.getItem('agri_show_tech_details') === 'true') {
          return true;
        }
      }
      return import.meta.env?.VITE_SHOW_TECH_DETAILS === 'true';
    } catch {
      return false;
    }
  };

  const [showTechnicalDetails, setShowTechnicalDetailsState] = useState(getInitialTechDetails);

  const setShowTechnicalDetails = (val) => {
    setShowTechnicalDetailsState(Boolean(val));
    try {
      if (typeof window !== 'undefined') {
        sessionStorage.setItem('agri_show_tech_details', val ? 'true' : 'false');
      }
    } catch {
      // ignore storage errors
    }
  };

  const [isCreditsOpen, setIsCreditsOpen] = useState(false);

  const getInitialTab = () => {
    const path = typeof window !== 'undefined' ? window.location.pathname.replace(/^\//, '') : '';
    if (path === 'design-system') return 'design-system';
    if (path === 'technical') return 'technical';
    if (path === 'credits') return 'credits';
    if (['diagnosis', 'risk', 'recommendations', 'marketplace', 'orders', 'experts', 'about', 'knowledge', 'contact', 'insights', 'home', 'mandi', 'coverage', 'weather'].includes(path)) {
      return path;
    }
    return 'home';
  };

  const [activeTab, setActiveTabState] = useState(getInitialTab);

  const setActiveTab = (tab) => {
    setActiveTabState(tab);
    if (typeof window !== 'undefined') {
      const urlPath = tab === 'home' ? '/' : `/${tab}`;
      window.history.pushState(null, '', urlPath);
    }
  };

  useEffect(() => {
    const handlePopState = () => {
      setActiveTabState(getInitialTab());
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const [activeCrop, setActiveCrop] = useState('Tomato');
  
  // Farmer location profile (defaults to Maharashtra)
  const [farmerState, setFarmerState] = useState(() => {
    try {
      return localStorage.getItem('agri_farmer_state') || 'Maharashtra';
    } catch {
      return 'Maharashtra';
    }
  });

  const [farmerDistrict, setFarmerDistrict] = useState(() => {
    try {
      return localStorage.getItem('agri_farmer_district') || '';
    } catch {
      return '';
    }
  });

  const [mandiTargetCommodity, setMandiTargetCommodity] = useState('');

  const navigateToMandi = (cropName) => {
    const commodity = getMandiCommodityForCrop(cropName);
    setMandiTargetCommodity(commodity);
    setActiveTab('mandi');
    if (typeof window !== 'undefined') {
      window.history.pushState(null, '', `/mandi?commodity=${encodeURIComponent(commodity)}`);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const [weatherTargetCrop, setWeatherTargetCrop] = useState('');

  const navigateToWeather = (cropName, district = '') => {
    if (cropName) setWeatherTargetCrop(cropName);
    if (district) setFarmerDistrict(district);
    setActiveTab('weather');
    if (typeof window !== 'undefined') {
      const q = cropName ? `?crop=${encodeURIComponent(cropName)}` : '';
      window.history.pushState(null, '', `/weather${q}`);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
  
  // Multi-language support: English, Marathi, Hindi
  const [language, setLanguageState] = useState(() => {
    try {
      return localStorage.getItem('agri_language') || 'English';
    } catch {
      return 'English';
    }
  });

  const setLanguage = (lang) => {
    setLanguageState(lang);
    try {
      localStorage.setItem('agri_language', lang);
    } catch (err) {
      console.warn('Could not persist language:', err);
    }
  };

  // Persist active diagnosis so refreshing /recommendations retains the diagnosed crop & disease
  const [activeDiagnosis, setActiveDiagnosisState] = useState(() => {
    try {
      const saved = localStorage.getItem('agri_active_diagnosis');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const setActiveDiagnosis = (diag) => {
    setActiveDiagnosisState(diag);
    if (diag) {
      localStorage.setItem('agri_active_diagnosis', JSON.stringify(diag));
    } else {
      localStorage.removeItem('agri_active_diagnosis');
    }
  };

  // Authentication State
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('agri_jwt_token'));
  const [isAuthOpen, setIsAuthOpen] = useState(false);

  // Cart Drawer State
  const [cart, setCart] = useState({ items: [], total_amount: 0, item_count: 0 });
  const [isCartOpen, setIsCartOpen] = useState(false);

  // Farmer Voice Chatbot State
  const [isChatbotOpen, setIsChatbotOpen] = useState(false);

  // Notification Toast State
  const [toast, setToast] = useState(null);

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3500);
  };

  const loadCart = async () => {
    try {
      const data = await fetchCart();
      setCart(data);
    } catch (err) {
      console.warn('Could not load cart:', err);
    }
  };

  useEffect(() => {
    loadCart();
  }, []);

  useEffect(() => {
    if (token) {
      localStorage.setItem('agri_jwt_token', token);
      fetchCurrentUser()
        .then((userData) => setUser(userData))
        .catch(() => {
          localStorage.removeItem('agri_jwt_token');
          setToken(null);
          setUser(null);
        });
    } else {
      localStorage.removeItem('agri_jwt_token');
      setUser(null);
    }
  }, [token]);

  const login = (jwtToken, userData) => {
    setToken(jwtToken);
    setUser(userData);
    showToast(`Welcome back, ${userData.full_name}!`);
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    showToast('Logged out successfully.');
  };

  return (
    <AppContext.Provider
      value={{
        activeTab,
        setActiveTab,
        activeCrop,
        setActiveCrop,
        language,
        setLanguage,
        activeDiagnosis,
        setActiveDiagnosis,
        user,
        token,
        login,
        logout,
        cart,
        setCart,
        refreshCart: loadCart,
        isCartOpen,
        setIsCartOpen,
        isAuthOpen,
        setIsAuthOpen,
        isChatbotOpen,
        setIsChatbotOpen,
        toast,
        showToast,
        farmerState,
        setFarmerState,
        farmerDistrict,
        setFarmerDistrict,
        mandiTargetCommodity,
        setMandiTargetCommodity,
        navigateToMandi,
        weatherTargetCrop,
        setWeatherTargetCrop,
        navigateToWeather,
        showTechnicalDetails,
        setShowTechnicalDetails,
        isCreditsOpen,
        setIsCreditsOpen,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => useContext(AppContext);

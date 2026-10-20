import React, { createContext, useContext, useState, useEffect } from 'react';
import { fetchCart, fetchCurrentUser } from '../api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  const getInitialTab = () => {
    const path = typeof window !== 'undefined' ? window.location.pathname.replace(/^\//, '') : '';
    if (path === 'design-system') return 'design-system';
    if (['diagnosis', 'risk', 'recommendations', 'marketplace', 'orders', 'experts', 'about', 'modules', 'knowledge', 'contact', 'insights', 'home'].includes(path)) {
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
  const [activeDiagnosis, setActiveDiagnosis] = useState(null);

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
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => useContext(AppContext);

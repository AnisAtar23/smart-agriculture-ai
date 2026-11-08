import React from 'react';
import { AppProvider, useApp } from './context/AppContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { CartDrawer } from './components/CartDrawer';
import { AuthModal } from './components/AuthModal';
import { DiagnosisPage } from './pages/DiagnosisPage';
import { RiskDashboard } from './pages/RiskDashboard';
import { RecommendationsPage } from './pages/RecommendationsPage';
import { MarketplacePage } from './pages/MarketplacePage';
import { OrdersPage } from './pages/OrdersPage';
import { ExpertConnectPage } from './pages/ExpertConnectPage';
import { InsightsPage } from './pages/InsightsPage';
import { HomePage } from './pages/HomePage';
import { AboutPage } from './pages/AboutPage';
import { KnowledgePage } from './pages/KnowledgePage';
import { ContactPage } from './pages/ContactPage';
import { DesignSystemShowcasePage } from './pages/DesignSystemShowcasePage';
import { CoveragePage } from './pages/CoveragePage';
import { MandiPage } from './pages/MandiPage';
import { TechnicalPage } from './pages/TechnicalPage';
import { CreditsModal } from './components/CreditsModal';
import { FarmerVoiceChatbot } from './components/FarmerVoiceChatbot';
import { NoiseOverlay } from './components/NoiseOverlay';
import { CheckCircle2, AlertCircle, Mic } from 'lucide-react';

import { ErrorBoundary } from './components/ErrorBoundary';

const MainLayout = () => {
  const {
    activeTab,
    toast,
    isChatbotOpen,
    setIsChatbotOpen,
    showTechnicalDetails,
    isCreditsOpen,
    setIsCreditsOpen,
  } = useApp();

  const renderActivePage = () => {
    switch (activeTab) {
      case 'home':
        return <HomePage />;
      case 'about':
        return <AboutPage />;
      case 'knowledge':
        return <KnowledgePage />;
      case 'contact':
        return <ContactPage />;
      case 'design-system':
        return <DesignSystemShowcasePage />;
      case 'technical':
        return showTechnicalDetails ? <TechnicalPage /> : <HomePage />;
      case 'diagnosis':
        return <DiagnosisPage />;
      case 'mandi':
        return <MandiPage />;
      case 'coverage':
        return <CoveragePage />;
      case 'risk':
        return <RiskDashboard />;
      case 'recommendations':
        return <RecommendationsPage />;
      case 'marketplace':
        return <MarketplacePage />;
      case 'orders':
        return <OrdersPage />;
      case 'experts':
        return <ExpertConnectPage />;
      case 'insights':
        return <InsightsPage />;
      default:
        return <HomePage />;
    }
  };

  return (
    <div className="app-container">
      <NoiseOverlay />
      <Navbar />

      <main className="main-content">
        <ErrorBoundary>
          {renderActivePage()}
        </ErrorBoundary>
      </main>

      <Footer />
      <CartDrawer />
      <AuthModal />
      <CreditsModal isOpen={isCreditsOpen} onClose={() => setIsCreditsOpen(false)} />

      {/* Floating Kisan AI Chatbot & Voice Assistant Launcher */}
      <button
        type="button"
        onClick={() => setIsChatbotOpen(true)}
        style={{
          position: 'fixed',
          bottom: '26px',
          right: '26px',
          zIndex: 998,
          backgroundColor: '#15803d',
          color: '#ffffff',
          borderRadius: '999px',
          padding: '12px 22px',
          boxShadow: '0 12px 28px -4px rgba(21, 128, 61, 0.45), 0 8px 12px -6px rgba(21, 128, 61, 0.25)',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          fontWeight: 700,
          fontSize: '0.94rem',
          border: '2px solid rgba(255, 255, 255, 0.25)',
          cursor: 'pointer',
          transition: 'all 0.25s cubic-bezier(0.4, 0, 0.2, 1)',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = 'translateY(-3px) scale(1.03)';
          e.currentTarget.style.backgroundColor = '#166534';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = 'translateY(0) scale(1)';
          e.currentTarget.style.backgroundColor = '#15803d';
        }}
      >
        <span
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            backgroundColor: 'rgba(255, 255, 255, 0.2)',
            borderRadius: '50%',
            width: '28px',
            height: '28px',
          }}
        >
          <Mic size={16} color="#86efac" />
        </span>
        <span>Kisan AI • Voice & Chat</span>
      </button>

      {/* Kisan AI Farmer Voice Chatbot Modal */}
      <FarmerVoiceChatbot isOpen={isChatbotOpen} onClose={() => setIsChatbotOpen(false)} />

      {/* Real-time Feedback Toast */}
      {toast && (
        <div className="toast-container">
          <div className="toast">
            {toast.type === 'error' ? (
              <AlertCircle size={18} color="#ef4444" />
            ) : (
              <CheckCircle2 size={18} color="#10b981" />
            )}
            <span>{toast.message}</span>
          </div>
        </div>
      )}
    </div>
  );
};

export default function App() {
  return (
    <AppProvider>
      <MainLayout />
    </AppProvider>
  );
}

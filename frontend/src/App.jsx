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
import { ModulesPage } from './pages/ModulesPage';
import { KnowledgePage } from './pages/KnowledgePage';
import { ContactPage } from './pages/ContactPage';
import { DesignSystemShowcasePage } from './pages/DesignSystemShowcasePage';
import { NoiseOverlay } from './components/NoiseOverlay';
import { CheckCircle2, AlertCircle } from 'lucide-react';

import { ErrorBoundary } from './components/ErrorBoundary';

const MainLayout = () => {
  const { activeTab, toast } = useApp();

  const renderActivePage = () => {
    switch (activeTab) {
      case 'home':
        return <HomePage />;
      case 'about':
        return <AboutPage />;
      case 'modules':
        return <ModulesPage />;
      case 'knowledge':
        return <KnowledgePage />;
      case 'contact':
        return <ContactPage />;
      case 'design-system':
        return <DesignSystemShowcasePage />;
      case 'diagnosis':
        return <DiagnosisPage />;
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

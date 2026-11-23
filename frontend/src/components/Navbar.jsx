import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  ShoppingBag,
  Search,
  User,
  Home,
  ScanLine,
  BookOpen,
  Users,
  Sprout,
  Menu,
  X,
  Mic,
} from 'lucide-react';

/**
 * Navbar Component:
 * Clean, modern header matching the reference mockup:
 * - Brand: `- AGRI AI` with leaf icon.
 * - Center: Horizontal pill links (Home, Modules, Diagnose, Marketplace, Knowledge, Experts, About).
 * - Right: Search button, Cart button with item badge, User profile avatar.
 * - Mobile: Fixed bottom navigation bar (Screen 14 in mockup).
 */
export const Navbar = () => {
  const {
    activeTab,
    setActiveTab,
    cart,
    setIsCartOpen,
    setIsAuthOpen,
    setIsChatbotOpen,
    user
  } = useApp();


  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navLinks = [
    { id: 'home', label: 'Home' },
    { id: 'diagnosis', label: 'Diagnose' },
    { id: 'weather', label: 'Weather & Spray' },
    { id: 'mandi', label: 'Mandi Prices' },
    { id: 'coverage', label: 'Coverage' },
    { id: 'marketplace', label: 'Marketplace' },
    { id: 'knowledge', label: 'Knowledge' },
    { id: 'experts', label: 'Experts' },
    { id: 'about', label: 'About' },
  ];

  const handleNavClick = (id) => {
    setActiveTab(id);
    setMobileMenuOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const cartItemCount = cart?.items?.reduce((sum, item) => sum + (item.quantity || 1), 0) || 0;

  return (
    <>
      <header className="navbar-fixed">
        <div className="navbar-inner">
          {/* Left: Brand Logo `- AGRI AI` with Green Leaf */}
          <div className="nav-brand-logo" onClick={() => handleNavClick('home')}>
            <span style={{ color: 'var(--color-forest)', fontWeight: 900 }}>- AGRI</span>
            <span style={{ color: 'var(--color-accent-green)', fontWeight: 900 }}>AI</span>
            <span className="nav-brand-leaf">
              <Sprout size={20} color="var(--color-accent-green)" />
            </span>
          </div>

          {/* Center: Clean Horizontal Nav Links */}
          <nav className="nav-links-row" aria-label="Main Navigation">
            {navLinks.map((item) => {
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`nav-link-item ${isActive ? 'active' : ''}`}
                  onClick={() => handleNavClick(item.id)}
                >
                  {item.label}
                </button>
              );
            })}
          </nav>

          {/* Right: Search, Cart Pill & Profile Circle */}
          <div className="nav-right-actions">
            {/* Kisan AI Voice & Chatbot Button */}
            <button
              type="button"
              className="nav-icon-btn"
              onClick={() => setIsChatbotOpen(true)}
              title="Ask Kisan AI (Voice & Chat)"
              aria-label="Kisan AI Chatbot"
              style={{
                backgroundColor: '#dcfce7',
                color: '#15803d',
                borderColor: '#86efac',
              }}
            >
              <Mic size={16} />
            </button>

            {/* Search Icon Button */}
            <button
              type="button"
              className="nav-icon-btn"
              onClick={() => handleNavClick('knowledge')}
              title="Search knowledge & products"
              aria-label="Search"
            >
              <Search size={16} />
            </button>


            {/* Cart Pill with Count Badge */}
            <button
              type="button"
              className="nav-cart-btn"
              onClick={() => setIsCartOpen(true)}
              aria-label={`Shopping Cart with ${cartItemCount} items`}
            >
              <ShoppingBag size={16} />
              <span>Cart</span>
              {cartItemCount > 0 && (
                <span className="nav-cart-badge">{cartItemCount}</span>
              )}
            </button>

            {/* User Profile Avatar */}
            <button
              type="button"
              className="nav-icon-btn"
              onClick={() => setIsAuthOpen(true)}
              title={user ? user.full_name : 'Sign in / Profile'}
              aria-label="Profile"
              style={{
                backgroundColor: user ? 'var(--color-accent-light)' : '#ffffff',
                color: 'var(--color-forest)'
              }}
            >
              <User size={16} />
            </button>

            {/* Mobile Menu Toggle Button (Fallback for full list) */}
            <button
              type="button"
              className="nav-icon-btn"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              style={{ display: 'none' }}
              id="mobile-menu-trigger"
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X size={16} /> : <Menu size={16} />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown Menu if triggered */}
        {mobileMenuOpen && (
          <div
            style={{
              position: 'absolute',
              top: '4rem',
              left: '1rem',
              right: '1rem',
              background: '#ffffff',
              borderRadius: 'var(--radius-card)',
              border: 'var(--border-card)',
              padding: '1.25rem',
              boxShadow: 'var(--shadow-deep)',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.4rem',
              zIndex: 1001,
            }}
          >
            {navLinks.map((item) => (
              <button
                key={item.id}
                type="button"
                className={`nav-link-item ${activeTab === item.id ? 'active' : ''}`}
                onClick={() => handleNavClick(item.id)}
                style={{ textAlign: 'left', padding: '0.65rem 1rem' }}
              >
                {item.label}
              </button>
            ))}
          </div>
        )}
      </header>

      {/* Screen 14: Mobile Bottom Navigation Bar */}
      <nav className="mobile-bottom-nav" aria-label="Mobile Bottom Navigation">
        <button
          type="button"
          className={`mobile-nav-item ${activeTab === 'home' ? 'active' : ''}`}
          onClick={() => handleNavClick('home')}
        >
          <Home size={18} />
          <span>Home</span>
        </button>

        <button
          type="button"
          className={`mobile-nav-item ${activeTab === 'diagnosis' ? 'active' : ''}`}
          onClick={() => handleNavClick('diagnosis')}
        >
          <ScanLine size={18} />
          <span>Diagnose</span>
        </button>

        <button
          type="button"
          className={`mobile-nav-item ${activeTab === 'marketplace' ? 'active' : ''}`}
          onClick={() => handleNavClick('marketplace')}
        >
          <ShoppingBag size={18} />
          <span>Shop</span>
        </button>

        <button
          type="button"
          className={`mobile-nav-item ${activeTab === 'knowledge' ? 'active' : ''}`}
          onClick={() => handleNavClick('knowledge')}
        >
          <BookOpen size={18} />
          <span>Learn</span>
        </button>

        <button
          type="button"
          className={`mobile-nav-item ${activeTab === 'experts' ? 'active' : ''}`}
          onClick={() => handleNavClick('experts')}
        >
          <Users size={18} />
          <span>Experts</span>
        </button>
      </nav>
    </>
  );
};

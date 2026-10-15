import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { ShoppingCart, Menu, X } from 'lucide-react';

/**
 * Navbar Component:
 * Fixed navigation matching the Forest and Sage specification:
 * - Left: Logo, bold uppercase, hyphen prefix (`-AGRIVISION`).
 * - Center: Frosted glass pill nav, backdrop-filter blur(20px), links uppercase 10px bold.
 * - Right: Cart button with count badge in a white pill.
 * - Mobile: Toggle menu under 768px.
 */
export const Navbar = () => {
  const {
    activeTab,
    setActiveTab,
    cart,
    setIsCartOpen,
  } = useApp();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navLinks = [
    { id: 'home', label: 'Home' },
    { id: 'modules', label: 'Modules' },
    { id: 'diagnosis', label: 'Diagnose' },
    { id: 'insights', label: 'Insights' },
    { id: 'marketplace', label: 'Marketplace' },
    { id: 'knowledge', label: 'Knowledge' },
    { id: 'experts', label: 'Experts' },
    { id: 'about', label: 'About' },
    { id: 'design-system', label: 'Tokens' },
  ];

  const handleNavClick = (id) => {
    setActiveTab(id);
    setMobileMenuOpen(false);
  };

  const cartItemCount = cart?.items?.reduce((sum, item) => sum + (item.quantity || 1), 0) || 0;

  return (
    <header className="navbar-fixed">
      <div className="navbar-inner">
        {/* Left: Brand Logo with Hyphen Prefix */}
        <div className="nav-logo" onClick={() => handleNavClick('home')}>
          <span>-AGRIVISION</span>
        </div>

        {/* Center: Frosted Glass Pill Nav */}
        <nav className="nav-pill-center" aria-label="Primary navigation">
          {navLinks.map((item) => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                className={`nav-link-btn ${isActive ? 'active' : ''}`}
                onClick={() => handleNavClick(item.id)}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* Right: Cart Button in White Pill & Mobile Menu Toggle */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <button
            type="button"
            className="nav-cart-pill"
            onClick={() => setIsCartOpen(true)}
            aria-label={`Shopping Cart with ${cartItemCount} items`}
          >
            <ShoppingCart size={16} />
            <span>Cart</span>
            {cartItemCount > 0 && (
              <span className="cart-count-badge">{cartItemCount}</span>
            )}
          </button>

          {/* Mobile Menu Toggle Button */}
          <button
            type="button"
            className="btn-fs btn-fs-secondary btn-fs-sm"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle mobile menu"
            style={{
              padding: '0.45rem',
              minHeight: '38px',
              width: '38px',
              display: 'none', // Shown on mobile via CSS
            }}
            id="mobile-menu-trigger"
          >
            {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div
          style={{
            position: 'absolute',
            top: '4.5rem',
            left: '1.5rem',
            right: '1.5rem',
            background: 'rgba(254, 250, 224, 0.98)',
            backdropFilter: 'blur(20px)',
            borderRadius: 'var(--radius-card)',
            border: 'var(--border-moss)',
            padding: '1.5rem',
            boxShadow: 'var(--shadow-deep)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.5rem',
            pointerEvents: 'auto',
          }}
        >
          {navLinks.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-link-btn ${activeTab === item.id ? 'active' : ''}`}
              onClick={() => handleNavClick(item.id)}
              style={{ textAlign: 'left', padding: '0.75rem 1rem', fontSize: '11px' }}
            >
              {item.label}
            </button>
          ))}
        </div>
      )}
    </header>
  );
};

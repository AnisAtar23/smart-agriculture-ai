import React from 'react';
import { useApp } from '../context/AppContext';
import { Sprout } from 'lucide-react';

/**
 * Footer Component:
 * Clean, dark forest green footer matching the Agri AI design system
 */
export const Footer = () => {
  const { setActiveTab, setIsCreditsOpen, showTechnicalDetails } = useApp();

  return (
    <footer
      style={{
        backgroundColor: 'var(--color-forest)',
        color: '#ffffff',
        padding: '4rem 1.5rem 3rem',
        marginTop: 'auto',
        position: 'relative',
        zIndex: 10,
        borderTop: '1px solid rgba(255, 255, 255, 0.1)',
      }}
    >
      <div style={{ maxWidth: '1240px', margin: '0 auto' }}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
            gap: '3rem',
            marginBottom: '3rem',
          }}
        >
          {/* Brand Col */}
          <div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.45rem',
                fontSize: '1.4rem',
                fontWeight: 900,
                color: '#ffffff',
                marginBottom: '1rem',
              }}
            >
              <span>- AGRI</span>
              <span style={{ color: 'var(--color-accent-green)' }}>AI</span>
              <Sprout size={20} color="var(--color-accent-green)" />
            </div>

            <p style={{ fontSize: '0.9rem', color: 'rgba(255, 255, 255, 0.85)', lineHeight: 1.6, maxWidth: '360px' }}>
              Helping farmers spot crop problems early, check local weather, and choose safe treatments for healthy crops.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '1.25rem', color: 'var(--color-footer-accent, #86efac)' }}>
              Core Features
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              {[
                { label: 'Disease Check', tab: 'diagnosis' },
                { label: 'Weather & Outbreak Risk', tab: 'risk' },
                { label: 'Safe Crop Advice', tab: 'recommendations' },
                { label: 'Farmer Marketplace', tab: 'marketplace' },
                { label: 'Consult Agricultural Experts', tab: 'experts' },
              ].map((item) => (
                <li key={item.tab}>
                  <button
                    type="button"
                    onClick={() => {
                      setActiveTab(item.tab);
                      window.scrollTo({ top: 0, behavior: 'smooth' });
                    }}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: 'rgba(255, 255, 255, 0.85)',
                      fontSize: '0.875rem',
                      cursor: 'pointer',
                      padding: 0,
                      transition: 'color 0.2s',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.color = '#ffffff')}
                    onMouseLeave={(e) => (e.currentTarget.style.color = 'rgba(255, 255, 255, 0.85)')}
                  >
                    {item.label}
                  </button>
                </li>
              ))}
            </ul>
          </div>

          {/* Academic & Project Details */}
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '1.25rem', color: 'var(--color-footer-accent, #86efac)' }}>
              Information & Credits
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              {[
                { label: 'Knowledge Guide', tab: 'knowledge' },
                { label: 'About Us', tab: 'about' },
                { label: 'Field Insights', tab: 'insights' },
              ].map((item) => (
                <li key={item.tab}>
                  <button
                    type="button"
                    onClick={() => {
                      setActiveTab(item.tab);
                      window.scrollTo({ top: 0, behavior: 'smooth' });
                    }}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: 'rgba(255, 255, 255, 0.85)',
                      fontSize: '0.875rem',
                      cursor: 'pointer',
                      padding: 0,
                      transition: 'color 0.2s',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.color = '#ffffff')}
                    onMouseLeave={(e) => (e.currentTarget.style.color = 'rgba(255, 255, 255, 0.85)')}
                  >
                    {item.label}
                  </button>
                </li>
              ))}

              {/* Credits & Data Sources Modal Trigger */}
              <li>
                <button
                  type="button"
                  onClick={() => setIsCreditsOpen(true)}
                  style={{
                    background: 'none',
                    border: 'none',
                    color: 'var(--color-footer-accent, #86efac)',
                    fontSize: '0.875rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    padding: 0,
                    textDecoration: 'underline',
                    transition: 'color 0.2s',
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.color = '#ffffff')}
                  onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--color-footer-accent, #86efac)')}
                >
                  Credits & Data Sources
                </button>
              </li>

              {/* Technical Inspection View Link (when active) */}
              {showTechnicalDetails && (
                <li>
                  <button
                    type="button"
                    onClick={() => {
                      setActiveTab('technical');
                      window.scrollTo({ top: 0, behavior: 'smooth' });
                    }}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: '#38bdf8',
                      fontSize: '0.875rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      padding: 0,
                      textDecoration: 'underline',
                    }}
                  >
                    System Architecture & Models (Tech Mode)
                  </button>
                </li>
              )}
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div
          style={{
            borderTop: '1px solid rgba(255, 255, 255, 0.1)',
            paddingTop: '2rem',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '1rem',
            fontSize: '0.8rem',
            color: 'rgba(255, 255, 255, 0.6)',
          }}
        >
          <div>© 2026 Agri AI (Tech Coders). Department of Computer Science & Engineering.</div>
          <div>B.Tech Capstone Project · Guided by Prof. Mrs. Amruta A. Chitari</div>
        </div>
      </div>
    </footer>
  );
};

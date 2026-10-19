import React from 'react';
import { useApp } from '../context/AppContext';
import { Sprout } from 'lucide-react';

/**
 * Footer Component:
 * Clean, dark forest green footer matching the Agri AI design system
 */
export const Footer = () => {
  const { setActiveTab } = useApp();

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

            <p style={{ fontSize: '0.9rem', color: 'rgba(255, 255, 255, 0.75)', lineHeight: 1.6, maxWidth: '360px' }}>
              Smart Agriculture AI Assistant. Dual-stage deep learning vision diagnostics, microclimate risk forecasting, and evidence-grounded treatment plans for sustainable, high-yield farming.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '1.25rem', color: 'var(--color-accent-green)' }}>
              Core Modules
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              {[
                { label: 'Disease Detection', tab: 'diagnosis' },
                { label: 'Risk Analysis', tab: 'risk' },
                { label: 'Treatment Guidance', tab: 'recommendations' },
                { label: 'Agri Marketplace', tab: 'marketplace' },
                { label: 'Expert Consultation', tab: 'experts' },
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
                      color: 'rgba(255, 255, 255, 0.8)',
                      fontSize: '0.875rem',
                      cursor: 'pointer',
                      padding: 0,
                      transition: 'color 0.2s',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.color = '#ffffff')}
                    onMouseLeave={(e) => (e.currentTarget.style.color = 'rgba(255, 255, 255, 0.8)')}
                  >
                    {item.label}
                  </button>
                </li>
              ))}
            </ul>
          </div>

          {/* Academic & Project Details */}
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '1.25rem', color: 'var(--color-accent-green)' }}>
              Information
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              {[
                { label: 'Knowledge Hub', tab: 'knowledge' },
                { label: 'About Agri AI', tab: 'about' },
                { label: 'Engineering Architecture', tab: 'modules' },
                { label: 'Regional Field Insights', tab: 'insights' },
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
                      color: 'rgba(255, 255, 255, 0.8)',
                      fontSize: '0.875rem',
                      cursor: 'pointer',
                      padding: 0,
                      transition: 'color 0.2s',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.color = '#ffffff')}
                    onMouseLeave={(e) => (e.currentTarget.style.color = 'rgba(255, 255, 255, 0.8)')}
                  >
                    {item.label}
                  </button>
                </li>
              ))}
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

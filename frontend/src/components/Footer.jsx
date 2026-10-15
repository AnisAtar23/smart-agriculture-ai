import React from 'react';
import { useApp } from '../context/AppContext';

/**
 * Footer Component:
 * Forest (#01472e) background, Sage (#ccd5ae) text, 12-column grid.
 * - Left 6: Large underline-only input labeled "Seasonal alerts - coming soon" (disabled, no fake success).
 * - Right 6: Two link columns, bold 11px uppercase tracked.
 * - Bottom: Copyright and legal links at 30% opacity, plus template credit link.
 */
export const Footer = () => {
  const { setActiveTab } = useApp();

  return (
    <footer
      style={{
        backgroundColor: 'var(--color-forest)',
        color: 'var(--color-sage)',
        padding: 'clamp(4rem, 8vw, 6.5rem) 1.5rem 3rem',
        marginTop: 'auto',
        position: 'relative',
        zIndex: 10,
        borderTop: '1px solid rgba(163, 177, 138, 0.2)',
      }}
    >
      <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
        {/* 12-Column Grid */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(12, 1fr)',
            gap: 'clamp(2rem, 4vw, 4rem)',
            marginBottom: '4.5rem',
          }}
        >
          {/* Left 6 Columns: Seasonal Alerts Disabled Underline Input */}
          <div style={{ gridColumn: 'span 6' }}>
            <div style={{ marginBottom: '1.25rem' }}>
              <span
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: 'clamp(1.75rem, 3.5vw, 2.5rem)',
                  textTransform: 'uppercase',
                  color: 'var(--color-cream)',
                  lineHeight: 1.1,
                  display: 'block',
                }}
              >
                Intelligent Agri-Telemetry
              </span>
              <p
                style={{
                  fontSize: '0.925rem',
                  color: 'rgba(204, 213, 174, 0.8)',
                  marginTop: '0.65rem',
                  maxWidth: '460px',
                  lineHeight: 1.55,
                }}
              >
                Integrating PyTorch CNN diagnostics, NASA POWER weather forecasting, and evidence-grounded treatment plans for precision horticulture.
              </p>
            </div>

            <div style={{ marginTop: '2.5rem', maxWidth: '480px' }}>
              <label
                htmlFor="seasonal-alerts-input"
                className="label-tracked-light"
                style={{ display: 'block', marginBottom: '0.5rem' }}
              >
                Seasonal alerts — Coming soon
              </label>
              <input
                id="seasonal-alerts-input"
                type="text"
                disabled
                placeholder="Notification pipeline under development..."
                className="fs-input-underline"
                aria-disabled="true"
              />
              <span
                style={{
                  display: 'block',
                  fontSize: '0.72rem',
                  color: 'rgba(204, 213, 174, 0.6)',
                  marginTop: '0.5rem',
                }}
              >
                SMS & WhatsApp outbreak alerts will activate following regional weather calibration.
              </span>
            </div>
          </div>

          {/* Right 6 Columns: Two Link Columns (3 + 3) */}
          <div
            style={{
              gridColumn: 'span 6',
              display: 'grid',
              gridTemplateColumns: 'repeat(2, 1fr)',
              gap: '2rem',
            }}
          >
            {/* Column 1: System Modules */}
            <div>
              <span
                style={{
                  fontFamily: 'var(--font-body)',
                  fontSize: '11px',
                  fontWeight: 800,
                  textTransform: 'uppercase',
                  letterSpacing: '0.28em',
                  color: 'var(--color-cream)',
                  display: 'block',
                  marginBottom: '1.5rem',
                }}
              >
                Core Modules
              </span>
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                {[
                  { label: 'CNN Crop Diagnosis', tab: 'diagnosis' },
                  { label: 'NASA POWER Risk Engine', tab: 'risk' },
                  { label: 'Scientific Guidance', tab: 'recommendations' },
                  { label: 'Regional Field Insights', tab: 'insights' },
                  { label: 'Local Agri-Marketplace', tab: 'marketplace' },
                  { label: 'RFQ Orders Timeline', tab: 'orders' },
                  { label: 'Agronomist Consultation', tab: 'experts' },
                ].map((item, idx) => (
                  <li key={idx}>
                    <button
                      type="button"
                      onClick={() => setActiveTab(item.tab)}
                      style={{
                        background: 'none',
                        border: 'none',
                        color: 'var(--color-sage)',
                        fontSize: '0.875rem',
                        cursor: 'pointer',
                        padding: 0,
                        textAlign: 'left',
                        transition: 'color 0.2s ease',
                      }}
                      onMouseEnter={(e) => (e.target.style.color = 'var(--color-cream)')}
                      onMouseLeave={(e) => (e.target.style.color = 'var(--color-sage)')}
                    >
                      {item.label}
                    </button>
                  </li>
                ))}
              </ul>
            </div>

            {/* Column 2: Academic & Institutional */}
            <div>
              <span
                style={{
                  fontFamily: 'var(--font-body)',
                  fontSize: '11px',
                  fontWeight: 800,
                  textTransform: 'uppercase',
                  letterSpacing: '0.28em',
                  color: 'var(--color-cream)',
                  display: 'block',
                  marginBottom: '1.5rem',
                }}
              >
                Project & Ethics
              </span>
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                {[
                  { label: 'About & Research Team', tab: 'about' },
                  { label: 'Module Architecture', tab: 'modules' },
                  { label: 'Pathology Knowledge Base', tab: 'knowledge' },
                  { label: 'Contact & Verification', tab: 'contact' },
                  { label: 'Design System Tokens', tab: 'design-system' },
                ].map((item, idx) => (
                  <li key={idx}>
                    <button
                      type="button"
                      onClick={() => setActiveTab(item.tab)}
                      style={{
                        background: 'none',
                        border: 'none',
                        color: 'var(--color-sage)',
                        fontSize: '0.875rem',
                        cursor: 'pointer',
                        padding: 0,
                        textAlign: 'left',
                        transition: 'color 0.2s ease',
                      }}
                      onMouseEnter={(e) => (e.target.style.color = 'var(--color-cream)')}
                      onMouseLeave={(e) => (e.target.style.color = 'var(--color-sage)')}
                    >
                      {item.label}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Bottom Bar: Copyright & License Attribution */}
        <div
          style={{
            paddingTop: '2rem',
            borderTop: '1px solid rgba(163, 177, 138, 0.2)',
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem',
            fontSize: '0.8rem',
            color: 'rgba(204, 213, 174, 0.45)',
          }}
        >
          <div>
            © 2026 Smart Agriculture AI Assistant. Department of Computer Science & Engineering.
          </div>

          <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
            <span>Final-Year B.Tech Capstone Project</span>
            <span>•</span>
            <a
              href="https://bootstrapmade.com/"
              target="_blank"
              rel="noreferrer"
              style={{
                color: 'rgba(204, 213, 174, 0.45)',
                textDecoration: 'none',
                transition: 'color 0.2s ease',
              }}
              onMouseEnter={(e) => (e.target.style.color = 'var(--color-cream)')}
              onMouseLeave={(e) => (e.target.style.color = 'rgba(204, 213, 174, 0.45)')}
            >
              Layout inspired by AgriCulture, BootstrapMade
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};

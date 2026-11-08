import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Code2, ChevronDown, ChevronRight } from 'lucide-react';

/**
 * TechDetail Component:
 * Evaluator / Viva inspection container for internal model metrics, calibration statistics,
 * raw document citations, and architectural timings.
 *
 * Renders ONLY when `showTechnicalDetails` is enabled (?tech=1 or VITE_SHOW_TECH_DETAILS=true).
 * Remains 100% invisible to farmers during normal usage.
 */
export const TechDetail = ({
  title = 'Technical details',
  children,
  modelName,
  metrics = [],
  sources = [],
  timing = null,
  style = {},
  defaultOpen = false,
}) => {
  const { showTechnicalDetails } = useApp();
  const [isOpen, setIsOpen] = useState(defaultOpen);

  if (!showTechnicalDetails) {
    return null;
  }

  return (
    <div
      className="tech-detail-card"
      style={{
        marginTop: '0.85rem',
        marginBottom: '0.85rem',
        backgroundColor: '#f8fafc',
        border: '1px solid #cbd5e1',
        borderRadius: '12px',
        overflow: 'hidden',
        fontSize: '0.82rem',
        color: '#334155',
        ...style,
      }}
    >
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        style={{
          width: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0.65rem 0.95rem',
          backgroundColor: '#f1f5f9',
          border: 'none',
          borderBottom: isOpen ? '1px solid #cbd5e1' : 'none',
          cursor: 'pointer',
          color: '#1e293b',
          fontWeight: 700,
          fontSize: '0.8rem',
          textAlign: 'left',
          transition: 'background-color 0.2s',
        }}
        onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#e2e8f0')}
        onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#f1f5f9')}
      >
        <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Code2 size={15} color="#0f766e" />
          <span>{title}</span>
          {modelName && (
            <span
              style={{
                fontSize: '0.72rem',
                backgroundColor: '#ccfbf1',
                color: '#0f766e',
                padding: '2px 8px',
                borderRadius: '999px',
                fontWeight: 600,
                fontFamily: 'monospace',
              }}
            >
              {modelName}
            </span>
          )}
        </span>
        {isOpen ? <ChevronDown size={15} color="#64748b" /> : <ChevronRight size={15} color="#64748b" />}
      </button>

      {isOpen && (
        <div style={{ padding: '0.85rem 1rem', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
          {children}

          {metrics && metrics.length > 0 && (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
                gap: '0.5rem',
                marginTop: '0.25rem',
              }}
            >
              {metrics.map((m, idx) => (
                <div
                  key={idx}
                  style={{
                    backgroundColor: '#ffffff',
                    padding: '0.45rem 0.65rem',
                    borderRadius: '8px',
                    border: '1px solid #e2e8f0',
                  }}
                >
                  <div style={{ fontSize: '0.7rem', color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    {m.label}
                  </div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 800, color: '#0f172a', fontFamily: 'monospace' }}>
                    {m.value}
                  </div>
                </div>
              ))}
            </div>
          )}

          {sources && sources.length > 0 && (
            <div style={{ fontSize: '0.75rem', color: '#475569', marginTop: '0.25rem' }}>
              <span style={{ fontWeight: 700, color: '#1e293b' }}>Verified Sources: </span>
              {sources.join(' · ')}
            </div>
          )}

          {timing && (
            <div style={{ fontSize: '0.72rem', color: '#64748b', fontFamily: 'monospace' }}>
              Latency: {timing}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

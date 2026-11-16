import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { ShieldCheck, HelpCircle, CheckCircle, Clock } from 'lucide-react';

export const SafetyPromiseSection = () => {
  const { language = 'English' } = useApp();
  const t = homeTranslations[language]?.safetyPromise || homeTranslations.English.safetyPromise;

  const promises = [
    {
      id: 'honest-certainty',
      title: t.p1Title,
      desc: t.p1Desc,
      icon: <HelpCircle size={26} color="#0284c7" aria-hidden="true" />,
      accentBg: '#e0f2fe',
      borderAccent: '#bae6fd',
      enforcedBy: 'Enforced by two-stage confidence threshold (< 70% prompts expert)',
    },
    {
      id: 'approved-guidance',
      title: t.p2Title,
      desc: t.p2Desc,
      icon: <ShieldCheck size={26} color="#15803d" aria-hidden="true" />,
      accentBg: '#dcfce7',
      borderAccent: '#bbf7d0',
      enforcedBy: 'Enforced by government approved list validation filter',
    },
    {
      id: 'waiting-periods',
      title: t.p3Title,
      desc: t.p3Desc,
      icon: <Clock size={26} color="#7c3aed" aria-hidden="true" />,
      accentBg: '#ede9fe',
      borderAccent: '#ddd6fe',
      enforcedBy: 'Enforced by pre-harvest interval (PHI) display on every chemical plan',
    },
  ];

  return (
    <section
      aria-labelledby="home-safety-title"
      style={{
        padding: '3.5rem 1rem',
        backgroundColor: '#fbfcf9',
        borderTop: '1px solid #e5e7eb',
        borderBottom: '1px solid #e5e7eb',
      }}
    >
      <div style={{ maxWidth: '1240px', margin: '0 auto' }}>
        <Reveal direction="up" distance={20}>
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.4rem',
                padding: '0.3rem 0.85rem',
                borderRadius: '999px',
                backgroundColor: '#dcfce7',
                color: '#15803d',
                fontSize: '0.8rem',
                fontWeight: 700,
                marginBottom: '0.75rem',
              }}
            >
              <CheckCircle size={14} />
              <span>Verified System Rules</span>
            </div>
            <h2
              id="home-safety-title"
              style={{
                fontSize: 'clamp(1.5rem, 3.5vw, 2.2rem)',
                fontWeight: 800,
                color: 'var(--color-primary-dark, #1b4332)',
                marginBottom: '0.5rem',
              }}
            >
              {t.title}
            </h2>
            <p
              style={{
                fontSize: '1rem',
                color: 'var(--text-secondary, #4b5563)',
                maxWidth: '640px',
                margin: '0 auto',
                lineHeight: 1.5,
              }}
            >
              {t.sub}
            </p>
          </div>
        </Reveal>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {promises.map((p, idx) => (
            <Reveal key={p.id} direction="up" delay={idx * 0.08} distance={20}>
              <div
                className="agri-card"
                style={{
                  height: '100%',
                  padding: '1.75rem 1.5rem',
                  backgroundColor: '#ffffff',
                  borderRadius: '18px',
                  border: `1.5px solid ${p.borderAccent}`,
                  boxShadow: '0 4px 18px rgba(0,0,0,0.03)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                }}
              >
                <div>
                  <div
                    style={{
                      width: '48px',
                      height: '48px',
                      borderRadius: '14px',
                      backgroundColor: p.accentBg,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      marginBottom: '1rem',
                    }}
                  >
                    {p.icon}
                  </div>

                  <h3
                    style={{
                      fontSize: '1.15rem',
                      fontWeight: 700,
                      color: 'var(--color-primary-dark, #1b4332)',
                      marginBottom: '0.5rem',
                    }}
                  >
                    {p.title}
                  </h3>
                  <p
                    style={{
                      fontSize: '0.9rem',
                      color: 'var(--text-secondary, #4b5563)',
                      lineHeight: 1.55,
                      marginBottom: '1.25rem',
                    }}
                  >
                    {p.desc}
                  </p>
                </div>

                <div
                  style={{
                    padding: '0.55rem 0.85rem',
                    borderRadius: '10px',
                    backgroundColor: '#f9fafb',
                    border: '1px solid #f3f4f6',
                    fontSize: '0.74rem',
                    color: 'var(--text-muted, #6b7280)',
                    fontStyle: 'italic',
                  }}
                >
                  {p.enforcedBy}
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
};

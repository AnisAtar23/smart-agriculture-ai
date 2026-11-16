import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { Leaf, ShieldCheck, FlaskConical, Sparkles, AlertTriangle } from 'lucide-react';

export const ChooseYourWaySection = () => {
  const { language = 'English', setActiveTab } = useApp();
  const t = homeTranslations[language]?.chooseWay || homeTranslations.English.chooseWay;

  const pathways = [
    {
      id: 'organic',
      title: t.organicTitle,
      desc: t.organicDesc,
      icon: <Leaf size={24} color="#15803d" aria-hidden="true" />,
      accentBg: '#dcfce7',
      borderAccent: '#bbf7d0',
      badge: 'Zero Chemical Residue',
    },
    {
      id: 'biological',
      title: t.bioTitle,
      desc: t.bioDesc,
      icon: <Sparkles size={24} color="#0d9488" aria-hidden="true" />,
      accentBg: '#ccfbf1',
      borderAccent: '#99f6e4',
      badge: 'Beneficial Microbes',
    },
    {
      id: 'chemical',
      title: t.chemTitle,
      desc: t.chemDesc,
      icon: <FlaskConical size={24} color="#b45309" aria-hidden="true" />,
      accentBg: '#fef3c7',
      borderAccent: '#fde68a',
      badge: 'Official Approved List Only',
    },
    {
      id: 'mixed',
      title: t.mixedTitle,
      desc: t.mixedDesc,
      icon: <ShieldCheck size={24} color="#2563eb" aria-hidden="true" />,
      accentBg: '#dbeafe',
      borderAccent: '#bfdbfe',
      badge: 'Long-term Field Balance',
    },
  ];

  return (
    <section
      aria-labelledby="home-choose-way-title"
      style={{
        padding: '3.5rem 1rem',
        maxWidth: '1240px',
        margin: '0 auto',
      }}
    >
      <Reveal direction="up" distance={20}>
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <h2
            id="home-choose-way-title"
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
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '1.25rem',
          marginBottom: '2rem',
        }}
      >
        {pathways.map((p, idx) => (
          <Reveal key={p.id} direction="up" delay={idx * 0.08} distance={20}>
            <div
              className="agri-card"
              style={{
                height: '100%',
                padding: '1.5rem',
                backgroundColor: '#ffffff',
                borderRadius: '18px',
                border: `1.5px solid ${p.borderAccent}`,
                boxShadow: '0 2px 12px rgba(0,0,0,0.03)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
                  <div
                    style={{
                      width: '44px',
                      height: '44px',
                      borderRadius: '12px',
                      backgroundColor: p.accentBg,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {p.icon}
                  </div>
                  <span
                    style={{
                      fontSize: '0.72rem',
                      fontWeight: 700,
                      color: 'var(--text-muted, #6b7280)',
                      backgroundColor: '#f3f4f6',
                      padding: '0.2rem 0.55rem',
                      borderRadius: '999px',
                    }}
                  >
                    {p.badge}
                  </span>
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
                    fontSize: '0.88rem',
                    color: 'var(--text-secondary, #4b5563)',
                    lineHeight: 1.55,
                    margin: 0,
                  }}
                >
                  {p.desc}
                </p>
              </div>
            </div>
          </Reveal>
        ))}
      </div>

      <Reveal direction="up" delay={0.3} distance={15}>
        <div
          role="note"
          style={{
            maxWidth: '780px',
            margin: '0 auto',
            padding: '1rem 1.25rem',
            borderRadius: '14px',
            backgroundColor: '#fffbeb',
            border: '1px solid #fef3c7',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '0.75rem',
          }}
        >
          <AlertTriangle size={20} color="#d97706" style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
          <p style={{ margin: 0, fontSize: '0.88rem', color: '#92400e', lineHeight: 1.5, fontWeight: 500 }}>
            {t.safetyNote}
          </p>
        </div>
      </Reveal>
    </section>
  );
};

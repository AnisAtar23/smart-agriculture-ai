import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { Calendar, BookOpen, CheckCircle, Wheat, Sprout } from 'lucide-react';

export const SeasonalTipsSection = () => {
  const { language = 'English' } = useApp();
  const t = homeTranslations[language]?.seasonalTips || homeTranslations.English.seasonalTips;

  const tips = [
    {
      id: 'wheat-sowing',
      title: t.tip1Title,
      desc: t.tip1Desc,
      timing: 'Nov 1 - Nov 15',
      icon: <Wheat size={22} color="#b45309" aria-hidden="true" />,
      accentBg: '#fef3c7',
      borderAccent: '#fde68a',
    },
    {
      id: 'chickpea-care',
      title: t.tip2Title,
      desc: t.tip2Desc,
      timing: 'Nov - Dec',
      icon: <Sprout size={22} color="#15803d" aria-hidden="true" />,
      accentBg: '#dcfce7',
      borderAccent: '#bbf7d0',
    },
    {
      id: 'onion-transplant',
      title: t.tip3Title,
      desc: t.tip3Desc,
      timing: 'Dec - Jan',
      icon: <Calendar size={22} color="#0284c7" aria-hidden="true" />,
      accentBg: '#e0f2fe',
      borderAccent: '#bae6fd',
    },
  ];

  return (
    <section
      aria-labelledby="home-seasonal-title"
      style={{
        padding: '3.5rem 1rem',
        backgroundColor: '#f8faf7',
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
                backgroundColor: '#ecfdf5',
                color: '#065f46',
                fontSize: '0.8rem',
                fontWeight: 700,
                marginBottom: '0.75rem',
              }}
            >
              <Calendar size={14} />
              <span>Current Rabi Season Advisory</span>
            </div>
            <h2
              id="home-seasonal-title"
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
                margin: '0 auto 0.75rem auto',
                lineHeight: 1.5,
              }}
            >
              {t.sub}
            </p>
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.4rem',
                fontSize: '0.82rem',
                color: 'var(--text-muted, #6b7280)',
              }}
            >
              <BookOpen size={14} />
              <span>{t.source}</span>
            </div>
          </div>
        </Reveal>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {tips.map((tip, idx) => (
            <Reveal key={tip.id} direction="up" delay={idx * 0.08} distance={20}>
              <div
                className="agri-card"
                style={{
                  height: '100%',
                  padding: '1.5rem',
                  backgroundColor: '#ffffff',
                  borderRadius: '18px',
                  border: `1.5px solid ${tip.borderAccent}`,
                  boxShadow: '0 4px 14px rgba(0,0,0,0.03)',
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
                        backgroundColor: tip.accentBg,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                      }}
                    >
                      {tip.icon}
                    </div>
                    <span
                      style={{
                        fontSize: '0.74rem',
                        fontWeight: 700,
                        padding: '0.2rem 0.55rem',
                        borderRadius: '6px',
                        backgroundColor: '#f3f4f6',
                        color: '#4b5563',
                      }}
                    >
                      {tip.timing}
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
                    {tip.title}
                  </h3>
                  <p
                    style={{
                      fontSize: '0.9rem',
                      color: 'var(--text-secondary, #4b5563)',
                      lineHeight: 1.55,
                      margin: 0,
                    }}
                  >
                    {tip.desc}
                  </p>
                </div>

                <div
                  style={{
                    marginTop: '1.25rem',
                    paddingTop: '0.75rem',
                    borderTop: '1px solid #f3f4f6',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.4rem',
                    fontSize: '0.76rem',
                    color: '#15803d',
                    fontWeight: 600,
                  }}
                >
                  <CheckCircle size={13} />
                  <span>University Recommended Package of Practices</span>
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
};

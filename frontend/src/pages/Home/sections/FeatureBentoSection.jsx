import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import {
  Camera,
  CloudSun,
  ShieldAlert,
  TrendingUp,
  UserCheck,
  MessageSquare,
  ArrowRight,
} from 'lucide-react';

export const FeatureBentoSection = () => {
  const { language = 'English', setActiveTab } = useApp();
  const t = homeTranslations[language]?.bento || homeTranslations.English.bento;

  const tiles = [
    {
      id: 'photo-check',
      title: t.tile1Title,
      desc: t.tile1Desc,
      icon: <Camera size={26} color="var(--color-primary-dark, #1b4332)" aria-hidden="true" />,
      accentBg: '#e8f5e9',
      borderAccent: '#c8e6c9',
      span: 'span 2',
      badge: 'Visual AI',
      targetTab: 'diagnosis',
      preview: (
        <div style={{ marginTop: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.6rem', padding: '0.55rem 0.85rem', backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #d1e7dd', fontSize: '0.8rem', color: '#1b4332' }}>
          <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#2d6a4f' }}></span>
          <span>Leaf spot & blight analysis</span>
        </div>
      ),
    },
    {
      id: 'weather-advice',
      title: t.tile2Title,
      desc: t.tile2Desc,
      icon: <CloudSun size={26} color="#d97706" aria-hidden="true" />,
      accentBg: '#fef3c7',
      borderAccent: '#fde68a',
      span: 'span 1',
      badge: 'Forecast',
      targetTab: 'risk',
      preview: (
        <div style={{ marginTop: '0.75rem', padding: '0.55rem 0.85rem', backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #fef08a', fontSize: '0.8rem', color: '#92400e' }}>
          Safe spray timing: Wind &lt; 15 km/h
        </div>
      ),
    },
    {
      id: 'mandi-rates',
      title: t.tile4Title,
      desc: t.tile4Desc,
      icon: <TrendingUp size={26} color="#0284c7" aria-hidden="true" />,
      accentBg: '#e0f2fe',
      borderAccent: '#bae6fd',
      span: 'span 1',
      badge: 'Agmarknet',
      targetTab: 'mandi',
      preview: (
        <div style={{ marginTop: '0.75rem', padding: '0.55rem 0.85rem', backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #bae6fd', fontSize: '0.8rem', color: '#0369a1' }}>
          Live APMC wholesale market feeds
        </div>
      ),
    },
    {
      id: 'treatment-choice',
      title: t.tile3Title,
      desc: t.tile3Desc,
      icon: <ShieldAlert size={26} color="#059669" aria-hidden="true" />,
      accentBg: '#d1fae5',
      borderAccent: '#a7f3d0',
      span: 'span 2',
      badge: 'Integrated IPM',
      targetTab: 'diagnosis',
      preview: (
        <div style={{ marginTop: '0.75rem', display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          <span style={{ fontSize: '0.74rem', padding: '0.2rem 0.55rem', borderRadius: '999px', backgroundColor: '#ffffff', border: '1px solid #a7f3d0', color: '#065f46' }}>Organic</span>
          <span style={{ fontSize: '0.74rem', padding: '0.2rem 0.55rem', borderRadius: '999px', backgroundColor: '#ffffff', border: '1px solid #a7f3d0', color: '#065f46' }}>Biological</span>
          <span style={{ fontSize: '0.74rem', padding: '0.2rem 0.55rem', borderRadius: '999px', backgroundColor: '#ffffff', border: '1px solid #a7f3d0', color: '#065f46' }}>Approved Chemical</span>
        </div>
      ),
    },
    {
      id: 'expert-help',
      title: t.tile5Title,
      desc: t.tile5Desc,
      icon: <UserCheck size={26} color="#7c3aed" aria-hidden="true" />,
      accentBg: '#ede9fe',
      borderAccent: '#ddd6fe',
      span: 'span 1',
      badge: 'Agronomists',
      targetTab: 'experts',
      preview: (
        <div style={{ marginTop: '0.75rem', padding: '0.55rem 0.85rem', backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #ddd6fe', fontSize: '0.8rem', color: '#5b21b6' }}>
          Direct guidance from verified officers
        </div>
      ),
    },
    {
      id: 'marathi-voice',
      title: t.tile6Title,
      desc: t.tile6Desc,
      icon: <MessageSquare size={26} color="#b45309" aria-hidden="true" />,
      accentBg: '#ffedd5',
      borderAccent: '#fed7aa',
      span: 'span 2',
      badge: 'Local Speech',
      targetTab: null,
      preview: (
        <div style={{ marginTop: '0.75rem', padding: '0.55rem 0.85rem', backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #fed7aa', fontSize: '0.8rem', color: '#9a3412' }}>
          &quot;माझ्या टोमॅटोच्या पानांवर पिवळे डाग पडले आहेत&quot;
        </div>
      ),
    },
  ];

  return (
    <section
      aria-labelledby="home-bento-title"
      style={{
        padding: '3rem 1rem',
        maxWidth: '1240px',
        margin: '0 auto',
      }}
    >
      <Reveal direction="up" distance={20}>
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <h2
            id="home-bento-title"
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
        className="bento-grid"
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '1.25rem',
        }}
      >
        {tiles.map((tile, idx) => (
          <Reveal key={tile.id} direction="up" delay={idx * 0.06} distance={20}>
            <div
              className="agri-card"
              style={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '1.5rem',
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: `1.5px solid ${tile.borderAccent}`,
                boxShadow: '0 4px 18px rgba(0,0,0,0.03)',
                transition: 'transform 0.2s ease, box-shadow 0.2s ease',
                cursor: tile.targetTab ? 'pointer' : 'default',
              }}
              onClick={() => {
                if (tile.targetTab && setActiveTab) {
                  setActiveTab(tile.targetTab);
                }
              }}
              role={tile.targetTab ? 'button' : undefined}
              tabIndex={tile.targetTab ? 0 : undefined}
              onKeyDown={(e) => {
                if (tile.targetTab && setActiveTab && (e.key === 'Enter' || e.key === ' ')) {
                  e.preventDefault();
                  setActiveTab(tile.targetTab);
                }
              }}
            >
              <div>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    marginBottom: '1rem',
                  }}
                >
                  <div
                    style={{
                      width: '48px',
                      height: '48px',
                      borderRadius: '14px',
                      backgroundColor: tile.accentBg,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {tile.icon}
                  </div>
                  <span
                    style={{
                      fontSize: '0.72rem',
                      fontWeight: 700,
                      color: 'var(--text-muted, #6b7280)',
                      backgroundColor: '#f3f4f6',
                      padding: '0.2rem 0.55rem',
                      borderRadius: '999px',
                      textTransform: 'uppercase',
                      letterSpacing: '0.04em',
                    }}
                  >
                    {tile.badge}
                  </span>
                </div>

                <h3
                  style={{
                    fontSize: '1.15rem',
                    fontWeight: 700,
                    color: 'var(--color-primary-dark, #1b4332)',
                    marginBottom: '0.45rem',
                    lineHeight: 1.3,
                  }}
                >
                  {tile.title}
                </h3>
                <p
                  style={{
                    fontSize: '0.88rem',
                    color: 'var(--text-secondary, #4b5563)',
                    lineHeight: 1.5,
                    margin: 0,
                  }}
                >
                  {tile.desc}
                </p>

                {tile.preview}
              </div>

              {tile.targetTab && (
                <div
                  style={{
                    marginTop: '1.25rem',
                    paddingTop: '0.75rem',
                    borderTop: '1px solid #f0fdf4',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.4rem',
                    fontSize: '0.82rem',
                    fontWeight: 700,
                    color: 'var(--color-primary, #2d6a4f)',
                  }}
                >
                  <span>Open</span>
                  <ArrowRight size={14} aria-hidden="true" />
                </div>
              )}
            </div>
          </Reveal>
        ))}
      </div>
    </section>
  );
};

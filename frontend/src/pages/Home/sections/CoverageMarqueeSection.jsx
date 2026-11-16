import React, { useEffect, useState } from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { Marquee } from '../../../components/motion/Marquee';
import { ArrowRight, CheckCircle2, Clock } from 'lucide-react';
import axios from 'axios';

const STATIC_FALLBACK_CROPS = [
  { name: 'Tomato', nameMr: 'टोमॅटो', status: 'Supported', diseasesCount: 10, icon: '🍅' },
  { name: 'Potato', nameMr: 'बटाटा', status: 'Supported', diseasesCount: 3, icon: '🥔' },
  { name: 'Pepper', nameMr: 'मिरची / शिमला मिरची', status: 'Supported', diseasesCount: 2, icon: '🌶️' },
  { name: 'Sugarcane', nameMr: 'ऊस', status: 'Early support', diseasesCount: 4, icon: '🎋' },
  { name: 'Cotton', nameMr: 'कापूस', status: 'Early support', diseasesCount: 3, icon: '☁️' },
  { name: 'Soybean', nameMr: 'सोयाबीन', status: 'Early support', diseasesCount: 3, icon: '🌱' },
  { name: 'Rice', nameMr: 'भात / धान', status: 'Early support', diseasesCount: 4, icon: '🌾' },
];

export const CoverageMarqueeSection = () => {
  const { language = 'English', setActiveTab } = useApp();
  const t = homeTranslations[language]?.crops || homeTranslations.English.crops;
  const [crops, setCrops] = useState(STATIC_FALLBACK_CROPS);

  useEffect(() => {
    let mounted = true;
    axios.get('/api/v1/coverage')
      .then(res => {
        if (mounted && res.data && Array.isArray(res.data.crops)) {
          const mapped = res.data.crops.map(c => ({
            name: c.crop_name || c.name,
            nameMr: c.crop_name_mr || c.name,
            status: c.status === 'Full' || c.status === 'Supported' ? 'Supported' : 'Early support',
            diseasesCount: c.disease_count || c.diseases?.length || 3,
            icon: c.crop_name === 'Tomato' ? '🍅' : c.crop_name === 'Potato' ? '🥔' : c.crop_name?.includes('Pepper') ? '🌶️' : '🌿',
          }));
          if (mapped.length > 0) setCrops(mapped);
        }
      })
      .catch(() => {
        // Graceful fallback to verified static data
      });
    return () => { mounted = false; };
  }, []);

  return (
    <section
      aria-labelledby="home-coverage-title"
      style={{
        padding: '3rem 0',
        backgroundColor: '#f8faf7',
        borderTop: '1px solid #e5e7eb',
        borderBottom: '1px solid #e5e7eb',
        overflow: 'hidden',
      }}
    >
      <div style={{ maxWidth: '1240px', margin: '0 auto', padding: '0 1rem', textAlign: 'center', marginBottom: '2rem' }}>
        <Reveal direction="up" distance={20}>
          <h2
            id="home-coverage-title"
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
              maxWidth: '620px',
              margin: '0 auto 1rem auto',
            }}
          >
            {t.sub}
          </p>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.35rem 0.85rem',
              borderRadius: '999px',
              backgroundColor: '#ecfdf5',
              border: '1px solid #a7f3d0',
              fontSize: '0.82rem',
              color: '#065f46',
              fontWeight: 600,
            }}
          >
            <CheckCircle2 size={15} color="#059669" aria-hidden="true" />
            <span>{t.more}</span>
          </div>
        </Reveal>
      </div>

      <Marquee speed={28} pauseOnHover={true}>
        {crops.map((c, i) => (
          <div
            key={`${c.name}-${i}`}
            className="agri-card"
            style={{
              minWidth: '220px',
              margin: '0 0.75rem',
              padding: '1.25rem',
              backgroundColor: '#ffffff',
              borderRadius: '16px',
              border: '1px solid var(--color-card-border, #e5e7eb)',
              boxShadow: '0 2px 10px rgba(0,0,0,0.03)',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              cursor: 'pointer',
            }}
            onClick={() => setActiveTab && setActiveTab('coverage')}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (setActiveTab && (e.key === 'Enter' || e.key === ' ')) {
                e.preventDefault();
                setActiveTab('coverage');
              }
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
              <span style={{ fontSize: '1.8rem' }} role="img" aria-label={c.name}>
                {c.icon}
              </span>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 700,
                  padding: '0.2rem 0.55rem',
                  borderRadius: '999px',
                  backgroundColor: c.status === 'Supported' ? '#dcfce7' : '#fef3c7',
                  color: c.status === 'Supported' ? '#15803d' : '#b45309',
                  border: `1px solid ${c.status === 'Supported' ? '#bbf7d0' : '#fde68a'}`,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.25rem',
                }}
              >
                {c.status === 'Supported' ? <CheckCircle2 size={12} /> : <Clock size={12} />}
                <span>{c.status === 'Supported' ? t.supported : t.early}</span>
              </span>
            </div>

            <div>
              <div style={{ fontSize: '1.05rem', fontWeight: 800, color: 'var(--color-primary-dark, #1b4332)' }}>
                {language === 'Marathi' ? c.nameMr : c.name}
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted, #6b7280)', marginTop: '0.2rem' }}>
                {c.diseasesCount} plant conditions identified
              </div>
            </div>
          </div>
        ))}
      </Marquee>

      <div style={{ textAlign: 'center', marginTop: '1.75rem' }}>
        <button
          type="button"
          onClick={() => setActiveTab && setActiveTab('coverage')}
          className="btn-agri-secondary"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.65rem 1.35rem',
            fontSize: '0.9rem',
            fontWeight: 700,
            borderRadius: '12px',
            backgroundColor: '#ffffff',
            border: '1px solid #d1d5db',
            color: 'var(--color-primary-dark, #1b4332)',
            cursor: 'pointer',
            minHeight: '44px',
          }}
        >
          <span>{t.link}</span>
          <ArrowRight size={16} aria-hidden="true" />
        </button>
      </div>
    </section>
  );
};

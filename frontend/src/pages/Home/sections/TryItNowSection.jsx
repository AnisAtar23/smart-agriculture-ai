import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import samplesData from '../../../data/samples.json';
import { Sparkles, ArrowRight, Camera } from 'lucide-react';

export const TryItNowSection = () => {
  const { language = 'English', setActiveTab, setActiveDiagnosis } = useApp();
  const t = homeTranslations[language]?.tryItNow || homeTranslations.English.tryItNow;

  const handleSelectSample = (sample) => {
    if (setActiveDiagnosis) {
      const sampleObj = {
        crop_name: sample.crop,
        predicted_class: `${sample.crop} ${sample.condition}`,
        pathogen: sample.pathogen,
        confidence: 0.95,
        decision: 'ACCEPT',
        quality_assessment: { is_acceptable: true },
        is_example_sample: true,
        direct_answer: `Identified sample: ${sample.crop} with ${sample.condition} (${sample.pathogen}).`,
        treatment: `Follow recommended IPM protocol for ${sample.condition}. Consult official dosage guidelines.`,
      };
      setActiveDiagnosis(sampleObj);
    }
    if (setActiveTab) {
      setActiveTab('diagnosis');
    }
  };

  return (
    <section
      aria-labelledby="home-try-it-title"
      style={{
        padding: '3.5rem 1rem',
        maxWidth: '1240px',
        margin: '0 auto',
      }}
    >
      <Reveal direction="up" distance={20}>
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.3rem 0.85rem',
              borderRadius: '999px',
              backgroundColor: '#e0f2fe',
              color: '#0284c7',
              fontSize: '0.8rem',
              fontWeight: 700,
              marginBottom: '0.75rem',
            }}
          >
            <Sparkles size={14} />
            <span>Interactive Demo</span>
          </div>
          <h2
            id="home-try-it-title"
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
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1.25rem',
        }}
      >
        {samplesData.map((sample, idx) => {
          const cropDisplay = language === 'Marathi' ? sample.crop_mr : language === 'Hindi' ? sample.crop_hi : sample.crop;
          const conditionDisplay = language === 'Marathi' ? sample.condition_mr : language === 'Hindi' ? sample.condition_hi : sample.condition;

          return (
            <Reveal key={sample.id} direction="up" delay={idx * 0.07} distance={20}>
              <div
                className="agri-card"
                onClick={() => handleSelectSample(sample)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    handleSelectSample(sample);
                  }
                }}
                style={{
                  height: '100%',
                  padding: '1rem',
                  backgroundColor: '#ffffff',
                  borderRadius: '18px',
                  border: '1px solid var(--color-card-border, #e5e7eb)',
                  boxShadow: '0 4px 14px rgba(0,0,0,0.03)',
                  cursor: 'pointer',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  transition: 'transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease',
                }}
              >
                <div>
                  <div
                    style={{
                      width: '100%',
                      height: '140px',
                      borderRadius: '12px',
                      overflow: 'hidden',
                      position: 'relative',
                      backgroundColor: '#f3f4f6',
                      marginBottom: '0.85rem',
                    }}
                  >
                    <img
                      src={sample.file}
                      alt={`${sample.crop} ${sample.condition}`}
                      loading="lazy"
                      style={{
                        width: '100%',
                        height: '100%',
                        objectFit: 'cover',
                      }}
                    />
                    <span
                      style={{
                        position: 'absolute',
                        top: '8px',
                        left: '8px',
                        padding: '0.2rem 0.5rem',
                        borderRadius: '6px',
                        backgroundColor: 'rgba(27, 67, 50, 0.85)',
                        color: '#ffffff',
                        fontSize: '0.7rem',
                        fontWeight: 700,
                        backdropFilter: 'blur(4px)',
                      }}
                    >
                      Field Leaf
                    </span>
                  </div>

                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted, #6b7280)', fontWeight: 600 }}>
                    {cropDisplay}
                  </div>
                  <div
                    style={{
                      fontSize: '1rem',
                      fontWeight: 800,
                      color: 'var(--color-primary-dark, #1b4332)',
                      marginTop: '0.2rem',
                      lineHeight: 1.3,
                    }}
                  >
                    {conditionDisplay}
                  </div>
                  <div
                    style={{
                      fontSize: '0.74rem',
                      color: 'var(--text-muted, #9ca3af)',
                      fontStyle: 'italic',
                      marginTop: '0.25rem',
                    }}
                  >
                    {sample.pathogen}
                  </div>
                </div>

                <div
                  style={{
                    marginTop: '1rem',
                    paddingTop: '0.75rem',
                    borderTop: '1px solid #f3f4f6',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontSize: '0.8rem',
                    fontWeight: 700,
                    color: 'var(--color-primary, #2d6a4f)',
                  }}
                >
                  <span>{t.clickPrompt || 'Try leaf check'}</span>
                  <ArrowRight size={14} aria-hidden="true" />
                </div>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
};

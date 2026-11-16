import React from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { Camera, Mic, ShieldCheck, Sparkles } from 'lucide-react';

export const FinalCtaSection = () => {
  const { language = 'English', setActiveTab, setIsChatbotOpen } = useApp();
  const t = homeTranslations[language]?.cta || homeTranslations.English.cta;

  return (
    <section
      aria-labelledby="home-final-cta-title"
      style={{
        padding: '3rem 1rem 4.5rem 1rem',
        maxWidth: '1040px',
        margin: '0 auto',
      }}
    >
      <Reveal direction="up" distance={20}>
        <div
          style={{
            padding: ' clamp(2rem, 5vw, 3.5rem) clamp(1.5rem, 4vw, 3rem)',
            borderRadius: '28px',
            background: 'linear-gradient(135deg, #1b4332 0%, #2d6a4f 60%, #40916c 100%)',
            color: '#ffffff',
            textAlign: 'center',
            boxShadow: '0 12px 36px rgba(27, 67, 50, 0.25)',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          {/* Subtle background glow */}
          <div
            style={{
              position: 'absolute',
              top: '-40%',
              right: '-20%',
              width: '400px',
              height: '400px',
              borderRadius: '50%',
              background: 'radial-gradient(circle, rgba(149, 213, 178, 0.2) 0%, transparent 70%)',
              pointerEvents: 'none',
            }}
          />

          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.35rem 0.95rem',
              borderRadius: '999px',
              backgroundColor: 'rgba(255, 255, 255, 0.15)',
              color: '#d8f3dc',
              fontSize: '0.82rem',
              fontWeight: 700,
              marginBottom: '1.25rem',
              backdropFilter: 'blur(6px)',
            }}
          >
            <Sparkles size={14} />
            <span>Free For Every Farmer</span>
          </div>

          <h2
            id="home-final-cta-title"
            style={{
              fontSize: 'clamp(1.75rem, 4vw, 2.6rem)',
              fontWeight: 800,
              color: '#ffffff',
              marginBottom: '0.85rem',
              lineHeight: 1.25,
            }}
          >
            {t.title}
          </h2>
          <p
            style={{
              fontSize: 'clamp(0.95rem, 2vw, 1.15rem)',
              color: '#d8f3dc',
              maxWidth: '620px',
              margin: '0 auto 2rem auto',
              lineHeight: 1.6,
            }}
          >
            {t.sub}
          </p>

          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '1rem',
            }}
          >
            <button
              type="button"
              onClick={() => setActiveTab && setActiveTab('diagnosis')}
              className="btn-agri-primary"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.6rem',
                padding: '0.95rem 1.85rem',
                fontSize: '1rem',
                fontWeight: 800,
                borderRadius: '16px',
                backgroundColor: '#ffffff',
                color: '#1b4332',
                border: 'none',
                cursor: 'pointer',
                minHeight: '48px',
                boxShadow: '0 4px 14px rgba(0,0,0,0.15)',
                transition: 'transform 0.15s ease',
              }}
            >
              <Camera size={20} aria-hidden="true" />
              <span>{t.btn}</span>
            </button>

            <button
              type="button"
              onClick={() => setIsChatbotOpen && setIsChatbotOpen(true)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.6rem',
                padding: '0.95rem 1.65rem',
                fontSize: '1rem',
                fontWeight: 700,
                borderRadius: '16px',
                backgroundColor: 'rgba(255, 255, 255, 0.12)',
                color: '#ffffff',
                border: '1.5px solid rgba(255, 255, 255, 0.3)',
                cursor: 'pointer',
                minHeight: '48px',
                backdropFilter: 'blur(6px)',
                transition: 'background-color 0.15s ease',
              }}
            >
              <Mic size={20} aria-hidden="true" />
              <span>Talk to Kisan AI</span>
            </button>
          </div>

          <div
            style={{
              marginTop: '2rem',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.8rem',
              color: '#b7e4c7',
            }}
          >
            <ShieldCheck size={16} />
            <span>Government pesticide recommendations &amp; harvest waiting periods strictly verified</span>
          </div>
        </div>
      </Reveal>
    </section>
  );
};

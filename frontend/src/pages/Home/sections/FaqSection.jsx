import React, { useState } from 'react';
import { useApp } from '../../../context/AppContext';
import { homeTranslations } from '../i18n/translations';
import { Reveal } from '../../../components/motion/Reveal';
import { ChevronDown, HelpCircle } from 'lucide-react';

export const FaqSection = () => {
  const { language = 'English' } = useApp();
  const t = homeTranslations[language]?.faq || homeTranslations.English.faq;

  const [openIndex, setOpenIndex] = useState(0);

  const faqs = [
    { q: t.q1, a: t.a1 },
    { q: t.q2, a: t.a2 },
    { q: t.q3, a: t.a3 },
    { q: t.q4, a: t.a4 },
    { q: t.q5, a: t.a5 },
    { q: t.q6, a: t.a6 },
    { q: t.q7, a: t.a7 },
    { q: t.q8, a: t.a8 },
  ];

  const toggleFaq = (index) => {
    setOpenIndex(prev => (prev === index ? -1 : index));
  };

  return (
    <section
      aria-labelledby="home-faq-title"
      style={{
        padding: '3.5rem 1rem',
        maxWidth: '880px',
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
              backgroundColor: '#f3f4f6',
              color: '#4b5563',
              fontSize: '0.8rem',
              fontWeight: 700,
              marginBottom: '0.75rem',
            }}
          >
            <HelpCircle size={14} />
            <span>Common Questions</span>
          </div>
          <h2
            id="home-faq-title"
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
              maxWidth: '600px',
              margin: '0 auto',
              lineHeight: 1.5,
            }}
          >
            {t.sub}
          </p>
        </div>
      </Reveal>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
        {faqs.map((faq, index) => {
          const isOpen = openIndex === index;
          return (
            <Reveal key={index} direction="up" delay={index * 0.04} distance={15}>
              <div
                style={{
                  backgroundColor: '#ffffff',
                  borderRadius: '16px',
                  border: `1.5px solid ${isOpen ? 'var(--color-primary, #2d6a4f)' : 'var(--color-card-border, #e5e7eb)'}`,
                  boxShadow: isOpen ? '0 6px 20px rgba(0,0,0,0.04)' : '0 1px 4px rgba(0,0,0,0.02)',
                  overflow: 'hidden',
                  transition: 'border-color 0.2s ease, box-shadow 0.2s ease',
                }}
              >
                <button
                  type="button"
                  id={`faq-btn-${index}`}
                  aria-expanded={isOpen}
                  aria-controls={`faq-panel-${index}`}
                  onClick={() => toggleFaq(index)}
                  style={{
                    width: '100%',
                    padding: '1.15rem 1.25rem',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: '1rem',
                    backgroundColor: 'transparent',
                    border: 'none',
                    textAlign: 'left',
                    cursor: 'pointer',
                    minHeight: '48px',
                  }}
                >
                  <span
                    style={{
                      fontSize: '1rem',
                      fontWeight: 700,
                      color: isOpen ? 'var(--color-primary, #2d6a4f)' : 'var(--color-primary-dark, #1b4332)',
                      lineHeight: 1.4,
                    }}
                  >
                    {faq.q}
                  </span>
                  <div
                    style={{
                      transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                      transition: 'transform 0.25s ease',
                      flexShrink: 0,
                      color: isOpen ? 'var(--color-primary, #2d6a4f)' : '#9ca3af',
                    }}
                  >
                    <ChevronDown size={20} />
                  </div>
                </button>

                {isOpen && (
                  <div
                    id={`faq-panel-${index}`}
                    role="region"
                    aria-labelledby={`faq-btn-${index}`}
                    style={{
                      padding: '0 1.25rem 1.25rem 1.25rem',
                      fontSize: '0.92rem',
                      color: 'var(--text-secondary, #4b5563)',
                      lineHeight: 1.6,
                      borderTop: '1px solid #f3f4f6',
                      paddingTop: '0.85rem',
                    }}
                  >
                    {faq.a}
                  </div>
                )}
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
};

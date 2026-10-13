import React from 'react';
import { useApp } from '../context/AppContext';
import { SectionBlock } from '../components/SectionBlock';
import { ModuleGrid } from '../components/ModuleGrid';
import { FeatureBand } from '../components/FeatureBand';
import { PhotoCarousel } from '../components/PhotoCarousel';
import { PostCard } from '../components/PostCard';
import { FloatingImage } from '../components/FloatingImage';
import { Reveal } from '../components/Reveal';
import { Compass, Sparkles, ArrowRight, ShieldCheck, Activity } from 'lucide-react';

/**
 * Home Page (/)
 * - Full viewport Sage (#ccd5ae) hero with huge Anton word "AGRI" revealed letter-by-letter (0.05s stagger)
 * - Subtitle: "Smart Agriculture AI Assistant"
 * - 2-3 floating rounded photos (3rem corners, @keyframes float, scroll parallax)
 * - Bottom two-column text and tracked labels (Diagnose, Predict, Guide, Shop, Consult)
 * - Olive section (5rem top corners): "MODULES" at 15vw with circular "Start diagnosis" CTA and ModuleGrid (01-05)
 * - FeatureBand: "Why verified guidance" (evidence-ranked recommendations, weather risk, expert fallback)
 * - PhotoCarousel: "Crops we cover"
 * - 3 PostCards from Knowledge Hub
 */
export const HomePage = () => {
  const { setActiveTab } = useApp();

  const heroLetters = ['A', 'G', 'R', 'I'];
  const disciplineLabels = [
    { label: 'DIAGNOSE', tab: 'diagnosis' },
    { label: 'PREDICT', tab: 'risk' },
    { label: 'GUIDE', tab: 'recommendations' },
    { label: 'SHOP', tab: 'marketplace' },
    { label: 'CONSULT', tab: 'experts' },
  ];

  return (
    <div style={{ width: '100%' }}>
      {/* 1. Sage Hero Section (Full Viewport) */}
      <section
        style={{
          minHeight: '100vh',
          backgroundColor: 'var(--color-sage)',
          position: 'relative',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          padding: 'clamp(7rem, 12vw, 9rem) 1.5rem 3.5rem',
          overflow: 'hidden',
        }}
      >
        <div style={{ maxWidth: '1280px', margin: '0 auto', width: '100%', position: 'relative' }}>
          {/* Subtitle & Badge */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem', marginBottom: '1.25rem' }}>
            <span
              style={{
                backgroundColor: 'var(--color-forest)',
                color: 'var(--color-cream)',
                fontSize: '0.72rem',
                fontWeight: 800,
                letterSpacing: '0.2em',
                textTransform: 'uppercase',
                padding: '0.35rem 0.85rem',
                borderRadius: 'var(--radius-pill)',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.4rem',
              }}
            >
              <Sparkles size={12} />
              <span>B.Tech CSE Capstone</span>
            </span>
            <span className="label-tracked" style={{ color: 'var(--color-forest)' }}>
              RESEARCH PROTOCOL V1.0
            </span>
          </div>

          <div
            style={{
              fontSize: 'clamp(1rem, 2.2vw, 1.5rem)',
              fontFamily: 'var(--font-body)',
              fontWeight: 700,
              color: 'var(--color-forest)',
              letterSpacing: '0.05em',
              textTransform: 'uppercase',
              marginBottom: '1rem',
            }}
          >
            Smart Agriculture AI Assistant
          </div>

          {/* Huge Anton Word "AGRI" (23vw) Staggered Letter by Letter (0.05s) */}
          <div
            style={{
              display: 'flex',
              overflow: 'hidden',
              lineHeight: 0.75,
              userSelect: 'none',
              marginBottom: 'clamp(2rem, 5vw, 4rem)',
            }}
            aria-label="AGRI"
          >
            {heroLetters.map((char, index) => (
              <span
                key={index}
                className="reveal-init reveal-visible"
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: 'var(--font-hero)',
                  lineHeight: 0.75,
                  letterSpacing: '-0.05em',
                  color: 'var(--color-forest)',
                  display: 'inline-block',
                  animation: `revealUp 1.2s var(--ease-primary) ${index * 0.05}s both`,
                }}
              >
                {char}
              </span>
            ))}
          </div>

          {/* Floating Images (2-3 floating rounded photos, 3rem corners, @keyframes float) */}
          <div
            style={{
              position: 'absolute',
              top: '10%',
              right: '2%',
              display: 'flex',
              gap: '1.5rem',
              pointerEvents: 'none',
              zIndex: 2,
            }}
            className="hero-floating-container"
          >
            <FloatingImage
              src="https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=500&q=80"
              alt="Tomato foliar specimen"
              width="clamp(160px, 18vw, 240px)"
              height="clamp(160px, 18vw, 240px)"
              style={{ display: 'block' }}
            />
            <FloatingImage
              src="https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=500&q=80"
              alt="Potato tuber inspection"
              width="clamp(140px, 15vw, 210px)"
              height="clamp(140px, 15vw, 210px)"
              delayed
              style={{ marginTop: '3.5rem', display: 'block' }}
            />
          </div>

          {/* Bottom Two-Column Text & Tracked Labels */}
          <div
            className="grid-cols-2"
            style={{
              alignItems: 'flex-end',
              borderTop: '2px solid rgba(1, 71, 46, 0.25)',
              paddingTop: '2.5rem',
              marginTop: 'clamp(2rem, 4vw, 3.5rem)',
              position: 'relative',
              zIndex: 3,
            }}
          >
            <div>
              <p
                style={{
                  fontSize: 'clamp(1rem, 1.35vw, 1.2rem)',
                  lineHeight: 1.6,
                  color: 'var(--color-forest)',
                  maxWidth: '540px',
                  fontWeight: 500,
                }}
              >
                An end-to-end agronomic intelligence system integrating PyTorch CNN disease classification, NASA POWER climatological risk analysis, and scientifically ranked CIBRC treatments.
              </p>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: '1rem' }}>
              <span className="label-tracked" style={{ color: 'var(--color-forest)', opacity: 0.75 }}>
                System Capabilities:
              </span>
              <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
                {disciplineLabels.map((disc, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => setActiveTab(disc.tab)}
                    style={{
                      background: 'rgba(255, 255, 255, 0.65)',
                      border: '1px solid rgba(1, 71, 46, 0.35)',
                      borderRadius: 'var(--radius-pill)',
                      padding: '0.45rem 1rem',
                      fontFamily: 'var(--font-body)',
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      letterSpacing: '0.2em',
                      color: 'var(--color-forest)',
                      cursor: 'pointer',
                      transition: 'all 0.2s ease',
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.backgroundColor = 'var(--color-forest)';
                      e.currentTarget.style.color = 'var(--color-cream)';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.65)';
                      e.currentTarget.style.color = 'var(--color-forest)';
                    }}
                  >
                    {disc.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Olive Section (5rem Top Corners): "MODULES" at 15vw + Circular CTA + ModuleGrid */}
      <section
        className="section-block section-olive"
        style={{
          borderTopLeftRadius: '5rem',
          borderTopRightRadius: '5rem',
          padding: 'clamp(4rem, 8vw, 8rem) 1.5rem',
          position: 'relative',
        }}
      >
        <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
          {/* Section Header: Title at 15vw with Circular CTA */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '2rem',
              marginBottom: '3.5rem',
            }}
          >
            <div>
              <span className="label-tracked" style={{ display: 'block', marginBottom: '0.5rem' }}>
                Operational Architecture
              </span>
              <h2
                className="text-section-title"
                style={{
                  lineHeight: 0.85,
                  margin: 0,
                }}
              >
                MODULES
              </h2>
            </div>

            {/* Circular "Start Diagnosis" CTA Button */}
            <button
              type="button"
              className="btn-circle-cta"
              onClick={() => setActiveTab('diagnosis')}
              aria-label="Start Crop Diagnosis"
            >
              <Compass size={24} style={{ marginBottom: '0.35rem' }} />
              <span>Start</span>
              <span style={{ fontSize: '0.62rem', opacity: 0.85 }}>Diagnosis</span>
            </button>
          </div>

          {/* ModuleGrid (01-05 Numbered Cards) */}
          <ModuleGrid onSelectModule={(route) => setActiveTab(route)} />
        </div>
      </section>

      {/* 3. FeatureBand: "Why verified guidance" */}
      <section style={{ maxWidth: '1280px', margin: 'clamp(4rem, 8vw, 7rem) auto', padding: '0 1.5rem' }}>
        <Reveal>
          <FeatureBand
            title="Why Verified Guidance Matters"
            subtitle="Empirical Agronomy & Clinical Safety"
          />
        </Reveal>
      </section>

      {/* 4. PhotoCarousel: "Crops we cover" */}
      <section style={{ maxWidth: '1280px', margin: 'clamp(4rem, 8vw, 7rem) auto', padding: '0 1.5rem' }}>
        <PhotoCarousel />
      </section>

      {/* 5. Knowledge Hub Previews (3 PostCards) */}
      <section style={{ maxWidth: '1280px', margin: 'clamp(4rem, 8vw, 7rem) auto 6rem', padding: '0 1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', marginBottom: '2.5rem' }}>
          <div>
            <span className="label-tracked" style={{ display: 'block', marginBottom: '0.5rem' }}>
              Scientific Documentation
            </span>
            <h3
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: 'clamp(2rem, 4vw, 3.2rem)',
                textTransform: 'uppercase',
                letterSpacing: '-0.02em',
                lineHeight: 1,
              }}
            >
              Knowledge Hub Guides
            </h3>
          </div>

          <button
            type="button"
            className="btn-fs btn-fs-outline btn-fs-sm"
            onClick={() => setActiveTab('knowledge')}
          >
            <span>View All Guides</span>
            <ArrowRight size={14} />
          </button>
        </div>

        <div className="grid-cols-3">
          <PostCard
            crop="Tomato"
            title="Early Blight Management: Concentric Ring Lesions & CIBRC Spray Schedules"
            evidence="Grade A Field Trial"
            readTime="5 min read"
            onClick={() => setActiveTab('knowledge')}
          />
          <PostCard
            crop="Potato"
            title="Phytophthora infestans Outbreak Forecasting via NASA POWER Humidity Cycles"
            evidence="Grade A Meteorological Study"
            readTime="7 min read"
            onClick={() => setActiveTab('knowledge')}
          />
          <PostCard
            crop="Pepper Bell"
            title="Xanthomonas campestris: Bio-Control using Trichoderma viride Formulations"
            evidence="Grade B Field Validation"
            readTime="4 min read"
            onClick={() => setActiveTab('knowledge')}
          />
        </div>
      </section>
    </div>
  );
};

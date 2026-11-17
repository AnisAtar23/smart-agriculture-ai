import React from 'react';
import { useApp } from '../context/AppContext';
import {
  ArrowRight,
  Sprout,
  Wheat,
  Star,
  ScanLine,
  Activity,
  ShieldCheck,
  ShoppingBag,
  Users,
  Sparkles
} from 'lucide-react';
import heroFarmerImg from '../assets/hero_farmer.jpg';

/**
 * Screen 1: Home Page (/)
 * Matches reference mockup:
 * - 3-line bold condensed hero: SMART AGRICULTURE AI ASSISTANT
 * - Subtitle: "Detect crop diseases. Get expert guidance. Find the right products. Grow smarter."
 * - Buttons: "DIAGNOSE MY CROP ->" & "EXPLORE MARKETPLACE"
 * - Farmer image with floating "Healthy Crops, Better Tomorrow" badge
 * - Translucent 3-stat banner: 10K+ Farmers, 20+ Crops, 95% Satisfaction
 * - "OUR MODULES" with 5 numbered cards (01 to 05)
 * - Decorative floating leaves
 */
export const HomePage = () => {
  const { setActiveTab } = useApp();

  const modules = [
    {
      num: '01',
      title: 'Disease Detection',
      desc: 'Upload image and identify diseases',
      tab: 'diagnosis',
      icon: <ScanLine size={20} color="var(--color-forest)" />,
    },
    {
      num: '02',
      title: 'Risk Analysis',
      desc: 'Predict crop risk and yield impact',
      tab: 'risk',
      icon: <Activity size={20} color="var(--color-forest)" />,
    },
    {
      num: '03',
      title: 'Treatment Guidance',
      desc: 'Get university-backed treatment advice',
      tab: 'recommendations',
      icon: <ShieldCheck size={20} color="var(--color-forest)" />,
    },
    {
      num: '04',
      title: 'Agri Marketplace',
      desc: 'Buy fertilizers, seeds and more',
      tab: 'marketplace',
      icon: <ShoppingBag size={20} color="var(--color-forest)" />,
    },
    {
      num: '05',
      title: 'Expert Consultation',
      desc: 'Connect with agriculture experts',
      tab: 'experts',
      icon: <Users size={20} color="var(--color-forest)" />,
    },
  ];

  return (
    <div style={{ width: '100%', position: 'relative', overflow: 'hidden' }}>
      {/* Decorative Floating Leaves */}
      <div
        className="floating-leaf"
        style={{ top: '8%', left: '2%', width: '45px', height: '45px' }}
      >
        <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path
            d="M20 80 C 20 20, 80 20, 80 80 C 50 85, 25 85, 20 80 Z"
            fill="#a3b18a"
            opacity="0.45"
          />
        </svg>
      </div>
      <div
        className="floating-leaf"
        style={{ top: '18%', right: '3%', width: '55px', height: '55px', animationDelay: '-2.5s' }}
      >
        <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path
            d="M30 70 C 15 30, 85 15, 70 85 C 50 80, 35 75, 30 70 Z"
            fill="#84a98c"
            opacity="0.5"
          />
        </svg>
      </div>

      {/* 1. Hero Section (Screen 1 in reference mockup) */}
      <section
        style={{
          maxWidth: '1240px',
          margin: '0 auto',
          padding: '7.5rem 1.5rem 2.5rem',
          position: 'relative',
        }}
      >
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            alignItems: 'center',
            gap: '3rem',
            marginBottom: '3rem',
          }}
        >
          {/* Left Column: Bold 3-line Headline & CTAs */}
          <div>
            <h1
              className="hero-display-title"
              style={{
                marginBottom: '1.25rem',
                letterSpacing: '-0.02em',
              }}
            >
              SMART<br />
              AGRICULTURE<br />
              AI ASSISTANT
            </h1>

            <p
              style={{
                fontSize: '1.15rem',
                color: 'var(--text-secondary)',
                lineHeight: 1.6,
                maxWidth: '480px',
                marginBottom: '2rem',
              }}
            >
              Detect crop diseases. Get expert guidance. Find the right products. Grow smarter.
            </p>

            {/* Action Buttons */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '1rem',
                flexWrap: 'wrap',
              }}
            >
              <button
                type="button"
                className="btn-agri-primary"
                onClick={() => {
                  setActiveTab('diagnosis');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
              >
                <span>DIAGNOSE MY CROP</span>
                <ArrowRight size={16} />
              </button>

              <button
                type="button"
                className="btn-agri-secondary"
                onClick={() => {
                  setActiveTab('marketplace');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
              >
                EXPLORE MARKETPLACE
              </button>
            </div>
          </div>

          {/* Right Column: Farmer Image with Floating Badge */}
          <div
            style={{
              position: 'relative',
              display: 'flex',
              justifyContent: 'center',
            }}
          >
            <div
              style={{
                width: '100%',
                maxWidth: '520px',
                aspectRatio: '4 / 3',
                borderRadius: '24px',
                overflow: 'hidden',
                boxShadow: '0 16px 38px rgba(13, 56, 35, 0.12)',
                border: '4px solid #ffffff',
                position: 'relative',
              }}
            >
              <img
                src={heroFarmerImg}
                alt="Farmer in healthy sunlit crop field"
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  display: 'block',
                }}
              />
            </div>

            {/* Floating Badge (Healthy Crops, Better Tomorrow) */}
            <div
              style={{
                position: 'absolute',
                top: '40%',
                right: '-10px',
                backgroundColor: '#ffffff',
                padding: '0.75rem 1.25rem',
                borderRadius: 'var(--radius-pill)',
                boxShadow: '0 8px 24px rgba(13, 56, 35, 0.14)',
                border: '1px solid var(--color-card-border)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.65rem',
                animation: 'floatSlow 5s ease-in-out infinite',
              }}
            >
              <div
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  backgroundColor: '#e8f5e9',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Sprout size={18} color="var(--color-accent-green)" />
              </div>
              <div style={{ textAlign: 'left' }}>
                <div style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--color-forest)', lineHeight: 1.2 }}>
                  Healthy Crops
                </div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                  Better Tomorrow
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Translucent 3-Stat Card Across Hero Bottom */}
        <div
          style={{
            backgroundColor: 'rgba(255, 255, 255, 0.85)',
            backdropFilter: 'blur(10px)',
            border: '1px solid var(--color-card-border)',
            borderRadius: '20px',
            padding: '1.5rem 2rem',
            boxShadow: 'var(--shadow-card)',
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '1.5rem',
            alignItems: 'center',
          }}
        >
          {/* Stat 1 */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div
              style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                backgroundColor: '#e8f5e9',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Sprout size={22} color="var(--color-accent-green)" />
            </div>
            <div>
              <div style={{ fontSize: '1.4rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                15+ Crops
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Supported with verified advice
              </div>
            </div>
          </div>

          {/* Stat 2 */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div
              style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                backgroundColor: '#ecfccb',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Wheat size={22} color="#4d7c0f" />
            </div>
            <div>
              <div style={{ fontSize: '1.4rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                36 Districts
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Maharashtra market &amp; crop info
              </div>
            </div>
          </div>

          {/* Stat 3 */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div
              style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                backgroundColor: '#fef3c7',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Star size={22} color="#92400e" />
            </div>
            <div>
              <div style={{ fontSize: '1.4rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                3 Languages
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                English, Marathi &amp; Hindi
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. "FARMER SERVICES" Section */}
      <section
        style={{
          maxWidth: '1240px',
          margin: '0 auto',
          padding: '2rem 1.5rem 5rem',
        }}
      >
        <div style={{ marginBottom: '1.75rem' }}>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.75rem, 3.5vw, 2.5rem)',
              textTransform: 'uppercase',
              color: 'var(--color-forest)',
              letterSpacing: '-0.01em',
            }}
          >
            HOW WE CAN HELP
          </h2>
        </div>

        {/* 5 Horizontal Module Cards */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {modules.map((m) => (
            <div
              key={m.num}
              onClick={() => {
                setActiveTab(m.tab);
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '16px',
                border: '1px solid var(--color-card-border)',
                padding: '1.5rem',
                boxShadow: 'var(--shadow-sm)',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-3px)';
                e.currentTarget.style.boxShadow = 'var(--shadow-hover)';
                e.currentTarget.style.borderColor = 'var(--color-forest)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
                e.currentTarget.style.borderColor = 'var(--color-card-border)';
              }}
            >
              <div>
                <span className="module-step-badge">{m.num}</span>
                <h3
                  style={{
                    fontSize: '1.05rem',
                    fontWeight: 800,
                    color: 'var(--color-forest)',
                    marginBottom: '0.45rem',
                    lineHeight: 1.3,
                  }}
                >
                  {m.title}
                </h3>
                <p
                  style={{
                    fontSize: '0.825rem',
                    color: 'var(--text-secondary)',
                    lineHeight: 1.45,
                  }}
                >
                  {m.desc}
                </p>
              </div>

              <div
                style={{
                  marginTop: '1.25rem',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  paddingTop: '0.75rem',
                  borderTop: '1px solid rgba(13, 56, 35, 0.06)',
                }}
              >
                <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                  Explore
                </span>
                <ArrowRight size={14} color="var(--color-forest)" />
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};

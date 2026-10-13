import React from 'react';
import { ShieldCheck, CloudSun, UserCheck } from 'lucide-react';

/**
 * FeatureBand Component (Template-derived from AgriCulture about section):
 * Deep Forest (#01472e) band with overlapping rounded image on one side
 * and title + 3 icon rows on the other side.
 */
export const FeatureBand = ({
  title = 'Why Verified Guidance Matters',
  subtitle = 'Scientific Validation & Ground Truth',
  imageSrc = 'https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=800&q=80',
  imageAlt = 'Agronomic field inspection',
}) => {
  const features = [
    {
      icon: ShieldCheck,
      title: 'Evidence-Ranked Recommendations',
      desc: 'Treatments derived strictly from peer-reviewed ICAR field trials and registered CIBRC regulatory standards.',
    },
    {
      icon: CloudSun,
      title: 'Meteorological Risk Telemetry',
      desc: 'Anticipates foliar moisture and thermal spikes before pathogen lesions manifest visibly across the canopy.',
    },
    {
      icon: UserCheck,
      title: 'Human-in-the-Loop Expert Fallback',
      desc: 'Automatic escalation to university pathologists whenever diagnostic confidence falls below 70%.',
    },
  ];

  return (
    <div
      style={{
        backgroundColor: 'var(--color-forest)',
        borderRadius: 'var(--radius-section)',
        padding: 'clamp(3rem, 6vw, 6rem) clamp(1.5rem, 4vw, 4rem)',
        color: 'var(--color-cream)',
        position: 'relative',
        overflow: 'hidden',
        boxShadow: 'var(--shadow-deep)',
      }}
    >
      <div className="grid-cols-2" style={{ alignItems: 'center', gap: 'clamp(2rem, 5vw, 4.5rem)' }}>
        {/* Left: Overlapping Rounded Image */}
        <div style={{ position: 'relative' }}>
          <div
            style={{
              borderRadius: 'var(--radius-card)',
              overflow: 'hidden',
              boxShadow: 'var(--shadow-floating)',
              border: '1px solid rgba(163, 177, 138, 0.4)',
              aspectRatio: '4/3',
              background: 'linear-gradient(135deg, rgba(204, 213, 174, 0.3) 0%, rgba(1, 71, 46, 0.8) 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <img
              src={imageSrc}
              alt={imageAlt}
              loading="lazy"
              onError={(e) => { e.target.style.display = 'none'; }}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                display: 'block',
              }}
            />
          </div>
          {/* Subtle Accent Pill */}
          <div
            style={{
              position: 'absolute',
              bottom: '-1.25rem',
              right: '2rem',
              backgroundColor: 'var(--color-sage)',
              color: 'var(--color-forest)',
              padding: '0.65rem 1.5rem',
              borderRadius: 'var(--radius-pill)',
              fontFamily: 'var(--font-body)',
              fontSize: '0.75rem',
              fontWeight: 800,
              letterSpacing: '0.2em',
              textTransform: 'uppercase',
              boxShadow: 'var(--shadow-card)',
            }}
          >
            Empirical Rigor
          </div>
        </div>

        {/* Right: Content & 3 Icon Rows */}
        <div>
          <span className="label-tracked-light" style={{ display: 'block', marginBottom: '0.75rem' }}>
            {subtitle}
          </span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2.2rem, 4.5vw, 3.8rem)',
              lineHeight: 1.05,
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              marginBottom: '2rem',
              color: 'var(--color-cream)',
            }}
          >
            {title}
          </h2>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
            {features.map((feat, idx) => {
              const IconComp = feat.icon;
              return (
                <div key={idx} style={{ display: 'flex', gap: '1.25rem', alignItems: 'flex-start' }}>
                  <div
                    style={{
                      width: '48px',
                      height: '48px',
                      borderRadius: '1.25rem',
                      backgroundColor: 'rgba(204, 213, 174, 0.15)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'var(--color-sage)',
                      flexShrink: 0,
                    }}
                  >
                    <IconComp size={22} strokeWidth={2} />
                  </div>
                  <div>
                    <h4
                      style={{
                        fontSize: '1.1rem',
                        fontWeight: 700,
                        color: 'var(--color-cream)',
                        marginBottom: '0.35rem',
                      }}
                    >
                      {feat.title}
                    </h4>
                    <p
                      style={{
                        fontSize: '0.9rem',
                        lineHeight: 1.55,
                        color: 'rgba(254, 250, 224, 0.75)',
                      }}
                    >
                      {feat.desc}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

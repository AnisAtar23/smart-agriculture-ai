import React from 'react';
import { Card } from './Card';
import { ArrowUpRight, Scan, CloudSun, ShieldCheck, ShoppingBag, MessageSquareShare } from 'lucide-react';

/**
 * ModuleGrid Component (Template-derived from AgriCulture services section):
 * Numbered cards 01-05 with number in Moss top-right, thin-line Forest icon, title, 2-line description, link.
 */
export const ModuleGrid = ({ onSelectModule }) => {
  const modules = [
    {
      id: 'diagnosis',
      number: '01',
      title: 'AI Crop Diagnosis',
      desc: 'Dual-stage CNN pathogen classification & YOLO lesion localization with automatic confidence gating.',
      icon: Scan,
      route: 'diagnosis',
    },
    {
      id: 'risk',
      number: '02',
      title: 'Environmental Risk',
      desc: 'NASA POWER satellite weather telemetry ingested into XGBoost microclimate outbreak models.',
      icon: CloudSun,
      route: 'risk',
    },
    {
      id: 'recommendations',
      number: '03',
      title: 'Smart Guidance',
      desc: 'CIBRC-approved organic, biological, and conventional management options ranked by field efficacy.',
      icon: ShieldCheck,
      route: 'recommendations',
    },
    {
      id: 'marketplace',
      number: '04',
      title: 'Agri Marketplace',
      desc: 'Direct catalog strictly mapped to validated guidance. Compare multi-seller prices and delivery.',
      icon: ShoppingBag,
      route: 'marketplace',
    },
    {
      id: 'experts',
      number: '05',
      title: 'Expert Connect',
      desc: 'Low-confidence diagnostic specimens escalate to certified agronomists with complete triage records.',
      icon: MessageSquareShare,
      route: 'experts',
    },
  ];

  return (
    <div className="grid-cols-5" style={{ gap: '1.25rem' }}>
      {modules.map((m) => {
        const IconComponent = m.icon;
        return (
          <Card
            key={m.id}
            interactive
            onClick={() => onSelectModule && onSelectModule(m.route)}
            style={{
              padding: '2rem 1.75rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              minHeight: '260px',
            }}
          >
            {/* Top Row: Icon & Moss Number */}
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
              <div
                style={{
                  width: '46px',
                  height: '46px',
                  borderRadius: '1.25rem',
                  backgroundColor: 'rgba(1, 71, 46, 0.08)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'var(--color-forest)',
                }}
              >
                <IconComponent size={24} strokeWidth={1.75} />
              </div>
              <span
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: '2rem',
                  lineHeight: 1,
                  color: 'var(--color-moss)',
                  letterSpacing: '-0.02em',
                }}
              >
                {m.number}
              </span>
            </div>

            {/* Content Row */}
            <div>
              <h3
                style={{
                  fontSize: '1.15rem',
                  fontWeight: 700,
                  marginBottom: '0.6rem',
                  color: 'var(--color-forest)',
                }}
              >
                {m.title}
              </h3>
              <p
                style={{
                  fontSize: '0.875rem',
                  lineHeight: 1.5,
                  color: 'var(--text-muted)',
                }}
              >
                {m.desc}
              </p>
            </div>

            {/* Bottom Link Arrow */}
            <div
              style={{
                marginTop: '1.25rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.4rem',
                color: 'var(--color-forest)',
                fontSize: '0.75rem',
                fontWeight: 700,
                textTransform: 'uppercase',
                letterSpacing: '0.2em',
              }}
            >
              <span>Explore</span>
              <ArrowUpRight size={14} />
            </div>
          </Card>
        );
      })}
    </div>
  );
};

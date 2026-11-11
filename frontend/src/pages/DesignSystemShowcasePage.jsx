import React, { useState } from 'react';
import { Button } from '../components/Button';
import { Card } from '../components/Card';
import { Badge, SimulatedBadge } from '../components/Badge';
import { ConfidenceRing } from '../components/ConfidenceRing';
import { Input, Select } from '../components/Input';
import { ModuleGrid } from '../components/ModuleGrid';
import { FeatureBand } from '../components/FeatureBand';
import { PhotoCarousel } from '../components/PhotoCarousel';
import { PostCard } from '../components/PostCard';
import { ProductCard } from '../components/ProductCard';
import { FloatingImage } from '../components/FloatingImage';
import { Reveal } from '../components/Reveal';
import {
  Sparkles,
  ShieldCheck,
  AlertTriangle,
  Compass,
} from 'lucide-react';

/**
 * Design System Showcase Page (/design-system):
 * Comprehensive interactive reference verifying all tokens, typography,
 * buttons, cards, badges, and template-derived components.
 */
export const DesignSystemShowcasePage = () => {
  const [testInput, setTestInput] = useState('');
  const [testSelect, setTestSelect] = useState('tomato');

  const colorSwatches = [
    { name: 'Forest', hex: '#01472e', role: 'Primary Brand, Dark Blocks & Text', textColor: '#fefae0' },
    { name: 'Sage', hex: '#ccd5ae', role: 'Hero Canvas, Pills, Soft Accents', textColor: '#01472e' },
    { name: 'Olive', hex: '#e9edc9', role: 'Section Surfaces, Secondary Cards', textColor: '#01472e' },
    { name: 'Cream', hex: '#fefae0', role: 'Page Canvas, Light Surface', textColor: '#01472e' },
    { name: 'Moss', hex: '#a3b18a', role: 'Borders, Numeric Identifiers', textColor: '#01472e' },
    { name: 'Clay', hex: '#b5532f', role: 'Status: Severe / High Risk / Low Confidence', textColor: '#ffffff' },
    { name: 'Amber', hex: '#c98a1b', role: 'Status: Moderate / Simulated Warning', textColor: '#ffffff' },
  ];

  return (
    <div style={{ paddingBottom: '6rem' }}>
      {/* Page Header */}
      <div className="page-container" style={{ paddingBottom: '2.5rem' }}>
        <Reveal>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Design Reference</span>
            <span className="label-tracked">SPECIFICATION V1.0</span>
          </div>
          <h1 className="text-page-title" style={{ marginBottom: '1rem' }}>
            Forest & Sage Design System
          </h1>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)', maxWidth: '780px', lineHeight: 1.6 }}>
            A tailored, organic aesthetic engineered for the Smart Agriculture AI Assistant. Grounded in rich earthy contrast, Anton display typography, tactile 2.5rem corners, and hardware-accelerated motion.
          </p>
        </Reveal>
      </div>

      <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '0 1.5rem', display: 'flex', flexDirection: 'column', gap: '4rem' }}>
        {/* 1. Color Palette Tokens */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">01. Chromatic Foundations</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Tailored Color Palette</h2>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
              gap: '1.25rem',
            }}
          >
            {colorSwatches.map((swatch, idx) => (
              <div
                key={idx}
                style={{
                  borderRadius: 'var(--radius-card)',
                  backgroundColor: swatch.hex,
                  color: swatch.textColor,
                  padding: '1.75rem 1.25rem',
                  boxShadow: 'var(--shadow-card)',
                  border: '1px solid rgba(163, 177, 138, 0.4)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  minHeight: '170px',
                }}
              >
                <div>
                  <div style={{ fontSize: '1.1rem', fontWeight: 800 }}>{swatch.name}</div>
                  <div style={{ fontFamily: 'monospace', fontSize: '0.85rem', opacity: 0.9, marginTop: '0.2rem' }}>
                    {swatch.hex}
                  </div>
                </div>
                <div style={{ fontSize: '0.75rem', opacity: 0.85, lineHeight: 1.35, marginTop: '1rem' }}>
                  {swatch.role}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* 2. Typography Scale */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">02. Editorial Hierarchy</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Display & Body Typography</h2>
          </div>

          <Card surface="white" style={{ padding: '2.5rem', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <div>
              <div className="label-tracked" style={{ marginBottom: '0.5rem' }}>Page Display Title — clamp(3.5rem, 9vw, 8rem)</div>
              <div className="text-page-title">
                PATHOGEN DIAGNOSTICS
              </div>
            </div>

            <div style={{ borderTop: '1px solid rgba(163, 177, 138, 0.3)', paddingTop: '1.5rem' }}>
              <div className="label-tracked" style={{ marginBottom: '0.5rem' }}>Tracked Labels & Buttons — Uppercase, letter-spacing 0.25em</div>
              <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap' }}>
                <span className="label-tracked">PHYTOPHTHORA INFESTANS</span>
                <span className="label-tracked">GOVERNMENT-APPROVED OPTION</span>
                <span className="label-tracked">WEATHER TELEMETRY</span>
              </div>
            </div>

            <div style={{ borderTop: '1px solid rgba(163, 177, 138, 0.3)', paddingTop: '1.5rem' }}>
              <div className="label-tracked" style={{ marginBottom: '0.5rem' }}>Body Text — Inter 400 & 700, 16px minimum</div>
              <p style={{ fontSize: '1rem', color: 'var(--text-primary)', maxWidth: '720px', lineHeight: 1.6 }}>
                Field symptoms initially manifest as water-soaked foliar spots that rapidly enlarge into dark brown necrotic lesions. Early detection via deep neural networks enables targeted micro-dosing before secondary inoculum vectors disperse.
              </p>
            </div>
          </Card>
        </section>

        {/* 3. Button Variants */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">03. Interactive Controls</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Button System</h2>
          </div>

          <Card surface="olive" style={{ padding: '2.25rem' }}>
            <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <Button variant="primary" icon={<Sparkles size={16} />}>
                Primary Action
              </Button>
              <Button variant="secondary" icon={<ShieldCheck size={16} />}>
                Secondary Surface
              </Button>
              <Button variant="outline">
                Outline Pill
              </Button>
              <Button variant="danger" icon={<AlertTriangle size={16} />}>
                Escalate Ticket
              </Button>
              <Button variant="primary" size="sm">
                Small Pill
              </Button>
              <Button variant="primary" disabled>
                Disabled
              </Button>
            </div>

            {/* Circular CTA */}
            <div style={{ marginTop: '2.5rem', display: 'flex', alignItems: 'center', gap: '2rem' }}>
              <button type="button" className="btn-circle-cta">
                <Compass size={22} style={{ marginBottom: '0.25rem' }} />
                <span>Start</span>
                <span style={{ fontSize: '0.62rem', opacity: 0.8 }}>Diagnosis</span>
              </button>
              <div>
                <h4 style={{ fontSize: '1.1rem', marginBottom: '0.2rem' }}>Circular CTA Button</h4>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Interactive focal point featured on Home and Module exploration transitions.
                </p>
              </div>
            </div>
          </Card>
        </section>

        {/* 4. Badges & Simulation Indicators */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">04. Classification & Audit Flags</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Badges & Simulation Badges</h2>
          </div>

          <Card surface="white" style={{ padding: '2.25rem' }}>
            <div style={{ display: 'flex', gap: '0.85rem', flexWrap: 'wrap', alignItems: 'center', marginBottom: '1.5rem' }}>
              <SimulatedBadge label="SIMULATED DETECTION (DEMO)" />
              <SimulatedBadge label="SIMULATED OUTBREAK RISK (DEMO)" />
              <Badge variant="forest">Grade A Efficacy</Badge>
              <Badge variant="sage">Organic Certified</Badge>
              <Badge variant="clay">Severe Outbreak</Badge>
              <Badge variant="amber">Moderate Risk</Badge>
            </div>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
              <strong>Audit Policy:</strong> Every simulated value produced by untrained models carries a visible Amber "Simulated" badge in the UI and <code>is_simulated: true</code> in the API payload. Verified AI predictions never display this flag.
            </p>
          </Card>
        </section>

        {/* 5. Metrics: ConfidenceRing */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">05. Diagnostic Telemetry</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>ConfidenceRing Component</h2>
          </div>

          <Card surface="white" style={{ padding: '2.5rem' }}>
            <div style={{ display: 'flex', gap: '3rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <ConfidenceRing confidence={0.94} size={130} label="High Confidence" />
              <ConfidenceRing confidence={0.62} size={130} label="Escalation Trigger (<70%)" />
              <div style={{ maxWidth: '420px' }}>
                <h4 style={{ fontSize: '1.15rem', marginBottom: '0.35rem' }}>Automated Threshold Routing</h4>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                  Confidence &ge; 70% displays Forest (#01472e) and opens validated treatments. Confidence below 70% triggers Clay (#b5532f), alerts the farmer, and surfaces the Agronomist Escalation ticket button.
                </p>
              </div>
            </div>
          </Card>
        </section>

        {/* 6. Form Controls */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">06. Inputs & Selectors</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Form Elements</h2>
          </div>

          <Card surface="white" style={{ padding: '2.5rem' }}>
            <div className="grid-cols-2" style={{ gap: '2rem' }}>
              <Input
                label="Farm Belting Coordinates"
                placeholder="e.g. 18.5204° N, 73.8567° E"
                value={testInput}
                onChange={(e) => setTestInput(e.target.value)}
              />
              <Select
                label="Host Crop Cultivar"
                value={testSelect}
                onChange={(e) => setTestSelect(e.target.value)}
                options={[
                  { value: 'tomato', label: 'Tomato (Solanum lycopersicum)' },
                  { value: 'potato', label: 'Potato (Solanum tuberosum)' },
                  { value: 'pepper', label: 'Pepper Bell (Capsicum annuum)' },
                ]}
              />
            </div>
          </Card>
        </section>

        {/* 7. Template-Derived: ModuleGrid */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">07. Services Section Mapping</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>ModuleGrid (01 — 05)</h2>
          </div>
          <ModuleGrid onSelectModule={(route) => console.log('Selected:', route)} />
        </section>

        {/* 8. Template-Derived: FeatureBand */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">08. About Section Mapping</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>FeatureBand</h2>
          </div>
          <FeatureBand />
        </section>

        {/* 9. Template-Derived: PhotoCarousel */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">09. Services-2 Section Mapping</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>PhotoCarousel (Crops We Cover)</h2>
          </div>
          <PhotoCarousel />
        </section>

        {/* 10. Template-Derived: PostCard */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">10. Recent Posts Mapping</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>PostCard (Knowledge Hub)</h2>
          </div>
          <div className="grid-cols-3">
            <PostCard
              crop="Tomato"
              title="Early Blight Management: Concentric Lesion Diagnostic Guide"
              evidence="Grade A Field Trial"
              readTime="5 min"
            />
            <PostCard
              crop="Potato"
              title="Phytophthora infestans Outbreak Forecasting with Weather Forecast"
              evidence="Grade A Weather Study"
              readTime="7 min"
            />
            <PostCard
              crop="Pepper Bell"
              title="Xanthomonas campestris: Copper Hydroxide vs Bacillus subtilis"
              evidence="Grade B Clinical Trial"
              readTime="4 min"
            />
          </div>
        </section>

        {/* 11. ProductCard with Hover Overlay */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">11. Commerce Catalog Card</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>ProductCard (Hover Scale & Rising Quick Add)</h2>
          </div>
          <div className="grid-cols-3">
            <ProductCard
              name="Trichoderma viride 1% WP"
              category="Bio-Fungicide"
              validatedFor="Early Blight"
              priceRange="₹180 - ₹220"
              distanceKm={14}
              onQuickAdd={() => alert('Quick Add triggered!')}
            />
            <ProductCard
              name="Bacillus subtilis 2% AS"
              category="Biological Input"
              validatedFor="Bacterial Spot"
              priceRange="₹310 - ₹350"
              distanceKm={8}
              onQuickAdd={() => alert('Quick Add triggered!')}
            />
            <ProductCard
              name="Copper Oxychloride 50% WP"
              category="Conventional Input"
              validatedFor="Late Blight"
              priceRange="₹275 - ₹310"
              distanceKm={22}
              onQuickAdd={() => alert('Quick Add triggered!')}
            />
          </div>
        </section>

        {/* 12. FloatingImage */}
        <section>
          <div style={{ marginBottom: '1.5rem' }}>
            <span className="label-tracked">12. Floating & Parallax Geometry</span>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>FloatingImage (3rem Corners)</h2>
          </div>
          <div style={{ display: 'flex', gap: '3rem', flexWrap: 'wrap', alignItems: 'center' }}>
            <FloatingImage
              src="https://images.unsplash.com/photo-1592841200221-a6898f307baa?auto=format&fit=crop&w=400&q=80"
              width="240px"
              height="240px"
            />
            <FloatingImage
              src="https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=400&q=80"
              width="240px"
              height="240px"
              delayed
            />
            <div style={{ maxWidth: '400px' }}>
              <h4 style={{ fontSize: '1.15rem', marginBottom: '0.35rem' }}>@keyframes float + Parallax</h4>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                Subtle organic floating motion with 3rem corner curvature and soft tinted shadows. Automatically disables when user activates <code>prefers-reduced-motion</code>.
              </p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};

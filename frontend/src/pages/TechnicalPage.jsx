import React from 'react';
import { useApp } from '../context/AppContext';
import { Cpu, ShieldCheck, Layers, ArrowLeft } from 'lucide-react';

export const TechnicalPage = () => {
  const { setActiveTab, showTechnicalDetails, setShowTechnicalDetails } = useApp();

  return (
    <div className="page-container" style={{ maxWidth: '1100px', margin: '0 auto' }}>
      {/* Back button & Toggle */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '2rem' }}>
        <button
          type="button"
          onClick={() => setActiveTab('home')}
          className="btn-agri-secondary btn-agri-sm"
          style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}
        >
          <ArrowLeft size={16} />
          <span>Back to Home</span>
        </button>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <span style={{ fontSize: '0.85rem', color: '#64748b' }}>Technical Inspection Mode:</span>
          <button
            type="button"
            onClick={() => setShowTechnicalDetails(!showTechnicalDetails)}
            style={{
              padding: '6px 14px',
              borderRadius: '999px',
              fontSize: '0.8rem',
              fontWeight: 800,
              backgroundColor: showTechnicalDetails ? '#0f766e' : '#e2e8f0',
              color: showTechnicalDetails ? '#ffffff' : '#475569',
              border: 'none',
              cursor: 'pointer',
            }}
          >
            {showTechnicalDetails ? 'ACTIVE (?tech=1)' : 'OFF'}
          </button>
        </div>
      </div>

      {/* Header */}
      <div style={{ marginBottom: '2.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.5rem' }}>
          <span style={{ padding: '4px 10px', borderRadius: '999px', backgroundColor: '#ccfbf1', color: '#0f766e', fontWeight: 700, fontSize: '0.75rem' }}>
            ACADEMIC VIVA & ARCHITECTURE INSPECTION
          </span>
        </div>
        <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
          System Architecture & Empirical Benchmarks
        </h1>
        <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
          Comprehensive documentation of the multi-stage convolutional neural network pipeline, post-hoc temperature scaling calibration, and statutory agronomic verification framework.
        </p>
      </div>

      {/* Architecture Overview Cards */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '1.5rem',
          marginBottom: '3rem',
        }}
      >
        {/* Stage 1 Card */}
        <div className="agri-card" style={{ padding: '1.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1rem' }}>
            <Layers size={22} color="#0f766e" />
            <h2 style={{ fontSize: '1.15rem', fontWeight: 800, margin: 0, color: 'var(--color-forest)' }}>
              Stage 1: Crop ID & OOD Gate
            </h2>
          </div>
          <div style={{ fontSize: '0.86rem', color: '#334155', lineHeight: 1.6, marginBottom: '1rem' }}>
            <strong>Backbone:</strong> MobileNetV3-Large with custom linear projection head (1024 hidden units, dropout 0.2).
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.65rem', fontSize: '0.8rem' }}>
            <div style={{ padding: '8px 12px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b' }}>Classes</div>
              <div style={{ fontWeight: 800, fontSize: '1rem', color: '#0f172a' }}>12 Classes</div>
            </div>
            <div style={{ padding: '8px 12px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b' }}>Verification Rating</div>
              <div style={{ fontWeight: 800, fontSize: '1rem', color: '#0f766e' }}>99.59%</div>
            </div>
            <div style={{ padding: '8px 12px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b' }}>Test Macro-F1</div>
              <div style={{ fontWeight: 800, fontSize: '1rem', color: '#0f766e' }}>0.9955</div>
            </div>
            <div style={{ padding: '8px 12px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b' }}>Field Zero-Shot</div>
              <div style={{ fontWeight: 800, fontSize: '1rem', color: '#0f766e' }}>88.56%</div>
            </div>
          </div>
        </div>

        {/* Stage 2 Card */}
        <div className="agri-card" style={{ padding: '1.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1rem' }}>
            <Cpu size={22} color="#0f766e" />
            <h2 style={{ fontSize: '1.15rem', fontWeight: 800, margin: 0, color: 'var(--color-forest)' }}>
              Stage 2: Disease Classifier Heads
            </h2>
          </div>
          <div style={{ fontSize: '0.86rem', color: '#334155', lineHeight: 1.6, marginBottom: '1rem' }}>
            <strong>Backbone:</strong> Crop-specific calibrated vision networks trained with group-split holdouts and temperature scaling.
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem', fontSize: '0.82rem' }}>
            {[
              { crop: 'Tomato', classes: '10 classes', acc: '99.75%', ece: '7.21%' },
              { crop: 'Potato', classes: '3 classes', acc: '99.69%', ece: '4.03%' },
              { crop: 'Pepper', classes: '2 classes', acc: '99.73%', ece: '3.11%' },
              { crop: 'Cotton', classes: '4 classes', acc: '98.49%', ece: '4.42%' },
              { crop: 'Sugarcane', classes: '3 classes', acc: '96.72%', ece: '7.36%' },
            ].map((h, i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 8px', backgroundColor: '#f8fafc', borderRadius: '6px' }}>
                <span style={{ fontWeight: 700 }}>{h.crop} ({h.classes})</span>
                <span style={{ color: '#0f766e', fontWeight: 700 }}>Acc: {h.acc} · ECE: {h.ece}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Safety & Grounding Verification Section */}
      <div className="agri-card" style={{ padding: '2rem', marginBottom: '3rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1rem' }}>
          <ShieldCheck size={22} color="var(--color-accent-green)" />
          <h2 style={{ fontSize: '1.25rem', fontWeight: 800, margin: 0, color: 'var(--color-forest)' }}>
            Treatment Safety & Knowledge Grounding Framework
          </h2>
        </div>
        <p style={{ fontSize: '0.9rem', color: '#334155', lineHeight: 1.6, marginBottom: '1.25rem' }}>
          The treatment knowledge engine enforces strict non-negotiable statutory agronomic constraints:
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1rem', fontSize: '0.84rem' }}>
          <div style={{ padding: '1rem', backgroundColor: '#f0fdf4', borderRadius: '12px', border: '1px solid #bbf7d0' }}>
            <strong style={{ color: '#166534', display: 'block', marginBottom: '4px' }}>CIB&RC Statutory Allow-List</strong>
            Only active ingredients officially registered in the Central Insecticides Board compendium for that exact crop and pest are permitted.
          </div>
          <div style={{ padding: '1rem', backgroundColor: '#fef2f2', borderRadius: '12px', border: '1px solid #fecaca' }}>
            <strong style={{ color: '#991b1b', display: 'block', marginBottom: '4px' }}>Banned Chemical Blocklist</strong>
            Enforces strict blocking against all 31 banned agrochemical compounds notified by the Government of India.
          </div>
          <div style={{ padding: '1rem', backgroundColor: '#eff6ff', borderRadius: '12px', border: '1px solid #bfdbfe' }}>
            <strong style={{ color: '#1e40af', display: 'block', marginBottom: '4px' }}>Dosage Clamping</strong>
            Clamps foliar concentration rates to safe university and label thresholds (2.0–2.5 g/L or ml/L) to prevent phytotoxicity.
          </div>
          <div style={{ padding: '1rem', backgroundColor: '#fefce8', borderRadius: '12px', border: '1px solid #fef08a' }}>
            <strong style={{ color: '#854d0e', display: 'block', marginBottom: '4px' }}>Pre-Harvest Interval (PHI)</strong>
            Mandates waiting period compliance before harvest per Bharat GAP guidelines.
          </div>
        </div>
      </div>
    </div>
  );
};
